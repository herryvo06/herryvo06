"""Pure streak functions (unit-tested). Dates are UTC calendar days."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable, TypedDict


class Streak(TypedDict):
    days: int
    start: str | None
    end: str | None


def _empty() -> Streak:
    return {"days": 0, "start": None, "end": None}


def _islands(active: Iterable[date]) -> list[tuple[date, date]]:
    days = sorted(set(active))
    islands: list[tuple[date, date]] = []
    for d in days:
        if islands and d - islands[-1][1] == timedelta(days=1):
            islands[-1] = (islands[-1][0], d)
        else:
            islands.append((d, d))
    return islands


def _to_streak(island: tuple[date, date]) -> Streak:
    start, end = island
    return {"days": (end - start).days + 1, "start": start.isoformat(), "end": end.isoformat()}


def longest_streak(calendar: Iterable[tuple[date, int]]) -> Streak:
    """Longest run of consecutive days with count > 0 (earliest wins ties)."""
    islands = _islands(d for d, c in calendar if c > 0)
    if not islands:
        return _empty()
    best = max(islands, key=lambda i: ((i[1] - i[0]).days, -i[0].toordinal()))
    return _to_streak(best)


def current_streak(calendar: Iterable[tuple[date, int]], today: date) -> Streak:
    """Run ending today, or yesterday (today may not have happened yet)."""
    islands = _islands(d for d, c in calendar if c > 0 and d <= today)
    if not islands:
        return _empty()
    last = islands[-1]
    if (today - last[1]).days > 1:
        return _empty()
    return _to_streak(last)
