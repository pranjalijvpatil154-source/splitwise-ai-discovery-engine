"""HTTP API and static server tests against a real threaded server on a temporary database."""

from __future__ import annotations

import base64
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import ROOT  # noqa: E402,F401

from engine import ingestion, server, spreadsheet  # noqa: E402


class ServerFixture(unittest.TestCase):
    """Each test gets its own server and freshly seeded temporary database."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="sed_server_test_")
        self.db_path = Path(self._tmp.name) / "test.db"
        self.httpd = server.make_server("127.0.0.1", 0, db_path=self.db_path, quiet=True)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)
        self._tmp.cleanup()

    def call(self, method, path, body=None, headers=None, raw=None):
        hdrs = dict(headers or {})
        data = raw
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        elif raw is not None:
            hdrs.setdefault("Content-Type", "application/json")
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = resp.read()
                status = resp.status
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        except urllib.error.HTTPError as exc:
            payload = exc.read()
            status = exc.code
            resp_headers = {k.lower(): v for k, v in exc.headers.items()}
        ctype = resp_headers.get("content-type", "")
        if "json" in ctype and payload:
            parsed = json.loads(payload.decode("utf-8"))
        else:
            parsed = payload.decode("utf-8", "replace")
        return status, parsed, resp_headers


class StaticAndReadApiTests(ServerFixture):
    def test_static_files_headers_and_traversal_blocking(self):
        st, body, hdrs = self.call("GET", "/")
        self.assertEqual(st, 200)
        self.assertIn("text/html", hdrs["content-type"])
        self.assertIn('<div id="app"', body)
        self.assertIn("default-src 'self'", hdrs.get("content-security-policy", ""))
        self.assertEqual(hdrs.get("x-content-type-options"), "nosniff")
        self.assertEqual(hdrs.get("x-frame-options"), "DENY")
        self.assertEqual(hdrs.get("referrer-policy"), "no-referrer")

        for path, ctype_part, min_len in (
            ("/app.js", "javascript", 1000),
            ("/styles.css", "text/css", 1000),
            ("/favicon.svg", "svg", 100),
        ):
            with self.subTest(path=path):
                st, body, hdrs = self.call("GET", path)
                self.assertEqual(st, 200)
                self.assertIn(ctype_part, hdrs["content-type"])
                self.assertGreater(len(body), min_len)

        for path in ("/engine/db.py", "/%2e%2e/engine/config.py", "/..%2fengine/config.py", "/nope.txt", "/.hidden"):
            with self.subTest(path=path):
                st, _, _ = self.call("GET", path)
                self.assertEqual(st, 404)

        st, body, hdrs = self.call("HEAD", "/")
        self.assertEqual(st, 200)
        self.assertEqual(body, "")
        self.assertIn("text/html", hdrs["content-type"])

        st, body, hdrs = self.call("POST", "/")
        self.assertEqual(st, 405)
        self.assertEqual(hdrs.get("allow"), "GET")

    def test_method_not_allowed_errors_include_allow_header_and_unknown_routes_404(self):
        cases = [
            ("PUT", "/api/health", "GET"),
            ("POST", "/api/evidence", "GET"),
            ("GET", "/api/ingest/comment", "POST"),
            ("DELETE", "/api/evaluation", "GET, POST"),
            ("GET", "/api/evaluation/benchmark", "POST"),
            ("GET", "/api/evaluation/custom", "POST"),
            ("DELETE", "/api/report", "GET"),
            ("POST", "/api/export", "GET"),
            ("POST", "/api/golden-set", "GET"),
        ]
        for method, path, allow in cases:
            with self.subTest(method=method, path=path):
                st, body, hdrs = self.call(method, path)
                self.assertEqual(st, 405)
                self.assertEqual(hdrs.get("allow"), allow)
                self.assertIn("error", body)
        st, body, _ = self.call("GET", "/api/does-not-exist")
        self.assertEqual(st, 404)
        self.assertIn("Unknown API endpoint", body["error"])

    def test_health_meta_dashboard_and_counts(self):
        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(st, 200)
        self.assertEqual(health["status"], "ok")
        self.assertEqual(health["evidence"], 66)
        self.assertEqual(health["sources"], 28)
        self.assertIn("provider", health)
        self.assertNotIn("api_key", json.dumps(health))

        st, meta, _ = self.call("GET", "/api/meta")
        self.assertEqual(st, 200)
        for key in ("app", "timing_categories", "themes", "evidence_types", "roles", "segments", "source_types", "provider", "limits", "benchmark", "counts"):
            self.assertIn(key, meta)
        self.assertEqual([t["key"] for t in meta["timing_categories"]], ["fast", "within_7", "after_7", "periodic", "unclear"])
        self.assertEqual(len(meta["themes"]), 9)
        self.assertEqual(meta["counts"], {"evidence": 66, "sources": 28})
        self.assertEqual(len(meta["constraints"]), 4)
        self.assertEqual(meta["benchmark"]["count"], 22)
        self.assertEqual(meta["limits"]["max_batch_items"], 100)
        self.assertEqual(meta["limits"]["max_eval_examples"], 100)
        self.assertNotIn("api_key", json.dumps(meta))

        st, dash, _ = self.call("GET", "/api/dashboard")
        self.assertEqual(st, 200)
        for key in (
            "generated_at", "app", "provider", "corpus", "support_method", "timing_distribution",
            "themes", "themes_total", "opportunities", "opportunities_total", "evaluation",
            "benchmark_evaluation", "source_mix", "evidence_type_mix", "segment_mix",
            "method_group_mix", "method_mentions_total", "contradictions", "caveats", "constraints",
        ):
            self.assertIn(key, dash)
        self.assertEqual(dash["corpus"]["evidence_total"], 66)
        self.assertEqual(dash["corpus"]["support_units_total"], 65)
        self.assertEqual(dash["themes_total"], 9)
        self.assertEqual(len(dash["themes"]), 9)
        self.assertEqual(dash["opportunities_total"], 9)
        self.assertLessEqual(len(dash["opportunities"]), 4)
        self.assertEqual(len(dash["constraints"]), 4)
        self.assertIn("distinct discussions", dash["support_method"]["summary"])
        self.assertIn("confirmed_unit", dash["support_method"])

    def test_evidence_endpoints_filters_and_errors(self):
        st, payload, _ = self.call("GET", "/api/evidence")
        self.assertEqual(st, 200)
        self.assertEqual(payload["total"], 66)
        self.assertEqual(payload["count"], 66)
        self.assertEqual(payload["items"][0]["id"], "E001")
        self.assertEqual(payload["items"][-1]["id"], "E066")

        st, payload, _ = self.call("GET", "/api/evidence?timing=unclear&theme=product_friction&human_only=0")
        self.assertEqual(st, 200)
        self.assertTrue(payload["items"])
        self.assertEqual(payload["count"], len(payload["items"]))
        for item in payload["items"]:
            self.assertEqual(item["timing_category"], "unclear")
            self.assertIn("product_friction", item["themes"])
            self.assertFalse(item["human_validated"])

        st, payload, _ = self.call("GET", "/api/evidence?q=splitwise&evidence_type=opinion")
        self.assertEqual(st, 200)
        self.assertEqual(payload["filters"]["q"], "splitwise")
        self.assertEqual(payload["filters"]["evidence_type"], "opinion")
        for item in payload["items"]:
            self.assertEqual(item["evidence_type"], "opinion")

        st, one, _ = self.call("GET", "/api/evidence/E001")
        self.assertEqual(st, 200)
        self.assertEqual(one["evidence"]["id"], "E001")
        self.assertEqual(one["source"]["id"], "S001")
        self.assertIn("auto_json", one["evidence"])

        for path, status, fragment in (
            ("/api/evidence/E999", 404, "was not found"),
            ("/api/evidence/bad%20id", 400, "Invalid evidence id"),
            ("/api/evidence?timing=bogus", 400, "Unknown timing filter"),
            ("/api/evidence?theme=bogus", 400, "Unknown theme filter"),
            ("/api/evidence?segment=bogus", 400, "Unknown segment filter"),
            ("/api/evidence?evidence_type=bogus", 400, "Unknown evidence_type"),
        ):
            with self.subTest(path=path):
                st, body, _ = self.call("GET", path)
                self.assertEqual(st, status)
                self.assertIn(fragment.split()[0], body["error"])
                self.assertIn(fragment.lower(), body["error"].lower())

    def test_sources_patterns_and_opportunities(self):
        st, sources, _ = self.call("GET", "/api/sources")
        self.assertEqual(st, 200)
        self.assertEqual(sources["count"], 28)
        self.assertEqual(len(sources["sources"]), 28)
        s001 = next(s for s in sources["sources"] if s["id"] == "S001")
        self.assertTrue(s001["url"].startswith("https://news.ycombinator.com/"))
        self.assertTrue(s001["evidence_ids"])
        self.assertEqual(sum(len(s["evidence_ids"]) for s in sources["sources"]), 66)

        st, pat, _ = self.call("GET", "/api/patterns")
        self.assertEqual(st, 200)
        self.assertEqual(len(pat["theme_patterns"]), 9)
        self.assertEqual(len(pat["outcome_patterns"]), 5)
        self.assertEqual(pat["corpus"]["support_units_total"], 65)
        self.assertEqual(pat["timing_distribution"]["total_evidence"], 66)
        self.assertIn("caveats", pat)
        self.assertIn("contradictions_and_nuance", pat)

        st, opps, _ = self.call("GET", "/api/opportunities")
        self.assertEqual(st, 200)
        self.assertEqual(len(opps["opportunities"]), 9)
        self.assertTrue(all(o["content_type"] == "unvalidated_hypothesis" for o in opps["opportunities"]))
        self.assertIn("disclaimer", opps)
        self.assertIn("scoring_rubric", opps)

    def test_golden_set_endpoint_serves_author_confirmed_evaluation(self):
        st, data, _ = self.call("GET", "/api/golden-set")
        self.assertEqual(st, 200)
        self.assertEqual(data["summary"]["n"], 22)
        self.assertEqual(data["summary"]["timing"]["correct"], 19)
        self.assertEqual(data["summary"]["evidence_type"]["correct"], 15)
        self.assertEqual(data["summary"]["themes_exact"]["correct"], 10)
        self.assertEqual(data["summary"]["outcomes"]["disagreement"], 3)
        self.assertEqual([c["id"] for c in data["evidence_log_candidates"]], ["G18", "G19", "G20"])
        self.assertEqual(len(data["per_item"]), 22)
        self.assertEqual(data["metadata"]["label_source"], "author_confirmed_ai_drafts")
        self.assertTrue(data["metadata"]["author_verified"])
        self.assertFalse(data["metadata"]["persisted_in_db"])
        self.assertEqual(data["metadata"]["llm_calls"], 0)


class ReportAndExportApiTests(ServerFixture):
    def test_report_json_and_markdown_endpoints(self):
        st, rep, _ = self.call("GET", "/api/report")
        self.assertEqual(st, 200)
        self.assertEqual(len(rep["sections"]), 8)
        self.assertEqual([s["id"] for s in rep["sections"]][-1], "quality_limitations_next")
        self.assertEqual(len(rep["appendices"]), 2)
        self.assertEqual(len(rep["content_type_legend"]), 4)
        self.assertIn("markdown", rep)
        self.assertEqual(rep["meta"]["evaluation_id"], None)
        self.assertEqual(rep["headline_stats"]["benchmark_timing_pct"], 100.0)

        st, rep_dl, hdrs = self.call("GET", "/api/report?download=1")
        self.assertEqual(st, 200)
        self.assertIn("attachment", hdrs.get("content-disposition", ""))
        self.assertIn("shared-expense-research-report.json", hdrs.get("content-disposition", ""))

        st, md, hdrs = self.call("GET", "/api/report.md")
        self.assertEqual(st, 200)
        self.assertIn("text/markdown", hdrs["content-type"])
        self.assertTrue(md.startswith("# Shared Expenses:"))
        self.assertIn("## 8. AI Quality Evaluation, Limitations & Next Research", md)
        self.assertIn("## Appendix A. Source ledger", md)
        self.assertIn("## Appendix B. Evidence ledger", md)
        self.assertIn("inline", hdrs.get("content-disposition", ""))

        st, md_dl, hdrs = self.call("GET", "/api/report.md?download=1")
        self.assertEqual(st, 200)
        self.assertIn("attachment", hdrs.get("content-disposition", ""))
        self.assertEqual(md_dl, md.replace(md, md_dl))

    def test_export_endpoint_contains_machine_readable_corpus(self):
        st, exp, hdrs = self.call("GET", "/api/export")
        self.assertEqual(st, 200)
        self.assertIn("attachment", hdrs.get("content-disposition", ""))
        for key in ("exported_at", "app", "provider", "constraints", "sources", "evidence", "patterns", "opportunities", "evaluation_runs", "latest_evaluation", "latest_benchmark_evaluation", "report"):
            self.assertIn(key, exp)
        self.assertEqual(len(exp["evidence"]), 66)
        self.assertEqual(len(exp["sources"]), 28)
        self.assertEqual(len(exp["report"]["sections"]), 8)
        self.assertEqual(exp["evaluation_runs"], [])


class EvaluationApiTests(ServerFixture):
    CUSTOM_EXAMPLES = [
        {"text": "I paid him back the same day.", "gold": {"timing_category": "fast", "evidence_type": "first_hand_experience", "themes": []}},
        {"id": "CUSTOM2", "text": "I hate asking my friends for money after I pay for dinner, so I usually wait until the end of the month to bring it up.", "gold": {"timing_category": "periodic", "evidence_type": "first_hand_experience", "themes": ["social_discomfort"]}},
    ]

    def test_evaluation_lifecycle_bundled_pinning_and_history(self):
        st, data, _ = self.call("GET", "/api/evaluation")
        self.assertEqual(st, 200)
        self.assertEqual(set(data.keys()), {"evaluation", "latest_bundled_benchmark", "benchmark", "history", "provider"})
        self.assertIsNone(data["evaluation"])
        self.assertIsNone(data["latest_bundled_benchmark"])
        self.assertEqual(data["benchmark"]["count"], 22)
        self.assertEqual(data["history"], [])
        self.assertNotIn("api_key", json.dumps(data["provider"]))

        st, res, _ = self.call("POST", "/api/evaluation/benchmark", {"use_llm": False})
        self.assertEqual(st, 200)
        self.assertEqual(res["summary"]["all_three_fields_exact"]["correct"], 22)
        self.assertEqual(res["summary"]["all_three_fields_exact"]["n"], 22)
        self.assertTrue(res["summary"]["is_bundled_benchmark"])
        self.assertEqual(res["summary"]["evaluation_id"], 1)
        self.assertIn("22 of 22", res["message"])
        self.assertEqual(res["evaluation"]["metrics"]["outcome_counts"]["agreement"], 22)
        self.assertFalse(res["evaluation"]["use_llm"])
        self.assertEqual(res["evaluation"]["llm_predicted_items"], 0)
        bench_id = res["summary"]["evaluation_id"]

        st, cres, _ = self.call("POST", "/api/evaluation/custom", {"examples": self.CUSTOM_EXAMPLES, "labeler": "Test Labeler"})
        self.assertEqual(st, 200)
        self.assertEqual(cres["summary"]["n_examples"], 2)
        self.assertFalse(cres["summary"]["is_bundled_benchmark"])
        self.assertEqual(cres["summary"]["labeler"], "Test Labeler")
        self.assertEqual(cres["summary"]["label_source"], "custom")
        self.assertEqual(cres["summary"]["all_three_fields_exact"]["correct"], 1)
        self.assertEqual(cres["summary"]["outcome_counts"], {"agreement": 1, "partial": 0, "disagreement": 1, "error": 0})
        self.assertFalse(cres["evaluation"]["llm_requested"])
        self.assertFalse(cres["evaluation"]["llm_available"])
        self.assertIn("1 of 2", cres["message"])
        custom_id = cres["summary"]["evaluation_id"]
        self.assertEqual(custom_id, bench_id + 1)

        st, data, _ = self.call("GET", "/api/evaluation")
        self.assertEqual(data["evaluation"]["evaluation_id"], custom_id)
        self.assertEqual(data["latest_bundled_benchmark"]["evaluation_id"], bench_id)
        self.assertEqual([h["evaluation_id"] for h in data["history"]], [custom_id, bench_id])
        self.assertEqual([h["is_bundled_benchmark"] for h in data["history"]], [False, True])

        # The generic POST /api/evaluation endpoint is an alias for custom evaluations.
        st, alias, _ = self.call("POST", "/api/evaluation", {"examples": self.CUSTOM_EXAMPLES[:1], "label_source": "custom"})
        self.assertEqual(st, 200)
        self.assertEqual(alias["summary"]["n_examples"], 1)
        self.assertEqual(alias["summary"]["all_three_fields_exact"]["correct"], 1)
        alias_id = alias["summary"]["evaluation_id"]

        st, data, _ = self.call("GET", "/api/evaluation")
        self.assertEqual(data["evaluation"]["evaluation_id"], alias_id)
        self.assertEqual(data["latest_bundled_benchmark"]["evaluation_id"], bench_id)

        # Report Section 8 stays pinned to the bundled benchmark, never the newer custom runs.
        st, rep, _ = self.call("GET", "/api/report")
        self.assertEqual(rep["meta"]["evaluation_id"], bench_id)
        self.assertIn("22/22", json.dumps(rep["sections"][-1]))
        self.assertNotIn("Test Labeler", json.dumps(rep["sections"][-1]))
        self.assertNotIn("Test Labeler", rep["markdown"])

        # Dashboard exposes both the latest run and the bundled benchmark summary.
        st, dash, _ = self.call("GET", "/api/dashboard")
        self.assertEqual(dash["evaluation"]["evaluation_id"], alias_id)
        self.assertEqual(dash["benchmark_evaluation"]["evaluation_id"], bench_id)
        self.assertEqual(dash["benchmark_evaluation"]["n_examples"], 22)

    def test_custom_evaluation_validation_and_bad_requests(self):
        st, res, _ = self.call("POST", self._custom_path(), {"examples": []})
        self.assertEqual(st, 400)
        self.assertIn("non-empty", res["error"])

        st, res, _ = self.call("POST", self._custom_path(), {"examples": [{"text": "short", "gold": {"timing_category": "fast", "evidence_type": "opinion", "themes": []}}]})
        self.assertEqual(st, 400)
        self.assertIn("too short", res["error"])

        st, res, _ = self.call("POST", self._custom_path(), {"examples": self.CUSTOM_EXAMPLES, "label_source": "Bad Source!"})
        self.assertEqual(st, 400)
        self.assertIn("label_source", res["error"])

        st, res, _ = self.call("POST", self._custom_path(), {"examples": [{"text": "A long enough example.", "gold": {"timing_category": "late", "evidence_type": "opinion", "themes": []}}]})
        self.assertEqual(st, 400)
        self.assertIn("timing_category", res["error"])

        st, res, _ = self.call("POST", self._custom_path(), {"examples": "not-json"})
        self.assertEqual(st, 400)

        st, res, _ = self.call("POST", self._custom_path(), raw=b"{not json")
        self.assertEqual(st, 400)
        self.assertIn("valid UTF-8 JSON", res["error"])

        st, res, _ = self.call("POST", self._custom_path(), raw=b"[]")
        self.assertEqual(st, 400)
        self.assertIn("non-empty", res["error"])

        st, res, hdrs = self.call("POST", self._custom_path(), raw=b'{"examples": []}', headers={"Content-Type": "text/plain"})
        self.assertEqual(st, 415)
        self.assertIn("application/json", res["error"])

        st, res, _ = self.call("POST", "/api/evaluation/benchmark", raw=b"[1, 2]")
        self.assertEqual(st, 400)
        self.assertIn("JSON object", res["error"])

        # None of the rejected requests created a saved run.
        st, data, _ = self.call("GET", "/api/evaluation")
        self.assertEqual(data["history"], [])

    def _custom_path(self):
        return "/api/evaluation/custom"


class EvidenceReviewApiTests(ServerFixture):
    def test_patch_review_dashboard_counts_reset_and_validation(self):
        st, before, _ = self.call("GET", "/api/evidence/E001")
        auto = before["evidence"]["auto_json"]
        self.assertFalse(before["evidence"]["human_validated"])

        patch = {
            "timing_category": "after_7",
            "evidence_type": "opinion",
            "themes": ["forgetfulness", "social_discomfort"],
            "role": "payer",
            "segment": "friends",
            "independent_experience": False,
            "human_notes": "Reviewed in test.",
        }
        st, res, _ = self.call("PATCH", "/api/evidence/E001", patch)
        self.assertEqual(st, 200)
        ev = res["evidence"]
        self.assertTrue(ev["human_validated"])
        self.assertEqual(ev["timing_category"], "after_7")
        self.assertEqual(ev["timing_basis"], "human_validated")
        self.assertEqual(ev["evidence_type"], "opinion")
        self.assertEqual(ev["themes"], ["social_discomfort", "forgetfulness"])  # canonical theme order
        self.assertEqual(ev["role"], "payer")
        self.assertEqual(ev["segment"], "friends")
        self.assertFalse(ev["independent_experience"])
        self.assertEqual(ev["human_notes"], "Reviewed in test.")
        self.assertEqual(ev["auto_json"]["timing_category"], auto["timing_category"])
        self.assertEqual(ev["auto_json"]["evidence_type"], auto["evidence_type"])
        self.assertEqual(ev["excerpt"], before["evidence"]["excerpt"])

        st, filtered, _ = self.call("GET", "/api/evidence?human_only=1")
        self.assertEqual(filtered["count"], 1)
        self.assertEqual(filtered["items"][0]["id"], "E001")
        self.assertEqual(filtered["total"], 66)

        st, dash, _ = self.call("GET", "/api/dashboard")
        self.assertEqual(dash["corpus"]["human_validated"], 1)

        # Reset restores automatic labels and clears the human flag.
        st, rst, _ = self.call("POST", "/api/evidence/E001/reset", {})
        self.assertEqual(st, 200)
        self.assertFalse(rst["evidence"]["human_validated"])
        self.assertEqual(rst["evidence"]["timing_category"], auto["timing_category"])
        self.assertEqual(rst["evidence"]["evidence_type"], auto["evidence_type"])
        self.assertEqual(rst["evidence"]["themes"], auto["themes"])
        self.assertEqual(rst["evidence"]["human_notes"], "")
        st, filtered, _ = self.call("GET", "/api/evidence?human_only=1")
        self.assertEqual(filtered["count"], 0)

        bad_patches = [
            ({"auto_json": {"timing_category": "fast"}}, 400, "cannot be edited"),
            ({"human_validated": True}, 400, "cannot be edited"),
            ({"timing_category": "whenever"}, 400, "timing_category must be"),
            ({"evidence_type": "hearsay"}, 400, "evidence_type must be"),
            ({"role": "boss"}, 400, "role must be"),
            ({"segment": "strangers"}, 400, "segment must be"),
            ({"themes": ["bogus"]}, 400, "Unknown theme"),
            ({"themes": "forgetfulness"}, 400, "themes must be"),
            ({"independent_experience": "yes"}, 400, "must be true or false"),
            ({"human_notes": 123}, 400, "must be a string"),
            ({"human_notes": "x" * 1001}, 400, "limited to 1000"),
            ({}, 400, "No editable fields"),
        ]
        for payload, status, fragment in bad_patches:
            with self.subTest(payload=str(payload)[:50]):
                st, body, _ = self.call("PATCH", "/api/evidence/E001", payload)
                self.assertEqual(st, status)
                self.assertIn(fragment.lower(), body["error"].lower())

        st, body, _ = self.call("PATCH", "/api/evidence/E001", raw=b"[1,2]")
        self.assertEqual(st, 400)
        self.assertIn("JSON object", body["error"])

        st, body, _ = self.call("PATCH", "/api/evidence/E001", raw=b"{bad")
        self.assertEqual(st, 400)
        self.assertIn("valid UTF-8 JSON", body["error"])

        st, body, _ = self.call("PATCH", "/api/evidence/E001", raw=b'{"timing_category": "fast"}', headers={"Content-Type": "text/plain"})
        self.assertEqual(st, 415)

        st, body, _ = self.call("PATCH", "/api/evidence/E999", {"timing_category": "fast"})
        self.assertEqual(st, 404)

        st, body, _ = self.call("GET", "/api/evidence/E001/reset")
        self.assertEqual(st, 405)
        self.assertEqual(body["error"], "Method not allowed. Use POST for this endpoint.")
        st, _, hdrs = self.call("GET", "/api/evidence/E001/reset")
        self.assertEqual(hdrs.get("allow"), "POST")

        st, body, _ = self.call("POST", "/api/evidence/E999/reset", {})
        self.assertEqual(st, 404)


class IngestionApiTests(ServerFixture):
    URL1 = "https://93.184.216.34/api-test/thread-1"
    URL2 = "https://93.184.216.34/api-test/thread-2"

    def test_comment_ingestion_duplicate_and_payload_validation(self):
        payload = {
            "text": "We split the cab fare and my friend paid me back the same day over UPI.",
            "url": self.URL1,
            "title": "API test thread",
            "platform": "Example forum",
            "source_type": "forum_thread",
            "external_id": "api-1",
            "discussion_id": "api-thread-1",
            "author": "RawApiHandle",
            "independent_experience": True,
            "allow_llm": False,
        }
        st, res, _ = self.call("POST", "/api/ingest/comment", payload)
        self.assertEqual(st, 201)
        self.assertTrue(res["created"])
        self.assertEqual(res["evidence"]["id"], "E067")
        # Seed source IDs run up to S401, so the next generated ID is S402.
        self.assertEqual(res["source"]["id"], "S402")
        self.assertEqual(res["evidence"]["timing_category"], "fast")
        self.assertEqual(res["evidence"]["evidence_type"], "first_hand_experience")
        self.assertEqual(res["engine_mode"], "heuristic")
        self.assertNotIn("RawApiHandle", json.dumps(res["evidence"]))
        self.assertTrue(res["evidence"]["author_key"].startswith("a_"))

        st, dup, _ = self.call("POST", "/api/ingest/comment", payload)
        self.assertEqual(st, 200)
        self.assertFalse(dup["created"])
        self.assertTrue(dup["duplicate"])
        self.assertEqual(dup["evidence"]["id"], "E067")

        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["evidence"], 67)
        self.assertEqual(health["sources"], 29)

    def test_comment_ingestion_rejects_bad_requests(self):
        cases = [
            ({"text": "short", "url": self.URL2}, 400, "too short"),
            ({"text": "Long enough text about shared rent.", "url": ""}, 400, "required"),
            ({"text": "Long enough text about shared rent.", "url": "http://127.0.0.1/private"}, 400, "Private"),
            ({"text": "Long enough text about shared rent.", "url": self.URL2, "source_id": "S999"}, 400, "does not exist"),
            ({"text": "Long enough text about shared rent.", "url": self.URL2, "source_type": "unknown_type"}, 400, "Unknown source_type"),
            ([1, 2, 3], 400, "JSON object"),
        ]
        for body, status, fragment in cases:
            with self.subTest(fragment=fragment):
                st, res, _ = self.call("POST", "/api/ingest/comment", body)
                self.assertEqual(st, status)
                self.assertIn(fragment.lower(), res["error"].lower())
        st, res, _ = self.call("POST", "/api/ingest/comment", raw=b"{bad")
        self.assertEqual(st, 400)
        st, res, _ = self.call("POST", "/api/ingest/comment", raw=b'{"text":"long enough text here"}', headers={"Content-Type": "text/plain"})
        self.assertEqual(st, 415)
        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["evidence"], 66)
        self.assertEqual(health["sources"], 28)

    def test_batch_ingestion_and_validation(self):
        first = {"text": "I paid him back the same day via UPI.", "url": self.URL2, "title": "Batch smoke", "platform": "Example forum", "external_id": "batch-1", "independent_experience": True, "allow_llm": False}
        items = [
            first,
            {"text": "We split the cab fare and my friend paid me back the same day over UPI.", "url": self.URL1, "platform": "Example forum", "external_id": "batch-2", "allow_llm": False},
            {"text": "short", "url": self.URL2},
            {"text": "Long enough but the URL is unsafe.", "url": "ftp://bad"},
            # Exact repeat of the first item: counted as a duplicate, not a new record.
            dict(first),
        ]
        st, res, _ = self.call("POST", "/api/ingest/batch", {"items": items})
        self.assertEqual(st, 200)
        self.assertEqual(res["total"], 5)
        self.assertEqual(res["created"], 2)
        self.assertEqual(res["duplicates"], 1)
        self.assertEqual([e["index"] for e in res["errors"]], [2, 3])
        self.assertEqual(res["results"][0]["evidence_id"], "E067")
        self.assertEqual(res["results"][0]["source_id"], "S402")
        self.assertTrue(res["results"][0]["created"])
        self.assertEqual(res["results"][1]["evidence_id"], "E068")
        self.assertEqual(res["results"][1]["source_id"], "S403")
        self.assertTrue(res["results"][1]["created"])
        self.assertFalse(res["results"][2]["created"])
        self.assertTrue(res["results"][2]["duplicate"])
        self.assertEqual(res["results"][2]["evidence_id"], "E067")
        self.assertIn("too short", res["errors"][0]["error"].lower())
        self.assertIn("http", res["errors"][1]["error"].lower())

        # A top-level array is also accepted.
        st, arr, _ = self.call("POST", "/api/ingest/batch", [
            {"text": "I paid him back the next day.", "url": "https://93.184.216.34/api-test/thread-3", "external_id": "arr-1", "independent_experience": True, "allow_llm": False}
        ])
        self.assertEqual(st, 200)
        self.assertEqual(arr["created"], 1)
        self.assertEqual(arr["results"][0]["evidence_id"], "E069")

        bad = [
            ({"items": items, "extra": 1}, "Unknown batch field"),
            ({"items": "nope"}, "items"),
            ({"items": []}, "non-empty"),
            ({"items": [{"text": "x"}] * 101}, "limited to 100"),
            ("not a list or object", "JSON array"),
        ]
        for body, fragment in bad:
            with self.subTest(fragment=fragment):
                st, res, _ = self.call("POST", "/api/ingest/batch", body)
                self.assertEqual(st, 400)
                self.assertIn(fragment.lower(), res["error"].lower())

    def test_public_url_ingestion_with_mocked_fetch_and_url_validation(self):
        fetched = {
            "requested_url": "https://example.org/post",
            "url": "https://example.org/post-final",
            "title": "A public post about splitting rent",
            "text": "My roommates and I use a spreadsheet for shared bills and settle up every month.",
            "available_text_chars": 80,
            "truncated": False,
            "content_type": "text/html",
            "fetched_at": "2026-01-01T00:00:00+00:00",
        }
        with mock.patch.object(ingestion, "fetch_public_url", return_value=fetched):
            st, res, _ = self.call("POST", "/api/ingest/url", {"url": "https://example.org/post", "allow_llm": False})
        self.assertEqual(st, 201)
        self.assertTrue(res["created"])
        self.assertEqual(res["source"]["url"], "https://example.org/post-final")
        self.assertEqual(res["source"]["source_type"], "public_url")
        self.assertFalse(res["evidence"]["independent_experience"])
        self.assertIn("fetch", res)
        self.assertEqual(res["fetch"]["text_chars_analysed"], len(fetched["text"]))
        self.assertIn("preview", res["fetch"])

        with mock.patch.object(ingestion, "fetch_public_url", return_value=fetched):
            st, dup, _ = self.call("POST", "/api/ingest/url", {"url": "https://example.org/post", "allow_llm": False})
        self.assertEqual(st, 200)
        self.assertFalse(dup["created"])

        for body, fragment in (
            ({}, "URL is required"),
            ({"url": 123}, "URL is required"),
            ({"url": "http://127.0.0.1:8765/api/health"}, "standard web ports"),
            ({"url": "https://localhost/page"}, "Local or private"),
            ({"url": "https://93.184.216.34/" + "x" * 2050}, "too long"),
        ):
            with self.subTest(fragment=fragment):
                st, res, _ = self.call("POST", "/api/ingest/url", body)
                self.assertEqual(st, 400)
                self.assertIn(fragment.lower(), res["error"].lower())


class SpreadsheetApiTests(ServerFixture):
    URL1 = "https://93.184.216.34/sheet-api/thread-1"
    URL2 = "https://93.184.216.34/sheet-api/thread-2"

    def _upload(self, path, filename, raw, **extra):
        payload = {"filename": filename, "content_base64": base64.b64encode(raw).decode("ascii")}
        payload.update(extra)
        return self.call("POST", path, payload)

    def _get_bytes(self, path):
        try:
            with urllib.request.urlopen(self.base + path, timeout=30) as resp:
                return resp.status, resp.read(), {k.lower(): v for k, v in resp.headers.items()}
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read(), {k.lower(): v for k, v in exc.headers.items()}

    def test_ingest_template_endpoints_download_valid_xlsx_and_csv(self):
        for base, expected_kind in (
            ("/api/ingest/template", "ingest"),
            ("/api/evaluation/template", "evaluation"),
        ):
            with self.subTest(endpoint=base):
                st, raw, hdrs = self._get_bytes(base + "?format=xlsx")
                self.assertEqual(st, 200)
                self.assertIn("spreadsheetml", hdrs["content-type"])
                self.assertIn("attachment", hdrs.get("content-disposition", ""))
                self.assertIn(".xlsx", hdrs.get("content-disposition", ""))
                self.assertEqual(raw[:2], b"PK")
                parsed = spreadsheet.parse_upload(expected_kind + "-template.xlsx", raw)
                self.assertEqual(len(parsed["rows"]), 3)

                st, text, hdrs = self.call("GET", base + "?format=csv")
                self.assertEqual(st, 200)
                self.assertIn("text/csv", hdrs["content-type"])
                self.assertIn("attachment", hdrs.get("content-disposition", ""))
                self.assertIn(".csv", hdrs.get("content-disposition", ""))
                self.assertTrue(text.startswith("\ufeff"))
                parsed_csv = spreadsheet.parse_upload(expected_kind + "-template.csv", text.encode("utf-8"))
                self.assertEqual(len(parsed_csv["rows"]), 3)

        st, body, _ = self.call("GET", "/api/ingest/template?format=pdf")
        self.assertEqual(st, 400)
        self.assertIn("format must be", body["error"].lower())

        for method, path, allow in (
            ("POST", "/api/ingest/template", "GET"),
            ("POST", "/api/evaluation/template", "GET"),
            ("GET", "/api/ingest/spreadsheet", "POST"),
            ("GET", "/api/evaluation/custom/spreadsheet", "POST"),
        ):
            with self.subTest(method=method, path=path):
                st, body, hdrs = self.call(method, path)
                self.assertEqual(st, 405)
                self.assertEqual(hdrs.get("allow"), allow)
                self.assertIn("error", body)

    def test_spreadsheet_ingestion_endpoint_ingests_xlsx_rows_and_reports_row_errors(self):
        rows = [
            ["text", "url", "title", "platform", "external_id", "independent_experience"],
            ["I paid him back the same day via UPI.", self.URL1, "Sheet API thread", "Example forum", "api-s-1", "true"],
            ["short", self.URL2, "Sheet API thread", "Example forum", "api-s-2", "no"],
            ["We settle up at the end of every month.", self.URL2, "Sheet API thread", "Example forum", "api-s-3", "true"],
        ]
        raw = spreadsheet.build_xlsx(rows, sheet_name="Comments")
        st, res, _ = self._upload("/api/ingest/spreadsheet", "comments.xlsx", raw, defaults={"allow_llm": False})
        self.assertEqual(st, 200)
        self.assertEqual(res["filename"], "comments.xlsx")
        self.assertEqual(res["format"], "xlsx")
        self.assertEqual(res["sheet"], "Comments")
        self.assertEqual(res["total"], 3)
        self.assertEqual(res["created"], 2)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual([e["row"] for e in res["errors"]], [3])
        self.assertIn("too short", res["errors"][0]["error"].lower())
        self.assertEqual([r["row"] for r in res["rows"]], [2, 3, 4])
        self.assertEqual(res["rows"][0]["status"], "created")
        self.assertEqual(res["rows"][0]["evidence_id"], "E067")
        self.assertEqual(res["rows"][0]["source_id"], "S402")
        self.assertEqual(res["rows"][0]["timing_category"], "fast")
        self.assertEqual(res["rows"][0]["evidence_type"], "first_hand_experience")
        self.assertEqual(res["rows"][1]["status"], "error")
        self.assertEqual(res["rows"][2]["status"], "created")
        self.assertEqual(res["rows"][2]["evidence_id"], "E068")
        self.assertIn("timing_category", res["results"][0])
        self.assertIn("themes", res["results"][0])
        self.assertIn("2 created", res["message"])

        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["evidence"], 68)
        self.assertEqual(health["sources"], 30)
        st, one, _ = self.call("GET", "/api/evidence/E067")
        self.assertEqual(st, 200)
        self.assertEqual(one["evidence"]["timing_category"], "fast")
        self.assertTrue(one["evidence"]["independent_experience"])
        self.assertEqual(one["source"]["title"], "Sheet API thread")

        # Re-uploading the same file reports duplicates and stores nothing twice.
        st, again, _ = self._upload("/api/ingest/spreadsheet", "comments.xlsx", raw, defaults={"allow_llm": False})
        self.assertEqual(st, 200)
        self.assertEqual(again["created"], 0)
        self.assertEqual(again["duplicates"], 2)
        self.assertEqual(again["rows"][0]["status"], "duplicate")
        self.assertEqual(again["rows"][0]["evidence_id"], "E067")
        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["evidence"], 68)

    def test_spreadsheet_ingestion_endpoint_bad_requests_leave_corpus_unchanged(self):
        cases = [
            ({"filename": "x.csv", "content_base64": "!!!not-base64!!!"}, 400, "not valid base64"),
            ({"content_base64": "dGV4dA=="}, 400, "filename is required"),
            ({"filename": "x.csv"}, 400, "content_base64 is required"),
            (["not", "an", "object"], 400, "json object"),
            ({"filename": "x.csv", "content_base64": base64.b64encode(b"text\nhello\n").decode(), "defaults": "nope"}, 400, "defaults must be"),
            ({"filename": "old.xls", "content_base64": base64.b64encode(b"anything").decode()}, 400, "legacy .xls"),
            ({"filename": "broken.xlsx", "content_base64": base64.b64encode(b"not a zip").decode()}, 400, "not a valid .xlsx"),
            ({"filename": "empty.csv", "content_base64": base64.b64encode(b"").decode()}, 400, "content_base64 is required"),
            ({"filename": "huge.csv", "content_base64": base64.b64encode(b"a" * (spreadsheet.MAX_UPLOAD_BYTES + 1)).decode()}, 413, "too large"),
            ({"filename": "bad.csv", "content_base64": base64.b64encode(b"notes,other\nhello,world\n").decode()}, 400, "no recognised column"),
        ]
        for body, status, fragment in cases:
            with self.subTest(fragment=fragment):
                st, res, _ = self.call("POST", "/api/ingest/spreadsheet", body)
                self.assertEqual(st, status)
                self.assertIn(fragment.lower(), res["error"].lower())
        st, res, _ = self.call("POST", "/api/ingest/spreadsheet", raw=b'{"filename":"x.csv"}', headers={"Content-Type": "text/plain"})
        self.assertEqual(st, 415)
        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["evidence"], 66)
        self.assertEqual(health["sources"], 28)

    def test_custom_evaluation_spreadsheet_endpoint_evaluates_valid_rows_and_skips_invalid_ones(self):
        csv_text = (
            "id,text,timing_category,evidence_type,themes,difficulty,source_url\n"
            "S01,I paid him back the same day via UPI.,fast,first_hand_experience,,clear,https://93.184.216.34/eval/s1\n"
            "S02,We settle up at the end of every month.,periodic,first_hand_experience,social_discomfort,clear,https://93.184.216.34/eval/s2\n"
            "S03,This row has an invalid timing category.,someday,opinion,,clear,\n"
        )
        st, res, _ = self._upload(
            "/api/evaluation/custom/spreadsheet", "labels.csv", csv_text.encode("utf-8"),
            labeler="Sheet Labeler", label_source="custom",
        )
        self.assertEqual(st, 200)
        self.assertEqual(res["summary"]["n_examples"], 2)
        self.assertFalse(res["summary"]["is_bundled_benchmark"])
        self.assertEqual(res["summary"]["labeler"], "Sheet Labeler")
        self.assertFalse(res["evaluation"]["llm_requested"])
        self.assertFalse(res["evaluation"]["llm_available"])
        self.assertEqual(res["upload"]["filename"], "labels.csv")
        self.assertEqual(res["upload"]["format"], "csv")
        self.assertEqual(res["upload"]["total_rows"], 3)
        self.assertEqual(res["upload"]["valid_rows"], 2)
        self.assertEqual(res["upload"]["invalid_rows"], 1)
        self.assertEqual([e["row"] for e in res["upload"]["row_errors"]], [4])
        self.assertIn("timing_category must be one of", res["upload"]["row_errors"][0]["error"])
        self.assertEqual(res["upload"]["row_by_id"], {"S01": 2, "S02": 3})
        self.assertIn("2 valid row(s)", res["message"])
        self.assertIn("1 row(s) were skipped", res["message"])
        ev_id = res["summary"]["evaluation_id"]
        self.assertIsInstance(ev_id, int)

        # The upload runs against the isolated in-memory database, never the main corpus.
        st, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["evidence"], 66)
        self.assertEqual(health["sources"], 28)
        st, ev_data, _ = self.call("GET", "/api/evaluation")
        self.assertEqual(ev_data["evaluation"]["evaluation_id"], ev_id)
        self.assertFalse(ev_data["evaluation"]["benchmark"]["is_bundled_benchmark"])
        self.assertEqual(ev_data["evaluation"]["labeler"], "Sheet Labeler")
        self.assertIsNone(ev_data["latest_bundled_benchmark"])
        self.assertEqual([h["evaluation_id"] for h in ev_data["history"]], [ev_id])

        # An xlsx upload with all rows invalid is rejected without saving a run.
        bad_rows = [
            ["text", "timing_category", "evidence_type", "themes"],
            ["A long enough excerpt here.", "wrong", "opinion", ""],
            ["Another long enough excerpt.", "fast", "opinion", "not_a_theme"],
        ]
        st, bad, _ = self._upload("/api/evaluation/custom/spreadsheet", "bad.xlsx", spreadsheet.build_xlsx(bad_rows))
        self.assertEqual(st, 400)
        self.assertIn("no valid labelled rows", bad["error"].lower())
        self.assertIn("row 2", bad["error"].lower())

        for filename, raw, fragment in (
            ("missing.csv", b"text,timing_category\nLong enough excerpt.,fast\n", "missing required column"),
            ("broken.xlsx", b"not a zip", "not a valid .xlsx"),
        ):
            with self.subTest(fragment=fragment):
                st, body, _ = self._upload("/api/evaluation/custom/spreadsheet", filename, raw)
                self.assertEqual(st, 400)
                self.assertIn(fragment.lower(), body["error"].lower())

        st, body, _ = self._upload("/api/evaluation/custom/spreadsheet", "labels.csv", csv_text.encode("utf-8"), label_source="Bad Source!")
        self.assertEqual(st, 400)
        self.assertIn("label_source", body["error"])
        st, body, _ = self.call("POST", "/api/evaluation/custom/spreadsheet", {"filename": "x.csv"})
        self.assertEqual(st, 400)
        self.assertIn("content_base64", body["error"])

        st, ev_data, _ = self.call("GET", "/api/evaluation")
        self.assertEqual([h["evaluation_id"] for h in ev_data["history"]], [ev_id])


class HostingPortTests(unittest.TestCase):
    """The server reads PORT from the environment so a hosting platform can assign it."""

    def test_port_env_is_used_when_valid(self):
        self.assertEqual(server.default_port({"PORT": "10000"}), 10000)
        self.assertEqual(server.default_port({"PORT": " 54321 "}), 54321)

    def test_default_is_8000_when_missing_or_invalid(self):
        self.assertEqual(server.default_port({}), 8000)
        self.assertEqual(server.default_port({"PORT": ""}), 8000)
        self.assertEqual(server.default_port({"PORT": "not-a-port"}), 8000)
        self.assertEqual(server.default_port({"PORT": "0"}), 8000)
        self.assertEqual(server.default_port({"PORT": "70000"}), 8000)
        self.assertEqual(server.default_port({"PORT": "-1"}), 8000)


if __name__ == "__main__":
    unittest.main()
