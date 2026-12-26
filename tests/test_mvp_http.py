"""HTTP API and static-server tests for ClearBy (stdlib unittest, local only).

Every test starts its own ClearBy server on an ephemeral port in demo mode.
Live-mode tests point the server at the local ``FakeLLM`` from
``test_mvp_providers`` — no external network is used.
"""

from __future__ import annotations

import contextlib
import http.client
import json
import os
import re
import sys
import threading
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import ROOT  # noqa: E402,F401
from test_mvp_providers import FakeLLM, live_payload, openai_reply  # noqa: E402

from mvp import __version__, prompts, server  # noqa: E402
from mvp.clearing import today_ist  # noqa: E402
from mvp.samples import SAMPLE_BY_ID  # noqa: E402

SECRET = "sk-http-test-secret-789"
DEMO_ENV = {"MVP_PROVIDER": "demo"}
TRIP = SAMPLE_BY_ID["trip"]
EMPTY_NOTE = "We went to Goa and had a lovely time with friends, no amounts written down."
# The note the fake LLM's quotes are grounded in (see live_payload()).
NOTE = "A paid 1200 for dinner, all 3\nB paid 600 for cab, only B and C"


class ServerFixture(unittest.TestCase):
    """One ClearBy server per test, running in demo mode with a quiet log."""

    def setUp(self):
        patcher = mock.patch.dict(os.environ, DEMO_ENV, clear=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.httpd = server.make_server("127.0.0.1", 0, quiet=True)
        self.port = self.httpd.server_address[1]
        # A short poll interval keeps teardown fast (default is 0.5 s per server).
        self.thread = threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        self.thread.start()
        self.addCleanup(self._stop)

    def _stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)

    # ---- helpers ----------------------------------------------------------
    def raw_call(self, method: str, path: str, data: bytes | None, headers: dict[str, str]):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        try:
            conn.request(method, path, body=data, headers=headers)
            resp = conn.getresponse()
            body = resp.read()
            status = resp.status
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        finally:
            conn.close()
        text = body.decode("utf-8", errors="replace")
        try:
            parsed = json.loads(text) if text.strip() else None
        except ValueError:
            parsed = None
        return status, parsed, resp_headers, text

    def call(self, method: str, path: str, body=None, headers: dict[str, str] | None = None,
             raw: bytes | None = None):
        hdrs = dict(headers or {})
        data = raw
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        return self.raw_call(method, path, data, hdrs)

    def post(self, path: str, body, headers: dict[str, str] | None = None):
        return self.call("POST", path, body=body, headers=headers)

    def assert_security_headers(self, headers: dict[str, str]):
        csp = headers.get("content-security-policy", "")
        self.assertEqual(
            csp,
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
            "connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'",
        )
        self.assertNotIn("unsafe-inline", csp)
        self.assertNotIn("unsafe-eval", csp)
        self.assertEqual(headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(headers.get("x-frame-options"), "DENY")
        self.assertEqual(headers.get("referrer-policy"), "no-referrer")
        self.assertEqual(headers.get("permissions-policy"), "camera=(), microphone=(), geolocation=(), payment=()")
        self.assertEqual(headers.get("connection"), "close")
        self.assertNotIn("access-control-allow-origin", headers)

    def fake_llm(self, responder) -> FakeLLM:
        fake = FakeLLM(responder)
        self.addCleanup(fake.close)
        return fake

    def openai_env(self, fake: FakeLLM) -> dict[str, str]:
        return {
            "MVP_PROVIDER": "openai",
            "MVP_OPENAI_API_KEY": SECRET,
            "MVP_OPENAI_BASE_URL": fake.base + "/v1",
            "MVP_OPENAI_MODEL": "fake-model",
            "MVP_LLM_TIMEOUT": "10",
        }

    @contextlib.contextmanager
    def env(self, values: dict[str, str]):
        with mock.patch.dict(os.environ, values, clear=False):
            yield


# ---------------------------------------------------------------------------
# Static app
# ---------------------------------------------------------------------------

class StaticTests(ServerFixture):
    def test_index_and_assets_are_served_with_security_headers(self):
        status, parsed, headers, text = self.call("GET", "/")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("content-type"), "text/html; charset=utf-8")
        self.assertEqual(headers.get("cache-control"), "no-cache")
        self.assert_security_headers(headers)
        self.assertIsNone(parsed)
        self.assertIn("<title>ClearBy", text)
        self.assertIn('src="/app.js"', text)
        self.assertIn('href="/styles.css"', text)

        index_bytes = len(text.encode("utf-8"))
        expected_assets = {
            "/index.html": ("text/html; charset=utf-8", "ClearBy"),
            "/app.js": ("application/javascript; charset=utf-8", "use strict"),
            "/styles.css": ("text/css; charset=utf-8", ":root{"),
            "/favicon.svg": ("image/svg+xml; charset=utf-8", "<svg"),
        }
        for path, (content_type, needle) in expected_assets.items():
            with self.subTest(path=path):
                status, _, headers, text = self.call("GET", path)
                self.assertEqual(status, 200)
                self.assertEqual(headers.get("content-type"), content_type)
                self.assertEqual(headers.get("cache-control"), "no-cache")
                self.assert_security_headers(headers)
                self.assertIn(needle, text)
                if path == "/index.html":
                    # "/" and "/index.html" serve the very same bytes.
                    self.assertEqual(len(text.encode("utf-8")), index_bytes)

        # HEAD returns the same headers and length as GET, with no body.
        status, parsed, headers, text = self.call("HEAD", "/")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("content-length"), str(index_bytes))
        self.assertEqual(headers.get("content-type"), "text/html; charset=utf-8")
        self.assert_security_headers(headers)
        self.assertEqual(text, "")
        self.assertIsNone(parsed)

    def test_static_allowlist_blocks_traversal_and_unknown_paths(self):
        for path in (
            "/mvp/server.py",
            "/app.py",
            "/server.py",
            "/../server.py",
            "/..%2fserver.py",
            "/%2e%2e/server.py",
            "/static/app.js",
            "/static/index.html",
            "/index.htm",
            "/robots.txt",
            "/app.js/",
            "/./app.js",
        ):
            with self.subTest(path=path):
                status, parsed, headers, text = self.call("GET", path)
                self.assertEqual(status, 404)
                self.assertEqual(headers.get("content-type"), "text/html; charset=utf-8")
                self.assertEqual(headers.get("cache-control"), "no-store")
                self.assert_security_headers(headers)
                self.assertIn("404", text)
                self.assertIn('href="/"', text)
                self.assertNotIn("SYSTEM_PROMPT", text)
                self.assertNotIn("BaseHTTPRequestHandler", text)

    def test_non_get_methods_on_static_paths_return_405_json(self):
        for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
            with self.subTest(method=method):
                status, parsed, headers, _ = self.call(method, "/", body={} if method in ("POST", "PUT", "PATCH") else None)
                self.assertEqual(status, 405)
                self.assertEqual(headers.get("allow"), "GET")
                self.assertEqual(headers.get("content-type"), "application/json; charset=utf-8")
                self.assert_security_headers(headers)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "method_not_allowed")

    def test_index_has_no_inline_scripts_styles_or_handlers(self):
        # The CSP forbids inline script/style, so the page must not rely on them.
        index = (ROOT / "mvp" / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"<script(?![^>]*\bsrc=)[^>]*>", index, re.I))
        self.assertIsNone(re.search(r"\sstyle\s*=", index, re.I))
        self.assertIsNone(re.search(r"\son[a-z]+\s*=", index, re.I))
        self.assertIsNone(re.search(r"javascript:", index, re.I))

    def test_client_script_avoids_html_injection_and_browser_storage(self):
        raw = (ROOT / "mvp" / "static" / "app.js").read_text(encoding="utf-8")
        # Strip comments so explanatory notes about what the script does *not* use don't count.
        js = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
        js = re.sub(r"^\s*//.*$", "", js, flags=re.M)
        for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(",
                          "new Function", "localStorage", "sessionStorage", "document.cookie", "indexedDB"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, js)
        # The only network calls go to same-origin relative /api paths.
        fetch_targets = re.findall(r"fetch\(\s*([\"'])(.*?)\1", js)
        self.assertTrue(fetch_targets)
        for _, target in fetch_targets:
            self.assertTrue(target.startswith("/api/"), target)
        self.assertNotRegex(js, r"https?://")


