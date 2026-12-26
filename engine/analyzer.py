"""Deterministic extraction, classification and validation layer.

The analyzer is intentionally rule-based and fully inspectable. It never invents
quotes: every extracted piece of evidence is a span from the submitted text.
An optional LLM layer can refine the analysis; every field is validated before use.
"""

from __future__ import annotations

import re
from typing import Any

from .config import (
    EVIDENCE_TYPES,
    FAST_MAX_DAYS,
    METHODS,
    ROLES,
    SEGMENTS,
    SEVEN_DAY_LIMIT,
    THEMES,
    THEME_ORDER,
    TIMING_CATEGORIES,
)
from .utils import clean_text, contains_quote, norm_text, truncate, unique_in_order

# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
TIMING_LABEL_TO_KEY = {v["label"].lower(): k for k, v in TIMING_CATEGORIES.items()}
TIMING_LABEL_TO_KEY.update({k.lower(): k for k in TIMING_CATEGORIES})
THEME_LABEL_TO_KEY = {v["label"].lower(): k for k, v in THEMES.items()}
THEME_LABEL_TO_KEY.update({k.lower(): k for k in THEMES})
ROLE_LABEL_TO_KEY = {v.lower(): k for k, v in ROLES.items()}
ROLE_LABEL_TO_KEY.update({k.lower(): k for k in ROLES})
SEGMENT_LABEL_TO_KEY = {v.lower(): k for k, v in SEGMENTS.items()}
SEGMENT_LABEL_TO_KEY.update({k.lower(): k for k in SEGMENTS})
EVIDENCE_LABEL_TO_KEY = {v.lower(): k for k, v in EVIDENCE_TYPES.items()}
EVIDENCE_LABEL_TO_KEY.update({k.lower(): k for k in EVIDENCE_TYPES})


def split_sentences(text: str) -> list[tuple[int, int, str]]:
    """Return (start, end, sentence) spans over the original text."""
    spans: list[tuple[int, int, str]] = []
    pos = 0
    for part in SENTENCE_RE.split(text):
        if not part:
            continue
        start = text.find(part, pos)
        if start < 0:
            start = pos
        end = start + len(part)
        spans.append((start, end, part.strip()))
        pos = end
    return spans


def sentence_at(text: str, start: int, end: int) -> str:
    for s, e, sent in split_sentences(text):
        if s <= start <= e or s <= end <= e:
            return sent
    return text


def sentence_containing_any(text: str, pattern: re.Pattern[str]) -> list[str]:
    return [sent for _, _, sent in split_sentences(text) if pattern.search(norm_text(sent))]


def _word_number(token: str) -> float | None:
    token = token.strip().lower()
    direct = {
        "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
        "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "couple": 2,
        "a couple": 2, "a couple of": 2, "couple of": 2, "few": 3, "a few": 3,
        "a few of": 3, "several": 4, "dozen": 12, "half a": 0.5,
    }
    if token in direct:
        return float(direct[token])
    try:
        return float(token)
    except ValueError:
        return None


def _to_days(number: float, unit: str) -> float:
    unit = unit.lower().rstrip("s")
    if unit in ("hour", "hr"):
        return number / 24.0
    if unit == "day":
        return number
    if unit == "week":
        return number * 7.0
    if unit == "month":
        return number * 30.0
    if unit == "year":
        return number * 365.0
    return number


# ---------------------------------------------------------------------------
# Timing extraction
# ---------------------------------------------------------------------------

NUM = r"(?:\d+(?:\.\d+)?|a couple of|a couple|a few of|a few|couple of|several|dozen|half a|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty)"
UNIT = r"(?:hours?|hrs?|days?|weeks?|months?|years?)"

SETTLEMENT_CUE = re.compile(
    r"\b(?:settl\w*|paid\s+(?:me|him|her|them|you|someone)?\s*back|paid\s+(?:me|up)|pay\s+(?:me|him|her|them|you|someone)?\s*back|"
    r"pay\s+(?:me|up)|paying\s+(?:me|him|her|them|you)?\s*back|repay\w*|reimburs\w*|owe[sd]?|owed|debt|debts|balance|square\s+up|"
    r"clear(?:ed|ing)?\s+(?:it|the\s+balance|debts?|up)|catch\s+up|"
    r"transfer(?:red|ring)?\s+(?:me|money|the\s+money|funds)|sent\s+me|send\s+(?:me|money|the\s+money)|"
    r"venmo(?:'?d|ed)?\s+me|cash\s?app(?:'?d|ed)?\s+me|deposit(?:ed)?|withdraw\w*|payout|money\s+back|"
    r"get\s+(?:their|his|her|my|the)\s+(?:money|cash|funds)|get\s+paid|getting\s+paid|"
    r"net\s+cost|who\s+(?:still\s+)?owes|needs?\s+to\s+(?:pay|send)|paid\s+up|pay\s+up|"
    r"for\s+(?:everyone|people|them|him|her|you|friends?|roommates?)\s+to\s+pay|to\s+pay\s+(?:me|back|up|it)|"
    r"fully\s+settled|e-?transfer|paid\s+me|pay\s+me|"
    r"tally(?:ing|ied)?\s+(?:it\s+|them\s+|everything\s+)?up|compare\s+(?:the\s+)?(?:sums?|totals?|spending|expenses?)|reconcil\w*)\b",
    re.I,
)

VAGUE_DELAY = re.compile(
    r"\b(?:took\s+a\s+long\s+time|takes?\s+a\s+long\s+time|long\s+delay|long\s+time\s+to\s+be\s+paid|"
    r"took\s+forever|takes?\s+forever|took\s+ages|haven'?t\s+paid\s+(?:me\s+)?(?:back\s+)?(?:in\s+)?a\s+while|"
    r"sometimes\s+took\s+a\s+long\s+time|slow\s+to\s+pay|late\s+payers?|delayed?\s+(?:payment|settlement)|"
    r"took\s+some\s+time|eventually\s+got\s+paid|took\s+a\s+while)\b",
    re.I,
)

UNSETTLED = re.compile(
    r"\b(?:haven'?t\s+paid|hasn'?t\s+paid|hadn'?t\s+paid|not\s+paid|unpaid|still\s+owe[sd]?|"
    r"still\s+not\s+(?:paid|settled|deposited)|never\s+paid|didn'?t\s+actually\s+pay\s+up|didn'?t\s+pay\s+up|"
    r"not\s+deposited|money\s+not\s+deposited|not\s+been\s+paid|"
    r"has\s+not\s+paid|have\s+not\s+paid|wasn'?t\s+paid|were\s+not\s+paid|isn'?t\s+settled|not\s+settled|"
    r"(?<!nothing )(?<!nothing was )(?:was\s+|were\s+)?left\s+unpaid|without\s+being\s+paid|still\s+owes?\s+me|owes?\s+me\s+[^.?!]{0,40}\b(?:still|not\s+yet)|"
    r"no\s+(?:money|funds?|cash|payment|transfer|deposit)\s+(?:has\s+|have\s+)?(?:appeared|arrived|shown\s+up|come\s+through|been\s+received|landed|cleared)|"
    r"(?:money|funds?|payment|transfer|deposit)\s+(?:has\s+|have\s+|is\s+|are\s+)?(?:not|never)\s+(?:appeared|arrived|shown\s+up|come\s+through|been\s+received|landed|cleared)|"
    r"(?:hasn'?t|haven'?t|has\s+not|have\s+not|still\s+hasn'?t|still\s+haven'?t)\s+(?:appeared|arrived|shown\s+up|come\s+through|been\s+received|landed|been\s+deposited|been\s+credited)|"
    r"not\s+(?:yet\s+)?(?:appeared|arrived|shown\s+up|come\s+through|been\s+received|been\s+deposited|been\s+credited))\b",
    re.I,
)
# Delays in accessing one's own funds (frozen account, withdrawal hold) are payout/rail
# delays: the stated duration is classified without implying that a debtor was late.
ACCESS_CUE = re.compile(
    r"\b(?:accounts?|funds?|money|balance|withdrawals?|payouts?|transfers?|deposits?|payments?|cards?)\b[^.?!\n]{0,35}\b(?:frozen|locked|on\s+hold|held|restricted|suspended|blocked|stuck|pending)\b|"
    r"\b(?:frozen|locked|on\s+hold|restricted|suspended|blocked|stuck|pending)\b[^.?!\n]{0,20}\b(?:accounts?|funds?|money|balance|withdrawals?|payouts?|transfers?|deposits?|payments?|cards?)\b",
    re.I,
)
# Recurring-expense feature requests ("add recurring rent every month") are product
# feedback, not evidence of a recurring settlement rhythm.
FEATURE_REQUEST_RE = re.compile(
    r"\b(?:feature|features|option|ability|would\s+like|would\s+love|wish|should\s+add|could\s+be\s+added|could\s+add|please\s+add|please\s+improve|no\s+way\s+to|needs?\s+to\s+(?:add|have)|allow(?:s|ed)?\s+(?:us|me|users?)?\s*to|it\s+would\s+be\s+(?:nice|great|good|helpful))\b",
    re.I,
)
RECURRING_BILL_RE = re.compile(
    r"\b(?:recurring\s+(?:expenses?|bills?|payments?|transactions?|rent|entries|costs?)|rent|utility\s+bills?|subscriptions?|monthly\s+bills?|bills?\s+every\s+month)\b",
    re.I,
)
# Strong "this is a feature request" language used for app-store reviews that contain a
# personal pronoun ("I feel features could be added") but describe no experience event.
FEATURE_FEEDBACK = re.compile(
    r"\b(?:feature\s+requests?|features?\b[^.?!\n]{0,25}\b(?:could|should|would|might)\s+be\s+added\b|"
    r"(?:add|adding|include|including)\s+(?:a\s+|the\s+|these\s+)?features?\b|"
    r"no\s+(?:feature|option|way)\s+to\b|"
    r"would\s+(?:like|love)\s+(?:to\s+see|a\s+feature|an?\s+option|the\s+ability)|"
    r"\bi\s+wish\b[^.?!\n]{0,40}\b(?:feature|option|ability|could|would)\b|"
    r"please\s+(?:add|improve|fix|update|make)\b|"
    r"it\s+would\s+be\s+(?:nice|great|good|helpful)\s+(?:if|to|to\s+have)\b|"
    r"could\s+you\s+(?:add|make|improve)\b)",
    re.I,
)
# Negated forms mean the opposite of "unsettled" (e.g. "nothing was left unpaid").
NEGATED_UNSETTLED = re.compile(
    r"\bnothing\s+(?:was\s+|is\s+|were\s+)?(?:left\s+)?unpaid\b|\bnone\s+(?:was\s+|were\s+)?(?:left\s+)?unpaid\b|"
    r"\beverything\s+(?:was|got|gets)\s+paid\b|\bnothing\s+left\s+owing\b",
    re.I,
)

