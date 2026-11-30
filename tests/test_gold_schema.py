import json
from datetime import datetime, timezone

import pytest

from lake.gold import build_gold, validate_gold, write_gold
from lake.silver import build_silver
from lake.streaks import current_streak, longest_streak

NOW = datetime(2026, 11, 29, 6, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def gold(cfg):
    con = build_silver(cfg)
    return build_gold(con, cfg, now=NOW)


def test_schema_valid_and_key_order_matches_design(gold):
    validate_gold(gold)
    assert list(gold) == ["schemaVersion", "generatedAt", "range", "calendar", "totals", "streaks",
                          "activeDays", "weekday", "monthly", "languages", "tackleBox"]
    assert gold["generatedAt"] == "2026-11-29T06:00:00Z"
    assert gold["range"] == {"from": "2026-01-01", "to": "2026-11-29"}


def test_validator_rejects_deviations(gold):
    bad = json.loads(json.dumps(gold))
    bad["totals"].pop("starsEarned")
    with pytest.raises(ValueError):
        validate_gold(bad)
    bad = json.loads(json.dumps(gold))
    bad["weekday"] = [0] * 6
    with pytest.raises(ValueError):
        validate_gold(bad)


def test_calendar_is_zero_filled_full_range(gold):
    assert len(gold["calendar"]) == 333          # 2026-01-01 .. 2026-11-29
    assert gold["activeDays"]["total"] == 333
    assert sum(c["count"] for c in gold["calendar"]) == gold["totals"]["contributions"]
    assert sum(gold["weekday"]) == gold["totals"]["contributions"]
    assert sum(m["count"] for m in gold["monthly"]) == gold["totals"]["contributions"]


def test_streaks_match_pure_python(gold):
    from datetime import date
    cal = [(date.fromisoformat(c["date"]), c["count"]) for c in gold["calendar"]]
    assert gold["streaks"]["longest"] == longest_streak(cal)
    assert gold["streaks"]["current"] == current_streak(cal, date(2026, 11, 29))
    assert gold["streaks"]["current"]["end"] == "2026-11-29"


def test_totals_and_languages(gold):
    t = gold["totals"]
    assert (t["commits"], t["pullRequests"], t["issues"], t["reposContributedTo"]) == (38, 4, 3, 5)
    assert t["starsEarned"] == 4                  # fork's 40 stars excluded
    by_size = gold["languages"]["bySize"]
    assert by_size[0]["name"] == "TypeScript"
    assert abs(sum(i["pct"] for i in by_size) - 100) < 0.5
    py = next(i for i in gold["languages"]["byRepo"] if i["name"] == "Python")
    assert py["pct"] == 66.7                      # 2 of 3 public non-fork repos


def test_tackle_box_rules(gold):
    tb = gold["tackleBox"]
    assert [c["url"].rsplit("/", 1)[1] for c in tb["catches"]] == ["1", "6"]  # newest first
    assert tb["catches"][1]["answeredAt"] == "2026-11-04T23:15:00Z"
    assert tb["open"] == 1                        # PR #7 and duplicate #2 not double counted


def test_no_private_repo_names_in_gold(gold):
    assert "secret-project" not in json.dumps(gold)


def test_write_gold(cfg, gold):
    path = write_gold(gold, cfg)
    assert json.loads(path.read_text()) == gold