# ---------------------------------------------------------------------------
# Read-only API endpoints
# ---------------------------------------------------------------------------

class MetaApiTests(ServerFixture):
    def test_health(self):
        status, parsed, headers, _ = self.call("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("content-type"), "application/json; charset=utf-8")
        self.assertEqual(headers.get("cache-control"), "no-store")
        self.assert_security_headers(headers)
        self.assertEqual(parsed, {
            "ok": True,
            "service": "clearby-mvp",
            "version": __version__,
            "provider": "demo",
            "prompt_version": prompts.PROMPT_VERSION,
        })

    def test_meta_in_demo_mode(self):
        status, parsed, headers, text = self.call("GET", "/api/meta")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("cache-control"), "no-store")
        self.assert_security_headers(headers)
        self.assertEqual(parsed["ok"], True)
        self.assertEqual(parsed["app"]["name"], "ClearBy")
        self.assertEqual(parsed["app"]["version"], __version__)
        self.assertEqual(parsed["limits"]["note_min_chars"], 20)
        self.assertEqual(parsed["limits"]["note_max_chars"], 8000)
        self.assertEqual(parsed["limits"]["body_bytes"], 64 * 1024)
        self.assertEqual(parsed["default_norm"], "this_week")
        self.assertEqual([n["key"] for n in parsed["norms"]], ["none", "same_day", "this_week", "within_7", "month_end", "salary_day", "custom"])
        self.assertEqual([s["id"] for s in parsed["samples"]], ["trip", "flatmates", "friends", "manali"])
        self.assertEqual(parsed["provider"]["mode"], "demo")
        self.assertFalse(parsed["provider"]["is_llm"])
        self.assertEqual(parsed["provider"]["label"], "Demo parser (offline, not an LLM)")
        # The test fixture forces demo mode explicitly.
        self.assertIn("Demo mode is forced", parsed["provider"]["reason"])
        self.assertEqual(parsed["prompt"], {"version": "clearby-1.0", "sha256": prompts.prompt_sha256()})
        self.assertTrue(any("does not move money" in d for d in parsed["disclaimers"]))
        self.assertTrue(any("does not store your note" in p for p in parsed["privacy"]))
        self.assertIn("A paid 1,200 for dinner", parsed["demo_format_hint"])
        self.assertEqual(parsed["static"], ["/", "/app.js", "/favicon.svg", "/index.html", "/styles.css"])
        self.assertEqual(parsed["api"], {
            "health": "/api/health", "meta": "/api/meta", "prompt": "/api/prompt", "schema": "/api/schema",
            "extract": "/api/extract", "apply_answers": "/api/apply-answers",
        })
        # No provider secrets or internal settings are ever exposed.
        for forbidden in ("api_key", "base_url", "timeout"):
            self.assertNotIn(forbidden, text)
        self.assertEqual(set(parsed["provider"]), {"mode", "is_llm", "label", "model", "reason"})

    def test_meta_without_any_key_explains_the_demo_fallback(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            status, parsed, _, _ = self.call("GET", "/api/meta")
        self.assertEqual(status, 200)
        self.assertEqual(parsed["provider"]["mode"], "demo")
        self.assertFalse(parsed["provider"]["is_llm"])
        self.assertIn("No LLM API key is configured", parsed["provider"]["reason"])
        self.assertEqual(parsed["provider"]["model"], "")
        self.assertEqual(parsed["provider"]["reason"].count("sk-"), 0)

    def test_meta_and_health_in_live_mode_never_leak_key_or_url(self):
        fake = self.fake_llm(lambda n, path, body: openai_reply(json.dumps(live_payload())))
        env = self.openai_env(fake)
        with self.env(env):
            status, meta, _, meta_text = self.call("GET", "/api/meta")
            self.assertEqual(status, 200)
            self.assertEqual(meta["provider"], {
                "mode": "openai", "is_llm": True, "label": "OpenAI-compatible LLM", "model": "fake-model", "reason": "",
            })
            self.assertNotIn(SECRET, meta_text)
            self.assertNotIn(fake.base, meta_text)
            self.assertNotIn("127.0.0.1", meta_text)

            status, health, _, health_text = self.call("GET", "/api/health")
            self.assertEqual(status, 200)
            self.assertEqual(health["provider"], "openai")
            self.assertNotIn(SECRET, health_text)
            self.assertNotIn("127.0.0.1", health_text)

    def test_prompt_and_schema(self):
        status, parsed, _, _ = self.call("GET", "/api/prompt")
        self.assertEqual(status, 200)
        self.assertEqual(parsed["ok"], True)
        self.assertEqual(parsed["version"], prompts.PROMPT_VERSION)
        self.assertEqual(parsed["sha256"], prompts.prompt_sha256())
        self.assertEqual(parsed["system_prompt"], prompts.SYSTEM_PROMPT)

        status, parsed, headers, _ = self.call("GET", "/api/schema")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("cache-control"), "no-store")
        self.assertEqual(parsed["ok"], True)
        schema = parsed["schema"]
        self.assertEqual(schema["type"], "object")
        for key in ("members", "items", "payments", "questions", "assumptions", "not_counted", "notes", "warnings"):
            self.assertIn(key, schema["properties"])
        self.assertIn("items", schema["required"])

    def test_unknown_api_routes_and_wrong_methods(self):
        for path in ("/api", "/api/", "/api/nope", "/api/nope/", "/api/../mvp/server.py", "/api/extract/extra"):
            with self.subTest(path=path):
                status, parsed, headers, _ = self.call("GET", path)
                self.assertEqual(status, 404)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "not_found")
                self.assertEqual(headers.get("cache-control"), "no-store")
                self.assert_security_headers(headers)

        cases = [
            ("GET", "/api/extract", "POST"),
            ("GET", "/api/apply-answers", "POST"),
            ("PUT", "/api/apply-answers", "POST"),
            ("POST", "/api/health", "GET"),
            ("DELETE", "/api/meta", "GET"),
            ("PATCH", "/api/prompt", "GET"),
            ("PUT", "/api/schema", "GET"),
        ]
        for method, path, allow in cases:
            with self.subTest(method=method, path=path):
                body = {} if method in ("POST", "PUT", "PATCH") else None
                status, parsed, headers, _ = self.call(method, path, body=body)
                self.assertEqual(status, 405)
                self.assertEqual(headers.get("allow"), allow)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "method_not_allowed")
                self.assertIn("Method not allowed", parsed["message"])

        # A trailing slash on a real API route is tolerated.
        status, parsed, _, _ = self.call("GET", "/api/health/")
        self.assertEqual(status, 200)
        self.assertEqual(parsed["service"], "clearby-mvp")


