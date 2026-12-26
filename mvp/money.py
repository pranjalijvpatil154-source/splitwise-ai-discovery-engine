"""Rupee parsing, Indian formatting and exact integer-paise allocation.

Money is never handled as a float. The LLM returns rupee amounts as strings
("1200", "450.50"); they are parsed with Decimal into integer paise here and
every split is allocated in paise with a deterministic remainder rule, so the
shares of an item always add up to the item exactly.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
from typing import Mapping, Sequence

# ₹1,00,00,000 (one crore) is the per-line ceiling. It is far above any normal
# shared expense and keeps arithmetic bounded.
MAX_ITEM_PAISE = 1_000_000_000
MAX_WEIGHT = Decimal("1000")

_CLEAN_RE = re.compile(
    r"^(?:₹|rs\.?|inr)?\s*(?P<num>\d[\d,]*(?:\.\d+)?)\s*(?P<mult>k|thousand|lakh|lac|l)?$",
    re.IGNORECASE,
)
_MULTIPLIERS = {"": 1, "k": 1000, "thousand": 1000, "lakh": 100000, "lac": 100000, "l": 100000}


def parse_money(value: object) -> int | None:
    """Parse a rupee amount into integer paise, or return None if not a valid amount.

    Accepts positive numbers (rupees) or strings such as "1200", "1,200",
    "₹1,200", "Rs 500/-", "450.50", "2k", "1.5k", "1 lakh". Zero, negative
    values, more than two decimal places and amounts above ₹1 crore are invalid.
    """
    if value is None or isinstance(value, bool):
        return None
    try:
        if isinstance(value, int):
            dec = Decimal(value)
        elif isinstance(value, float):
            if value != value or value in (float("inf"), float("-inf")):
                return None
            dec = Decimal(str(value))
        elif isinstance(value, str):
            text = value.strip().replace("\u00a0", "").replace(" ", "")
            text = re.sub(r"(?i)rupees?$", "", text)
            text = text.replace("/-", "").replace("/=", "")
            match = _CLEAN_RE.match(text)
            if not match:
                return None
            try:
                dec = Decimal(match.group("num").replace(",", ""))
            except InvalidOperation:
                return None
            dec = dec * _MULTIPLIERS[(match.group("mult") or "").lower()]
        else:
            return None
    except (InvalidOperation, ValueError, OverflowError):
        return None
    if not dec.is_finite() or dec <= 0:
        return None
    paise = dec * 100
    if paise != paise.to_integral_value():
        return None  # more than two decimal places
    result = int(paise)
    if result <= 0 or result > MAX_ITEM_PAISE:
        return None
    return result


def parse_weight(value: object) -> Decimal | None:
    """Parse a positive split weight (max 3 decimal places), or return None."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        text = str(value)
    elif isinstance(value, str):
        text = value.strip()
    else:
        return None
    if not text or len(text) > 12:
        return None
    try:
        weight = Decimal(text)
    except InvalidOperation:
        return None
    if not weight.is_finite() or weight <= 0 or weight > MAX_WEIGHT:
        return None
    scaled = weight * 1000
    if scaled != scaled.to_integral_value():
        return None  # at most 3 decimal places
    return weight


def _group_indian(digits: str) -> str:
    """Group an integer digit string the Indian way: 12,34,567."""
    if len(digits) <= 3:
        return digits
    last3 = digits[-3:]
    rest = digits[:-3]
    groups: list[str] = []
    while len(rest) > 2:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.insert(0, rest)
    return ",".join(groups + [last3])


def format_inr(paise: int) -> str:
    """₹1,20,000.50 style formatting of a non-negative paise amount."""
    paise = int(paise)
    sign = "-" if paise < 0 else ""
    paise = abs(paise)
    rupees, rem = divmod(paise, 100)
    return f"{sign}₹{_group_indian(str(rupees))}.{rem:02d}"


def format_plain(paise: int) -> str:
    """Plain decimal rupee string without symbol or commas: "1200.00"."""
    paise = int(paise)
    sign = "-" if paise < 0 else ""
    paise = abs(paise)
    rupees, rem = divmod(paise, 100)
    return f"{sign}{rupees}.{rem:02d}"


def format_signed_inr(paise: int) -> str:
    """+₹1,200.00 / -₹250.00 / ₹0.00 for balances."""
    if paise > 0:
        return "+" + format_inr(paise)
    if paise < 0:
        return "-" + format_inr(-paise)
    return format_inr(0)


def allocate_equal(paise: int, members: Sequence[str]) -> dict[str, int]:
    """Split ``paise`` equally. Leftover paise go to the earliest-listed members."""
    if paise < 0 or not members or len(set(members)) != len(members):
        raise ValueError("allocate_equal needs a non-negative amount and distinct members")
    base, remainder = divmod(paise, len(members))
    return {member: base + (1 if index < remainder else 0) for index, member in enumerate(members)}


def allocate_shares(paise: int, weights: Mapping[str, Decimal]) -> dict[str, int]:
    """Split ``paise`` in proportion to weights using largest-remainder rounding.

    Ties on the fractional part are broken by the order of ``weights`` (which
    the ledger sets to the extraction's member order), so the result is
    deterministic and always adds up to ``paise`` exactly.
    """
    if paise < 0 or not weights:
        raise ValueError("allocate_shares needs a non-negative amount and at least one weight")
    total = sum(weights.values(), Decimal(0))
    if total <= 0:
        raise ValueError("weights must add up to a positive number")
    keys = list(weights.keys())
    exact = {k: Decimal(paise) * weights[k] / total for k in keys}
    floors = {k: int(exact[k].to_integral_value(rounding=ROUND_FLOOR)) for k in keys}
    remainder = paise - sum(floors.values())
    order = sorted(range(len(keys)), key=lambda i: (-(exact[keys[i]] - floors[keys[i]]), i))
    result = dict(floors)
    for idx in order[:remainder]:
        result[keys[idx]] += 1
    return result