PERIODIC_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b(?:once\s+)?(?:every|each)\s+(?:single\s+|other\s+)?(?:month|week|fortnight|two\s+weeks|quarter|year)\b", re.I), "recurring cadence"),
    (re.compile(r"\b(?:once\s+)?(?:every|each)\s+(?:couple|few|two|three|four)\s+(?:of\s+)?(?:months?|weeks?)\b", re.I), "recurring cadence"),
    (re.compile(r"\b(?:once|once\s+every|about\s+once)\s+(?:a|per|every)\s+(?:month|week|fortnight|two\s+weeks|quarter|year)\b", re.I), "recurring cadence"),
    (re.compile(r"\b(?:once|about\s+once)\s+(?:a|per|every)\s+(?:couple|few|two|three|four)\s+(?:of\s+)?(?:months?|weeks?)\b", re.I), "recurring cadence"),
    (re.compile(r"\bevery\s+payday\b|\bon\s+payday\b|\beach\s+payday\b", re.I), "payday rhythm"),
    (re.compile(r"\b(?:settle|settled|settling|settles|square\s+up|clear|clear\s+it|total|totals|totalled|totaled|close\s+it\s+out|true\s+up|catch\s+up|tally|tallied|tallies|tallying|compare|compares|compared|comparing|reconcile|reconciles|reconciled|reconciling|venmo|venmos|venmoed|venmo'd|venmoing)\b[^.?!\n]{0,55}\b(?:at|by|on|until|before|after|for)\s+(?:the\s+|each\s+|every\s+|a\s+)?(?:end\s+of\s+(?:the\s+|each\s+|every\s+)?month|month'?s\s+end|month[- ]end|end\s+of\s+the\s+week|first\s+of\s+(?:the\s+|each\s+|every\s+)?month|1st\s+of\s+(?:each|every|the)\s+month)\b", re.I), "month-end rhythm"),
    (re.compile(r"\b(?:at|by|on|until|before)\s+(?:the\s+|each\s+|every\s+|a\s+)?(?:end\s+of\s+(?:the\s+|each\s+|every\s+)?month|month'?s\s+end|month[- ]end|first\s+of\s+(?:the\s+|each\s+|every\s+)?month|1st\s+of\s+(?:each|every|the)\s+month)\b[^.?!\n]{0,45}\b(?:settle|settled|settling|square\s+up|owe|owes|pays?|paid|sends?|transfer|clear|total)\b", re.I), "month-end rhythm"),
    (re.compile(r"\b(?:close\s+it\s+out|settle\s+it|settle\s+up|square\s+up|clear\s+it)\b[^.?!\n]{0,25}\bafter\s+(?:a|one|two|couple|few)\s+(?:month|months|weeks?)\b", re.I), "recurring batch"),
    (re.compile(r"\b(?:monthly|weekly|biweekly|fortnightly|quarterly)\b[^.?!\n]{0,30}\b(?:settle|settled|settling|settlement|summary|reminder|total|totalling|totaling|clear|square\s+up|transfer)\b", re.I), "monthly cadence"),
    (re.compile(r"\b(?:settle|settled|settling|settlement|total|totalling|totaling|clear|square\s+up|transfer)\b[^.?!\n]{0,30}\b(?:monthly|weekly|biweekly|fortnightly|quarterly)\b", re.I), "monthly cadence"),
    (re.compile(r"\b(?:settle|settled|settling)\b[^.?!\n]{0,20}\bperiodically\b|\bsettle\s+the\s+balances\s+periodically\b", re.I), "periodically"),
    (re.compile(r"\b(?:at|by|until)\s+(?:the\s+)?(?:end\s+of\s+(?:the\s+|each\s+|every\s+)?month|month'?s\s+end|month[- ]end|payday)\b[^.?!\n]{0,35}\b(?:settle|settled|square\s+up|clear|pays?|paid|who(?:ever)?\s+owes?|other\s+person\s+pays?|sends?)\b", re.I), "month-end rhythm"),
    (re.compile(r"\b(?:at|by|until)\s+(?:the\s+)?(?:end\s+of\s+(?:the\s+|each\s+|every\s+)?month|month'?s\s+end|month[- ]end|payday)\b[^.?!\n]{0,25}\b(?:owe|owes|who(?:ever)?\s+owes?|send\s+how\s+much|needs?\s+to\s+send)\b", re.I), "month-end rhythm"),
]

DURATION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b(?:right\s+then\s+and\s+there|there\s+and\s+then|on\s+the\s+spot|right\s+away|straight\s+away|immediately|instantly|same[- ]day|within\s+(?:a\s+few\s+|a\s+couple\s+of\s+|\d+\s+)?(?:minutes?|seconds?|hours?))\b", re.I), "immediate"),
    (re.compile(r"\b(?:the\s+)?next\s+(?:day|morning)\b", re.I), "next_day"),
    (re.compile(r"\bnext\s+week\b", re.I), "next_week"),
    # "It's been a week and no money has appeared" / "it's been over a month".
    (re.compile(r"\b(?:it'?s|it\s+has|it\s+hasn'?t|has|have)\s+been\s+(?:(?P<qual>over|more\s+than|just\s+over|about|around|almost|nearly|at\s+least|at\s+most|less\s+than|up\s+to|roughly)\s+)?(?P<num>" + NUM + r")\s*(?P<unit>" + UNIT + r")\b", re.I), "bounded"),
    # "it'll take me three weeks", "took me over 4 weeks", "takes you 2 days".
    (re.compile(r"\b(?:(?:it|that|this)(?:'?ll|\s+will|\s+would)\s+|(?:would|will|can|could|might|may|should)\s+)?(?:took|takes?|taking|take)\s+(?:me|us|him|her|them|you)\s+(?:(?P<qual>over|more\s+than|just\s+over|about|around|almost|nearly|at\s+least|at\s+most|less\s+than|up\s+to|roughly)\s+)?(?P<num>" + NUM + r")\s*(?P<unit>" + UNIT + r")\b", re.I), "verb_duration"),
    (re.compile(r"\bwithin\s+(?P<num>" + NUM + r")\s*(?P<unit>" + UNIT + r")\b", re.I), "within"),
    (re.compile(r"\b(?P<qual>in|after|for|took|takes|taking|over|about|around|almost|at\s+least|at\s+most|more\s+than|less\s+than|up\s+to(?:\s+about)?|nearly|roughly|just\s+over)\s+(?:(?:about|around|almost|roughly|nearly)\s+)?(?P<num>" + NUM + r")\s*(?P<unit>" + UNIT + r")\b", re.I), "bounded"),
    (re.compile(r"\b(?P<num>" + NUM + r")\s*(?P<unit>" + UNIT + r")\s*(?:later|after(?:wards)?|after\s+that)\b", re.I), "later"),
    (re.compile(r"\b(?:took|takes|taking|spent|waited|for)\s+(?P<unit>weeks|months|years)\b", re.I), "vague_plural"),
    (re.compile(r"\b(?P<unit>weeks|months)\s+(?:later|after(?:wards)?|to\s+get\s+paid|to\s+settle)\b", re.I), "vague_plural"),
]


def _periodic_candidates(text: str):
    out = []
    for pattern, note in PERIODIC_PATTERNS:
        for m in pattern.finditer(text):
            out.append((m.start(), m.end(), m.group(0), note))
    return sorted(out, key=lambda x: x[0])