# ---------------------------------------------------------------------------
# /api/extract
# ---------------------------------------------------------------------------

class ExtractApiTests(ServerFixture):
    def test_trip_sample_with_default_norm(self):
        status, card, headers, text = self.post("/api/extract", {"note": TRIP["note"]})
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("content-type"), "application/json; charset=utf-8")
        self.assertEqual(headers.get("cache-control"), "no-store")
        self.assert_security_headers(headers)
        self.assertTrue(card["ok"])
        self.assertEqual(card["status"], "draft")
        self.assertFalse(card["final"])
        self.assertEqual(card["mode"]["mode"], "demo")
        self.assertFalse(card["mode"]["is_llm"])
        self.assertEqual(card["clearing"]["norm"], "this_week")
        self.assertEqual(card["today"], today_ist().isoformat())
        self.assertEqual(card["today"], card["clearing"]["today"])
        # "This week" means the coming Sunday (today itself when today is Sunday).
        days_to_sunday = (6 - today_ist().weekday()) % 7
        self.assertEqual(card["clearing"]["days"], days_to_sunday)
        self.assertEqual(card["clearing"]["date"], (today_ist() + timedelta(days=days_to_sunday)).isoformat())
        nets = {b["member"]: b["net_signed"] for b in card["ledger"]["balances"]}
        self.assertEqual(nets, {"A": "+₹387.50", "B": "+₹1,387.00", "C": "-₹122.50", "D": "-₹1,152.00", "E": "-₹500.00"})
        self.assertEqual(len(card["questions"]), 1)
        self.assertEqual(card["questions"][0]["id"], "q1")
        self.assertEqual(card["meta"]["provider_calls"], 0)
        self.assertEqual(card["meta"]["attempts"], 1)
        self.assertEqual(len(card["ledger"]["lines"]), 7)
        self.assertEqual(len(card["extraction"]["not_counted"]), 1)
        # The note itself is never echoed back wholesale in the response envelope.
        self.assertNotIn(TRIP["note"], text)

    def test_norm_none_is_honoured(self):
        status, card, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": "none"})
        self.assertEqual(status, 200)
        self.assertTrue(card["ok"])
        self.assertEqual(card["clearing"]["norm"], "none")
        self.assertIsNone(card["clearing"]["date"])
        self.assertEqual(card["clearing"]["headline"], "No clearing norm selected")
        self.assertEqual(card["status"], "draft")

    def test_custom_date(self):
        today = today_ist()
        future = (today + timedelta(days=30)).isoformat()
        status, card, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": "custom", "custom_date": future})
        self.assertEqual(status, 200)
        self.assertTrue(card["ok"])
        self.assertEqual(card["clearing"]["norm"], "custom")
        self.assertEqual(card["clearing"]["date"], future)
        self.assertEqual(card["clearing"]["days"], 30)
        self.assertFalse(card["clearing"]["within_7_days"])
        self.assertTrue(card["clearing"]["beyond_7_days"])

        yesterday = (today - timedelta(days=1)).isoformat()
        too_far = (today + timedelta(days=400)).isoformat()
        today_iso = today.isoformat()
        cases = [
            ({"note": TRIP["note"], "norm": "custom"}, 422, "Pick the date your group expects to clear up"),
            ({"note": TRIP["note"], "norm": "custom", "custom_date": ""}, 422, "Pick the date your group expects to clear up"),
            ({"note": TRIP["note"], "norm": "custom", "custom_date": yesterday}, 422, "cannot be in the past"),
            ({"note": TRIP["note"], "norm": "custom", "custom_date": too_far}, 422, "within the next 12 months"),
            ({"note": TRIP["note"], "norm": "custom", "custom_date": "05-01-2027"}, 422, "YYYY-MM-DD"),
            ({"note": TRIP["note"], "norm": "custom", "custom_date": "2027-02-30"}, 422, "does not exist"),
        ]
        for body, want_status, needle in cases:
            with self.subTest(body={k: v for k, v in body.items() if k != "note"}):
                status, parsed, headers, text = self.post("/api/extract", body)
                self.assertEqual(status, want_status)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "bad_clearing_date")
                self.assertIn(needle, parsed["message"])
                self.assert_security_headers(headers)

        # Non-string values are rejected as a malformed request, not as a bad date.
        for value in (20270105, True, ["2027-01-05"], {"date": "2027-01-05"}):
            with self.subTest(value=value):
                status, parsed, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": "custom", "custom_date": value})
                self.assertEqual(status, 400)
                self.assertEqual(parsed["error"], "bad_clearing_date")

        # Today itself is allowed for a custom norm.
        status, card, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": "custom", "custom_date": today_iso})
        self.assertEqual(status, 200)
        self.assertEqual(card["clearing"]["days"], 0)

    def test_bad_norm(self):
        status, parsed, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": "next_week"})
        self.assertEqual(status, 422)
        self.assertEqual(parsed["ok"], False)
        self.assertEqual(parsed["error"], "bad_clearing_norm")
        self.assertNotIn("Traceback", parsed["message"])
        for value in (123, ["this_week"], {"key": "this_week"}, True):
            with self.subTest(value=value):
                status, parsed, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": value})
                self.assertEqual(status, 400)
                self.assertEqual(parsed["error"], "bad_request")

    def test_pii_is_rejected_and_never_echoed(self):
        cases = {
            "upi": ("A paid 1200 for dinner, settle to secret.person@okhdfcbank please", "secret.person@okhdfcbank"),
            "email": ("A paid 1200 for dinner, mail me at hidden.user@example.com", "hidden.user@example.com"),
            "phone": ("A paid 1200 for dinner, call 9876543210 to confirm", "9876543210"),
            "phone_spaced": ("A paid 1200 for dinner, call +91 98765 43210 to confirm", "98765 43210"),
            "long_digits": ("A paid 1200 for dinner, account 123456789012 is mine", "123456789012"),
            "aadhaar": ("A paid 1200 for dinner, ID 1234 5678 9012", "1234 5678 9012"),
            "handle": ("A paid 1200 for dinner, ping @rahul_secret about it", "@rahul_secret"),
        }
        for name, (note, secret) in cases.items():
            with self.subTest(name=name):
                status, parsed, headers, text = self.post("/api/extract", {"note": note})
                self.assertEqual(status, 422)
                self.assertEqual(headers.get("cache-control"), "no-store")
                self.assert_security_headers(headers)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "pii_detected")
                self.assertIn("Nothing was stored or sent", parsed["message"])
                self.assertNotIn(secret, text)
                self.assertNotIn(secret.split()[0], text)
                self.assertNotIn("ledger", parsed)

    def test_note_length_and_shape_errors(self):
        status, parsed, _, _ = self.post("/api/extract", {"note": "A paid 100"})
        self.assertEqual(status, 422)
        self.assertEqual(parsed["error"], "note_too_short")
        self.assertIn("at least 20 characters", parsed["message"])

        status, parsed, _, _ = self.post("/api/extract", {"note": "A paid 100 for dinner. " + "x" * 8000})
        self.assertEqual(status, 422)
        self.assertEqual(parsed["error"], "note_too_long")
        self.assertIn("8,000", parsed["message"])
        self.assertNotIn("x" * 50, parsed["message"])

        # Missing or non-string notes are malformed requests.
        for body in ({}, {"norm": "this_week"}, {"note": 123}, {"note": None}, {"note": ["A paid 100 for dinner"]}, {"note": {}}):
            with self.subTest(body=body):
                status, parsed, _, _ = self.post("/api/extract", body)
                self.assertEqual(status, 400)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "bad_request")

        # A note that is only whitespace, or short after cleaning, is too short.
        status, parsed, _, _ = self.post("/api/extract", {"note": "   \n\n  short  \n"})
        self.assertEqual(status, 422)
        self.assertEqual(parsed["error"], "note_too_short")

    def test_note_length_boundary_at_twenty_characters(self):
        note = "A paid 1200 for tea!"  # 20 characters after cleaning
        self.assertEqual(len(note), 20)
        status, card, _, _ = self.post("/api/extract", {"note": "  " + note + "  "})
        self.assertEqual(status, 200)
        self.assertTrue(card["ok"])
        # One character fewer is rejected by the guardrail.
        status, parsed, _, _ = self.post("/api/extract", {"note": note[:-1]})
        self.assertEqual(status, 422)
        self.assertEqual(parsed["error"], "note_too_short")

    def test_unrecognised_note_returns_an_empty_card_not_an_error(self):
        status, card, _, _ = self.post("/api/extract", {"note": EMPTY_NOTE})
        self.assertEqual(status, 200)
        self.assertTrue(card["ok"])
        self.assertEqual(card["status"], "empty")
        self.assertFalse(card["final"])
        self.assertIn("No shared expense with a stated amount", card["empty_message"])
        self.assertEqual(card["ledger"]["lines"], [])
        self.assertEqual(card["ledger"]["payments"], [])
        self.assertEqual(card["ledger"]["balances"], [])
        self.assertEqual(card["ledger"]["transfers"], [])
        self.assertEqual(card["meta"]["items"], 0)

    def test_ready_sample_needs_no_answers(self):
        sample = SAMPLE_BY_ID["manali"]
        status, card, _, _ = self.post("/api/extract", {"note": sample["note"], "norm": sample["norm"]})
        self.assertEqual(status, 200)
        self.assertEqual(card["status"], "ready")
        self.assertTrue(card["final"])
        self.assertEqual(card["questions"], [])
        self.assertEqual(card["answers_sent"], 0)
        self.assertEqual(card["clearing"]["days"], 7)
        nets = {b["member"]: b["net_signed"] for b in card["ledger"]["balances"]}
        self.assertEqual(nets, {"A": "+₹1,116.66", "B": "+₹733.33", "C": "-₹516.67", "D": "-₹1,333.32"})

    def test_charset_on_content_type_is_accepted(self):
        status, card, _, _ = self.post("/api/extract", {"note": TRIP["note"]}, headers={"Content-Type": "application/json; charset=utf-8"})
        self.assertEqual(status, 200)
        self.assertTrue(card["ok"])
        status, card, _, _ = self.post("/api/extract", {"note": TRIP["note"]}, headers={"Content-Type": "text/json"})
        self.assertEqual(status, 200)
        self.assertTrue(card["ok"])


