"""Orchestration for ClearBy: guardrails → prompt → LLM (or demo parser) → checks → ledger.

Everything the browser receives is assembled here, so the HTTP layer stays
thin and tests can call :func:`extract_card` directly.
"""

from __future__ import annotations

import json
import re
import secrets
import time
from datetime import datetime, timezone
from typing import Any

from . import config, guardrails, prompts, providers
from .clearing import compute_clearing, today_ist
from .demo_parser import parse_demo_note
from .guardrails import GuardrailError
from .ledger import build_ledger
from .schema import OutputParseError, link_questions, parse_json_object, validate_extraction

_ANSWER_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,24}$")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _clean_answers(raw: object, *, required: bool) -> list[dict[str, str]]:
    """Validate the answers sent with an apply-answers request."""
    if raw is None:
        raw = []
    if not isinstance(raw, list):
        raise GuardrailError("bad_answers", "answers must be a list of {question_id, answer} objects.", status=400)
    if required and not raw:
        raise GuardrailError("no_answers", "Pick or type at least one answer first.", status=400)
    if len(raw) > config.MAX_ANSWERS:
        raise GuardrailError("too_many_answers", f"At most {config.MAX_ANSWERS} answers can be applied at once.")
    cleaned: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, entry in enumerate(raw):
        if not isinstance(entry, dict):
            raise GuardrailError("bad_answers", f"Answer {index + 1} must be an object with question_id and answer.", status=400)
        qid = entry.get("question_id")
        if not isinstance(qid, str) or not _ANSWER_ID_RE.match(qid.strip()):
            raise GuardrailError("bad_answers", f"Answer {index + 1} has an invalid question id.", status=400)
        qid = qid.strip()
        if qid in seen:
            raise GuardrailError("bad_answers", "Each question can be answered only once.", status=400)
        seen.add(qid)
        answer = guardrails.screen_answer(entry.get("answer"), index=index)
        if not answer:
            raise GuardrailError("empty_answer", f"Answer {index + 1} is empty.")
        item: dict[str, str] = {"question_id": qid, "answer": answer}
        question = entry.get("question")
        if isinstance(question, str) and question.strip():
            text = " ".join(question.split())[:220]
            if guardrails.contains_pii(text):
                raise GuardrailError(
                    "pii_detected",
                    f"The question text sent with answer {index + 1} looks like it contains private information. "
                    "Start again from a fresh card. Nothing was stored or sent.",
                )
            item["question"] = text
        cleaned.append(item)
    return cleaned


def _previous_context(previous: object) -> str | None:
    """Serialise an earlier extraction for the revision prompt (data only, size-limited)."""
    if previous is None:
        return None
    if not isinstance(previous, dict):
        raise GuardrailError("bad_previous", "previous must be the extraction object from the earlier card.", status=400)
    allowed = ("members", "items", "payments", "questions", "assumptions", "not_counted", "notes", "warnings")
    slim = {key: previous.get(key) for key in allowed if key in previous}
    text = json.dumps(slim, ensure_ascii=False, separators=(",", ":"))
    if len(text) > config.MAX_PREVIOUS_CHARS:
        raise GuardrailError("previous_too_large", "The earlier card is too large to revise at once. Start again with the note.")
    if guardrails.contains_pii(text):
        raise GuardrailError("pii_detected", "The earlier card looks like it contains private information. Start again with the note.")
    return text


def _empty_message(mode: dict[str, Any]) -> str:
    base = "No shared expense with a stated amount was found in this note, so there is nothing to balance yet."
    if mode.get("is_llm"):
        return base + " Check that the note says who paid and how much, add the missing detail and try again."
    return base + " In demo mode, write one entry per line like \"A paid 1,200 for dinner — all except D\"."


