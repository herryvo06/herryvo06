from datetime import date

from lake.streaks import current_streak, longest_streak

D = date


def cal(*pairs):
    return [(D.fromisoformat(d), c) for d, c in pairs]


def test_empty_calendar():
    assert longest_streak([]) == {"days": 0, "start": None, "end": None}
    assert current_streak([], D(2026, 3, 1)) == {"days": 0, "start": None, "end": None}


def test_longest_picks_longest_island_and_earliest_on_tie():
    c = cal(("2026-01-01", 1), ("2026-01-02", 2), ("2026-01-03", 0),
            ("2026-01-04", 1), ("2026-01-05", 1), ("2026-01-06", 1),
            ("2026-01-07", 0), ("2026-01-08", 1), ("2026-01-09", 1), ("2026-01-10", 1))
    assert longest_streak(c) == {"days": 3, "start": "2026-01-04", "end": "2026-01-06"}


def test_current_alive_if_ends_yesterday():
    c = cal(("2026-03-01", 1), ("2026-03-02", 1), ("2026-03-03", 1))
    assert current_streak(c, D(2026, 3, 4)) == {"days": 3, "start": "2026-03-01", "end": "2026-03-03"}


def test_current_alive_if_ends_today():
    c = cal(("2026-03-03", 1), ("2026-03-04", 5))
    assert current_streak(c, D(2026, 3, 4))["days"] == 2


def test_current_broken_after_a_gap_day():
    c = cal(("2026-03-01", 1), ("2026-03-02", 1))
    assert current_streak(c, D(2026, 3, 4)) == {"days": 0, "start": None, "end": None}


def test_unsorted_and_duplicate_days_are_handled():
    c = cal(("2026-03-02", 1), ("2026-03-01", 1), ("2026-03-02", 1))
    assert longest_streak(c)["days"] == 2
