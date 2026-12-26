"""Small shared helpers (stdlib only)."""

from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def json_loads(value: Any, default: Any = None) -> Any:
    if value is None or value == "":
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return default


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="replace")).hexdigest()


def author_key(platform: str, author: str | None) -> str:
    """Irreversibly key an author so raw handles are never stored or displayed."""
    raw = (author or "").strip().lower()
    if not raw:
        return ""
    return "a_" + hashlib.sha256(f"{platform.strip().lower()}::{raw}".encode("utf-8")).hexdigest()[:16]


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    value = html.unescape(value)
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def norm_text(value: str | None) -> str:
    """Normalise for quote containment and matching; original text is always stored separately."""
    value = clean_text(value).lower()
    value = value.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    value = value.replace("\u2014", "-").replace("\u2013", "-").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", value).strip()


def contains_quote(source: str, quote: str) -> bool:
    if not quote:
        return False
    return norm_text(quote) in norm_text(source)


def truncate(value: str, limit: int = 240) -> str:
    value = (value or "").strip()
    if len(value) <= limit:
        return value
    cut = value[: limit - 1].rsplit(" ", 1)[0]
    return (cut or value[: limit - 1]) + "…"


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def pct(part: float, whole: float) -> float:
    return round((part / whole) * 100, 1) if whole else 0.0


def unique_in_order(items):
    seen = set()
    out = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