def _duration_candidates(text: str):
    out = []
    for pattern, kind in DURATION_PATTERNS:
        for m in pattern.finditer(text):
            phrase = m.group(0)
            if kind == "immediate":
                lo, hi = 0.0, 0.0
            elif kind == "next_day":
                lo, hi = 1.0, 1.0
            elif kind == "next_week":
                lo, hi = 7.0, 7.0
            elif kind == "vague_plural":
                unit = m.group("unit").lower()
                base = _to_days(2, unit)
                lo, hi = base, base
                # plural "weeks"/"months" is at least two; keep lower bound open above 7
            else:
                num = _word_number(m.group("num"))
                if num is None:
                    continue
                base = _to_days(num, m.group("unit"))
                qual = (m.groupdict().get("qual") or "").lower().strip()
                if kind == "within":
                    lo, hi = 0.0, base
                elif kind == "later":
                    lo, hi = base, base
                elif qual in ("over", "more than", "just over"):
                    lo = base + (1.0 if (m.group("unit") or "").lower().rstrip("s") in ("day", "week", "month", "year") else 0.05)
                    hi = None
                elif qual == "at least":
                    lo, hi = base, None
                elif qual in ("less than", "almost", "nearly", "up to", "up to about", "at most"):
                    lo, hi = 0.0, base - (0.0 if qual in ("almost", "nearly", "up to", "up to about", "at most") else 0.05)
                elif qual in ("about", "around", "roughly"):
                    lo, hi = max(0.0, base - 0.5), base + 0.5
                else:
                    lo, hi = base, base
            out.append({"start": m.start(), "end": m.end(), "phrase": phrase, "kind": kind, "min": lo, "max": hi})
    # De-duplicate overlapping matches (prefer the longer, more specific phrase).
    out.sort(key=lambda d: (d["start"], -(d["end"] - d["start"])))
    deduped = []
    for cand in out:
        if any(not (cand["end"] <= kept["start"] or cand["start"] >= kept["end"]) for kept in deduped):
            continue
        deduped.append(cand)
    return sorted(deduped, key=lambda d: d["start"])


def _timing_context_ok(text: str, start: int, end: int, phrase: str) -> bool:
    sent = sentence_at(text, start, end)
    sent_l = norm_text(sent)
    # Local window avoids reading timing from an unrelated clause in the same sentence.
    rel_start = max(0, start - (text.rfind("\n", 0, start) + 1))
    local = norm_text(text[max(0, start - 65): min(len(text), end + 65)])
    if not SETTLEMENT_CUE.search(local) and not SETTLEMENT_CUE.search(sent_l) and not ACCESS_CUE.search(sent_l):
        return False
    # "add recurring rent every month" is a feature request, not a settlement cadence.
    if re.match(r"^(?:once\s+)?(?:every|each)\b", phrase.lower()):
        window = norm_text(text[max(0, start - 100): min(len(text), end + 100)])
        if RECURRING_BILL_RE.search(window) and FEATURE_REQUEST_RE.search(window):
            return False
    # A reminder/email being sent "next week" is not a settlement duration.
    if re.search(r"\b(?:send|sent|sending|shoot|shoots?|put\s+out)\b[^.?!\n]{0,45}\b(?:e-?mails?|reminders?|messages?|texts?|nudges?)\b", sent_l):
        payment_verbs = r"\b(?:paid|pay|paying|settled|settling|transferred|venmo(?:ed)?|sent\s+me|sent\s+the\s+money|owe[sd]?)\b"
        if not re.search(payment_verbs, local):
            return False
    if phrase.lower().startswith("next week") and re.search(r"\b(?:email|reminder|message|nudge|stragglers?)\b", local):
        return False
    return True


def _classify_days(lo: float | None, hi: float | None) -> tuple[str, str]:
    """Return (timing_category, reason) for a bounded duration."""
    if lo is None and hi is None:
        return "unclear", "no_duration"
    if lo is not None and hi is not None:
        if hi <= FAST_MAX_DAYS:
            return "fast", "duration_0_1_day"
        if hi <= SEVEN_DAY_LIMIT:
            return "within_7", "duration_2_7_days"
        if lo > SEVEN_DAY_LIMIT:
            return "after_7", "duration_over_7_days"
        if lo == SEVEN_DAY_LIMIT and hi == SEVEN_DAY_LIMIT:
            return "within_7", "duration_exactly_7_days"
        return "unclear", "range_spans_7_day_threshold"
    if lo is not None:
        if lo > SEVEN_DAY_LIMIT:
            return "after_7", "open_ended_over_7_days"
        return "unclear", "open_ended_duration"
    if hi is not None:
        if hi <= FAST_MAX_DAYS:
            return "fast", "upper_bound_0_1_day"
        if hi <= SEVEN_DAY_LIMIT:
            return "within_7", "upper_bound_2_7_days"
        return "unclear", "upper_bound_over_7_days"
    return "unclear", "no_duration"


def extract_timing(text: str, *, documentation: bool = False) -> dict[str, Any]:
    """Extract settlement timing. Recording, fee or reminder timing is rejected."""
    text_l = norm_text(text)
    if documentation:
        return {
            "timing_category": "unclear",
            "timing_evidence": "",
            "timing_days_min": None,
            "timing_days_max": None,
            "timing_basis": "product_documentation_not_user_timing",
            "timing_confidence": "high",
            "unsettled": False,
            "vague_delay": False,
            "cycle_hint": "",
            "duration_candidates": [],
        }

    periodic = []
    for start, end, phrase, note in _periodic_candidates(text_l):
        if _timing_context_ok(text, start, end, phrase):
            periodic.append({"start": start, "end": end, "phrase": phrase, "note": note})

    durations = []
    for cand in _duration_candidates(text_l):
        if _timing_context_ok(text, cand["start"], cand["end"], cand["phrase"]):
            durations.append(cand)

    unsettled = bool(UNSETTLED.search(text_l)) and not bool(NEGATED_UNSETTLED.search(text_l))
    vague_delay = bool(VAGUE_DELAY.search(text_l))

    if periodic:
        first = periodic[0]
        return {
            "timing_category": "periodic",
            "timing_evidence": first["phrase"],
            "timing_days_min": None,
            "timing_days_max": None,
            "timing_basis": f"periodic_phrase:{first['note']}",
            "timing_confidence": "high",
            "unsettled": unsettled,
            "vague_delay": vague_delay,
            "cycle_hint": first["phrase"],
            "duration_candidates": [{"phrase": p["phrase"], "note": p["note"]} for p in periodic],
        }

    if not durations:
        basis = "unsettled_without_duration" if unsettled else ("vague_delay_without_duration" if vague_delay else "no_timing_signal")
        return {
            "timing_category": "unclear",
            "timing_evidence": "",
            "timing_days_min": None,
            "timing_days_max": None,
            "timing_basis": basis,
            "timing_confidence": "medium" if (unsettled or vague_delay) else "high",
            "unsettled": unsettled,
            "vague_delay": vague_delay,
            "cycle_hint": "",
            "duration_candidates": [],
        }

    # Prefer explicit bounded durations with numbers over vague plurals.
    durations_sorted = sorted(
        durations,
        key=lambda d: (1 if d["kind"] == "vague_plural" else 0, d["start"]),
    )
    chosen = durations_sorted[0]
    lo, hi = chosen["min"], chosen["max"]
    category, reason = _classify_days(lo, hi)
    return {
        "timing_category": category,
        "timing_evidence": chosen["phrase"],
        "timing_days_min": None if lo is None else round(float(lo), 2),
        "timing_days_max": None if hi is None else round(float(hi), 2),
        "timing_basis": reason,
        "timing_confidence": "medium" if chosen["kind"] in ("vague_plural", "next_week") else "high",
        "unsettled": unsettled,
        "vague_delay": vague_delay,
        "cycle_hint": "",
        "duration_candidates": [
            {"phrase": d["phrase"], "min_days": d["min"], "max_days": d["max"], "kind": d["kind"]}
            for d in durations
        ],
    }


# ---------------------------------------------------------------------------
# Themes
# ---------------------------------------------------------------------------

