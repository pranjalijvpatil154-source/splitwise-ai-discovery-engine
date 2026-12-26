"""LLM provider adapters for ClearBy (stdlib only).

Two wire formats are supported behind one provider-neutral chat interface
(messages with roles system / user / assistant):

  * OpenAI-compatible ``POST {base_url}/chat/completions`` with JSON mode
    (``response_format: {"type": "json_object"}``) and the key in an
    ``Authorization: Bearer`` header.
  * Google Gemini ``POST {base_url}/models/{model}:generateContent`` with
    ``responseMimeType: application/json``, a ``system_instruction`` and the
    key in an ``x-goog-api-key`` header (never in the URL).

Keys are never logged, echoed or included in error messages.
"""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from typing import Any

from .config import MAX_LLM_OUTPUT_TOKENS


class ProviderError(Exception):
    """A provider call failed. The message is safe to show to the user."""

    def __init__(self, message: str, *, status: int | None = None, detail: str = ""):
        super().__init__(message)
        self.message = message
        self.status = status
        self.detail = detail


def _error_snippet(raw: bytes) -> str:
    """Pull a short human-readable message out of a provider error body."""
    try:
        data = json.loads(raw.decode("utf-8", "replace"))
    except (ValueError, UnicodeDecodeError):
        return ""
    message = ""
    if isinstance(data, dict):
        err = data.get("error")
        if isinstance(err, dict):
            message = str(err.get("message") or err.get("status") or "")
        elif isinstance(err, str):
            message = err
        elif isinstance(data.get("message"), str):
            message = data["message"]
    return " ".join(message.split())[:200]


def _scrub(text: str, secret: str) -> str:
    """Remove any echo of the API key (full or as a long prefix/suffix) from provider text."""
    if not text or not secret:
        return text
    out = text.replace(secret, "[redacted]")
    if len(secret) >= 12:
        for size in range(8, len(secret)):
            out = out.replace(secret[:size], "[redacted]").replace(secret[-size:], "[redacted]")
    return out


def _post_json(url: str, body: dict[str, Any], headers: dict[str, str], timeout: float, *, secret: str = "") -> dict[str, Any]:
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=payload, method="POST", headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(2_000_000)
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            # Some providers echo the key in an auth error; never pass that through.
            detail = _scrub(_error_snippet(exc.read(65_536)), secret)
        except Exception:  # pragma: no cover - defensive only
            detail = ""
        hint = ""
        if exc.code == 429:
            hint = " The provider is rate-limiting requests or the quota is exhausted."
        elif exc.code in (401, 403):
            hint = " The provider rejected the API key."
        elif exc.code == 404:
            hint = " The configured model or endpoint was not found."
        elif exc.code == 400:
            hint = " The provider rejected the request format."
        elif exc.code >= 500:
            hint = " The provider had a server error."
        message = f"The LLM provider returned HTTP {exc.code}.{hint}"
        if detail:
            message += f" Provider message: {detail}"
        raise ProviderError(message, status=exc.code, detail=detail) from None
    except (urllib.error.URLError, TimeoutError, socket.timeout, OSError):
        raise ProviderError("Could not reach the LLM provider (network error or timeout). Check the connection and try again.") from None
    try:
        data = json.loads(raw.decode("utf-8", "replace"))
    except (ValueError, UnicodeDecodeError):
        raise ProviderError("The LLM provider returned a response that was not JSON.") from None
    if not isinstance(data, dict):
        raise ProviderError("The LLM provider returned an unexpected response shape.")
    return data


# ---------------------------------------------------------------------------
# OpenAI-compatible chat completions
# ---------------------------------------------------------------------------

def _openai_text(data: dict[str, Any]) -> str:
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ProviderError("The LLM provider returned no choices.")
    choice = choices[0]
    message = choice.get("message") if isinstance(choice.get("message"), dict) else {}
    content = message.get("content")
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    if not isinstance(content, str) or not content.strip():
        if choice.get("finish_reason") == "length":
            raise ProviderError("The LLM reply was cut off at the token limit. Try a shorter note.")
        raise ProviderError("The LLM provider returned an empty reply.")
    return content


def complete_openai(messages: list[dict[str, str]], cfg: dict[str, Any]) -> str:
    url = cfg["base_url"].rstrip("/") + "/chat/completions"
    secret = cfg["api_key"]
    headers = {"Authorization": "Bearer " + secret}
    body: dict[str, Any] = {
        "model": cfg["model"],
        "messages": messages,
        "temperature": 0,
        "max_tokens": MAX_LLM_OUTPUT_TOKENS,
        "response_format": {"type": "json_object"},
    }
    try:
        data = _post_json(url, body, headers, cfg["timeout"], secret=secret)
    except ProviderError as exc:
        # Some OpenAI-compatible servers do not support JSON mode; retry once without it.
        if exc.status == 400 and "response_format" in (exc.detail or "").lower():
            body.pop("response_format", None)
            data = _post_json(url, body, headers, cfg["timeout"], secret=secret)
        else:
            raise
    return _openai_text(data)


# ---------------------------------------------------------------------------
# Google Gemini generateContent
# ---------------------------------------------------------------------------

def _gemini_text(data: dict[str, Any]) -> str:
    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates or not isinstance(candidates[0], dict):
        feedback = data.get("promptFeedback") if isinstance(data.get("promptFeedback"), dict) else {}
        reason = str(feedback.get("blockReason") or "").strip()
        if reason:
            raise ProviderError(f"The LLM provider blocked the reply (reason: {reason[:40]}).")
        raise ProviderError("The LLM provider returned no candidates.")
    candidate = candidates[0]
    content = candidate.get("content") if isinstance(candidate.get("content"), dict) else {}
    parts = content.get("parts") if isinstance(content.get("parts"), list) else []
    text = "".join(
        str(part.get("text") or "")
        for part in parts
        if isinstance(part, dict) and not part.get("thought")
    )
    if not text.strip():
        if candidate.get("finishReason") == "MAX_TOKENS":
            raise ProviderError("The LLM reply was cut off at the token limit. Try a shorter note.")
        reason = str(candidate.get("finishReason") or "").strip()
        raise ProviderError(f"The LLM provider returned an empty reply{f' (finish reason: {reason[:30]})' if reason else ''}.")
    return text


def complete_gemini(messages: list[dict[str, str]], cfg: dict[str, Any]) -> str:
    url = f"{cfg['base_url'].rstrip('/')}/models/{cfg['model']}:generateContent"
    secret = cfg["api_key"]
    headers = {"x-goog-api-key": secret}
    system_parts = [m["content"] for m in messages if m.get("role") == "system"]
    contents: list[dict[str, Any]] = []
    for message in messages:
        role = message.get("role")
        if role == "system":
            continue
        contents.append(
            {
                "role": "model" if role == "assistant" else "user",
                "parts": [{"text": message.get("content", "")}],
            }
        )
    body: dict[str, Any] = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0,
            "maxOutputTokens": MAX_LLM_OUTPUT_TOKENS,
            "responseMimeType": "application/json",
        },
    }
    if system_parts:
        body["system_instruction"] = {"parts": [{"text": "\n\n".join(system_parts)}]}
    data = _post_json(url, body, headers, cfg["timeout"], secret=secret)
    return _gemini_text(data)


def complete(messages: list[dict[str, str]], cfg: dict[str, Any]) -> str:
    """Send provider-neutral chat messages to the configured live provider."""
    provider = cfg.get("provider")
    if provider == "openai":
        return complete_openai(messages, cfg)
    if provider == "gemini":
        return complete_gemini(messages, cfg)
    raise ProviderError("No live LLM provider is configured.")