# ---------------------------------------------------------------------------
# /api/apply-answers
# ---------------------------------------------------------------------------

class ApplyAnswersApiTests(ServerFixture):
    def _draft(self):
        status, card, _, _ = self.post("/api/extract", {"note": TRIP["note"], "norm": "this_week"})
        self.assertEqual(status, 200)
        self.assertEqual(card["status"], "draft")
        return card

    def _apply(self, card, answers, **extra):
        body = {"note": TRIP["note"], "norm": "this_week", "previous": card["extraction"], "answers": answers}
        body.update(extra)
        return self.post("/api/apply-answers", body)

    def test_choosing_an_option_confirms_the_card(self):
        card = self._draft()
        question = card["questions"][0]
        status, updated, headers, text = self._apply(card, [
            {"question_id": "q1", "question": question["question"], "answer": "All except E (A, B, C, D)"},
        ])
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("cache-control"), "no-store")
        self.assertTrue(updated["ok"])
        self.assertEqual(updated["status"], "ready")
        self.assertTrue(updated["final"])
        self.assertEqual(updated["questions"], [])
        self.assertEqual(updated["answers_sent"], 1)
        self.assertEqual(updated["answers_applied"], 1)
        self.assertEqual(updated["extraction"]["assumptions"], [])
        nets = {b["member"]: b["net_signed"] for b in updated["ledger"]["balances"]}
        self.assertEqual(nets["E"], "-₹410.00")
        self.assertEqual(nets["A"], "+₹365.00")
        self.assertEqual(nets["D"], "-₹1,174.50")
        self.assertEqual(sum(b["net_paise"] for b in updated["ledger"]["balances"]), 0)
        lines = {line["description"]: line for line in updated["ledger"]["lines"]}
        self.assertEqual(lines["snacks"]["split"]["among"], ["A", "B", "C", "D"])
        self.assertFalse(lines["snacks"]["split"]["assumed"])
        self.assertEqual(lines["snacks"]["question_ids"], [])
        # The request included the earlier draft; the response does not echo the note.
        self.assertNotIn(TRIP["note"], text)

    def test_typed_answer_stays_open_in_demo_mode(self):
        card = self._draft()
        status, updated, _, _ = self._apply(card, [{"question_id": "q1", "answer": "just me and B"}])
        self.assertEqual(status, 200)
        self.assertTrue(updated["ok"])
        self.assertEqual(updated["status"], "draft")
        self.assertFalse(updated["final"])
        self.assertEqual(updated["answers_sent"], 1)
        self.assertEqual(updated["answers_applied"], 0)
        self.assertEqual(len(updated["questions"]), 1)
        self.assertTrue(any("can only apply the listed options" in w for w in updated["extraction"]["warnings"]))
        nets = {b["member"]: b["net_signed"] for b in updated["ledger"]["balances"]}
        self.assertEqual(nets["A"], "+₹387.50")

    def test_apply_answers_without_previous_draft_still_works_in_demo_mode(self):
        status, updated, _, _ = self.post("/api/apply-answers", {
            "note": TRIP["note"], "norm": "this_week",
            "answers": [{"question_id": "q1", "answer": "Only A (personal)"}],
        })
        self.assertEqual(status, 200)
        self.assertEqual(updated["status"], "ready")
        self.assertEqual(updated["answers_applied"], 1)
        nets = {b["member"]: b["net_signed"] for b in updated["ledger"]["balances"]}
        self.assertEqual(nets["A"], "+₹27.50")

    def test_apply_custom_norm_is_recomputed(self):
        card = self._draft()
        future = (today_ist() + timedelta(days=20)).isoformat()
        status, updated, _, _ = self._apply(card, [{"question_id": "q1", "answer": "All 5 (A, B, C, D, E)"}], norm="custom", custom_date=future)
        self.assertEqual(status, 200)
        self.assertEqual(updated["clearing"]["norm"], "custom")
        self.assertEqual(updated["clearing"]["date"], future)
        self.assertEqual(updated["clearing"]["days"], 20)

    def test_validation_errors(self):
        card = self._draft()
        good = {"question_id": "q1", "answer": "All 5 (A, B, C, D, E)"}
        cases = [
            ("missing", {"note": TRIP["note"], "previous": card["extraction"]}, 400, "no_answers"),
            ("empty list", {"note": TRIP["note"], "answers": []}, 400, "no_answers"),
            ("not a list", {"note": TRIP["note"], "answers": "q1"}, 400, "bad_answers"),
            ("entry not object", {"note": TRIP["note"], "answers": ["q1"]}, 400, "bad_answers"),
            ("invalid id", {"note": TRIP["note"], "answers": [{"question_id": "bad id!", "answer": "x"}]}, 400, "bad_answers"),
            ("duplicate id", {"note": TRIP["note"], "answers": [good, good]}, 400, "bad_answers"),
            ("missing answer", {"note": TRIP["note"], "answers": [{"question_id": "q1"}]}, 422, "bad_answer"),
            ("blank answer", {"note": TRIP["note"], "answers": [{"question_id": "q1", "answer": "   "}]}, 422, "empty_answer"),
            ("long answer", {"note": TRIP["note"], "answers": [{"question_id": "q1", "answer": "x" * 201}]}, 422, "answer_too_long"),
            ("too many answers", {"note": TRIP["note"], "answers": [{"question_id": f"q{i}", "answer": "A"} for i in range(9)]}, 422, "too_many_answers"),
            ("previous not object", {"note": TRIP["note"], "previous": "draft", "answers": [good]}, 400, "bad_previous"),
            ("previous list", {"note": TRIP["note"], "previous": [1, 2], "answers": [good]}, 400, "bad_previous"),
            ("previous too large", {"note": TRIP["note"], "previous": {"notes": "x" * 30000}, "answers": [good]}, 422, "previous_too_large"),
        ]
        for name, body, want_status, code in cases:
            with self.subTest(name=name):
                status, parsed, headers, _ = self.post("/api/apply-answers", body)
                self.assertEqual(status, want_status)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], code)
                self.assert_security_headers(headers)

    def test_pii_in_answers_question_or_previous_is_rejected_without_echo(self):
        card = self._draft()
        secrets = ["a@okaxis", "x@y.in", "9876543210", "a@okhdfcbank"]
        cases = [
            [{"question_id": "q1", "answer": "send to a@okaxis"}],
            [{"question_id": "q1", "question": "mail me at x@y.in", "answer": "A and B"}],
            [{"question_id": "q1", "answer": "call 9876543210"}],
        ]
        for answers in cases:
            with self.subTest(answers=str(answers)[:50]):
                status, parsed, _, text = self._apply(card, answers)
                self.assertEqual(status, 422)
                self.assertEqual(parsed["error"], "pii_detected")
                self.assertIn("Nothing was stored or sent", parsed["message"])
                for secret in secrets:
                    self.assertNotIn(secret, text)

        status, parsed, _, text = self.post("/api/apply-answers", {
            "note": TRIP["note"], "previous": {"notes": "pay me at a@okhdfcbank"},
            "answers": [{"question_id": "q1", "answer": "A and B"}],
        })
        self.assertEqual(status, 422)
        self.assertEqual(parsed["error"], "pii_detected")
        self.assertNotIn("a@okhdfcbank", text)

    def test_pii_in_note_is_rejected_before_anything_else(self):
        status, parsed, _, text = self.post("/api/apply-answers", {
            "note": TRIP["note"] + "\nsettle to secret.person@okhdfcbank",
            "answers": [{"question_id": "q1", "answer": "A"}],
        })
        self.assertEqual(status, 422)
        self.assertEqual(parsed["error"], "pii_detected")
        self.assertNotIn("secret.person", text)