THEME_PATTERNS: dict[str, list[re.Pattern[str]]] = {
    "social_discomfort": [
        re.compile(r"\bawkward(?:ness)?\b", re.I),
        re.compile(r"\buncomfortable\b[^.?!\n]{0,50}\b(?:ask|asking|remind|chase|money|repay|split|friend)\b", re.I),
        re.compile(r"\b(?:don'?t|do\s+not|didn'?t)\s+want\s+to\s+(?:look|seem|come\s+across|feel|be)\b[^.?!\n]{0,35}\b(?:cheap|petty|pushy|greedy|bad|desperate|annoying)\b", re.I),
        re.compile(r"\blook(?:ing)?\s+(?:cheap|petty|pushy|desperate|greedy)\b", re.I),
        re.compile(r"\b(?:hate|dislike|dread|avoid|scared|afraid|nervous|hesitat\w*)\b[^.?!\n]{0,45}\b(?:ask|asking|remind|reminding|chase|chasing|collect|collecting|talking|money|repayment|dues|debt|bill)\b", re.I),
        re.compile(r"\b(?:asking|chasing|collecting|reminding|repayment)\b[^.?!\n]{0,35}\b(?:awkward|uncomfortable|hard|difficult|petty|cheap|uncomfortable)\b", re.I),
        re.compile(r"\b(?:social\s+pressure|implied\s+shame|social\s+shame|tracking[/-]shame|shame\s+(?:board|trello|list)|ashamed|shameful|embarrass\w*|guilt\w*|debt\s+collector|cheapskate|drama[- ]avoid\w*)\b", re.I),
        re.compile(r"\b(?:hate|dislike|avoid)\b[^.?!\n]{0,30}\b(?:talking|asking|discussing)\b[^.?!\n]{0,30}\b(?:money|repayment|debt|bills?)\b", re.I),
        re.compile(r"\b(?:harass|nag|nagging|bother|pester)\w*\b[^.?!\n]{0,35}\b(?:friends?|people|roommates?|coworkers?|late\s+payers?)\b", re.I),
        re.compile(r"\b(?:hate|dislike|tired\s+of)\b[^.?!\n]{0,30}\b(?:collect|collecting|chase|chasing|nag|nagging)\b", re.I),
        re.compile(r"\bhesitat\w*\s+to\s+ask\b|\bshouldn'?t\s+hesitate\s+to\s+ask\b", re.I),
    ],
    "cash_flow_constraints": [
        re.compile(r"\b(?:broke|tight\s+on\s+(?:money|cash)|cash[- ]strapped|cash\s+crunch|short\s+on\s+(?:money|cash|funds)|low\s+on\s+(?:money|cash|funds)|can'?t\s+afford|unable\s+to\s+pay|struggling\s+financially|financial\s+hardship|financially\s+healthy)\b", re.I),
        re.compile(r"\b(?:waiting|wait)\s+(?:for|on|until)\s+(?:my\s+|the\s+|next\s+)?(?:salary|paycheck|payday|pay\s+day|wages|next\s+paycheck)\b", re.I),
        re.compile(r"\b(?:until|till|on|after)\s+payday\b|\bwhen\s+i\s+get\s+paid\b|\bbetween\s+paychecks?\b|\bpay\s+cycle\b", re.I),
        re.compile(r"\b(?:rent|bills?)\s+(?:is|are|was|were)\s+due\b|\bbudget(?:ing)?\s+(?:is|was)\s+tight\b", re.I),
        re.compile(r"\b(?:no\s+money|out\s+of\s+cash|don'?t\s+have\s+(?:the\s+)?(?:money|cash|funds)|doesn'?t\s+have\s+(?:the\s+)?(?:money|cash|funds)|can'?t\s+pay\s+(?:right\s+now|yet|until|me|him|her|them))\b", re.I),
        re.compile(r"\b(?:if|when)\s+(?:you|i|we|they|he|she|someone|people)\s+(?:don'?t|doesn'?t|didn'?t)\s+have\s+(?:it|enough|the\s+(?:money|cash|funds)|(?:this|that)\s+(?:week|month|time))\b", re.I),
    ],
    "forgetfulness": [
        re.compile(r"\b(?:forgot|forget(?:ting)?|forgotten|slipped\s+my\s+mind|out\s+of\s+sight|didn'?t\s+remember|don'?t\s+remember|failed\s+to\s+remember)\b", re.I),
        re.compile(r"\baccidentally\s+(?:missed|forgot|didn'?t\s+pay|not\s+paid)\b", re.I),
        re.compile(r"\bmemory\s+(?:is\s+)?(?:obstructed|fuzzy|failed)\b|\bforget\s+who\s+paid\b", re.I),
        re.compile(r"\bsaves?\s+(?:me|us|him|her|them)\s+(?:from\s+)?being\s+late\b|\bkeeps?\s+(?:me|us|him|her|them)\s+from\s+(?:being\s+late|forgetting)\b", re.I),
    ],
    "disagreements": [
        re.compile(r"\b(?:argu(?:e|ed|ing|ment)|disagree(?:d|s|ment)?|dispute(?:d|s)?|falling\s+out|conflict|confront\w*|fought\s+(?:about|over)|fight(?:ing)?\s+(?:about|over))\b", re.I),
        re.compile(r"\bsecond\s+argument\b|\bno\s+argument\b[^.?!\n]{0,30}\b(?:whether|about)\b", re.I),
        re.compile(r"\b(?:refus(?:e|ed|es)\s+to\s+pay|wouldn'?t\s+pay|won'?t\s+pay|claimed\s+(?:i|they|he|she)\s+owed|said\s+(?:i|they|he|she)\s+owed)\b", re.I),
    ],
    "incorrect_expense_records": [
        re.compile(r"\b(?:wrong\s+(?:amount|calculation|balance|split|entry|charge|addictions?)|miscalculat\w*|calculat\w*\s+(?:all\s+)?(?:wrong|incorrectly)|bad\s+calculations?|math\s+(?:was\s+not|isn'?t|is\s+not)\s+mathing|way\s+off|incorrect|inaccurate)\b", re.I),
        re.compile(r"\b(?:wrong|incorrect|inaccurate)\b[^.?!\n]{0,30}\b(?:balance|amount|split|calculation|record|tracking|figures?|values?|charge|debt)\b", re.I),
        re.compile(r"\b(?:input(?:ting)?\s+(?:it\s+|their\s+expenses?\s+)?wrong|entered?\s+(?:it\s+|their\s+expenses?\s+)?wrong|make\s+mistakes|calculation\s+error|app\s+(?:says?|shows?|was\s+showing)\b[^.?!\n]{0,45}\bowes?\b|calculates?\s+all\s+wrong|doesn'?t\s+calculate|does\s+not\s+do\s+the\s+one\s+thing)\b", re.I),
        re.compile(r"\b(?:doesn'?t|does\s+not|didn'?t|can'?t|cannot)\s+(?:show|see|explain|verify|tell)\b[^.?!\n]{0,45}\b(?:detail|breakdown|who\s+paid|what\s+we\s+actually\s+paid|who\s+owes|how\s+much|already\s+settled|repaid)\b", re.I),
        re.compile(r"\b(?:what\s+for\?|proof\s+(?:for|of)\b|no\s+second\s+argument\b|itemi[sz]ed\s+summary|breakdown\s+of\s+what\s+we\s+each\s+pay|hard\s+to\s+track\b|impossible\s+to\s+keep\s+track\b|keeping\s+track\s+of\s+who\s+owes|figure\s+out\s+who\s+(?:really\s+)?owed\s+whom|who\s+paid\s+for\s+what|record\s+of\s+changes|already\s+paid\s+each\s+other|who\s+has\s+paid\s+who\s+back|not\s+clear\s+.{0,30}\b(?:paid|owes|reimburse)\b)\b", re.I),
        re.compile(r"\b(?:missing\s+expense|double[- ]charged|receipt\s+so\s+there'?s\s+no\s+(?:second\s+)?argument|lost\s+all\s+of\s+our\s+information|erased\s+all\s+of\s+the\s+data|manual\s+check|have\s+to\s+go\s+through\s+each\s+purchase|go\s+line\s+by\s+line|forget\s+to\s+change\s+the\s+payer|take\s+one\s+person\s+off\s+the\s+split)\b", re.I),
    ],
    "group_expectations": [
        re.compile(r"\b(?:supposed\s+to|expected\s+to|group\s+norm|make\s+it\s+a\s+habit|it'?s\s+healthy|habit\s+among\s+(?:your|the)\s+group|everyone\s+agreed\s+in\s+principle)\b", re.I),
        re.compile(r"\beveryone\s+else\s+(?:repays?|pays?|paid|chips?\s+in|splits?|settles?|should|is\s+expected|agreed)\b", re.I),
        re.compile(r"\bwho(?:ever)?\s+(?:owed?|owes?|is|was)\s+(?:the\s+)?(?:most|more|behind|farthest|furthest)\b[^.?!\n]{0,50}\b(?:pa(?:y|id|ys)|picks?\s+up|gets?\s+the\s+bill|sends?)\b", re.I),
        re.compile(r"\byour\s+turn\s+to\s+pay\b|\btreat\s+it\s+like\s+a\s+balancing\s+act\b", re.I),
        re.compile(r"\b(?:takes?|taking|take)\s+turns?\s+(?:paying|to\s+pay|for)\b|\bturns?\s+paying\b|\broster\s+of\s+\"?person\s+paying\b", re.I),
        re.compile(r"\b(?:fixed\s+settle\s+day|settle\s+day|settle\s+up\s+within\s+a\s+week|in\s+the\s+long\s+run|it\s+is\s+fair\s+to\s+everyone|reasonably\s+consistent|consistent\s+participation|everyone\s+has\s+a\s+big\s+bill\s+once\s+in\s+a\s+while)\b", re.I),
        re.compile(r"\b(?:make\s+it\s+a\s+habit|log\s+your\s+spendings?\s+as\s+a\s+group|settle\s+the\s+balances?\s+periodically|whenever\s+it'?s\s+a\s+dutch)\b", re.I),
        re.compile(r"\b(?:half\s+the\s+bills?\s+paid\s+for\s+by\s+each\s+party|each\s+party\s+every\s+month)\b", re.I),
        re.compile(r"\b(?:whats\s?app\s+group|common\s+whats\s?app\s+group|gentle\s+reminder\s+in\s+the\s+group|pointing\s+out\s+the\s+names)\b", re.I),
    ],
    "trust_and_accountability": [
        re.compile(r"\b(?:trust|distrust\w*|trusted\s+folks|blind\s+trust|reliable|unreliable|deadbeat|flaky|ghost(?:ed|ing)?)\b", re.I),
        re.compile(r"\b(?:doesn'?t|does\s+not|didn'?t|don'?t)\s+(?:even\s+)?care\b[^.?!\n]{0,30}\b(?:pay|paying|owe|debt|back)\b|\bdoesn'?t\s+even\s+care\s+for\s+paying\b", re.I),
        re.compile(r"\b(?:never\s+pays?|never\s+paid|habitually\s+take\s+longer|always\s+(?:pays?\s+)?late|late\s+payers?|previous\s+non-payers?|bad\s+payer|not\s+getting\s+paid\s+at\s+all|give\s+up\s+trying\s+to\s+\'?collect|nothing\s+was\s+left\s+unpaid\s+but)\b", re.I),
        re.compile(r"\b(?:honesty\s+of\s+(?:co-?workers?|friends?|people)|measure\s+the\s+honesty|took\s+advantage|taking\s+advantage|shameless|tracking[/-]shame|shame\s+trello\s+board|shame\s+board|social\s+pressure\s+and\s+implied\s+shame)\b", re.I),
        re.compile(r"\b(?:didn'?t\s+actually\s+pay\s+up|didn'?t\s+pay\s+up|not\s+pay\s+up|haven'?t\s+paid\s+me\s+back\s+in\s+a\s+while|hasn'?t\s+paid\s+me\s+back\s+in\s+a\s+while|not\s+entering\s+your\s+updates\s+was\s+effectively)\b", re.I),
        re.compile(r"\b(?:no\s+confidence|lost\s+confidence|cannot\s+trust|can'?t\s+trust|don'?t\s+trust|not\s+trust)\b", re.I),
        re.compile(r"\bscam(?:s|med|ming|mer|mers)?\b|\bfreeload\w*\b", re.I),
        re.compile(r"\b(?:held|holding|holds?|hold)\b[^.?!\n]{0,25}\b(?:money|funds|cash)\b[^.?!\n]{0,10}\bhostage\b|\b(?:money|funds|cash)\s+hostage\b", re.I),
    ],
    "convenience_and_fewer_transfers": [
        re.compile(r"\b(?:fewer\s+(?:payments?|transfers?)|minimiz\w*\s+(?:the\s+)?(?:number\s+of\s+)?(?:payments?|transfers?)|reduc\w*\s+(?:the\s+)?number\s+of\s+(?:payments?|transfers?)|few\s+as\s+possible\s+transactions?|one\s+transaction\s+instead\s+of\s+two)\b", re.I),
        re.compile(r"\b(?:combining\s+(?:them\s+)?into|combine\s+(?:payments?|debts?|expenses?|them)|combining\s+debits?|simplif\w*\s+(?:the\s+)?debts?|debt\s+simplification|simplified?\s+debts?|net\s+(?:cost|it\s+off|balance)|offset)\b", re.I),
        re.compile(r"\b(?:instead\s+of\s+transferring\s+money\s+any\s+time|close\s+it\s+out\s+after\s+a\s+month|not\s+worth\s+(?:the\s+)?(?:hassle|transfer)|too\s+many\s+transfers?|small\s+amounts?,?\s+frequent|micromanagement\s+of\s+getting\s+each\s+dollar|avoid\s+all\s+the\s+micromanagement|just\s+as\s+much\s+work|hassle)\b", re.I),
        re.compile(r"\b(?:settle\s+(?:it\s+)?once\s+a\s+month|settle\s+it\s+at\s+the\s+end\s+of\s+the\s+month|settle\s+up\s+every\s+(?:month|couple\s+of\s+months)|only\s+settle\s+up\s+every\s+(?:month|couple\s+of\s+months)|total\s+it\s+up\s+every\s+month|whoever\s+owes?\s+more\s+sends\s+an?\s+e-?transfer|generated?\s+from\s+one\s+person\s+buying|half\s+the\s+bills?\s+paid\s+for\s+by\s+each\s+party)\b", re.I),
        re.compile(r"\b(?:credit\s+in\s+their\s+system|use\s+that\s+for\s+future\s+lunches|reimbursed?\s+at\s+a\s+later\s+time|reduces?\s+the\s+number\s+of\s+payments|no\s+need\s+for\s+(?:a|any)\s+transaction|running\s+tally|we'?re\s+square)\b", re.I),
        re.compile(r"\b(?:venmo\w*|tally\w*|compar(?:e|es|ed|ing)|reconcil\w*|total(?:s|led|ed|ling)?|settle[sd]?|settling|square\s+up|true\s+up|clear|pays?|paid|paying|transfers?|transferred)\b[^.?!\n]{0,35}\b(?:at\s+the\s+end\s+of\s+(?:the\s+|each\s+|every\s+)?month|monthly|once\s+a\s+month)\b", re.I),
        re.compile(r"\binstead\s+of\s+(?:constantly\s+|always\s+|having\s+to\s+)?(?:venmo\w*|paying\s+each\s+other|transferring|sending\s+money|splitting\s+every)\b|\b(?:do|doing|did|handle|handled|pay|paid|settle|settled)\b[^.?!\n]{0,25}\ball\s+at\s+once\b", re.I),
        re.compile(r"\bwho(?:ever)?\s+(?:owed?|owes?)\s+(?:the\s+)?most\b[^.?!\n]{0,50}\b(?:pa(?:y|id|ys)|picks?\s+up|gets?\s+the\s+bill)\b|\blevels?\s+of\s+debt\s+(?:stayed|stay|kept|remained?|remains?|are|is)\s+(?:pretty\s+|very\s+|quite\s+)?(?:low|small|manageable|minimal|in\s+check)\b", re.I),
    ],
    "product_friction": [
        re.compile(r"\b(?:not\s+intuitive|unintuitive|confusing|clunky|hard\s+to\s+use|hard\s+to\s+(?:see|find|navigate|retrieve|track)|too\s+many\s+clicks|multiple\s+clicks|not\s+user[- ]friendly|struggled\s+with\s+the\s+ux|struggle\s+with\s+the\s+ux|challenges\s+with\s+the\s+user\s+interface|small\s+input\s+fields|confusing\s+feature\s+placements?)\b", re.I),
        re.compile(r"\b(?:bug|bugs|glitch\w*|crash(?:es|ed)?|doesn'?t\s+work|does\s+not\s+work|stopped\s+working|not\s+function|messed\s+up|limitations?|limited\s+to|limit\s+of\s+\d+|daily\s+limits?|weekly\s+limit|entry\s+limit|entries\s+per\s+day|only\s+adding\s+\d+[-–]\d+\s+per\s+day|paywall|behind\s+a\s+paywall|too\s+expensive|too\s+big\s+a\s+gap|free\s+tier|free\s+version|premium|ads|advertisement|spammy|nagged|too\s+many\s+notifications?|useless\s+notifications?|constantly\s+sends\s+notifications?|random\s+engagement\s+notifications?|no\s+way\s+to\s+disable)\b", re.I),
        re.compile(r"\b(?:not\s+automatic|have\s+to\s+input|have\s+to\s+log|have\s+to\s+manually|putting\s+them\s+in\s+by\s+hand|manually|tedious|part-time\s+job|more\s+trouble\s+than\s+it'?s\s+worth|pain\s+in\s+(?:the\s+)?neck|waste\s+time|regret\s+it\s+later|not\s+worth|tedious|hassle)\b", re.I),
        re.compile(r"\b(?:takes?\s+(?:weeks|days|forever|so\s+long)|took\s+(?:weeks|days|forever)|too\s+slow|slow\s+to|wait\s+times?|processing|not\s+deposited|at\s+least\s+\d+\s+days?|over\s+a\s+week\s+for\s+anyone\s+to\s+get\s+their\s+money|withdraw\s+the\s+funds|deposit\s+my\s+money|takes?\s+forever\s+to\s+recieve|awful\s+debit\s+card|link\s+your\s+bank\s+account|third[- ]party|not\s+allow(?:ed)?|no\s+guidance|no\s+upi|no\s+credit\s+card\s+option|doesn'?t\s+even\s+give\s+you\s+individualized\s+debts?|only\s+a\s+net\s+summary|nonsense\s+of\s+an\s+app|stupid\s+settle\s+up\s+mechanism)\b", re.I),
        re.compile(r"\b(?:reminders?\s+(?:are|were)\s+(?:lost|unread|unclear)|lost\s+in\s+a\s+pile\s+of\s+emails?|not\s+everybody\s+checks\s+their\s+email|email\s+reminders?\s+but\s+no\s+luck|no\s+way\s+to\s+disable|block\s+the\s+entire\s+category|should\s+send\s+auto\s+reminders?|had\s+to\s+(?:call|message|text|chase|remind|export|put|enter|input|delete|check)\b|whats\s?app\s+is\s+better|people\s+won'?t\s+sit\s+and\s+install\s+the\s+app|can'?t\s+expect\s+everyone\s+at\s+work\s+to\s+install\s+it)\b", re.I),
        re.compile(r"\b(?:not\s+clear|unclear|impossible\s+to\s+ask|can'?t\s+figure\s+out|confusing\s+workaround|straightforward\s+way\s+to\s+record|only\s+mark\s+the\s+entire\s+.*?\s+as\s+paid|automatically\s+erased|customer\s+service|customer\s+support)\b", re.I),
        re.compile(r"\b(?:put|puts|putting|impose[sd]?|imposing|place[sd]?|placing|set|sets|setting)\s+(?:a\s+|an\s+)?(?:limit|cap|restriction|ceiling)\s+on\b|\b(?:withdrawal|transfer|transaction|daily|weekly|monthly|entry|entries)\s+(?:limit|limits|cap|caps|restriction)\b", re.I),
        re.compile(r"\b(?:cap|caps|capped|capping)\s+(?:your|the|my|our|a)?\s*(?:weekly|daily|monthly|annual)?\s*(?:withdrawal|transfer|transaction|expense|entry)?\s*(?:limit|amount|at)\b", re.I),
        re.compile(r"\bheld\s+(?:my|our|your|their|his|her)\s+(?:own\s+)?(?:money|funds|cash)\s+hostage\b|\bmoney\s+hostage\b", re.I),
        re.compile(r"\b(?:accounts?|funds?|money|balance|withdrawals?|transfers?|cards?)\b[^.?!\n]{0,30}\b(?:frozen|locked|on\s+hold|restricted|suspended)\b", re.I),
        re.compile(r"\bno\s+clear\b[^.?!\n]{0,30}\b(?:option|way|instructions?|guidance|explanation|indication|articles?|steps?)\b", re.I),
        re.compile(r"\bno\s+(?:feature|option|way|ability)\s+(?:to|for)\b", re.I),
        re.compile(r"\bno\s+(?:money|funds?|payment|transfer|deposit)\s+(?:has\s+|have\s+)?(?:appeared|arrived|shown\s+up|come\s+through|been\s+received)\b|\b(?:hasn'?t|haven'?t|has\s+not|have\s+not)\s+(?:appeared|arrived|shown\s+up|come\s+through|been\s+received|been\s+deposited|been\s+credited)\b", re.I),
    ],
}

