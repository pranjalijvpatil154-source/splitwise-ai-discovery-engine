"""Offline demo reader: a deterministic, rule-based parser (NOT an LLM).

When no LLM API key is configured, ClearBy falls back to this small parser so
the whole flow — note → questions → answers → balances → clear-by date — can
still be tried. It is always labelled "Demo parser (offline, not an LLM)" in
the API and the UI, and its notes are checked by the same validator as an LLM
reply.

It reads one line per entry, for example:

    A paid 2k for cab from airport, all 5
    C paid 840 for lunch — all except D
    B paid 599 for fuel, only B and D
    C paid 300 for dessert — split 2:1 between C and B
    B gave A 1,000 via gpay
    D paid 180 for his own smoothie (personal, not shared)

An item with no participant hint becomes a provisional "shared by everyone"
line plus an open question; answering the question with one of the offered
options updates the split deterministically.
"""

from __future__ import annotations

import re
from typing import Any

from .config import MAX_ANSWERS, MAX_QUESTIONS
from .money import format_plain, parse_money, parse_weight

_LINE_PREFIX = re.compile(r"^\s*(?:[-*•]+|\d+[.)])\s*")
_STANDALONE_MEMBER = re.compile(r"(?<![A-Za-z0-9_\-])[A-Z](?![A-Za-z0-9_\-])")
_CUR = r"(?:₹|rs\.?|inr)?\s*"
_AMT = r"(?:₹|rs\.?|inr)?\s*(?P<amt>\d[\d,]*(?:\.\d{1,2})?)\s*(?P<mult>[kK])?"

_PAY_AB = re.compile(
    r"^(?P<from>[A-Z])\s+(?i:gave|sent|paid|transferred|returned|repaid)\s+(?P<to>[A-Z])(?![A-Za-z])\s+"
    + _AMT
    + r"(?P<rest>.*)$"
)
_PAY_BA = re.compile(
    r"^(?P<from>[A-Z])\s+(?i:settled|repaid|returned|transferred|sent|gave|paid\s+back)\s+"
    + _AMT
    + r"\s+(?i:to|towards)\s+(?P<to>[A-Z])(?![A-Za-z])(?P<rest>.*)$"
)
_PAID = re.compile(
    r"^(?P<payer>[A-Z])\s+(?i:paid|pays|covered|shelled\s+out)\s+"
    + _CUR
    + r"(?P<amt>\d[\d,]*(?:\.\d{1,2})?)\s*(?P<mult>[kK])?\s+(?i:for|towards|on)\s+(?P<tail>.+)$"
)
_LOOSE_PAID = re.compile(r"^(?P<payer>[A-Z])\s+(?i:paid|pays|gave|settled|covered|sent|transferred)\b")

_PERSONAL = re.compile(
    r"(?i)\(\s*personal\b|\bnot\s+shared\b|\b(?:his|her|my|their)\s+own\b|"
    r"\bfor\s+(?:himself|herself|myself)\b|\bonly\s+for\s+me\b|\bpersonal\s+expense\b"
)
_RATIO = re.compile(
    r"(?i)(?P<w1>\d+(?:\.\d+)?)\s*:\s*(?P<w2>\d+(?:\.\d+)?)\s*(?:between|among|for|to)?\s*"
    r"(?P<p1>[A-Z])\s*(?:and|&|,)\s*(?P<p2>[A-Z])(?![A-Za-z])"
)
_ALL_EXCEPT = re.compile(r"(?i)\ball\s+except\s+(?P<who>[A-Z](?:\s*(?:,|and|&)\s*[A-Z])*)")
_ONLY = re.compile(r"(?i)\b(?:only|just)\s+(?P<who>[A-Z](?:\s*(?:,|and|&)\s*[A-Z])*)")
_WITH = re.compile(
    r"(?i)\b(?:among|with|between|shared\s+by|split\s+between|split\s+among)\s+"
    r"(?P<who>[A-Z](?:\s*(?:,|and|&)\s*[A-Z])*)"
)
_ALL = re.compile(r"(?i)\b(?:all(?:\s+(?:of\s+us|\d+))?|everyone|everybody|sab(?:ne|hi)?)\b")
_TRAILING_PAREN = re.compile(r"\((?P<inner>[^()]*)\)\s*$")
_MEMBER_LIST = re.compile(r"^[A-Z](?:\s*(?:,|and|&)\s*[A-Z])*$")