# ---------------------------------------------------------------------------
# Request parsing and error envelopes
# ---------------------------------------------------------------------------

class RequestParsingTests(ServerFixture):
    def test_malformed_json_and_non_object_bodies(self):
        status, parsed, headers, _ = self.raw_call("POST", "/api/extract", b"{not json", {"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(parsed["error"], "bad_json")
        self.assert_security_headers(headers)

        status, parsed, _, _ = self.raw_call("POST", "/api/extract", b"\xff\xfe", {"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(parsed["error"], "bad_json")

        for raw in (b"[1, 2]", b'"text"', b"123", b"null", b"true"):
            with self.subTest(raw=raw):
                status, parsed, _, _ = self.raw_call("POST", "/api/extract", raw, {"Content-Type": "application/json"})
                self.assertEqual(status, 400)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "bad_request")
                self.assertIn('"note"', parsed["message"])

        status, parsed, _, _ = self.raw_call("POST", "/api/extract", b"", {"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(parsed["error"], "bad_json")

        # The same envelope applies to apply-answers.
        status, parsed, _, _ = self.raw_call("POST", "/api/apply-answers", b"{oops", {"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(parsed["error"], "bad_json")

    def test_unsupported_media_type(self):
        for content_type in ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data; boundary=x", "application/xml"):
            with self.subTest(content_type=content_type):
                status, parsed, headers, _ = self.raw_call(
                    "POST", "/api/extract", b'{"note": "A paid 1200 for dinner, all 3"}',
                    {"Content-Type": content_type},
                )
                self.assertEqual(status, 415)
                self.assertEqual(parsed["ok"], False)
                self.assertEqual(parsed["error"], "unsupported_media_type")
                self.assert_security_headers(headers)

    def test_content_length_required_and_validated(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        try:
            conn.putrequest("POST", "/api/extract")
            conn.putheader("Content-Type", "application/json")
            conn.endheaders()
            resp = conn.getresponse()
            body = resp.read().decode("utf-8")
        finally:
            conn.close()
        self.assertEqual(resp.status, 411)
        parsed = json.loads(body)
        self.assertEqual(parsed["error"], "length_required")

        for bad in ("abc", "-1", "12.5"):
            with self.subTest(bad=bad):
                conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
                try:
                    conn.putrequest("POST", "/api/extract")
                    conn.putheader("Content-Type", "application/json")
                    conn.putheader("Content-Length", bad)
                    conn.endheaders()
                    resp = conn.getresponse()
                    raw = resp.read()
                finally:
                    conn.close()
                self.assertEqual(resp.status, 400)
                self.assertEqual(json.loads(raw.decode("utf-8"))["error"], "bad_request")

    def test_oversized_body_is_rejected_with_413(self):
        big = b'{"note": "' + b"a" * (64 * 1024) + b'"}'
        status, parsed, headers, text = self.raw_call("POST", "/api/extract", big, {"Content-Type": "application/json"})
        self.assertEqual(status, 413)
        self.assertEqual(parsed["ok"], False)
        self.assertEqual(parsed["error"], "body_too_large")
        self.assertIn("64 KB", parsed["message"])
        self.assert_security_headers(headers)
        self.assertNotIn("aaaa", text)

        # The server is still healthy afterwards.
        status, parsed, _, _ = self.call("GET", "/api/health")
        self.assertEqual(status, 200)

    def test_error_responses_never_include_tracebacks(self):
        for status, parsed, _, text in [
            self.call("GET", "/api/nope"),
            self.call("GET", "/api/extract"),
            self.post("/api/extract", {"note": "A paid 100"}),
        ]:
            self.assertIn(status, (404, 405, 422))
            self.assertEqual(parsed["ok"], False)
            self.assertNotIn("Traceback", text)
            self.assertNotIn("File \"", text)
            self.assertNotIn("mvp/", text)


# ---------------------------------------------------------------------------
# Live mode over HTTP (fake local LLM)
# ---------------------------------------------------------------------------

class LiveModeHttpTests(ServerFixture):
    def test_successful_extraction(self):
        fake = self.fake_llm(lambda n, path, body: openai_reply(json.dumps(live_payload())))
        with self.env(self.openai_env(fake)):
            status, card, _, text = self.post("/api/extract", {"note": NOTE})
            self.assertEqual(status, 200)
            self.assertTrue(card["ok"])
            self.assertEqual(card["status"], "ready")
            self.assertEqual(card["mode"]["mode"], "openai")
            self.assertTrue(card["mode"]["is_llm"])
            self.assertEqual(card["mode"]["model"], "fake-model")
            self.assertEqual(card["meta"]["attempts"], 1)
            self.assertFalse(card["meta"]["repaired"])
            self.assertEqual(card["meta"]["provider_calls"], 1)
            self.assertEqual(len(fake.requests), 1)
            self.assertNotIn(SECRET, text)
            self.assertNotIn("127.0.0.1", text)
            self.assertNotIn(NOTE, text)
        # The fake LLM saw the system prompt and the nonce-tagged note.
        sent = fake.requests[0]["body"]["messages"][1]["content"]
        self.assertIn(NOTE, sent)
        self.assertRegex(sent, r"<group_note_[0-9a-f]{8}>")
        self.assertEqual(fake.requests[0]["headers"].get("authorization"), "Bearer " + SECRET)

    def test_repair_retry_is_visible_in_meta(self):
        bad = live_payload()
        bad["items"][0]["quote"] = "A paid 1200 for everybody"

        def responder(n, path, body):
            return openai_reply(json.dumps(bad if n == 1 else live_payload()))

        fake = self.fake_llm(responder)
        with self.env(self.openai_env(fake)):
            status, card, _, _ = self.post("/api/extract", {"note": NOTE})
            self.assertEqual(status, 200)
            self.assertTrue(card["ok"])
            self.assertEqual(card["meta"]["attempts"], 2)
            self.assertTrue(card["meta"]["repaired"])
            self.assertEqual(card["meta"]["first_attempt_errors"], 1)
            self.assertEqual(card["meta"]["provider_calls"], 2)
            self.assertEqual(len(fake.requests), 2)
            roles = [m["role"] for m in fake.requests[1]["body"]["messages"]]
            self.assertEqual(roles, ["system", "user", "assistant", "user"])

    def test_unverified_reply_is_http_200_with_no_balances(self):
        fake = self.fake_llm(lambda n, path, body: openai_reply('Here is the JSON: {"members": ["A"]}'))
        with self.env(self.openai_env(fake)):
            status, card, headers, text = self.post("/api/extract", {"note": NOTE})
            self.assertEqual(status, 200)
            self.assertEqual(headers.get("cache-control"), "no-store")
            self.assert_security_headers(headers)
            self.assertFalse(card["ok"])
            self.assertEqual(card["status"], "unverified")
            self.assertEqual(card["error"], "unverified_output")
            self.assertIn("one repair attempt", card["message"])
            self.assertTrue(card["reasons"])
            self.assertTrue(any("not valid JSON" in reason for reason in card["reasons"]))
            self.assertNotIn("ledger", card)
            self.assertNotIn("extraction", card)
            # No balances, transfers or lines are present anywhere in the response.
            for absent in ('"ledger"', '"balances"', '"transfers"', '"net_signed"', '"extraction"'):
                self.assertNotIn(absent, text)
            self.assertEqual(card["meta"]["attempts"], 2)
            self.assertEqual(card["meta"]["provider_calls"], 2)
            self.assertNotIn(SECRET, text)
            self.assertNotIn("Traceback", text)

    def test_validation_failure_after_repair_lists_reasons(self):
        bad = live_payload()
        bad["items"][0]["quote"] = "not in the note at all"
        bad["items"][1]["amount"] = "12.345"
        fake = self.fake_llm(lambda n, path, body: openai_reply(json.dumps(bad)))
        with self.env(self.openai_env(fake)):
            status, card, _, _ = self.post("/api/extract", {"note": NOTE})
            self.assertEqual(status, 200)
            self.assertFalse(card["ok"])
            self.assertEqual(card["status"], "unverified")
            self.assertEqual(card["meta"]["first_attempt_errors"], 2)
            self.assertEqual(len(card["reasons"]), 2)
            self.assertTrue(all(len(reason) <= 260 for reason in card["reasons"]))
            self.assertNotIn("ledger", card)
            self.assertTrue(any("items[0].quote is not a verbatim excerpt" in reason for reason in card["reasons"]))
            self.assertTrue(any("items[1].amount" in reason for reason in card["reasons"]))
            # Only the short reasons are echoed — never the raw AI reply or its structure.
            reasons_text = json.dumps(card["reasons"])
            self.assertNotIn('"members"', reasons_text)
            self.assertNotIn('"split"', reasons_text)
            self.assertNotIn('"confidence"', reasons_text)

    def test_provider_errors_map_to_502_without_leaking_details(self):
        cases = [
            ("upstream 500", lambda n, path, body: (500, {"error": {"message": "upstream boom"}}), "HTTP 500"),
            ("bad gateway 503", lambda n, path, body: (503, {"error": {"message": "overloaded"}}), "HTTP 503"),
            ("auth 401", lambda n, path, body: (401, {"error": {"message": "Incorrect API key provided: " + SECRET}}), "rejected the API key"),
        ]
        for name, responder, needle in cases:
            with self.subTest(name=name):
                fake = self.fake_llm(responder)
                with self.env(self.openai_env(fake)):
                    status, parsed, headers, text = self.post("/api/extract", {"note": NOTE})
                    self.assertEqual(status, 502)
                    self.assertEqual(headers.get("cache-control"), "no-store")
                    self.assert_security_headers(headers)
                    self.assertFalse(parsed["ok"])
                    self.assertEqual(parsed["error"], "provider_error")
                    self.assertIn(needle, parsed["message"])
                    self.assertNotIn(SECRET, text)
                    self.assertNotIn("Traceback", text)
                    self.assertNotIn("ledger", parsed)

    def test_provider_error_on_apply_answers(self):
        def responder(n, path, body):
            return (500, {"error": {"message": "boom"}})

        fake = self.fake_llm(responder)
        with self.env(self.openai_env(fake)):
            status, parsed, _, _ = self.post("/api/apply-answers", {
                "note": NOTE, "norm": "this_week",
                "previous": live_payload(), "answers": [{"question_id": "q1", "answer": "A, B and C"}],
            })
            self.assertEqual(status, 502)
            self.assertEqual(parsed["error"], "provider_error")

    def test_unreachable_provider_maps_to_502(self):
        dead = FakeLLM(lambda n, path, body: openai_reply("{}"))
        base = dead.base
        dead.close()
        env = {
            "MVP_PROVIDER": "openai", "MVP_OPENAI_API_KEY": SECRET,
            "MVP_OPENAI_BASE_URL": base + "/v1", "MVP_OPENAI_MODEL": "fake-model", "MVP_LLM_TIMEOUT": "5",
        }
        with self.env(env):
            status, parsed, _, text = self.post("/api/extract", {"note": NOTE})
            self.assertEqual(status, 502)
            self.assertEqual(parsed["error"], "provider_error")
            self.assertIn("Could not reach the LLM provider", parsed["message"])
            self.assertNotIn(SECRET, text)


if __name__ == "__main__":
    unittest.main()
