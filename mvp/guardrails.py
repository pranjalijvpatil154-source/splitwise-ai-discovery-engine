"""Input guardrails for ClearBy.

The brief forbids collecting UPI IDs, bank details, phone numbers or payment
credentials. The MVP screens notes before anything is stored (nothing is),
sent to an LLM or answered. Matched values are never echoed back, logged or
included in error payloads.
"""

from __future__ import annotations

import re

from .config import MAX_ANSWER_CHARS, MAX_NOTE_CHARS, MIN_NOTE_CHARS

# A UPI ID or e-mail address: something@something.
_UPI_OR_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z][A-Za-z0-9.\-]{1,}")
# A standalone @handle such as "@rahul" (not an e-mail/UPI tail, which the pattern above catches).
_HANDLE = re.compile(r"(?<![\w@.])@[A-Za-z][A-Za-z0-9_.]{1,}")
# Indian mobile-like 10-digit number, optionally prefixed with +91 / 91.
_PHONE = re.compile(r"(?<![\d])(?:\+?91[\s\-]?)?[6-9]\d{9}(?!\d)")
# The common 5-5 written form, e.g. "98765 43210" or "+91 98765-43210".
_PHONE_SPACED = re.compile(r"(?<![\d])(?:\+?91[\s\-]?)?[6-9]\d{4}[\s\-]\d{5}(?!\d)")
# Any run of 10+ digits (account numbers, Aadhaar, card-like strings).
_LONG_DIGITS = re.compile(r"(?<![\d])\d{10,}(?!\d)")
# Aadhaar-style 4-4-4 grouping.
_AADHAAR = re.compile(r"(?<!\d)\d{4}[\s\-]\d{4}[\s\-]\d{4}(?!\d)")
_ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"), None)


class GuardrailError(Exception):
    """A user-fixable input problem. ``status`` is the HTTP status to return."""

    def __init__(self, code: str, message: str, *, status: int = 422, details: dict | None = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        self.details = details or {}


def contains_pii(text: str) -> bool:
    """True if ``text`` looks like it contains a UPI ID, e-mail, phone or long number."""
    if not isinstance(text, str) or not text:
        return False
    return bool(
        _UPI_OR_EMAIL.search(text)
        or _HANDLE.search(text)
        or _PHONE.search(text)
        or _PHONE_SPACED.search(text)
        or _LONG_DIGITS.search(text)
        or _AADHAAR.search(text)
    )


def clean_note(raw: object) -> str:
    """Normalise line endings and whitespace without changing the wording.

    Returns the cleaned note or raises GuardrailError. Quotes returned later
    by the LLM are checked against this exact text, so cleaning is limited to
    line endings, edge whitespace, zero-width characters and repeated blank
    lines.
    """
    if not isinstance(raw, str):
        raise GuardrailError("invalid_note", "The group note must be text.", status=400)
    text = raw.translate(_ZERO_WIDTH)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.strip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


def screen_note(raw: object) -> str:
    """Validate a note: length limits and the PII screen. Returns the cleaned note."""
    text = clean_note(raw)
    if len(text) < MIN_NOTE_CHARS:
        raise GuardrailError(
            "note_too_short",
            f"Add a little more detail — a note needs at least {MIN_NOTE_CHARS} characters, "
            "for example who paid and how much.",
        )
    if len(text) > MAX_NOTE_CHARS:
        raise GuardrailError(
            "note_too_long",
            f"That note is {len(text):,} characters; the limit is {MAX_NOTE_CHARS:,}. "
            "Split it into smaller notes (for example one per trip or month).",
        )
    kinds: list[str] = []
    if _UPI_OR_EMAIL.search(text) or _HANDLE.search(text):
        kinds.append("a UPI ID, e-mail address or @handle")
    if _AADHAAR.search(text) or _LONG_DIGITS.search(text) or _PHONE.search(text) or _PHONE_SPACED.search(text):
        kinds.append("a phone number or a long ID/account-like number")
    if kinds:
        raise GuardrailError(
            "pii_detected",
            "For everyone's privacy, remove " + " and ".join(kinds) + " from the note and try again. "
            "Use initials like A, B, C instead of names. Nothing was stored or sent.",
            details={"kinds": len(kinds)},
        )
    return text


def screen_answer(raw: object, *, index: int = 0) -> str:
    """Validate one free-text answer. Never echoes its content in errors."""
    if not isinstance(raw, str):
        raise GuardrailError("bad_answer", f"Answer {index + 1} must be text.")
    text = raw.translate(_ZERO_WIDTH).replace("\r", " ").replace("\n", " ").strip()
    text = re.sub(r"\s{2,}", " ", text)
    if len(text) > MAX_ANSWER_CHARS:
        raise GuardrailError(
            "answer_too_long",
            f"Answer {index + 1} is too long ({len(text)} characters); keep each answer under {MAX_ANSWER_CHARS}.",
        )
    if contains_pii(text):
        raise GuardrailError(
            "pii_detected",
            f"Answer {index + 1} looks like it contains a UPI ID, phone number, e-mail or long number. "
            "Remove it and answer with a short phrase (for example \"A, B and D\"). Nothing was stored or sent.",
            details={"kinds": 1},
        )
    return text


def find_pii_kind(text: str) -> str:
    """Describe (without echoing) which PII-like pattern a string matches, or ''."""
    if not isinstance(text, str) or not text:
        return ""
    if _UPI_OR_EMAIL.search(text) or _HANDLE.search(text):
        return "a UPI ID, e-mail or @handle"
    if _AADHAAR.search(text) or _LONG_DIGITS.search(text) or _PHONE.search(text) or _PHONE_SPACED.search(text):
        return "a phone number or long number"
    return ""