THEME_FALSE_POSITIVE_FILTERS = {
    "forgetfulness": [
        re.compile(r"forget\s+all\s+the\s+fun", re.I),
    ],
    # "No money has appeared" is a payout/delay statement, not evidence of the author's cash-flow constraints.
    "cash_flow_constraints": [
        re.compile(r"no\s+(?:money|funds?|cash|payment|transfer|deposit)\s+(?:has\s+|have\s+)?(?:appeared|arrived|shown\s+up|come\s+through|been\s+received|landed)", re.I),
    ],
}


def _theme_matches(text_l: str) -> tuple[list[str], dict[str, list[str]]]:
    themes: list[str] = []
    evidence: dict[str, list[str]] = {}
    for theme in THEME_ORDER:
        found: list[str] = []
        for pat in THEME_PATTERNS[theme]:
            for m in pat.finditer(text_l):
                phrase = m.group(0).strip()
                if not phrase:
                    continue
                local = text_l[max(0, m.start() - 20): min(len(text_l), m.end() + 20)]
                if any(fp.search(local) for fp in THEME_FALSE_POSITIVE_FILTERS.get(theme, [])):
                    continue
                found.append(phrase)
        if found:
            themes.append(theme)
            evidence[theme] = unique_in_order(found)[:4]
    return themes, evidence


