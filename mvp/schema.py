"""Structured-output contract for ClearBy: JSON schema, strict parsing and checking.

The LLM's reply is treated as an untrusted proposal. It must be a single JSON
object that passes every check here before any balance is shown:

  * shape: required keys, types, enums, length limits;
  * money: rupee amounts written as strings, parsed to positive paise with at
    most 2 decimals; exact splits must add up to the item amount;
  * grounding: every item, payment and "not counted" quote must be a verbatim
    excerpt of the note (whitespace / case / quote-style insensitive);
  * privacy: no UPI-like, phone-like or long-number-like text in output fields;
  * questions: 2–5 distinct short options each, at most 6 questions.

A failure produces human-readable errors that are sent back to the model for
one repair attempt. If errors remain, the card is rejected (never partially
trusted).
"""

from __future__ import annotations

import json
import re
from datetime import date
from typing import Any

from .config import (
    MAX_ASSUMPTIONS,
    MAX_ITEMS,
    MAX_MEMBERS,
    MAX_NOT_COUNTED,
    MAX_PAYMENTS,
    MAX_QUESTIONS,
    MAX_WARNINGS,
)
from .guardrails import contains_pii
from .money import format_plain, parse_money, parse_weight

CONFIDENCE_VALUES = ("high", "medium", "low")
SPLIT_TYPES = ("equal", "shares", "exact")

_QUOTE_TRANS = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"})
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,24}$")
_ABOUT_RE = re.compile(r"^\s*(items?|payments?)\s*\[?\s*(\d+)\s*\]?", re.IGNORECASE)


class OutputParseError(Exception):
    """The model's reply was not a single JSON object."""


# ---------------------------------------------------------------------------
# JSON schema (shown to the model and served at /api/schema)
# ---------------------------------------------------------------------------

SPLIT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "description": "How an item is shared.",
    "properties": {
        "type": {"type": "string", "enum": list(SPLIT_TYPES)},
        "among": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Member labels sharing the item, in the same spelling as members. Required for equal and shares.",
        },
        "weights": {
            "type": "object",
            "additionalProperties": {"type": "string"},
            "description": "shares only: weight per member, e.g. {\"C\":\"2\",\"B\":\"1\"}.",
        },
        "amounts": {
            "type": "object",
            "additionalProperties": {"type": "string"},
            "description": "exact only: rupee amount per member; must add up to the item amount.",
        },
        "assumed": {
            "type": "boolean",
            "description": "true when participants or shares are a provisional default because the note does not say.",
        },
    },
    "required": ["type"],
}

ITEM_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "description": {"type": "string", "description": "Short label for the expense, e.g. \"Cab from airport\"."},
        "amount": {"type": "string", "description": "Rupee amount as a string, max 2 decimals, no symbol or commas: \"1200\", \"450.50\"."},
        "paid_by": {"type": ["string", "null"], "description": "Member label who paid, or null if the note does not say (then add a question)."},
        "split": SPLIT_SCHEMA,
        "date": {"type": ["string", "null"], "description": "YYYY-MM-DD only if stated or resolvable from the note; else null."},
        "quote": {"type": "string", "description": "Exact contiguous excerpt copied from the note, max 160 characters."},
        "confidence": {"type": "string", "enum": list(CONFIDENCE_VALUES)},
    },
    "required": ["description", "amount", "paid_by", "split", "quote", "confidence"],
}

PAYMENT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "from": {"type": "string", "description": "Member who gave the money."},
        "to": {"type": "string", "description": "Member who received it."},
        "amount": {"type": "string", "description": "Rupee amount as a string."},
        "date": {"type": ["string", "null"]},
        "quote": {"type": "string", "description": "Exact contiguous excerpt copied from the note."},
        "confidence": {"type": "string", "enum": list(CONFIDENCE_VALUES)},
    },
    "required": ["from", "to", "amount", "quote", "confidence"],
}

QUESTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "description": "Short unique id such as q1."},
        "about": {"type": "string", "description": "\"items[2].split\" (0-based index), \"items[2].paid_by\", \"payments[0]\" or \"general\"."},
        "question": {"type": "string", "description": "One clear question, at most 200 characters."},
        "why": {"type": "string", "description": "Why the balance depends on the answer."},
        "options": {"type": "array", "items": {"type": "string"}, "description": "2 to 5 short answer options, most likely first."},
    },
    "required": ["id", "about", "question", "why", "options"],
}

EXTRACTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "members": {"type": "array", "items": {"type": "string"}, "description": "Distinct people labels as written in the note (A, B, C or initials; \"Me\" for I/me)."},
        "items": {"type": "array", "items": ITEM_SCHEMA, "description": "Shared expenses with a stated amount (max 40)."},
        "payments": {"type": "array", "items": PAYMENT_SCHEMA, "description": "Money already given back or settled between members (max 20)."},
        "questions": {"type": "array", "items": QUESTION_SCHEMA, "description": "What you must ask the user (max 6; empty if nothing is ambiguous)."},
        "assumptions": {"type": "array", "items": {"type": "string"}, "description": "Every provisional default you used, in plain words."},
        "not_counted": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"quote": {"type": "string"}, "reason": {"type": "string"}},
                "required": ["quote", "reason"],
            },
            "description": "Lines deliberately left out (personal items etc.), with the reason.",
        },
        "notes": {"type": "string", "description": "One to three neutral sentences describing what the note contains."},
        "warnings": {"type": "array", "items": {"type": "string"}, "description": "Anything the user should know."},
    },
    "required": ["members", "items", "payments", "questions", "assumptions", "notes"],
}


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

def _reject_constant(token: str) -> None:
    raise ValueError(f"non-standard JSON constant {token}")


def parse_json_object(raw: object) -> dict[str, Any]:
    """Parse the model's reply as exactly one JSON object.

    Leading/trailing whitespace and a single surrounding ```json fence are
    tolerated; anything else (prose, two objects, a list, NaN) is rejected.
    """
    if not isinstance(raw, str) or not raw.strip():
        raise OutputParseError("The model returned no text.")
    text = raw.strip()
    if text.startswith("```"):
        fenced = re.match(r"^```(?:json)?[ \t]*\n?(.*?)\n?```$", text, flags=re.DOTALL | re.IGNORECASE)
        if fenced:
            text = fenced.group(1).strip()
    try:
        data = json.loads(text, parse_constant=_reject_constant)
    except json.JSONDecodeError as exc:
        raise OutputParseError(f"The reply was not valid JSON ({exc.msg} at line {exc.lineno}, column {exc.colno}).") from None
    except ValueError as exc:
        raise OutputParseError(f"The reply was not valid JSON ({exc}).") from None
    if not isinstance(data, dict):
        raise OutputParseError("The reply must be a single JSON object, not a list or a scalar.")
    return data


def norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def norm_key(text: str) -> str:
    """Normalisation used for quote grounding (case, whitespace, quote/dash style)."""
    return norm_ws((text or "").translate(_QUOTE_TRANS)).casefold()


def _strip_wrapping_quotes(text: str) -> str:
    out = text.strip()
    pairs = {'"': '"', "'": "'", "“": "”", "‘": "’"}
    while len(out) >= 2 and out[0] in pairs and out[-1] == pairs[out[0]]:
        out = out[1:-1].strip()
    return out


def _clean_text(value: object, limit: int) -> str:
    if not isinstance(value, str):
        return ""
    return norm_ws(value)[:limit]