def _clean_line(raw: str) -> str:
    return _LINE_PREFIX.sub("", raw).strip()


def _letters(text: str) -> list[str]:
    return _STANDALONE_MEMBER.findall(text)


def _clean_desc(text: str) -> str:
    desc = re.sub(r"\s+", " ", text).strip()
    desc = re.sub(r"^[\s—–\-,;:.()]+|[\s—–\-,;:.(]+$", "", desc).strip()
    desc = re.sub(r"(?i)\s+(?:split|divided|shared)$", "", desc).strip()
    desc = re.sub(r"(?i)^(?:split|divide|share)\s+$", "", desc).strip()
    desc = re.sub(r"(?i)^the\s+", "", desc).strip()
    return desc or "Expense"


def _ordered(labels: list[str], members: list[str]) -> list[str]:
    wanted = set(labels)
    return [m for m in members if m in wanted]


def _amount(match: re.Match[str]) -> int | None:
    mult = match.group("mult") or ""
    return parse_money(match.group("amt") + mult)


def _parse_hint(tail: str, members: list[str], payer: str) -> dict[str, Any]:
    """Work out who shared an item from the tail of a paid line.

    Returns {"description", "kind": "explicit"|"ambiguous", "among"|None,
    "weights"|None, "reason"}.
    """
    # 1) Explicit weights: "2:1 between C and B"
    m = _RATIO.search(tail)
    if m:
        p1, p2 = m.group("p1"), m.group("p2")
        w1, w2 = parse_weight(m.group("w1")), parse_weight(m.group("w2"))
        if w1 is not None and w2 is not None and p1 != p2 and p1 in members and p2 in members:
            return {
                "description": _clean_desc(tail[: m.start()]),
                "kind": "explicit",
                "among": [p1, p2],
                "weights": {p1: str(int(w1)) if w1 == w1.to_integral_value() else format(w1, "f"),
                            p2: str(int(w2)) if w2 == w2.to_integral_value() else format(w2, "f")},
                "reason": "",
            }

    # 2) "all except D" (possibly followed by a parenthetical remark)
    m = _ALL_EXCEPT.search(tail)
    if m:
        excluded = set(_letters(m.group("who")))
        among = [x for x in members if x not in excluded]
        if among:
            return {
                "description": _clean_desc(tail[: m.start()]),
                "kind": "explicit",
                "among": among,
                "weights": None,
                "reason": "",
            }

    # 3) "only B and D" / "just B"
    m = _ONLY.search(tail)
    if m:
        among = _ordered(_letters(m.group("who")), members)
        if among:
            return {
                "description": _clean_desc(tail[: m.start()]),
                "kind": "explicit",
                "among": among,
                "weights": None,
                "reason": "",
            }

    # 4) A trailing parenthetical list: "(A, B, C, D)" or "(4 of us: A, B, C, D)"
    m = _TRAILING_PAREN.search(tail)
    if m:
        inner = m.group("inner").strip()
        listed = ""
        if ":" in inner:
            head, listed = inner.split(":", 1)
            listed = listed.strip()
        elif _MEMBER_LIST.match(inner):
            listed = inner
        elif " of us" in inner.lower():
            listed = ""
        if listed and _MEMBER_LIST.match(listed):
            among = _ordered(_letters(listed), members)
            if among:
                return {
                    "description": _clean_desc(tail[: m.start()]),
                    "kind": "explicit",
                    "among": among,
                    "weights": None,
                    "reason": "",
                }

    # 5) "among / with / between A and B"
    m = _WITH.search(tail)
    if m:
        among = _ordered(_letters(m.group("who")), members)
        if among:
            return {
                "description": _clean_desc(tail[: m.start()]),
                "kind": "explicit",
                "among": among,
                "weights": None,
                "reason": "",
            }

    # 6) "all 5", "all of us", "everyone", "sabne" … (a stated count that does not match is ambiguous)
    m = _ALL.search(tail)
    if m:
        stated = re.search(r"\d+", m.group(0))
        if stated and int(stated.group(0)) != len(members):
            return {
                "description": _clean_desc(tail[: m.start()]),
                "kind": "ambiguous",
                "among": None,
                "weights": None,
                "reason": f"The note says {stated.group(0)} people but does not name them.",
            }
        return {
            "description": _clean_desc(tail[: m.start()]),
            "kind": "explicit",
            "among": list(members),
            "weights": None,
            "reason": "",
        }

    # 7) No hint at all → provisional "everyone" plus a question.
    return {
        "description": _clean_desc(tail),
        "kind": "ambiguous",
        "among": None,
        "weights": None,
        "reason": "The note does not say who shared this.",
    }