# ---------------------------------------------------------------------------
# Role, segment, evidence type, methods
# ---------------------------------------------------------------------------

def extract_role(text: str) -> tuple[str, list[str], list[str]]:
    t = norm_text(text)
    roles: list[str] = []
    cues: list[str] = []
    payer_patterns = [
        r"\bi\s+(?:usually\s+|generally\s+|often\s+)?(?:end\s+up\s+paying|ended\s+up\s+paying|paid|pay|covered|fronted|lent)\b",
        r"\bi(?:'ve|\s+have)?\s+(?:paid|fronted|covered|lent)\b",
        r"\bi\s+(?:organized|organised)\s+and\s+paid\b",
        r"\bi(?:'m|\s+am)\s+the\s+one\s+who\s+(?:pays?|paid)\b",
        r"\bi\s+get\s+paid\s+back\b|\bi\s+need\s+to\s+get\s+paid\s+back\b",
        r"\b(?:paid|pay)\s+me\s+back\b|\bowed?\s+me\b|\bowes?\s+me\b|\bpay\s+me\s+back\b",
        r"\bi(?:'m|\s+am)\s+owed\b|\bwho\s+owes\s+me\b|\bpeople\s+who\s+owe\s+me\b",
        r"\b(?:i\s+)?hate\s+trying\s+to\s+'?collect\s+dues\b|\bcollect(?:ing)?\s+(?:money|dues|repayment)\b",
        r"\bi\s+get\s+people\s+to\s+send\s+me\b|\bsend\s+me\s+(?:square\s+cash|cash|money)\s+right\b",
        r"\bmy\s+friends?\s+(?:all\s+)?(?:pay|paid)\s+me\b|\bthey\s+owe\s+me\b",
    ]
    owes_patterns = [
        r"\bi\s+(?:still\s+)?owe\b", r"\bi(?:'ve|\s+have)?\s+owed\b",
        r"\bi\s+haven'?t\s+paid\b", r"\bi\s+forgot\s+to\s+pay\b",
        r"\bi\s+need\s+to\s+pay\s+(?:back|him|her|them|someone)\b",
        r"\bi\s+can\s+only\s+mark\s+the\s+entire\b", r"\bi\s+am\s+paying\s+now\b",
        r"\bif\s+i\s+owe\s+a\s+friend\b",
    ]
    recipient_patterns = [
        r"\bi\s+(?:received|got)\s+(?:the\s+)?(?:money|payment|transfer|funds)\b",
        r"\bmoney\s+(?:is|was|not)\s+deposited\b", r"\bwithdraw\s+(?:the\s+)?funds\b",
        r"\bmy\s+(?:payout|money)\s+(?:is|was)\b", r"\bsent\s+me\s+(?:the\s+)?(?:money|cash|payment|transfer)\b",
    ]
    for label, pats in (("payer", payer_patterns), ("person_who_owes", owes_patterns), ("recipient", recipient_patterns)):
        for pat in pats:
            m = re.search(pat, t, re.I)
            if m:
                if label not in roles:
                    roles.append(label)
                cues.append(m.group(0))
    if "payer" in roles:
        primary = "payer"
    elif "person_who_owes" in roles:
        primary = "person_who_owes"
    elif "recipient" in roles:
        primary = "recipient"
    else:
        primary = "unknown"
    return primary, roles, unique_in_order(cues)[:4]


SEGMENT_PATTERNS: dict[str, re.Pattern[str]] = {
    "roommates": re.compile(r"\b(?:roommates?|flatmates?|housemates?|apartment|coop\s+house|group\s+house|shared\s+house|housemates?|4\s+dudes\s+living\s+together|living\s+together|my\s+apartment|our\s+apartment|rent|utilities|electric\s+bill|electricity\s+bill|roommate\s+bills?|housemates?\s+made\s+an\s+app)\b", re.I),
    "couples": re.compile(r"\b(?:girlfriends?|boyfriends?|partners?|wives|wife|husbands?|husband|fianc[ée]e?|spouses?|couples?|coparents?|co-parents?|my\s+partner|my\s+wife|my\s+husband|my\s+girlfriend|my\s+boyfriend|my\s+fianc)\b", re.I),
    "families": re.compile(r"\b(?:families|family|parents?|siblings?|brothers?|sisters?|mom|mum|dad|mother|father|kids|children|in-laws?|baby\s+daddy)\b", re.I),
    "colleagues": re.compile(r"\b(?:co-?workers?|colleagues?|office|workplace|at\s+work|my\s+company|former\s+company|our\s+company|the\s+team|co-?workers?\s+at\s+uni|at\s+the\s+office)\b", re.I),
    "travel_groups": re.compile(r"\b(?:trips?|travel(?:l)?ing|travel(?:l)?ed|vacations?|holidays?|road\s+trips?|getaways?|weekend\s+away|group\s+travel|international\s+trips?|flights?|hotels?|airbnbs?|tours?|group\s+vacation|travel\s+friends?|travel\s+pals?|while\s+traveling|on\s+a\s+trip|group\s+activities)\b", re.I),
    "friends": re.compile(r"\b(?:friends?|friendship|buddy|buddies|mates|friend\s+circle|group\s+of\s+friends|hang\s+out|going\s+out|party|parties)\b", re.I),
}


def extract_segments(text: str) -> tuple[str, list[str], dict[str, list[str]]]:
    t = norm_text(text)
    found: list[tuple[int, str, str]] = []
    cues: dict[str, list[str]] = {}
    for seg, pat in SEGMENT_PATTERNS.items():
        for m in pat.finditer(t):
            found.append((m.start(), seg, m.group(0)))
            cues.setdefault(seg, []).append(m.group(0))
    if not found:
        return "unknown", [], {}
    found.sort(key=lambda x: x[0])
    segments = unique_in_order([seg for _, seg, _ in found])
    # "girlfriend"/"boyfriend" should not also count as friends (word-boundary regex already avoids it).
    primary = found[0][1]
    return primary, segments, {k: unique_in_order(v)[:3] for k, v in cues.items()}


