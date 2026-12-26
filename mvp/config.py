"""Configuration, limits and provider status for ClearBy (MVP).

Environment variables (all optional):

  MVP_PROVIDER            auto (default) | openai | gemini | demo
  MVP_OPENAI_API_KEY      falls back to OPENAI_API_KEY
  MVP_OPENAI_BASE_URL     falls back to OPENAI_BASE_URL (default https://api.openai.com/v1)
  MVP_OPENAI_MODEL        falls back to OPENAI_MODEL (default gpt-4o-mini)
  MVP_GEMINI_API_KEY      falls back to GEMINI_API_KEY / GOOGLE_API_KEY
  MVP_GEMINI_BASE_URL     default https://generativelanguage.googleapis.com/v1beta
  MVP_GEMINI_MODEL        falls back to GEMINI_MODEL (default gemini-3.5-flash-lite)
  MVP_LLM_TIMEOUT         seconds (default 45)

With no key configured the app runs the clearly-labelled offline **demo
parser** (rule-based, not an LLM) so the product can still be tried end to end.
API keys are never logged, returned to the browser or embedded in errors.
"""

from __future__ import annotations

import os
from typing import Any

APP_NAME = "ClearBy"
APP_TAGLINE = "A clarity card for Splitwise-style shared-expense notes"
VERSION = "1.0.0"

# Input / output limits (also sent to the browser in /api/meta).
MIN_NOTE_CHARS = 20
MAX_NOTE_CHARS = 8000
MAX_ITEMS = 40
MAX_MEMBERS = 12
MAX_PAYMENTS = 20
MAX_QUESTIONS = 6
MAX_ASSUMPTIONS = 8
MAX_WARNINGS = 8
MAX_NOT_COUNTED = 10
MAX_ANSWERS = 8
MAX_ANSWER_CHARS = 200
MAX_PREVIOUS_CHARS = 24000
MAX_BODY_BYTES = 64 * 1024
# Output cap for one model reply. It is generous because (a) a long note can list
# many expenses and (b) on Gemini 3.x models the cap also covers the model's
# internal thinking tokens. Real cards are far smaller; the cap only stops a run.
MAX_LLM_OUTPUT_TOKENS = 8192
DEFAULT_TIMEOUT_SECONDS = 45.0
DEFAULT_NORM = "this_week"

LIMITS = {
    "note_min_chars": MIN_NOTE_CHARS,
    "note_max_chars": MAX_NOTE_CHARS,
    "items": MAX_ITEMS,
    "members": MAX_MEMBERS,
    "payments": MAX_PAYMENTS,
    "questions": MAX_QUESTIONS,
    "answers": MAX_ANSWERS,
    "answer_chars": MAX_ANSWER_CHARS,
}

DISCLAIMERS = [
    "ClearBy does not move money, change UPI, send requests, schedule reminders or contact anyone in your group.",
    "Every balance is calculated by deterministic code in integer paise. The AI only structures your note into JSON.",
    "\"Clear by\" comes from the clearing norm you choose. It is the group's own checkpoint, not an automatic deadline.",
    "A draft card can include provisional assumptions. Answer the open questions to confirm the split.",
]

PRIVACY_NOTES = [
    "ClearBy does not store your note, your card or your answers: the server keeps them in memory for one request only.",
    "Use initials like A, B, C for people. ClearBy rejects notes that look like they contain UPI IDs, phone numbers, long account-like numbers or emails.",
    "In demo mode the note never leaves this server. With a live LLM configured, the note is sent to that provider to be read; the provider's own data policy then applies.",
    "No payment credentials, payment screenshots, bank details or group-member names should be entered.",
]

DEMO_HINT = (
    "Demo mode reads one expense per line, like \"A paid 1,200 for dinner — all except D\", "
    "\"B gave A 500 via gpay\", or \"C paid 300 for dessert — split 2:1 between C and B\". "
    "Connect an LLM key for free-form notes."
)


def _env(env: dict[str, str], *names: str) -> str:
    for name in names:
        value = (env.get(name) or "").strip()
        if value:
            return value
    return ""