def _label(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    text = norm_ws(value)
    if not text or len(text) > 24 or contains_pii(text):
        return None
    return text


def _valid_date(value: object) -> str | None:
    if not isinstance(value, str) or not _DATE_RE.match(value.strip()):
        return None
    try:
        return date.fromisoformat(value.strip()).isoformat()
    except ValueError:
        return None


def _clean_list(value: object, limit: int, max_len: int, max_items: int) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for entry in value:
        text = _clean_text(entry, max_len)
        if not text or text in seen or contains_pii(text):
            continue
        seen.add(text)
        out.append(text)
        if len(out) >= max_items:
            break
    return out


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_extraction(data: object, note: str) -> tuple[dict[str, Any], list[str], dict[str, Any]]:
    """Validate a raw extraction object against the note.

    Returns ``(extraction, errors, stats)``. ``errors`` must be empty for the
    extraction to be trusted. The extraction is always returned (best effort)
    so callers can inspect counts even when errors exist.
    """
    errors: list[str] = []
    stats: dict[str, Any] = {"dropped_questions": 0, "questions_truncated": 0}
    note_key = norm_key(note)
    out: dict[str, Any] = {
        "members": [],
        "items": [],
        "payments": [],
        "questions": [],
        "assumptions": [],
        "not_counted": [],
        "notes": "",
        "warnings": [],
    }
    if not isinstance(data, dict):
        return out, ["The response must be a JSON object."], stats

    # ---- members ---------------------------------------------------------
    raw_members = data.get("members")
    members: list[str] = []
    if not isinstance(raw_members, list):
        errors.append("members must be a list of labels such as [\"A\", \"B\", \"C\"].")
        raw_members = []
    for idx, raw in enumerate(raw_members):
        label = _label(raw)
        if label is None:
            errors.append(f"members[{idx}] must be a short label of at most 24 characters with no UPI/phone/e-mail-like text.")
            continue
        if label not in members:
            members.append(label)
    if len(members) > MAX_MEMBERS:
        errors.append(f"Too many members: {len(members)} (the limit is {MAX_MEMBERS} people per note).")
        members = members[:MAX_MEMBERS]

    def ensure_member(label: str) -> None:
        if label not in members and len(members) < MAX_MEMBERS:
            members.append(label)

    def check_label(value: object, where: str) -> str | None:
        label = _label(value)
        if label is None:
            errors.append(f"{where} must be a short member label (max 24 characters, no UPI/phone/e-mail-like text).")
            return None
        ensure_member(label)
        return label

    def check_quote(value: object, where: str, *, required: bool = True) -> str | None:
        text = _strip_wrapping_quotes(_clean_text(value, 400))
        if not text:
            if required:
                errors.append(f"{where}.quote is missing; every line needs a verbatim excerpt copied from the note.")
            return None
        key = norm_key(text)
        if len(key) < 3 or key not in note_key:
            snippet = text[:60] + ("…" if len(text) > 60 else "")
            errors.append(f"{where}.quote is not a verbatim excerpt from the note: \"{snippet}\". Copy it character-for-character.")
            return None
        return text

    def check_text(value: object, where: str, limit: int) -> str:
        text = _clean_text(value, limit)
        if text and contains_pii(text):
            errors.append(f"{where} looks like it contains a UPI ID, phone number, e-mail or long number; remove it.")
            return ""
        return text

    # ---- items -----------------------------------------------------------
    raw_items = data.get("items")
    if not isinstance(raw_items, list):
        errors.append("items must be a list (use [] when the note has no expenses).")
        raw_items = []
    if len(raw_items) > MAX_ITEMS:
        errors.append(f"Too many items: {len(raw_items)} (the limit is {MAX_ITEMS}). Split the note into smaller notes.")
        raw_items = raw_items[:MAX_ITEMS]

    for i, raw in enumerate(raw_items):
        where = f"items[{i}]"
        if not isinstance(raw, dict):
            errors.append(f"{where} must be an object.")
            continue
        description = check_text(raw.get("description"), f"{where}.description", 140)
        if not description:
            errors.append(f"{where}.description is missing.")
        amount_paise = parse_money(raw.get("amount"))
        if amount_paise is None:
            shown = _clean_text(str(raw.get("amount", "")), 24) or "nothing"
            errors.append(
                f"{where}.amount must be a positive rupee amount as a string with at most 2 decimals (got \"{shown}\")."
            )
        paid_by: str | None = None
        raw_payer = raw.get("paid_by")
        if raw_payer not in (None, ""):
            paid_by = check_label(raw_payer, f"{where}.paid_by")
        raw_split = raw.get("split")
        split: dict[str, Any] = {"type": "equal", "among": [], "assumed": False}
        if not isinstance(raw_split, dict):
            errors.append(f"{where}.split must be an object with a \"type\" of equal, shares or exact.")
        else:
            stype = str(raw_split.get("type") or "").strip().lower()
            assumed = bool(raw_split.get("assumed", False))
            raw_among = raw_split.get("among")
            if stype not in SPLIT_TYPES:
                errors.append(f"{where}.split.type must be one of equal, shares or exact (got \"{_clean_text(stype, 20)}\").")
            elif stype == "equal":
                among = _label_list(raw_split.get("among"), errors, f"{where}.split.among", check_label)
                if among:
                    split = {"type": "equal", "among": among, "assumed": assumed}
            elif stype == "shares":
                raw_weights = raw_split.get("weights")
                if not isinstance(raw_weights, dict) or not raw_weights:
                    errors.append(f"{where}.split.weights must map each sharing member to a positive weight, e.g. {{\"C\": \"2\", \"B\": \"1\"}}.")
                else:
                    if raw_among is None:
                        raw_among = list(raw_weights.keys())
                    among = _label_list(raw_among, errors, f"{where}.split.among", check_label)
                    weights: dict[str, str] = {}
                    weight_keys: list[str] = []
                    for key, value in raw_weights.items():
                        label = _label(key)
                        if label is None:
                            errors.append(f"{where}.split.weights has an invalid member label.")
                            continue
                        weight = parse_weight(value)
                        if weight is None:
                            errors.append(f"{where}.split.weights[{label}] must be a positive number with at most 3 decimals (got \"{_clean_text(str(value), 16)}\").")
                            continue
                        ensure_member(label)
                        if label not in weight_keys:
                            weight_keys.append(label)
                        weights[label] = str(int(weight)) if weight == weight.to_integral_value() else format(weight.normalize(), "f")
                    if set(weight_keys) != set(among):
                        errors.append(f"{where}.split.weights must list exactly the members in split.among.")
                    elif weights:
                        split = {"type": "shares", "among": among, "weights": weights, "assumed": assumed}
            else:  # exact
                raw_amounts = raw_split.get("amounts")
                if not isinstance(raw_amounts, dict) or not raw_amounts:
                    errors.append(f"{where}.split.amounts must map each sharing member to an exact rupee amount, e.g. {{\"A\": \"1200\", \"B\": \"800\"}}.")
                else:
                    amounts: dict[str, str] = {}
                    amount_keys: list[str] = []
                    total = 0
                    for key, value in raw_amounts.items():
                        label = _label(key)
                        if label is None:
                            errors.append(f"{where}.split.amounts has an invalid member label.")
                            continue
                        paise = parse_money(value)
                        if paise is None:
                            errors.append(f"{where}.split.amounts[{label}] must be a positive rupee amount with at most 2 decimals (got \"{_clean_text(str(value), 16)}\").")
                            continue
                        ensure_member(label)
                        if label not in amount_keys:
                            amount_keys.append(label)
                            total += paise
                        amounts[label] = format_plain(paise)
                    if raw_among is not None:
                        among = _label_list(raw_among, errors, f"{where}.split.among", check_label)
                        if set(among) != set(amount_keys):
                            errors.append(f"{where}.split.among and split.amounts must list the same members.")
                    among = amount_keys
                    if amount_paise is not None and amounts and total != amount_paise:
                        errors.append(
                            f"{where}.split.amounts add up to ₹{format_plain(total)[:-3]} but the item amount is ₹{format_plain(amount_paise)[:-3]}; "
                            "exact shares must add up to the item amount."
                        )
                    if amounts and amount_paise is not None and total == amount_paise:
                        split = {"type": "exact", "among": among, "amounts": amounts, "assumed": assumed}
        quote = check_quote(raw.get("quote"), where)
        confidence = raw.get("confidence") if raw.get("confidence") in CONFIDENCE_VALUES else "medium"
        date_value = _valid_date(raw.get("date"))
        out["items"].append(
            {
                "index": i,
                "description": description,
                "amount_paise": amount_paise,
                "amount": format_plain(amount_paise) if amount_paise is not None else "",
                "paid_by": paid_by,
                "split": split,
                "date": date_value,
                "quote": quote or "",
                "confidence": confidence,
            }
        )

    # ---- payments --------------------------------------------------------
    raw_payments = data.get("payments", [])
    if not isinstance(raw_payments, list):
        errors.append("payments must be a list (use [] when there are none).")
        raw_payments = []
    if len(raw_payments) > MAX_PAYMENTS:
        errors.append(f"Too many payments: {len(raw_payments)} (the limit is {MAX_PAYMENTS}).")
        raw_payments = raw_payments[:MAX_PAYMENTS]
    for i, raw in enumerate(raw_payments):
        where = f"payments[{i}]"
        if not isinstance(raw, dict):
            errors.append(f"{where} must be an object.")
            continue
        payer = check_label(raw.get("from"), f"{where}.from")
        receiver = check_label(raw.get("to"), f"{where}.to")
        if payer and receiver and payer == receiver:
            errors.append(f"{where}.from and {where}.to must be two different members.")
        amount_paise = parse_money(raw.get("amount"))
        if amount_paise is None:
            shown = _clean_text(str(raw.get("amount", "")), 24) or "nothing"
            errors.append(f"{where}.amount must be a positive rupee amount as a string with at most 2 decimals (got \"{shown}\").")
        quote = check_quote(raw.get("quote"), where)
        confidence = raw.get("confidence") if raw.get("confidence") in CONFIDENCE_VALUES else "medium"
        out["payments"].append(
            {
                "index": i,
                "from": payer or "",
                "to": receiver or "",
                "amount_paise": amount_paise,
                "amount": format_plain(amount_paise) if amount_paise is not None else "",
                "date": _valid_date(raw.get("date")),
                "quote": quote or "",
                "confidence": confidence,
            }
        )

    # ---- not counted -----------------------------------------------------
    raw_not = data.get("not_counted", [])
    if not isinstance(raw_not, list):
        errors.append("not_counted must be a list (use [] when nothing was left out).")
        raw_not = []
    for i, raw in enumerate(raw_not[:MAX_NOT_COUNTED]):
        where = f"not_counted[{i}]"
        if not isinstance(raw, dict):
            errors.append(f"{where} must be an object with quote and reason.")
            continue
        quote = check_quote(raw.get("quote"), where)
        reason = check_text(raw.get("reason"), f"{where}.reason", 160)
        if not reason:
            errors.append(f"{where}.reason is missing.")
        if quote and reason:
            out["not_counted"].append({"quote": quote, "reason": reason})
    if isinstance(raw_not, list) and len(raw_not) > MAX_NOT_COUNTED:
        stats["not_counted_truncated"] = len(raw_not) - MAX_NOT_COUNTED

    # ---- questions -------------------------------------------------------
    raw_questions = data.get("questions", [])
    if not isinstance(raw_questions, list):
        errors.append("questions must be a list (use [] when nothing is ambiguous).")
        raw_questions = []
    questions: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for i, raw in enumerate(raw_questions):
        if not isinstance(raw, dict):
            stats["dropped_questions"] += 1
            continue
        question = check_text(raw.get("question"), f"questions[{i}].question", 220)
        options_raw = raw.get("options")
        options: list[str] = []
        if isinstance(options_raw, list):
            seen_options: set[str] = set()
            for opt in options_raw:
                if len(options) >= 5:
                    break  # keep the first five distinct options; a question needs 2 to 5
                text = check_text(opt, f"questions[{i}].options", 90)
                folded = text.casefold()
                if text and folded not in seen_options:
                    seen_options.add(folded)
                    options.append(text)
        if not question or len(question) < 6 or not (2 <= len(options) <= 5):
            stats["dropped_questions"] += 1
            continue
        if len(questions) >= MAX_QUESTIONS:
            stats["questions_truncated"] += 1
            continue
        qid = raw.get("id")
        qid = qid.strip() if isinstance(qid, str) else ""
        if not _ID_RE.match(qid) or qid in seen_ids:
            n = 1
            while f"q{n}" in seen_ids:
                n += 1
            qid = f"q{n}"
        seen_ids.add(qid)
        about = _clean_text(raw.get("about"), 60) or "general"
        if contains_pii(about):
            about = "general"
        questions.append(
            {
                "id": qid,
                "about": about,
                "question": question,
                "why": check_text(raw.get("why"), f"questions[{i}].why", 240),
                "options": options,
            }
        )
    out["questions"] = questions

    # ---- free text -------------------------------------------------------
    out["notes"] = check_text(data.get("notes"), "notes", 700)
    out["assumptions"] = _clean_list(data.get("assumptions", []), MAX_ASSUMPTIONS, 260, MAX_ASSUMPTIONS)
    out["warnings"] = _clean_list(data.get("warnings", []), MAX_WARNINGS, 260, MAX_WARNINGS)
    out["members"] = members

    # Bound the number of errors sent back for repair.
    if len(errors) > 18:
        stats["errors_total"] = len(errors)
        errors = errors[:18] + [f"…and {stats['errors_total'] - 18} more problems. Fix all of them."]
    stats["items"] = len(out["items"])
    stats["payments"] = len(out["payments"])
    stats["questions"] = len(out["questions"])
    return out, errors, stats


def _label_list(raw: object, errors: list[str], where: str, check_label) -> list[str]:
    if not isinstance(raw, list) or not raw:
        errors.append(f"{where} must be a non-empty list of member labels, e.g. [\"A\", \"B\"].")
        return []
    labels: list[str] = []
    for entry in raw:
        label = check_label(entry, where)
        if label and label not in labels:
            labels.append(label)
    return labels


def link_questions(questions: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Map a question id to the item/payment index its ``about`` field points at.

    Accepts the prompt's format: "items[2].split", "items[2].paid_by",
    "payments[0]". Unrecognised values simply produce no link.
    """
    links: dict[str, dict[str, Any]] = {}
    for question in questions or []:
        about = str(question.get("about") or "")
        match = _ABOUT_RE.match(about)
        if not match:
            continue
        kind = "item" if match.group(1).lower().startswith("item") else "payment"
        links[str(question.get("id"))] = {kind: int(match.group(2))}
    return links