FIRST_EVENT = re.compile(
    r"\b(?:i|we)(?:'ve|'d|'m|'re)?\s+(?:(?:have|had|used\s+to|usually|generally|often|once|recently|still|just|also|only|now|actually|even|never)\s+)?"
    r"(?:paid|pay|paying|used|use|using|had|have|got|received|owe|owed|took|take|takes|taking|gave|spent|lived|live|decided|created|built|made|keep|kept|fronted|covered|installed|switched|moved|struggled|struggle|settled|settle|split|reminded|remind|love|loved|hate|liked|realized|noticed|discovered)\b"
    r"|\b(?:i|we)\s+(?:usually\s+|generally\s+|often\s+|always\s+)?end(?:ed)?\s+up\s+(?:paying|covering|fronting|using|building|collecting)\b"
    r"|\b(?:i|we)\s+(?:usually\s+|generally\s+|often\s+|always\s+)?get\s+(?:people|friends?|everyone|them|others|family|my\s+\w+)\s+to\s+(?:send|pay|venmo|square\s+cash|transfer|settle|cover|chip\s+in)\b"
    r"|\bi(?:'m|\s+am)\s+(?:the\s+same\s+way|someone\s+who|a\s+person\s+who)\b[^.?!\n]{0,50}\b(?:hate|like|love|tired\s+of|end\s+up|try|trying|pay|paid|owe)\b",
    re.I,
)
# Review-style cues that describe the author's own product experience without an explicit "I ..." clause.
EXPERIENCE_CUES = re.compile(
    r"\b(?:have\s+been\s+using|has\s+been\s+using|worked\s+(?:great|well|fine|perfectly|until)|"
    r"used\s+(?:it|this|the\s+app)|after\s+many\s+attempts|i\s+was\s+able\s+to|i\s+ended\s+up|"
    r"it\s+was\s+showing|i\s+did\s+a\s+sanity\s+check|it\s+has\s+replaced|i\s+tried\s+the|"
    r"it(?:'s|’s|\s+has)\s+been\s+(?:almost\s+|about\s+|over\s+|nearly\s+)?\d+\s+(?:hours?|days?|weeks?|months?))\b",
    re.I,
)
FIRST_GROUP_EVENT = re.compile(
    r"\bmy\s+(?:roommates?|friends?|partner|wife|husband|girlfriend|boyfriend|family|coworkers?|co-?workers?|housemates?|flatmates?|group|circle)\b[^.?!\n]{0,55}\b(?:pay|paid|owes?|owed|settle|settled|split|use|used|forget|forgot|take|took|dinner|lunch|rent|bills?)\b",
    re.I,
)
FIRST_USAGE = re.compile(r"\bi(?:'m|’m|\s+am|\s+have|\s+'ve)?\s+(?:been\s+using|using|use|used)\b|\bwe(?:'re|\s+are|\s+have|\s+'ve)?\s+(?:been\s+using|using|use|used)\b", re.I)
ADVICE = re.compile(
    r"\byou\s+(?:should|can|could|need\s+to|have\s+to|might|must|guys\s+have|want|are\s+concerned)\b|"
    r"\b(?:i\s+would|i'?d)\s+(?:recommend|say)\b|\bmy\s+advice\b|\bthe\s+best\s+(?:way|tool|app|thing)\b|"
    r"\bone\s+approach\b|\banother\s+option\b|\bbest\s+to\b|\bworth\s+trying\b|\bmake\s+sure\b|"
    r"\bmake\s+it\s+a\s+habit\b|\btry\s+\w+|\balways\s+(?:do|use|ask|get|pay|carry)\b|\bnever\s+(?:lend|pay|use)\b|"
    r"\bdon'?t\s+(?:pay|for\s+everybody|lend|use|bother|hassle)\b|\bjust\s+(?:use|ask|put|send|get|pay|take|call|message|remind)\b|"
    r"\bcall\s+them\s+and\b|\bask\s+them\s+to\b|\bsend\s+out\b|\bput\s+the\s+message\s+there\b|\bwhy\s+not\b",
    re.I,
)
OPINION = re.compile(
    r"\bi\s+(?:think|believe|feel|guess|suspect|find|would\s+say)\b|\bin\s+my\s+opinion\b|\bimo\b|\bimho\b|"
    r"\bmy\s+theory\b|\bprobably\b|\bmaybe\b|\bseems?\b|\bi\s+don'?t\s+think\b|\bi(?:'m|\s+am)\s+not\s+sure\b|"
    r"\bi(?:'ve|\s+have)\s+heard\b|\bthere\s+must\s+be\s+something\b|"
    r"\b(?:isn'?t|is\s+not|aren'?t|are\s+not)\s+the\s+way\s+to\s+go\b|\bnot\s+the\s+way\s+to\s+go\b",
    re.I,
)
SECOND_HAND = re.compile(
    r"\b(?:my|a)\s+(?:friend|coworker|co-?worker|colleague|roommate|flatmate|brother|sister|cousin|boss)\b[^.?!\n]{0,45}\b(?:owes?\s+(?:him|her|them)|hasn'?t\s+paid\s+(?:him|her|them)|never\s+pays?\s+(?:him|her|them)|told\s+me)\b|"
    r"\b(?:a\s+friend\s+told\s+me|someone\s+told\s+me|i\s+know\s+someone\s+who)\b",
    re.I,
)
RESEARCH = re.compile(
    r"\b(?:a|the|one)\s+(?:survey|study|report|case\s+study|user\s+study|interviews?|research)\b|"
    r"\bresearch(?:ers)?\s+(?:shows?|found|suggests?)\b|\baccording\s+to\s+(?:a|the)\s+(?:study|survey|report)\b|"
    r"\bparticipants\s+(?:consistently|reported|noted|said|were)\b|\brespondents\b|\bdata\s+(?:shows?|suggests?)\b|"
    r"\bthink[- ]aloud\s+protocol\b|\bwe\s+conducted\s+the\b|\bthis\s+study\b",
    re.I,
)
DOCUMENTATION = re.compile(
    r"\b(?:help\s+center|knowledge\s+base|according\s+to\s+(?:the\s+)?(?:documentation|docs|help|support\s+page)|"
    r"recurring\s+expenses?\s+post|when\s+adding\s+a\s+recurring\s+expense|"
    r"splitwise\s+has\s+a\s+\"?settle\s+up\"?\s+button|the\s+app\s+lets\s+you|our\s+app\s+allows|"
    r"we\s+do\s+send\s+monthly\s+reminders|jon\s+from\s+splitwise\s+here)\b",
    re.I,
)


def extract_evidence_type(text: str, context: dict[str, Any] | None = None) -> tuple[str, str]:
    context = context or {}
    t = norm_text(text)
    source_type = (context.get("source_type") or "").lower()
    hint = (context.get("evidence_type_hint") or "").lower()
    if hint in EVIDENCE_TYPES:
        return hint, "curator_context_hint"
    if source_type in ("product_documentation",):
        return "product_documentation", "source_type_documentation"
    if source_type in ("secondary_research",):
        return "secondary_research", "source_type_secondary_research"
    if RESEARCH.search(t):
        return "secondary_research", "research_language"
    if DOCUMENTATION.search(t):
        return "product_documentation", "documentation_language"
    if SECOND_HAND.search(t):
        return "commenter_experience", "third_party_experience_language"
    if source_type == "app_store_review":
        # A public app-store review is written by someone using the product. If the
        # reviewer describes their own experience (or simply reports what happened to
        # them), it is first-hand; feature requests and general complaints are opinions.
        strong_personal = bool(
            FIRST_EVENT.search(t) or FIRST_GROUP_EVENT.search(t) or FIRST_USAGE.search(t)
            or EXPERIENCE_CUES.search(t)
        )
        if strong_personal:
            return "first_hand_experience", "app_store_review_personal_experience"
        # "Few features I feel could be added..." has a personal pronoun but is a feature
        # request, not a report of a personal experience event.
        if FEATURE_FEEDBACK.search(t):
            return "opinion", "app_store_review_feature_request_without_personal_experience"
        if re.search(r"\b(?:i|we|my|our|me|us)\b", t):
            return "first_hand_experience", "app_store_review_personal_pronoun"
        return "opinion", "app_store_review_feedback_without_personal_experience"

    first_event = bool(FIRST_EVENT.search(t) or FIRST_GROUP_EVENT.search(t) or FIRST_USAGE.search(t))
    advice = bool(ADVICE.search(t))
    opinion = bool(OPINION.search(t))
    # Imperative openings are advice even without "you".
    if re.match(r"^\s*(?:just|always|never|try|use|ask|call|make\s+sure|don'?t|do\s+not|keep|let|send|cash|propose|speak|agree|take|put|get|pay)\b", t):
        advice = True
    if advice and not first_event:
        return "advice", "advice_language_without_first_hand_event"
    if opinion and not first_event:
        return "opinion", "opinion_language_without_first_hand_event"
    if first_event:
        return "first_hand_experience", "first_person_experience_or_behaviour"
    if advice:
        return "advice", "advice_language"
    if opinion:
        return "opinion", "opinion_language"
    if re.search(r"\b(?:i|we|my|our)\b", t) and SETTLEMENT_CUE.search(t):
        return "opinion", "first_person_without_experience_event"
    if SETTLEMENT_CUE.search(t):
        return "commenter_experience", "general_third_person_observation"
    return "unknown", "no_evidence_type_signal"


def extract_methods(text: str) -> list[dict[str, str]]:
    t = norm_text(text)
    found: list[tuple[int, str, str]] = []
    for key, (label, group, pattern) in METHODS.items():
        m = re.search(pattern, t, re.I)
        if m:
            found.append((m.start(), key, group))
    found.sort(key=lambda x: x[0])
    return [{"key": k, "label": METHODS[k][0], "group": g} for _, k, g in found]


# ---------------------------------------------------------------------------
# Reasons, workarounds, behaviour, summary
# ---------------------------------------------------------------------------

