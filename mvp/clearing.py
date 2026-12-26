"""Clearing norms → a "clear by" date.

The research found that groups judge "late" against their own clearing norm
(weekly, month-end, salary day, end of trip), not a universal 7-day deadline.
ClearBy therefore asks for the group's norm and derives a date from it. The
7-day research yardstick is shown as context only; it is never imposed.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))

_WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

NORMS = [
    {
        "key": "none",
        "label": "No norm yet — just show balances",
        "hint": "Use this when the group has no agreed clearing point.",
    },
    {
        "key": "same_day",
        "label": "Same day",
        "hint": "Groups that settle on the spot, or before the day ends.",
    },
    {
        "key": "this_week",
        "label": "This week (by Sunday)",
        "hint": "Weekly clearing — e.g. a shared house that settles at week end.",
    },
    {
        "key": "within_7",
        "label": "Within 7 days of today",
        "hint": "A one-week checkpoint after the note.",
    },
    {
        "key": "month_end",
        "label": "Month-end",
        "hint": "Groups that clear everything at the end of the month.",
    },
    {
        "key": "salary_day",
        "label": "Salary day (1st of the month)",
        "hint": "Groups that settle when the next salary arrives (on the 1st).",
    },
    {
        "key": "custom",
        "label": "A specific date (e.g. end of trip)",
        "hint": "Pick the date the group expects to clear up.",
    },
]
NORM_KEYS = [n["key"] for n in NORMS]
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ClearingError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def today_ist(now: datetime | None = None) -> date:
    """Today's date in India Standard Time (UTC+5:30)."""
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return now.astimezone(IST).date()


def display_date(day: date) -> str:
    """'Sun, 27 Dec 2026' without relying on locale settings."""
    return f"{_WEEKDAYS[day.weekday()]}, {day.day} {_MONTHS[day.month - 1]} {day.year}"


def _add_month(day: date) -> date:
    if day.month == 12:
        return date(day.year + 1, 1, 1)
    return date(day.year, day.month + 1, 1)


def _month_end(day: date) -> date:
    return date(day.year, day.month, calendar.monthrange(day.year, day.month)[1])


def compute_clearing(norm: object, today: date, custom_date: object = None) -> dict:
    """Work out the clear-by date for ``norm`` relative to ``today``.

    Raises ClearingError with a user-facing message for unknown norms or
    invalid custom dates.
    """
    key = str(norm or "none").strip().lower()
    if key not in NORM_KEYS:
        raise ClearingError(
            "bad_clearing_norm",
            "Choose one of the clearing norms offered in the form (for example 'this_week' or 'month_end').",
        )
    norm_info = next(n for n in NORMS if n["key"] == key)
    target: date | None = None
    extra = ""

    if key == "same_day":
        target = today
    elif key == "this_week":
        target = today + timedelta(days=(6 - today.weekday()) % 7)
    elif key == "within_7":
        target = today + timedelta(days=7)
    elif key == "month_end":
        target = _month_end(today)
    elif key == "salary_day":
        target = today if today.day == 1 else _add_month(today)
    elif key == "custom":
        raw = str(custom_date or "").strip()
        if not raw:
            raise ClearingError("bad_clearing_date", "Pick the date your group expects to clear up (YYYY-MM-DD).")
        if not _DATE_RE.match(raw):
            raise ClearingError("bad_clearing_date", "Use a date in the form YYYY-MM-DD, for example 2027-01-05.")
        try:
            target = date.fromisoformat(raw)
        except ValueError:
            raise ClearingError("bad_clearing_date", "That date does not exist. Pick a real calendar date (YYYY-MM-DD).") from None
        earliest = today
        latest = today + timedelta(days=366)
        if target < earliest:
            raise ClearingError("bad_clearing_date", "Pick a date from today onwards — clearing dates cannot be in the past.")
        if target > latest:
            raise ClearingError("bad_clearing_date", "Pick a date within the next 12 months.")
        extra = "Your group's chosen date."

    result: dict = {
        "norm": key,
        "norm_label": norm_info["label"],
        "norm_hint": norm_info["hint"],
        "today": today.isoformat(),
        "today_display": display_date(today),
        "date": None,
        "date_display": "",
        "days": None,
        "within_7_days": None,
        "headline": "",
        "explanation": "",
        "note": "",
        "beyond_7_days": False,
    }

    if target is None:
        result["headline"] = "No clearing norm selected"
        result["explanation"] = (
            "Pick your group's usual clearing point (same day, this week, month-end, salary day, or a date) "
            "to get a \"clear by\" date on the card."
        )
        result["note"] = "ClearBy shows balances only when no norm is chosen."
        return result

    days = (target - today).days
    within_7 = 0 <= days <= 7
    if days == 0:
        when = "today"
        in_days = "today"
    elif days == 1:
        when = display_date(target)
        in_days = "in 1 day"
    else:
        when = display_date(target)
        in_days = f"in {days} days"

    result.update(
        {
            "date": target.isoformat(),
            "date_display": display_date(target),
            "days": days,
            "within_7_days": within_7,
            "headline": f"Clear by {when} — {in_days}",
            "explanation": f"Group norm: {norm_info['label']}. {extra}".strip(),
            "beyond_7_days": days > 7,
        }
    )
    if within_7:
        result["note"] = "This date is within 7 days of today."
    else:
        result["note"] = (
            f"By your group's norm this is {days} days away. The 7-day mark is only the study's yardstick, "
            "not a deadline ClearBy imposes."
        )
    return result