def _timeout(env: dict[str, str]) -> float:
    raw = _env(env, "MVP_LLM_TIMEOUT")
    if not raw:
        return DEFAULT_TIMEOUT_SECONDS
    try:
        value = float(raw)
    except ValueError:
        return DEFAULT_TIMEOUT_SECONDS
    return min(120.0, max(5.0, value))


def get_provider_config(env: dict[str, str] | None = None) -> dict[str, Any]:
    """Resolve the provider configuration. Never logged or exposed as-is."""
    env = os.environ if env is None else env
    choice = (_env(env, "MVP_PROVIDER", "CLEARBY_PROVIDER") or "auto").lower()
    openai_key = _env(env, "MVP_OPENAI_API_KEY", "OPENAI_API_KEY")
    gemini_key = _env(env, "MVP_GEMINI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
    openai_base = (_env(env, "MVP_OPENAI_BASE_URL", "OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
    openai_model = _env(env, "MVP_OPENAI_MODEL", "OPENAI_MODEL") or "gpt-4o-mini"
    gemini_base = (_env(env, "MVP_GEMINI_BASE_URL") or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
    gemini_model = _env(env, "MVP_GEMINI_MODEL", "GEMINI_MODEL") or "gemini-3.5-flash-lite"
    timeout = _timeout(env)

    def demo(reason: str) -> dict[str, Any]:
        return {
            "provider": "demo",
            "is_llm": False,
            "configured": False,
            "label": "Demo parser (offline, not an LLM)",
            "model": "",
            "base_url": "",
            "api_key": "",
            "timeout": timeout,
            "reason": reason,
        }

    if choice in ("demo", "offline", "none"):
        return demo("Demo mode is forced (MVP_PROVIDER=demo). The offline rule-based parser is active; no LLM is called.")

    provider = choice
    if provider in ("auto", ""):
        if openai_key:
            provider = "openai"
        elif gemini_key:
            provider = "gemini"
        else:
            return demo(
                "No LLM API key is configured, so the offline rule-based demo parser is active. "
                "Set MVP_OPENAI_API_KEY / OPENAI_API_KEY (or MVP_GEMINI_API_KEY / GEMINI_API_KEY) and restart to use a live LLM."
            )

    if provider == "openai":
        if not openai_key:
            return demo("MVP_PROVIDER=openai was requested but no OpenAI-compatible API key is set, so the demo parser is active.")
        return {
            "provider": "openai",
            "is_llm": True,
            "configured": True,
            "label": "OpenAI-compatible LLM",
            "model": openai_model,
            "base_url": openai_base,
            "api_key": openai_key,
            "timeout": timeout,
            "reason": "",
        }

    if provider == "gemini":
        if not gemini_key:
            return demo("MVP_PROVIDER=gemini was requested but no Gemini API key is set, so the demo parser is active.")
        return {
            "provider": "gemini",
            "is_llm": True,
            "configured": True,
            "label": "Google Gemini",
            "model": gemini_model,
            "base_url": gemini_base,
            "api_key": gemini_key,
            "timeout": timeout,
            "reason": "",
        }

    return demo(f"Unknown MVP_PROVIDER '{choice[:20]}'; expected auto, openai, gemini or demo. The demo parser is active.")


def is_live(cfg: dict[str, Any]) -> bool:
    return bool(cfg.get("is_llm") and cfg.get("configured"))


def public_mode(cfg: dict[str, Any]) -> dict[str, Any]:
    """Browser-safe description of the active reader. Never includes keys or URLs."""
    if is_live(cfg):
        return {
            "mode": cfg["provider"],
            "is_llm": True,
            "label": cfg["label"],
            "model": cfg["model"],
            "reason": "",
        }
    return {
        "mode": "demo",
        "is_llm": False,
        "label": "Demo parser (offline, not an LLM)",
        "model": "",
        "reason": cfg.get("reason", ""),
    }


def provider_status(env: dict[str, str] | None = None) -> dict[str, Any]:
    return public_mode(get_provider_config(env))