def _question_options(payer: str, members: list[str]) -> tuple[list[str], list[list[str]]]:
    """Build 2–5 options for "who shared this?" with the split each one applies."""
    dom = ", ".join(members)
    options: list[str] = []
    applies: list[list[str]] = []
    seen: set[frozenset[str]] = set()

    def add(label: str, among: list[str]) -> None:
        key = frozenset(among)
        if key in seen or len(options) >= 5:
            return
        seen.add(key)
        options.append(label)
        applies.append(among)

    add(f"All {len(members)} ({dom})", list(members))
    others = [m for m in members if m != payer]
    if len(members) >= 3:
        last_other = others[-1]
        subset = [m for m in members if m != last_other]
        add(f"All except {last_other} ({', '.join(subset)})", subset)
        pair = [payer, others[0]]
        add(f"Only {', '.join(pair)}", pair)
    add(f"Only {payer} (personal)", [payer])
    return options, applies


def parse_demo_note(note: str, answers: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Parse a note with fixed patterns.

    Returns ``{"extraction": raw-dict, "links": {qid: {"item": index}}, "warnings": [...]}``.
    The raw dict is deliberately in the same shape the LLM is asked to return,
    so it goes through the same validator before any balance is shown.
    """
    lines = [_clean_line(line) for line in note.split("\n")]
    lines = [line for line in lines if line]

    # ---- pass 1: members = single capital letters in recognised lines -----
    member_set: set[str] = set()
    for line in lines:
        if _PAY_AB.match(line) or _PAY_BA.match(line) or _PAID.match(line) or _LOOSE_PAID.match(line):
            member_set.update(_letters(line))
    members = sorted(member_set)

    # ---- pass 2: entries ---------------------------------------------------
    items: list[dict[str, Any]] = []
    payments: list[dict[str, Any]] = []
    not_counted: list[dict[str, Any]] = []
    pending_questions: list[dict[str, Any]] = []

    for line in lines:
        pay_ab = _PAY_AB.match(line)
        pay_ba = _PAY_BA.match(line)
        pay = pay_ab or pay_ba
        if pay:
            payer, receiver = pay.group("from"), pay.group("to")
            paise = _amount(pay)
            if payer == receiver:
                not_counted.append({"quote": line, "reason": "A member cannot pay back themselves — line left out."})
            elif paise is None:
                not_counted.append({"quote": line, "reason": "The payment amount could not be read."})
            else:
                payments.append(
                    {
                        "from": payer,
                        "to": receiver,
                        "amount": format_plain(paise),
                        "date": None,
                        "quote": line,
                        "confidence": "high",
                    }
                )
            continue

        paid = _PAID.match(line)
        if paid:
            payer = paid.group("payer")
            tail = paid.group("tail").strip()
            paise = _amount(paid)
            if _PERSONAL.search(tail):
                not_counted.append({"quote": line, "reason": "Personal or not shared — left out of the balance."})
                continue
            if paise is None:
                not_counted.append({"quote": line, "reason": "The amount could not be read by the demo parser."})
                continue
            hint = _parse_hint(tail, members, payer)
            if not members:
                not_counted.append({"quote": line, "reason": "No member labels (A, B, C) were found in the note."})
                continue
            item_index = len(items)
            if hint["kind"] == "explicit":
                if hint["weights"]:
                    split: dict[str, Any] = {"type": "shares", "among": hint["among"], "weights": hint["weights"], "assumed": False}
                else:
                    split = {"type": "equal", "among": hint["among"], "assumed": False}
            else:
                split = {"type": "equal", "among": list(members), "assumed": True}
            items.append(
                {
                    "description": hint["description"],
                    "amount": format_plain(paise),
                    "paid_by": payer,
                    "split": split,
                    "date": None,
                    "quote": line,
                    "confidence": "high" if hint["kind"] == "explicit" else "medium",
                }
            )
            if hint["kind"] == "ambiguous":
                options, applies = _question_options(payer, members)
                if len(options) >= 2:
                    pending_questions.append(
                        {
                            "item": item_index,
                            "question": f"Who shared “{hint['description']}” (paid by {payer})?",
                            "why": f"{hint['reason']} The split below is provisional — shared equally by all {len(members)} members.",
                            "options": options,
                            "applies": applies,
                        }
                    )
            continue

        loose = _LOOSE_PAID.match(line)
        if loose:
            not_counted.append(
                {
                    "quote": line,
                    "reason": "No amount in a format the demo parser reads. Try \"A paid 1,200 for dinner — all except D\".",
                }
            )

    # Number questions (cap at MAX_QUESTIONS) and tag their items.
    questions: list[dict[str, Any]] = []
    links: dict[str, dict[str, Any]] = {}
    for q in pending_questions[:MAX_QUESTIONS]:
        qid = f"q{len(questions) + 1}"
        questions.append(
            {
                "id": qid,
                "about": f"items[{q['item']}].split",
                "question": q["question"],
                "why": q["why"],
                "options": q["options"],
                "_item": q["item"],
                "_applies": q["applies"],
            }
        )
        links[qid] = {"item": q["item"]}
    if len(pending_questions) > MAX_QUESTIONS:
        not_counted.append(
            {
                "quote": items[pending_questions[MAX_QUESTIONS]["item"]]["quote"],
                "reason": "More open questions than ClearBy shows at once; this line is still counted provisionally.",
            }
        )

    # ---- answers to open questions ----------------------------------------
    warnings: list[str] = []
    answers = answers or []
    answers_by_id: dict[str, str] = {}
    for entry in answers[:MAX_ANSWERS]:
        qid = str(entry.get("question_id") or "").strip()
        text = " ".join(str(entry.get("answer") or "").split())
        if qid and text:
            answers_by_id[qid] = text

    applied = 0
    typed_unused = False
    unknown = 0
    known_ids = {q["id"] for q in questions}
    for q in list(questions):
        if q["id"] not in answers_by_id:
            continue
        answer = answers_by_id[q["id"]].casefold()
        match_index = next((i for i, opt in enumerate(q["options"]) if opt.casefold() == answer), None)
        if match_index is None:
            typed_unused = True
            continue
        among = q["_applies"][match_index]
        items[q["_item"]]["split"] = {"type": "equal", "among": list(among), "assumed": False}
        items[q["_item"]]["confidence"] = "high"
        questions.remove(q)
        links.pop(q["id"], None)
        applied += 1
    for qid in answers_by_id:
        if qid not in known_ids:
            unknown += 1
    if typed_unused:
        warnings.append(
            "The demo parser can only apply the listed options, so one typed answer was not used. "
            "Pick an option, or connect an LLM for free-text answers."
        )
    if unknown:
        warnings.append("One answer did not match an open question and was ignored (the card may already have changed).")

    # ---- assumptions: one per still-open question --------------------------
    assumptions: list[str] = []
    for q in questions:
        item = items[q["_item"]]
        assumptions.append(
            f"Provisional: assumed \"{item['description']}\" was shared equally by all {len(members)} members "
            f"({', '.join(members)}) because the note does not name who shared it. Answer {q['id'].upper()} to confirm."
        )

    if not members:
        notes = "The demo parser could not find member labels (single letters such as A, B, C) in this note."
    elif items or payments:
        notes = (
            f"Demo parser found {len(items)} shared expense(s) and {len(payments)} recorded payment(s) "
            f"for {len(members)} member(s). It reads one line at a time with fixed patterns; "
            "open questions mark anything the note left unclear."
        )
    else:
        notes = (
            "The demo parser could not find a shared expense it recognises. "
            "In demo mode, write lines like \"A paid 1,200 for dinner — all except D\"."
        )
    if not items and not payments:
        warnings.append(
            "No shared expense with an amount was read. Demo mode expects one entry per line, "
            "for example: A paid 1,200 for dinner — all except D."
        )

    questions_public = [
        {"id": q["id"], "about": q["about"], "question": q["question"], "why": q["why"], "options": list(q["options"])}
        for q in questions
    ]
    extraction = {
        "members": members,
        "items": items,
        "payments": payments,
        "questions": questions_public,
        "assumptions": assumptions,
        "not_counted": not_counted,
        "notes": notes,
        "warnings": warnings,
    }
    return {"extraction": extraction, "links": links, "warnings": warnings, "answers_applied": applied}