def extract_card(
    *,
    note: object,
    norm: object = None,
    custom_date: object = None,
    answers: object = None,
    previous: object = None,
    env: dict[str, str] | None = None,
    now: datetime | None = None,
    nonce: str | None = None,
    apply: bool = False,
) -> dict[str, Any]:
    """Build one clarity card.

    Raises GuardrailError for fixable input problems, ClearingError for bad
    norm/date values and providers.ProviderError when a live provider fails.
    Validation failures after the single repair attempt are returned as
    ``{"ok": False, "status": "unverified", ...}`` with no balances.
    """
    started = time.monotonic()
    cfg = config.get_provider_config(env)
    mode = config.public_mode(cfg)

    text = guardrails.screen_note(note)
    today = today_ist(now)
    norm_key = norm if norm not in (None, "") else config.DEFAULT_NORM
    clearing = compute_clearing(norm_key, today, custom_date)
    clean_answers = _clean_answers(answers, required=apply)
    previous_text = _previous_context(previous) if (clean_answers and previous is not None) else None

    meta: dict[str, Any] = {
        "prompt_version": prompts.PROMPT_VERSION,
        "prompt_sha256": prompts.prompt_sha256(),
        "model": mode.get("model", ""),
        "attempts": 1,
        "repaired": False,
        "provider_calls": 0,
    }
    generated_at = _utc_now_iso()
    answers_applied = 0

    def unverified(reasons: list[str], message: str) -> dict[str, Any]:
        meta["latency_ms"] = int((time.monotonic() - started) * 1000)
        return {
            "ok": False,
            "status": "unverified",
            "error": "unverified_output",
            "message": message,
            "reasons": [str(reason)[:260] for reason in reasons[:6]],
            "mode": mode,
            "clearing": clearing,
            "meta": meta,
            "generated_at": generated_at,
            "disclaimers": config.DISCLAIMERS,
        }

    if config.is_live(cfg):
        if nonce:
            boundary = nonce
        else:
            # A fresh random boundary per request; re-draw in the unlikely case the
            # text already contains the code, so user data cannot close its block.
            boundary = secrets.token_hex(4)
            for _ in range(5):
                if boundary not in text and (not previous_text or boundary not in previous_text):
                    break
                boundary = secrets.token_hex(4)
        messages = prompts.build_messages(
            text,
            clearing,
            today,
            nonce=boundary,
            answers=clean_answers or None,
            previous=previous_text,
        )
        extraction: dict[str, Any] | None = None
        last_reasons: list[str] = []
        for attempt in (1, 2):
            meta["attempts"] = attempt
            raw = providers.complete(messages, cfg)  # ProviderError propagates to the server
            meta["provider_calls"] += 1
            try:
                data = parse_json_object(raw)
            except OutputParseError as exc:
                errors = [str(exc)]
                stats: dict[str, Any] = {}
                parsed: dict[str, Any] | None = None
            else:
                parsed, errors, stats = validate_extraction(data, text)
            if not errors and parsed is not None:
                extraction = parsed
                break
            last_reasons = errors
            if attempt == 1:
                meta["repaired"] = True
                meta["first_attempt_errors"] = len(errors)
                messages = messages + [
                    {"role": "assistant", "content": raw},
                    {"role": "user", "content": prompts.build_repair_prompt(errors)},
                ]
        if extraction is None:
            return unverified(
                last_reasons,
                "The AI's reply failed ClearBy's checks even after one repair attempt, so no balances were shown and nothing was guessed. "
                "Try rephrasing the note or splitting it into smaller lines.",
            )
        links = link_questions(extraction["questions"])
        answers_applied = len(clean_answers)
    else:
        demo = parse_demo_note(text, clean_answers)
        extraction, errors, stats = validate_extraction(demo["extraction"], text)
        if errors:
            return unverified(
                errors,
                "The demo parser's output did not pass ClearBy's checks, so no balances were shown.",
            )
        links = demo["links"]
        answers_applied = int(demo.get("answers_applied", 0))

    ledger = build_ledger(extraction, question_links=links)
    questions = extraction["questions"]
    pending_items = ledger["pending_items"]
    if not ledger["lines"] and not ledger["payments"]:
        status = "empty"
    elif not questions and not pending_items:
        status = "ready"
    else:
        status = "draft"
    # "final" means confirmed: nothing is left open and there is something to confirm.
    final = status == "ready"

    meta["latency_ms"] = int((time.monotonic() - started) * 1000)
    meta["items"] = stats.get("items", len(extraction["items"]))
    meta["payments"] = stats.get("payments", len(extraction["payments"]))
    meta["questions"] = len(questions)
    meta["pending_items"] = len(pending_items)
    if stats.get("dropped_questions"):
        meta["dropped_questions"] = stats["dropped_questions"]
    if stats.get("questions_truncated"):
        meta["questions_truncated"] = stats["questions_truncated"]

    return {
        "ok": True,
        "status": status,
        "final": final,
        "empty_message": _empty_message(mode) if status == "empty" else "",
        "mode": mode,
        "clearing": clearing,
        "extraction": extraction,
        "questions": questions,
        "ledger": ledger,
        "answers_applied": answers_applied,
        "answers_sent": len(clean_answers),
        "meta": meta,
        "today": today.isoformat(),
        "generated_at": generated_at,
        "disclaimers": config.DISCLAIMERS,
    }