REASON_RE = re.compile(
    r"\b(?:because|due\s+to|so\s+that|which\s+is\s+why|that'?s\s+why|the\s+reason(?:s)?\b|reason\s+it\s+worked\b)\b",
    re.I,
)
PRODUCT_ORIGIN_RE = re.compile(
    r"\b(?:i\s+built|i\s+created|i\s+made\s+an?\s+app|housemate\s+made\s+an\s+app|i\s+decided\s+to\s+set\s+up)\b",
    re.I,
)
# A causal clause is only kept as an "explicit reason" when the sentence is about a
# settlement problem, delay, non-payment or workaround (not a product origin story or aside).
REASON_CONTEXT = re.compile(
    r"\b(?:late|delay\w*|slow|forgot\w*|forget|haven'?t|hasn'?t|didn'?t|don'?t|doesn'?t|won'?t|can'?t|couldn'?t|"
    r"not\s+(?:pay|paying|settle|settled|paid)|unpaid|owe[sd]?|awkward|hate[sd]?|avoid\w*|broke|payday|salary|"
    r"until|wait\w*|difficult|hard\s+(?:to|for)|hassle|instead|never|no\s+luck|workaround|struggl\w*|problem)\b|"
    r"\bwhy\s+not\b|\bbecause\s+users?\b",
    re.I,
)
WORKAROUND_RE = re.compile(
    r"\b(?:instead|workaround|ended\s+up|had\s+to|we\s+use|i\s+use|i\s+just|we\s+just|switched\s+to|moved\s+to|"
    r"took\s+all\s+the\s+expenses\s+out|spreadsheet|google\s+sheets?|excel|takes?\s+turns?|"
    r"email\s+reminder|whats\s?app|group\s+chat|call\s+them|i\s+get\s+people\s+to\s+send|cash\s+up\s+front|"
    r"cash\s+in\s+hand|prepay|credit\s+in\s+their\s+system|paid\s+for\s+lunch\s+once|"
    r"i\s+usually\s+end\s+up\s+paying|venmo\s+every\s+time|continue\s+to\s+use\s+venmo|"
    r"i\s+take\s+a\s+picture|a\s+photo\s+of\s+the\s+receipt|a\s+picture\s+of\s+the\s+restaurant\s+bill|"
    r"trello\s+board|google\s+doc|split\s+it\s+with\s+everyone|send\s+another\s+one|"
    r"put\s+the\s+message\s+there|gentle\s+reminder|nudges?\s+through|email\s+reminders?\s+but)\b",
    re.I,
)
BEHAVIOUR_VERBS = re.compile(
    r"\b(?:paid|pay|paying|settle|settled|settling|owe|owed|owes?|split|split|transfer|transferred|"
    r"venmo|sent|send|remind|reminded|forgot|forget|chase|collect|lent|fronted|covered|used|use|"
    r"kept|keep|takes?\s+turns|made\s+an\s+app|decided|created|built|screenshot|screenshots)\b",
    re.I,
)


def select_behavior_quote(text: str) -> str:
    best = None
    best_score = -1
    for idx, (start, end, sent) in enumerate(split_sentences(text)):
        s_l = norm_text(sent)
        score = 0
        if SETTLEMENT_CUE.search(s_l):
            score += 4
        if re.search(r"\b(?:i|we|my|our)\b", s_l):
            score += 2
        if BEHAVIOUR_VERBS.search(s_l):
            score += 2
        if _periodic_candidates(s_l) or _duration_candidates(s_l):
            score += 2
        if WORKAROUND_RE.search(s_l):
            score += 1
        if len(sent) < 25:
            score -= 1
        if score > best_score:
            best_score = score
            best = sent
    if not best or best_score <= 0:
        return "Not stated"
    return truncate(best, 300)


def extract_reason(text: str) -> str:
    for _, _, sent in split_sentences(text):
        s_l = norm_text(sent)
        m = REASON_RE.search(s_l)
        if not m:
            continue
        # Avoid pulling a causal clause from a sentence with no settlement/behaviour relevance.
        if not (SETTLEMENT_CUE.search(s_l) or BEHAVIOUR_VERBS.search(s_l)):
            continue
        # Anaphoric "because of this/that" is not a self-contained reason; product-origin
        # sentences explain why an app was built, not why a settlement was delayed.
        if re.search(r"\bbecause\s+of\s+(?:this|that|which)\b", s_l) or PRODUCT_ORIGIN_RE.search(s_l):
            continue
        if not REASON_CONTEXT.search(s_l):
            continue
        clause = sent[m.start():].strip(" ,;")
        if len(clause) >= 12:
            return truncate(clause, 260)
    return "Not stated"


def extract_workaround(text: str) -> str:
    candidates = []
    for _, _, sent in split_sentences(text):
        s_l = norm_text(sent)
        if WORKAROUND_RE.search(s_l):
            if not (SETTLEMENT_CUE.search(s_l) or re.search(r"\b(?:cash|spreadsheet|excel|venmo|whats\s?app|turns?|trello|email|nudges?|receipt|bill|paying|pay|paid)\b", s_l)):
                continue
            candidates.append(sent)
    if not candidates:
        return "Not stated"
    # Prefer a sentence that names a concrete tool or alternative behaviour.
    candidates.sort(key=lambda s: (0 if re.search(r"\b(?:spreadsheet|google\s+sheets?|excel|venmo|whats\s?app|turns?|trello|email|cash|paypal|tricount|settle\s?up|nudges?|credit|receipt|photo|picture)\b", norm_text(s), re.I) else 1, len(s)))
    return truncate(candidates[0], 280)


def _confidence(timing: dict[str, Any], themes: list[str], evidence_type: str, role: str, segments: list[str]) -> float:
    score = 0.38
    if timing["timing_category"] != "unclear":
        score += 0.27 if timing["timing_confidence"] == "high" else 0.17
    elif timing["timing_basis"] in ("unsettled_without_duration", "vague_delay_without_duration"):
        score += 0.10
    else:
        score += 0.12
    if themes:
        score += 0.10 + min(0.08, 0.03 * len(themes))
    if evidence_type not in ("unknown",):
        score += 0.10
    if role != "unknown":
        score += 0.05
    if segments:
        score += 0.05
    return round(max(0.3, min(0.96, score)), 2)


def build_summary(result: dict[str, Any]) -> str:
    """Interpretation text, clearly derived from extracted fields (never a quote)."""
    role = ROLES.get(result["role"], "Role unknown")
    seg = SEGMENTS.get(result["segment"], "segment unknown") if result["segment"] != "unknown" else "segment not stated"
    timing = TIMING_CATEGORIES[result["timing_category"]]["label"]
    bits = []
    if result.get("timing_evidence"):
        bits.append(f"timing evidence '{truncate(result['timing_evidence'], 80)}'")
    if result.get("unsettled"):
        bits.append("reported as not yet fully settled")
    theme_txt = ", ".join(THEMES[t]["label"].lower() for t in result["themes"]) if result["themes"] else "no mapped behavioural theme"
    return (
        f"{role} · {seg}. Classified as {timing}"
        + (f" ({'; '.join(bits)})" if bits else " (no settlement duration stated)")
        + f". Themes: {theme_txt}. Evidence type: {EVIDENCE_TYPES.get(result['evidence_type'], 'Unknown')}."
    )


def analyze_text(text: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run the full deterministic analysis for one piece of feedback."""
    context = context or {}
    cleaned = clean_text(text)
    if not cleaned:
        raise ValueError("Text is empty.")

    evidence_type, evidence_basis = extract_evidence_type(cleaned, context)
    timing = extract_timing(cleaned, documentation=(evidence_type == "product_documentation"))
    themes, theme_evidence = _theme_matches(norm_text(cleaned))
    role, roles, role_cues = extract_role(cleaned)
    segment, segments, segment_cues = extract_segments(cleaned)
    methods = extract_methods(cleaned)

    result: dict[str, Any] = {
        "timing_category": timing["timing_category"],
        "timing_label": TIMING_CATEGORIES[timing["timing_category"]]["label"],
        "timing_days_min": timing["timing_days_min"],
        "timing_days_max": timing["timing_days_max"],
        "timing_evidence": timing["timing_evidence"],
        "timing_basis": timing["timing_basis"],
        "timing_confidence": timing["timing_confidence"],
        "unsettled": timing["unsettled"],
        "vague_delay": timing["vague_delay"],
        "cycle_hint": timing["cycle_hint"],
        "duration_candidates": timing["duration_candidates"],
        "themes": themes,
        "theme_labels": [THEMES[t]["label"] for t in themes],
        "theme_evidence": theme_evidence,
        "problems": [THEMES[t]["problem"] for t in themes],
        "role": role,
        "roles": roles or ["unknown"],
        "role_cues": role_cues,
        "segment": segment,
        "segments": segments or ["unknown"],
        "segment_cues": segment_cues,
        "evidence_type": evidence_type,
        "evidence_type_label": EVIDENCE_TYPES[evidence_type],
        "evidence_type_basis": evidence_basis,
        "methods": methods,
        "explicit_reason": extract_reason(cleaned),
        "workaround": extract_workaround(cleaned),
        "actual_behaviour": select_behavior_quote(cleaned),
        "behaviour_basis": "extractive_quote_from_comment",
    }
    result["confidence"] = _confidence(timing, themes, evidence_type, role, result["segments"])
    result["ai_summary"] = build_summary(result)
    result["extra_methods_mentioned"] = [m["label"] for m in methods]
    return result


__all__ = [
    "analyze_text",
    "extract_timing",
    "extract_methods",
    "extract_role",
    "extract_segments",
    "extract_evidence_type",
    "split_sentences",
    "TIMING_LABEL_TO_KEY",
    "THEME_LABEL_TO_KEY",
    "ROLE_LABEL_TO_KEY",
    "SEGMENT_LABEL_TO_KEY",
    "EVIDENCE_LABEL_TO_KEY",
]
