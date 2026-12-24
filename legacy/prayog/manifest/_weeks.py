"""Weeks: the PM's appetite and every lane's best-effort estimate — total weeks and an ISO calendar-week range.

A missing estimate is never refused (it reads "not estimated"); only a value that is present and malformed is:
whole weeks of at least 1, ISO weeks written YYYY-Www that exist in their year, a range written start–end (an en
dash or a hyphen) whose end is not before its start. A mismatch between the appetite and an estimate is never
checked here or anywhere.
"""
from __future__ import annotations

import datetime
import re

__all__ = ['NOT_ESTIMATED', 'weeks_problem', 'iso_week', 'week_range', 'estimate_problems', 'estimate_text']


NOT_ESTIMATED = "not estimated"

ISO_WEEK = re.compile(r"^(\d\d\d\d)-W(\d\d)$")  # a calendar week, not an id
WEEK_RANGE = re.compile(r"^\s*(\S+?)\s*[–-]\s*(\d\d\d\d-W\S*)\s*$")


def weeks_problem(value, what: str) -> str:
    """'' when value is whole weeks (an integer of at least 1); else why not, as a malformed-weeks refusal."""
    if isinstance(value, int) and not isinstance(value, bool) and value >= 1:
        return ""
    return f"malformed-weeks: {what} is {value!r}, not whole weeks (an integer of at least 1)"


def iso_week(text) -> tuple[int, int] | None:
    """(year, week) for an ISO week written YYYY-Www that exists in its year (W53 only in a 53-week year); else None."""
    m = ISO_WEEK.match(str(text).strip()) if isinstance(text, str) else None
    if not m:
        return None
    year, week = int(m.group(1)), int(m.group(2))
    try:
        datetime.date.fromisocalendar(year, week, 1)
    except ValueError:
        return None
    return year, week


def week_range(text) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """(start, end) ISO weeks for a range written start–end (en dash or hyphen) with end not before start; else None."""
    m = WEEK_RANGE.match(text) if isinstance(text, str) else None
    if not m:
        return None
    start, end = iso_week(m.group(1)), iso_week(m.group(2))
    return (start, end) if start and end and start <= end else None


def estimate_problems(est, what: str) -> list[str]:
    """Refusals for a best-effort estimate {weeks?, calendar?}: none when it is absent or a part is absent; a
    malformed-weeks refusal for each part that is present and malformed."""
    if est is None:
        return []
    if not isinstance(est, dict) or set(est) - {"weeks", "calendar"}:
        return [f"malformed-weeks: {what} is {est!r}, not an estimate {{weeks, calendar}} (each part optional)"]
    errs = []
    if est.get("weeks") is not None and (p := weeks_problem(est["weeks"], f"{what}.weeks")):
        errs.append(p)
    if est.get("calendar") is not None and week_range(est["calendar"]) is None:
        errs.append(f"malformed-weeks: {what}.calendar is {est['calendar']!r}, not an ISO week range written "
                    f"start–end (e.g. 2027-W05–2027-W12), each week existing in its year, end not before start")
    return errs


def estimate_text(est) -> str:
    """An estimate as one line: '8 wk (2027-W05–2027-W12)', either part alone, or 'not estimated'."""
    est = est if isinstance(est, dict) else {}
    weeks = est.get("weeks") if not weeks_problem(est.get("weeks"), "") else None
    span = week_range(est.get("calendar"))
    cal = f"{span[0][0]}-W{span[0][1]:02d}–{span[1][0]}-W{span[1][1]:02d}" if span else ""
    if weeks and cal:
        return f"{weeks} wk ({cal})"
    return f"{weeks} wk" if weeks else cal or NOT_ESTIMATED
