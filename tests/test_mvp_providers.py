"""Provider-adapter tests for ClearBy against a local fake LLM HTTP server.

No external network is used. The fake server records every request so tests can
assert wire format, headers, JSON mode, repair retries and that API keys never
leak into results or error messages.
"""

from __future__ import annotations

import json
import re
import sys
import threading
import unittest
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import ROOT  # noqa: E402,F401

from mvp import prompts, providers, service  # noqa: E402

NOW = datetime(2026, 12, 25, 6, 0, tzinfo=timezone.utc)
NOTE = "A paid 1200 for dinner, all 3\nB paid 600 for cab, only B and C"
SECRET = "sk-test-secret-key-123"
GEMINI_SECRET = "gm-test-secret-key-456"


def live_payload(**overrides):
    payload = {
        "members": ["A", "B", "C"],
        "items": [
            {
                "description": "Dinner", "amount": "1200", "paid_by": "A",
                "split": {"type": "equal", "among": ["A", "B", "C"], "assumed": False},
                "date": None, "quote": "A paid 1200 for dinner, all 3", "confidence": "high",
            },
            {
                "description": "Cab", "amount": "600", "paid_by": "B",
                "split": {"type": "equal", "among": ["B", "C"], "assumed": False},
                "date": None, "quote": "B paid 600 for cab, only B and C", "confidence": "high",
            },
        ],
        "payments": [],
        "questions": [],
        "assumptions": [],
        "not_counted": [],
        "notes": "Two shared expenses: dinner paid by A and a cab paid by B.",
        "warnings": [],
    }
    payload.update(overrides)
    return payload


