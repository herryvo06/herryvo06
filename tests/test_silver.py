from datetime import date, datetime

import duckdb

from lake.silver import TABLES, build_silver


def test_writes_all_parquet_tables(cfg):
    build_silver(cfg)
    for t in TABLES:
        assert (cfg.silver_dir / f"{t}.parquet").exists()


def test_contributions_deduped_and_in_range(cfg):
    con = build_silver(cfg)
    rows = con.execute("SELECT date, count FROM contributions_daily ORDER BY date").fetchall()
    dates = [r[0] for r in rows]
    assert len(dates) == len(set(dates))                 # deduped (duplicated week)
    assert min(dates) >= date(2026, 1, 1)                # Dec 2025 days dropped
    assert max(dates) == date(2026, 11, 29)
    assert dict(rows)[date(2026, 11, 29)] == 2


def test_private_repo_names_never_in_silver(cfg):
    con = build_silver(cfg)
    assert con.execute("SELECT count(*) FROM repos WHERE is_private").fetchone()[0] == 2
    assert con.execute("SELECT count(name) FROM repos WHERE is_private").fetchone()[0] == 0
    assert con.execute("SELECT count(*) FROM repos").fetchone()[0] == 6   # duplicate public repo deduped
    for t in TABLES:
        blob = duckdb.sql(f"SELECT * FROM '{cfg.silver_dir}/{t}.parquet'").fetchall()
        assert "secret-project" not in str(blob) and "private-notes" not in str(blob)


def test_forks_and_private_excluded_from_languages(cfg):
    con = build_silver(cfg)
    langs = {r[0] for r in con.execute("SELECT DISTINCT language FROM repo_languages").fetchall()}
    assert "JavaScript" not in langs   # only in the fork
    assert "Rust" not in langs         # only in the private repo
    assert {"Python", "TypeScript", "SQL"} <= langs


def test_bait_issues_drop_prs_dedupe_and_utc(cfg):
    con = build_silver(cfg)
    nums = [r[0] for r in con.execute("SELECT number FROM bait_issues ORDER BY number").fetchall()]
    assert nums == [1, 2, 3, 4, 5, 6]                     # PR #7 dropped, #2 deduped
    closed6 = con.execute("SELECT closed_at FROM bait_issues WHERE number = 6").fetchone()[0]
    assert closed6 == datetime(2026, 11, 4, 23, 15)       # +02:00 converted to UTC


def test_totals(cfg):
    con = build_silver(cfg)
    assert con.execute("SELECT commits, pull_requests, issues, repos_contributed_to "
                       "FROM contribution_totals").fetchone() == (38, 4, 3, 5)


def test_empty_tackle_box_builds(cfg):
    # The real Tackle Box starts empty: read_json_auto cannot infer labels from [].
    (cfg.bronze_today / "issues_bait.json").write_text('{"fetchedAt": "2026-11-29T06:00:00Z", "source": "rest", "response": []}')
    con = build_silver(cfg)
    assert con.execute("SELECT count(*) FROM bait_issues").fetchone()[0] == 0
