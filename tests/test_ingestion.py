"""Ingestion, URL safety, HTML extraction, dedupe, human validation and seeding."""

from __future__ import annotations

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import new_conn, seeded_conn  # noqa: E402

from engine import db, ingestion, seed  # noqa: E402
from engine.ingestion import IngestError  # noqa: E402


PUBLIC_URL = "https://93.184.216.34/thread/example-1"
PUBLIC_URL_2 = "https://93.184.216.34/thread/example-2"


def public_dns(host, port, *args, **kwargs):
    return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]


class UrlSafetyTests(unittest.TestCase):
    def test_rejects_unsafe_or_malformed_urls(self):
        cases = [
            ("", "required"),
            ("ftp://93.184.216.34/file", "http"),
            ("https://user:secret@93.184.216.34/page", "credentials"),
            ("https://localhost/page", "Local or private"),
            ("https://printer.local/page", "Local or private"),
            ("https://something.internal/page", "Local or private"),
            ("http://127.0.0.1:80/page", "Private, loopback or reserved"),
            ("http://10.0.0.5/page", "Private, loopback or reserved"),
            ("http://192.168.1.20/page", "Private, loopback or reserved"),
            ("http://169.254.169.254/latest/meta-data", "Private, loopback or reserved"),
            ("http://[::1]/page", "Private, loopback or reserved"),
            ("https://93.184.216.34:8443/page", "standard web ports"),
            ("https://93.184.216.34:abc/page", "invalid port"),
            ("https:///missing-host", "no hostname"),
            ("https://93.184.216.34/" + "a" * 2050, "too long"),
        ]
        for url, fragment in cases:
            with self.subTest(url=url[:60]):
                with self.assertRaises(IngestError) as ctx:
                    ingestion.validate_public_url(url)
                self.assertIn(fragment.lower(), str(ctx.exception).lower())

    def test_normalises_public_url_and_keeps_query_removes_fragment(self):
        url = "HTTPS://93.184.216.34/Path/Page?Thread=1#comment-9"
        self.assertEqual(ingestion.validate_public_url(url), "https://93.184.216.34/Path/Page?Thread=1")

    def test_hostname_resolution_is_checked_for_private_addresses(self):
        with mock.patch.object(ingestion.socket, "getaddrinfo", return_value=public_dns("example.org", 443)):
            self.assertEqual(ingestion.validate_public_url("https://example.org/page#x"), "https://example.org/page")
        with mock.patch.object(ingestion.socket, "getaddrinfo", return_value=[(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.7", 443))]):
            with self.assertRaises(IngestError) as ctx:
                ingestion.validate_public_url("https://rebind.example/page")
            self.assertIn("resolves to a private", str(ctx.exception).lower())
        with mock.patch.object(ingestion.socket, "getaddrinfo", side_effect=socket.gaierror("no dns")):
            with self.assertRaises(IngestError) as ctx:
                ingestion.validate_public_url("https://does-not-resolve.example/page")
            self.assertIn("could not be resolved", str(ctx.exception).lower())

    def test_is_public_ip(self):
        self.assertTrue(ingestion._is_public_ip("93.184.216.34"))
        self.assertTrue(ingestion._is_public_ip("2606:2800:220:1:248:1893:25c8:1946"))
        for private in ("127.0.0.1", "10.1.2.3", "172.16.0.1", "192.168.0.1", "169.254.169.254", "::1", "fc00::1", "not-an-ip"):
            with self.subTest(ip=private):
                self.assertFalse(ingestion._is_public_ip(private))


class HtmlExtractionTests(unittest.TestCase):
    def test_extracts_title_and_main_text_without_scripts_navigation_or_footer(self):
        html = (
            "<!doctype html><html><head><title>  My Thread &amp; Replies </title>"
            "<style>.x{color:red}</style><script>var x=1;</script></head><body>"
            "<header>Site Header</header><nav>Menu Home</nav><main><h1>How we split rent</h1>"
            "<p>First para &amp; more.</p><div>Second <b>block</b> text."
            "<script>alert('bad')</script></div></main><footer>Footer stuff</footer></body></html>"
        )
        title, text = ingestion.extract_page_text(html)
        self.assertEqual(title, "My Thread & Replies")
        self.assertEqual(text, "How we split rent\nFirst para & more.\nSecond block text.")
        for excluded in ("Menu Home", "Site Header", "Footer stuff", "alert", "color:red", "var x"):
            self.assertNotIn(excluded, text)

    def test_truncates_to_max_chars(self):
        _, text = ingestion.extract_page_text("<html><body><p>" + "word " * 100 + "</p></body></html>", max_chars=40)
        self.assertLessEqual(len(text), 40)

    def test_as_bool(self):
        for value in (True, 1, "true", "YES", "on", "1"):
            self.assertTrue(ingestion._as_bool(value))
        for value in (False, 0, "false", "no", "off", "", None):
            self.assertFalse(ingestion._as_bool(value))
        self.assertTrue(ingestion._as_bool(None, default=True))


class SingleIngestionTests(unittest.TestCase):
    def setUp(self):
        self.conn = new_conn()

    def tearDown(self):
        self.conn.close()

    def _ingest(self, **overrides):
        payload = {
            "text": "My roommate paid me back within 2 days.",
            "url": PUBLIC_URL,
            "title": "Roommate thread",
            "platform": "Example forum",
            "source_type": "forum_thread",
            "external_id": "c-1",
            "discussion_id": "thread-1",
            "author": "RawHandleShouldNeverBeStored",
            "independent_experience": True,
        }
        payload.update(overrides)
        return ingestion.ingest_evidence(self.conn, payload, use_llm=False)

    def test_rejects_invalid_payloads(self):
        bad = [
            ("not a dict", "object"),
            ({"text": "short", "url": PUBLIC_URL}, "too short"),
            ({"text": "x" * (ingestion.MAX_TEXT_CHARS + 1), "url": PUBLIC_URL}, "too long"),
            ({"text": "Long enough text about splitting rent.", "url": ""}, "required"),
            ({"text": "Long enough text about splitting rent.", "url": "http://127.0.0.1/x"}, "Private"),
            ({"text": "Long enough text about splitting rent.", "url": PUBLIC_URL, "source_id": "S999"}, "does not exist"),
            ({"text": "Long enough text about splitting rent.", "url": PUBLIC_URL, "source_type": "bogus"}, "Unknown source_type"),
        ]
        for payload, fragment in bad:
            with self.subTest(fragment=fragment):
                with self.assertRaises(IngestError) as ctx:
                    ingestion.ingest_evidence(self.conn, payload, use_llm=False)
                self.assertIn(fragment.lower(), str(ctx.exception).lower())
        self.assertEqual(db.evidence_count(self.conn), 0)
        self.assertEqual(db.source_count(self.conn), 0)

    def test_creates_source_and_evidence_with_hashed_author_and_deterministic_labels(self):
        result = self._ingest()
        self.assertTrue(result["created"])
        self.assertFalse(result["duplicate"])
        self.assertEqual(result["engine_mode"], "heuristic")
        ev = result["evidence"]
        src = result["source"]
        self.assertEqual(ev["id"], "E001")
        self.assertEqual(src["id"], "S001")
        self.assertEqual(ev["timing_category"], "within_7")
        self.assertEqual(ev["evidence_type"], "first_hand_experience")
        self.assertTrue(ev["human_validated"] is False)
        self.assertEqual(ev["auto_json"]["timing_category"], "within_7")
        # Raw handle is hashed, not stored.
        self.assertTrue(ev["author_key"].startswith("a_"))
        self.assertNotIn("RawHandleShouldNeverBeStored", ev["author_key"])
        self.assertNotIn("RawHandleShouldNeverBeStored", str(dict(ev)))
        self.assertNotIn("RawHandleShouldNeverBeStored", str(src))
        row = self.conn.execute("SELECT author_key FROM evidence WHERE id = 'E001'").fetchone()
        self.assertEqual(row["author_key"], ev["author_key"])

    def test_without_handle_an_independent_item_gets_a_stable_hashed_key(self):
        result = self._ingest(author="", independent_experience=True)
        self.assertTrue(result["evidence"]["author_key"].startswith("a_"))

    def test_non_independent_item_defaults_to_source_level_discussion(self):
        result = self._ingest(author="", independent_experience=False, discussion_id="")
        self.assertEqual(result["evidence"]["discussion_id"], "src-S001")
        self.assertEqual(result["evidence"]["author_key"], "")
        self.assertFalse(result["evidence"]["independent_experience"])

    def test_exact_duplicate_is_returned_not_stored_twice(self):
        first = self._ingest()
        second = self._ingest()
        self.assertTrue(first["created"])
        self.assertFalse(second["created"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(second["evidence"]["id"], first["evidence"]["id"])
        self.assertEqual(db.evidence_count(self.conn), 1)
        self.assertEqual(db.source_count(self.conn), 1)

    def test_same_source_url_is_reused_for_a_different_excerpt(self):
        first = self._ingest()
        second = self._ingest(text="I paid him back the same day.", external_id="c-2")
        self.assertTrue(second["created"])
        self.assertEqual(second["evidence"]["id"], "E002")
        self.assertEqual(second["evidence"]["source_id"], first["source"]["id"])
        self.assertEqual(db.source_count(self.conn), 1)
        self.assertEqual(second["evidence"]["timing_category"], "fast")

    def test_attach_to_existing_source_and_missing_metadata(self):
        seeded = seeded_conn()
        try:
            result = ingestion.ingest_evidence(seeded, {
                "text": "One more data point: we settle up every month.",
                "url": "https://news.ycombinator.com/item?id=9785083",
                "source_id": "S001",
                "discussion_id": "hn-9785083",
                "independent_experience": True,
            }, use_llm=False)
            self.assertEqual(result["evidence"]["source_id"], "S001")
            self.assertEqual(result["evidence"]["id"], "E067")
            self.assertEqual(result["evidence"]["timing_category"], "periodic")
            self.assertEqual(db.source_count(seeded), 28)
        finally:
            seeded.close()

    def test_batch_processes_valid_rows_and_reports_partial_errors(self):
        items = [
            {"text": "I paid him back the same day.", "url": PUBLIC_URL_2, "platform": "Example forum", "external_id": "b-1", "independent_experience": True},
            {"text": "short", "url": PUBLIC_URL_2},
            {"text": "I paid him back the same day.", "url": PUBLIC_URL_2, "platform": "Example forum", "external_id": "b-1", "independent_experience": True},
            {"text": "We settle up every month.", "url": "ftp://bad"},
        ]
        result = ingestion.ingest_batch(self.conn, items, use_llm=False)
        self.assertEqual(result["total"], 4)
        self.assertEqual(result["created"], 1)
        self.assertEqual(result["duplicates"], 1)
        self.assertEqual([e["index"] for e in result["errors"]], [1, 3])
        self.assertIn("too short", result["errors"][0]["error"].lower())
        self.assertEqual(result["results"][0]["evidence_id"], "E001")
        self.assertTrue(result["results"][1]["duplicate"])
        self.assertEqual(db.evidence_count(self.conn), 1)

    def test_batch_limits(self):
        with self.assertRaises(IngestError):
            ingestion.ingest_batch(self.conn, [], use_llm=False)
        with self.assertRaises(IngestError):
            ingestion.ingest_batch(self.conn, [{"text": "x" * 10, "url": PUBLIC_URL}] * (ingestion.MAX_BATCH_ITEMS + 1), use_llm=False)


class PublicUrlIngestionTests(unittest.TestCase):
    def test_fetched_page_is_stored_as_one_non_independent_page_level_item(self):
        conn = new_conn()
        fetched = {
            "requested_url": "https://example.org/post",
            "url": "https://example.org/post-final",
            "title": "A public post about splitting rent",
            "text": "My roommates and I use a spreadsheet and settle up every month.",
            "available_text_chars": 62,
            "truncated": False,
            "content_type": "text/html",
            "fetched_at": "2026-01-01T00:00:00+00:00",
        }
        try:
            with mock.patch.object(ingestion, "fetch_public_url", return_value=fetched):
                result = ingestion.ingest_public_url(conn, "https://example.org/post", allow_llm=False)
            self.assertTrue(result["created"])
            ev = result["evidence"]
            src = result["source"]
            self.assertEqual(src["source_type"], "public_url")
            self.assertEqual(src["url"], "https://example.org/post-final")
            self.assertEqual(src["retrieval_url"], "https://example.org/post")
            self.assertFalse(ev["independent_experience"])
            self.assertTrue(ev["discussion_id"].startswith("url-"))
            self.assertTrue(ev["external_id"].startswith("page-"))
            self.assertEqual(result["fetch"]["text_chars_analysed"], len(fetched["text"]))
            self.assertIn("ONE page-level evidence item", src["notes"])
            # Repeat fetch yields a duplicate, not a second evidence row.
            with mock.patch.object(ingestion, "fetch_public_url", return_value=fetched):
                again = ingestion.ingest_public_url(conn, "https://example.org/post", allow_llm=False)
            self.assertFalse(again["created"])
            self.assertEqual(db.evidence_count(conn), 1)
        finally:
            conn.close()


class HumanValidationTests(unittest.TestCase):
    def test_human_edit_updates_final_labels_but_preserves_auto_json_and_reset_restores(self):
        conn = new_conn()
        try:
            res = ingestion.ingest_evidence(conn, {
                "text": "My roommate paid me back within 2 days.",
                "url": PUBLIC_URL,
                "source_type": "forum_thread",
                "external_id": "h-1",
                "independent_experience": True,
            }, use_llm=False)
            eid = res["evidence"]["id"]
            auto_before = dict(res["evidence"]["auto_json"])
            self.assertEqual(auto_before["timing_category"], "within_7")

            updated = db.update_evidence_human(conn, eid, {
                "timing_category": "after_7",
                "evidence_type": "opinion",
                "themes": ["social_discomfort", "forgetfulness", "not_a_real_theme"],
                "role": "payer",
                "segment": "friends",
                "independent_experience": False,
                "human_notes": "Reviewed against the full thread.",
            })
            self.assertTrue(updated["human_validated"])
            self.assertEqual(updated["timing_category"], "after_7")
            self.assertEqual(updated["timing_label"], "Settlement after seven days")
            self.assertEqual(updated["timing_basis"], "human_validated")
            self.assertEqual(updated["evidence_type"], "opinion")
            self.assertEqual(updated["evidence_type_basis"], "human_validated")
            self.assertEqual(updated["themes"], ["social_discomfort", "forgetfulness"])
            self.assertEqual(updated["theme_labels"], ["Social discomfort", "Forgetfulness"])
            self.assertEqual(updated["role"], "payer")
            self.assertEqual(updated["segment"], "friends")
            self.assertIn("friends", updated["segments"])
            self.assertFalse(updated["independent_experience"])
            self.assertEqual(updated["human_notes"], "Reviewed against the full thread.")
            # The preserved automatic analysis is untouched.
            self.assertEqual(updated["auto_json"]["timing_category"], "within_7")
            self.assertEqual(updated["auto_json"]["evidence_type"], "first_hand_experience")
            self.assertEqual(updated["auto_json"]["themes"], auto_before["themes"])
            # The original excerpt is never editable through this path.
            self.assertEqual(updated["excerpt"], "My roommate paid me back within 2 days.")

            restored = db.reset_evidence_to_auto(conn, eid)
            self.assertFalse(restored["human_validated"])
            self.assertEqual(restored["timing_category"], "within_7")
            self.assertEqual(restored["evidence_type"], "first_hand_experience")
            self.assertEqual(restored["themes"], [])
            self.assertEqual(restored["human_notes"], "")
            self.assertEqual(restored["timing_basis"], auto_before["timing_basis"])
            self.assertEqual(restored["auto_json"]["timing_category"], "within_7")
        finally:
            conn.close()

    def test_missing_ids_raise_key_error(self):
        conn = new_conn()
        try:
            with self.assertRaises(KeyError):
                db.update_evidence_human(conn, "E999", {"timing_category": "fast"})
            with self.assertRaises(KeyError):
                db.reset_evidence_to_auto(conn, "E999")
        finally:
            conn.close()

    def test_list_evidence_filters(self):
        conn = seeded_conn()
        try:
            self.assertEqual(len(db.list_evidence(conn)), 66)
            unclear = db.list_evidence(conn, timing="unclear")
            self.assertEqual(len(unclear), 52)
            self.assertTrue(all(e["timing_category"] == "unclear" for e in unclear))
            periodic_theme = db.list_evidence(conn, theme="product_friction")
            self.assertTrue(periodic_theme)
            self.assertTrue(all("product_friction" in e["themes"] for e in periodic_theme))
            self.assertEqual(len(db.list_evidence(conn, human_only=True)), 0)
            found = db.list_evidence(conn, q="splitwise")
            self.assertTrue(found)
            self.assertTrue(all("splitwise" in (e["excerpt"] + " " + e["ai_summary"] + " " + " ".join(e["theme_labels"])).lower() for e in found))
            db.update_evidence_human(conn, "E001", {"timing_category": "fast"})
            self.assertEqual([e["id"] for e in db.list_evidence(conn, human_only=True)], ["E001"])
            self.assertEqual(len(db.list_evidence(conn, timing="fast")), 1)
        finally:
            conn.close()


class SeedTests(unittest.TestCase):
    def test_seed_load_is_idempotent_and_preserves_human_edits(self):
        conn = new_conn()
        try:
            first = seed.load_seed(conn)
            self.assertEqual(first["sources_total"], 28)
            self.assertEqual(first["evidence_total"], 66)
            self.assertEqual(first["sources_created"], 28)
            self.assertEqual(first["evidence_created"], 66)
            ids = [r["id"] for r in conn.execute("SELECT id FROM evidence ORDER BY id").fetchall()]
            self.assertEqual(ids, [f"E{i:03d}" for i in range(1, 67)])

            db.update_evidence_human(conn, "E001", {"timing_category": "fast", "human_notes": "Keep me"})
            second = seed.load_seed(conn)
            self.assertEqual(second["evidence_created"], 0)
            self.assertEqual(second["evidence_skipped"], 66)
            self.assertEqual(second["sources_created"], 0)
            self.assertEqual(second["evidence_total"], 66)
            self.assertEqual(second["sources_total"], 28)
            kept = db.get_evidence(conn, "E001")
            self.assertTrue(kept["human_validated"])
            self.assertEqual(kept["timing_category"], "fast")
            self.assertEqual(kept["human_notes"], "Keep me")
        finally:
            conn.close()

    def test_ensure_seeded_only_seeds_when_empty(self):
        conn = new_conn()
        try:
            first = seed.ensure_seeded(conn)
            self.assertTrue(first["seeded"])
            self.assertEqual(first["evidence_total"], 66)
            second = seed.ensure_seeded(conn)
            self.assertFalse(second["seeded"])
            self.assertEqual(second["evidence_total"], 66)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