def openai_reply(content):
    return {"choices": [{"message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]}


def gemini_reply(content):
    return {"candidates": [{"content": {"parts": [{"text": content}], "role": "model"}, "finishReason": "STOP"}]}


class FakeLLM:
    """Tiny threaded HTTP server; ``responder(n, path, body) -> dict | (status, dict)``."""

    def __init__(self, responder):
        self.responder = responder
        self.requests: list[dict] = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, fmt, *args):  # noqa: A003
                return

            def do_POST(self):  # noqa: N802
                length = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(length)
                try:
                    body = json.loads(raw.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    body = None
                outer.requests.append({
                    "path": self.path,
                    "headers": {k.lower(): v for k, v in self.headers.items()},
                    "body": body,
                })
                result = outer.responder(len(outer.requests), self.path, body)
                status, payload = result if isinstance(result, tuple) else (200, result)
                data = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Connection", "close")
                self.end_headers()
                try:
                    self.wfile.write(data)
                except OSError:
                    pass
                self.close_connection = True

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.httpd.daemon_threads = True
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    @property
    def base(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def close(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)


class ProviderTestBase(unittest.TestCase):
    def start(self, responder) -> FakeLLM:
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

    def gemini_env(self, fake: FakeLLM) -> dict[str, str]:
        return {
            "MVP_PROVIDER": "gemini",
            "MVP_GEMINI_API_KEY": GEMINI_SECRET,
            "MVP_GEMINI_BASE_URL": fake.base + "/v1beta",
            "MVP_GEMINI_MODEL": "gemini-fake",
            "MVP_LLM_TIMEOUT": "10",
        }


class OpenAIAdapterTests(ProviderTestBase):
    def test_success_payload_headers_and_ledger(self):
        fake = self.start(lambda n, path, body: openai_reply(json.dumps(live_payload())))
        card = service.extract_card(note=NOTE, norm="this_week", env=self.openai_env(fake), now=NOW)

        self.assertTrue(card["ok"])
        self.assertEqual(card["status"], "ready")
        self.assertTrue(card["final"])
        self.assertEqual(card["mode"], {"mode": "openai", "is_llm": True, "label": "OpenAI-compatible LLM", "model": "fake-model", "reason": ""})
        self.assertEqual(card["meta"]["attempts"], 1)
        self.assertFalse(card["meta"]["repaired"])
        self.assertEqual(card["meta"]["provider_calls"], 1)
        self.assertEqual(card["meta"]["model"], "fake-model")
        nets = {b["member"]: b["net_paise"] for b in card["ledger"]["balances"]}
        self.assertEqual(nets, {"A": 80000, "B": -10000, "C": -70000})
        self.assertEqual([(t["from"], t["to"], t["amount_paise"]) for t in card["ledger"]["transfers"]],
                         [("C", "A", 70000), ("B", "A", 10000)])
        self.assertEqual(card["clearing"]["headline"], "Clear by Sun, 27 Dec 2026 — in 2 days")
        self.assertNotIn(SECRET, json.dumps(card))

        self.assertEqual(len(fake.requests), 1)
        req = fake.requests[0]
        self.assertEqual(req["path"], "/v1/chat/completions")
        self.assertEqual(req["headers"].get("authorization"), "Bearer " + SECRET)
        self.assertEqual(req["headers"].get("content-type"), "application/json")
        body = req["body"]
        self.assertEqual(body["model"], "fake-model")
        self.assertEqual(body["temperature"], 0)
        self.assertEqual(body["max_tokens"], 8192)
        self.assertEqual(body["response_format"], {"type": "json_object"})
        self.assertEqual([m["role"] for m in body["messages"]], ["system", "user"])
        self.assertEqual(body["messages"][0]["content"], prompts.SYSTEM_PROMPT)
        user = body["messages"][1]["content"]
        self.assertIn(NOTE, user)
        self.assertIn("<json_schema>", user)
        self.assertRegex(user, r"<group_note_[0-9a-f]{8}>\n" + re.escape(NOTE))

    def test_invalid_quote_is_repaired_on_the_second_attempt(self):
        bad = live_payload()
        bad["items"][0]["quote"] = "A paid 1200 for everybody"

        def responder(n, path, body):
            return openai_reply(json.dumps(bad if n == 1 else live_payload()))

        fake = self.start(responder)
        card = service.extract_card(note=NOTE, env=self.openai_env(fake), now=NOW)
        self.assertTrue(card["ok"])
        self.assertEqual(card["meta"]["attempts"], 2)
        self.assertTrue(card["meta"]["repaired"])
        self.assertEqual(card["meta"]["first_attempt_errors"], 1)
        self.assertEqual(card["meta"]["provider_calls"], 2)
        self.assertEqual(len(fake.requests), 2)
        retry = fake.requests[1]["body"]["messages"]
        self.assertEqual([m["role"] for m in retry], ["system", "user", "assistant", "user"])
        self.assertEqual(retry[2]["content"], json.dumps(bad))
        self.assertIn("items[0].quote is not a verbatim excerpt", retry[3]["content"])
        self.assertIn("return the complete corrected JSON object only", retry[3]["content"])
        # The first attempt's prompt is unchanged on retry (stable prefix).
        self.assertEqual(fake.requests[0]["body"]["messages"], retry[:2])

    def test_prose_reply_is_repaired_then_rejected_as_unverified(self):
        fake = self.start(lambda n, path, body: openai_reply('Sure! Here is the JSON: {"members": ["A"]}'))
        card = service.extract_card(note=NOTE, env=self.openai_env(fake), now=NOW)
        self.assertFalse(card["ok"])
        self.assertEqual(card["status"], "unverified")
        self.assertEqual(card["error"], "unverified_output")
        self.assertNotIn("ledger", card)
        self.assertNotIn("extraction", card)
        self.assertEqual(card["meta"]["attempts"], 2)
        self.assertTrue(card["meta"]["repaired"])
        self.assertEqual(card["meta"]["provider_calls"], 2)
        self.assertTrue(any("not valid JSON" in reason for reason in card["reasons"]))
        self.assertIn("one repair attempt", card["message"])
        self.assertTrue(card["mode"]["is_llm"])
        self.assertNotIn(SECRET, json.dumps(card))
        self.assertEqual(len(fake.requests), 2)
        repair = fake.requests[1]["body"]["messages"][3]["content"]
        self.assertIn("not valid JSON", repair)

    def test_validation_failure_after_repair_is_unverified(self):
        bad = live_payload()
        bad["items"][0]["quote"] = "not in the note at all"
        bad["items"][1]["amount"] = "12.345"
        fake = self.start(lambda n, path, body: openai_reply(json.dumps(bad)))
        card = service.extract_card(note=NOTE, env=self.openai_env(fake), now=NOW)
        self.assertFalse(card["ok"])
        self.assertEqual(card["status"], "unverified")
        self.assertNotIn("ledger", card)
        self.assertEqual(card["meta"]["first_attempt_errors"], 2)
        self.assertEqual(len(card["reasons"]), 2)
        self.assertLessEqual(len(card["reasons"]), 6)
        self.assertTrue(all(len(reason) <= 260 for reason in card["reasons"]))
        self.assertEqual(len(fake.requests), 2)

    def test_http_500_maps_to_safe_provider_error(self):
        fake = self.start(lambda n, path, body: (500, {"error": {"message": "upstream boom"}}))
        with self.assertRaises(providers.ProviderError) as ctx:
            service.extract_card(note=NOTE, env=self.openai_env(fake), now=NOW)
        exc = ctx.exception
        self.assertEqual(exc.status, 500)
        self.assertIn("HTTP 500", exc.message)
        self.assertIn("server error", exc.message)
        self.assertIn("upstream boom", exc.message)
        self.assertNotIn(SECRET, exc.message)
        self.assertEqual(len(fake.requests), 1)

    def test_http_401_maps_to_safe_provider_error(self):
        fake = self.start(lambda n, path, body: (401, {"error": {"message": "Incorrect API key provided: " + SECRET}}))
        with self.assertRaises(providers.ProviderError) as ctx:
            providers.complete_openai([{"role": "user", "content": "hi"}], self._cfg(fake))
        self.assertEqual(ctx.exception.status, 401)
        self.assertIn("rejected the API key", ctx.exception.message)
        # Even when the provider echoes the key in its error body, it is scrubbed.
        self.assertNotIn(SECRET, ctx.exception.message)
        self.assertNotIn(SECRET, ctx.exception.detail)
        self.assertIn("[redacted]", ctx.exception.message)

    def _cfg(self, fake):
        from mvp import config
        return config.get_provider_config(self.openai_env(fake))

    def test_400_on_response_format_retries_without_json_mode(self):
        def responder(n, path, body):
            if "response_format" in body:
                return 400, {"error": {"message": "response_format is not supported by this model"}}
            return openai_reply(json.dumps(live_payload()))

        fake = self.start(responder)
        card = service.extract_card(note=NOTE, env=self.openai_env(fake), now=NOW)
        self.assertTrue(card["ok"])
        self.assertEqual(len(fake.requests), 2)
        self.assertIn("response_format", fake.requests[0]["body"])
        self.assertNotIn("response_format", fake.requests[1]["body"])
        # The fallback happens inside one logical provider call.
        self.assertEqual(card["meta"]["provider_calls"], 1)

    def test_400_unrelated_error_is_not_retried(self):
        fake = self.start(lambda n, path, body: (400, {"error": {"message": "model not found"}}))
        with self.assertRaises(providers.ProviderError) as ctx:
            service.extract_card(note=NOTE, env=self.openai_env(fake), now=NOW)
        self.assertEqual(ctx.exception.status, 400)
        self.assertEqual(len(fake.requests), 1)

    def test_truncated_or_empty_replies(self):
        with self.assertRaises(providers.ProviderError) as ctx:
            providers._openai_text({"choices": [{"message": {"content": ""}, "finish_reason": "length"}]})
        self.assertIn("cut off at the token limit", ctx.exception.message)
        with self.assertRaises(providers.ProviderError) as ctx:
            providers._openai_text({"choices": []})
        self.assertIn("no choices", ctx.exception.message)
        with self.assertRaises(providers.ProviderError) as ctx:
            providers._openai_text({"choices": [{"message": {"content": None}, "finish_reason": "stop"}]})
        self.assertIn("empty reply", ctx.exception.message)
        parts = {"choices": [{"message": {"content": [{"type": "text", "text": '{"a":'}, {"type": "text", "text": "1}"}]}}]}
        self.assertEqual(providers._openai_text(parts), '{"a":1}')

    def test_apply_answers_sends_answers_and_previous_draft(self):
        fake = self.start(lambda n, path, body: openai_reply(json.dumps(live_payload())))
        previous = live_payload()
        card = service.extract_card(
            note=NOTE, norm="this_week", env=self.openai_env(fake), now=NOW, apply=True, nonce="feed1234",
            answers=[{"question_id": "q1", "question": "Who shared the snacks?", "answer": "A, B and C"}],
            previous=previous,
        )
        self.assertTrue(card["ok"])
        self.assertEqual(card["answers_applied"], 1)
        self.assertEqual(card["answers_sent"], 1)
        user = fake.requests[0]["body"]["messages"][1]["content"]
        self.assertIn("<user_answers_feed1234>", user)
        self.assertIn('[q1] "Who shared the snacks?" -> answer: "A, B and C"', user)
        self.assertIn("<previous_draft_feed1234>", user)
        self.assertIn('"members":["A","B","C"]', user)
        # The previous draft block comes before the schema; the schema is still sent last.
        self.assertLess(user.index("<previous_draft_feed1234>"), user.index("<json_schema>"))

    def test_network_failure_is_a_safe_provider_error(self):
        fake = FakeLLM(lambda n, path, body: openai_reply("{}"))
        base = fake.base
        fake.close()
        env = {
            "MVP_PROVIDER": "openai", "MVP_OPENAI_API_KEY": SECRET,
            "MVP_OPENAI_BASE_URL": base + "/v1", "MVP_LLM_TIMEOUT": "5",
        }
        with self.assertRaises(providers.ProviderError) as ctx:
            service.extract_card(note=NOTE, env=env, now=NOW)
        self.assertIn("Could not reach the LLM provider", ctx.exception.message)
        self.assertNotIn(SECRET, ctx.exception.message)


class GeminiAdapterTests(ProviderTestBase):
    def test_success_payload_headers_and_roles(self):
        fake = self.start(lambda n, path, body: gemini_reply(json.dumps(live_payload())))
        card = service.extract_card(note=NOTE, norm="this_week", env=self.gemini_env(fake), now=NOW)
        self.assertTrue(card["ok"])
        self.assertEqual(card["status"], "ready")
        self.assertEqual(card["mode"], {"mode": "gemini", "is_llm": True, "label": "Google Gemini", "model": "gemini-fake", "reason": ""})
        self.assertEqual(card["meta"]["attempts"], 1)
        self.assertEqual(card["meta"]["provider_calls"], 1)
        self.assertNotIn(GEMINI_SECRET, json.dumps(card))

        self.assertEqual(len(fake.requests), 1)
        req = fake.requests[0]
        self.assertEqual(req["path"], "/v1beta/models/gemini-fake:generateContent")
        self.assertNotIn(GEMINI_SECRET, req["path"])
        self.assertEqual(req["headers"].get("x-goog-api-key"), GEMINI_SECRET)
        self.assertNotIn("authorization", req["headers"])
        body = req["body"]
        self.assertEqual(body["system_instruction"], {"parts": [{"text": prompts.SYSTEM_PROMPT}]})
        self.assertEqual(len(body["contents"]), 1)
        self.assertEqual(body["contents"][0]["role"], "user")
        user = body["contents"][0]["parts"][0]["text"]
        self.assertIn(NOTE, user)
        self.assertIn("<json_schema>", user)
        self.assertEqual(body["generationConfig"], {"temperature": 0, "maxOutputTokens": 8192, "responseMimeType": "application/json"})
        self.assertNotIn("messages", body)

    def test_repair_maps_assistant_role_to_model(self):
        bad = live_payload()
        bad["not_counted"] = [{"quote": "a line that is not in the note", "reason": "Personal."}]

        def responder(n, path, body):
            return gemini_reply(json.dumps(bad if n == 1 else live_payload()))

        fake = self.start(responder)
        card = service.extract_card(note=NOTE, env=self.gemini_env(fake), now=NOW)
        self.assertTrue(card["ok"])
        self.assertEqual(card["meta"]["attempts"], 2)
        self.assertTrue(card["meta"]["repaired"])
        self.assertEqual(card["meta"]["first_attempt_errors"], 1)
        self.assertEqual(len(fake.requests), 2)
        contents = fake.requests[1]["body"]["contents"]
        self.assertEqual([c["role"] for c in contents], ["user", "model", "user"])
        self.assertIn("not_counted[0].quote is not a verbatim excerpt", contents[2]["parts"][0]["text"])
        self.assertEqual(contents[1]["parts"][0]["text"], json.dumps(bad))
        self.assertEqual(fake.requests[1]["body"]["system_instruction"], {"parts": [{"text": prompts.SYSTEM_PROMPT}]})

    def test_blocked_and_empty_replies(self):
        with self.assertRaises(providers.ProviderError) as ctx:
            providers._gemini_text({"promptFeedback": {"blockReason": "SAFETY"}})
        self.assertIn("blocked the reply (reason: SAFETY)", ctx.exception.message)
        with self.assertRaises(providers.ProviderError) as ctx:
            providers._gemini_text({"candidates": [{"finishReason": "MAX_TOKENS"}]})
        self.assertIn("cut off at the token limit", ctx.exception.message)
        with self.assertRaises(providers.ProviderError) as ctx:
            providers._gemini_text({"candidates": [{"content": {"parts": [{"text": "thinking", "thought": True}]}, "finishReason": "STOP"}]})
        self.assertIn("empty reply (finish reason: STOP)", ctx.exception.message)
        self.assertEqual(
            providers._gemini_text({"candidates": [{"content": {"parts": [{"text": "ignore", "thought": True}, {"text": '{"a":1}'}]}}]}),
            '{"a":1}',
        )

    def test_http_error_and_key_secrecy(self):
        fake = self.start(lambda n, path, body: (503, {"error": {"message": "overloaded"}}))
        with self.assertRaises(providers.ProviderError) as ctx:
            service.extract_card(note=NOTE, env=self.gemini_env(fake), now=NOW)
        self.assertEqual(ctx.exception.status, 503)
        self.assertIn("HTTP 503", ctx.exception.message)
        self.assertIn("overloaded", ctx.exception.message)
        self.assertNotIn(GEMINI_SECRET, ctx.exception.message)

    def test_complete_dispatch_rejects_unknown_provider(self):
        with self.assertRaises(providers.ProviderError) as ctx:
            providers.complete([{"role": "user", "content": "hi"}], {"provider": "demo"})
        self.assertIn("No live LLM provider", ctx.exception.message)


if __name__ == "__main__":
    unittest.main()
