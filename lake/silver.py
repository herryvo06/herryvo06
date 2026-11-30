"""Silver: bronze JSON -> typed, deduped Parquet tables, cleaned with DuckDB SQL."""
from __future__ import annotations

from pathlib import Path

import duckdb

from lake.config import Config

TABLES = ["contributions_daily", "contribution_totals", "repos", "repo_languages", "bait_issues"]

_RAW = {
    "raw_contributions": "contributions.json",
    "raw_repos": "repos.json",
    "raw_issues": "issues_bait.json",
}
_SQL = [
    "silver_contributions_daily.sql",
    "silver_contribution_totals.sql",
    "silver_repos.sql",
    "silver_repo_languages.sql",
    "silver_bait_issues.sql",
]


def _quote(path: Path) -> str:
    return "'" + str(path).replace("'", "''") + "'"


def build_silver(cfg: Config, bronze_dir: Path | None = None) -> duckdb.DuckDBPyConnection:
    """Run silver SQL over a bronze directory, write Parquet, return the connection."""
    bronze_dir = bronze_dir or cfg.bronze_today
    con = duckdb.connect(":memory:")
    con.execute("SET TimeZone='UTC'")
    for view, filename in _RAW.items():
        con.execute(
            f"CREATE TEMP VIEW {view} AS SELECT * FROM read_json_auto({_quote(bronze_dir / filename)})"
        )
    params = {"start": cfg.start.isoformat(), "today": cfg.today.isoformat()}
    for name in _SQL:
        sql = (cfg.sql_dir / name).read_text()
        used = {k: v for k, v in params.items() if f"${k}" in sql}
        con.execute(sql, used)
    cfg.silver_dir.mkdir(parents=True, exist_ok=True)
    for table in TABLES:
        out = cfg.silver_dir / f"{table}.parquet"
        con.execute(f"COPY {table} TO {_quote(out)} (FORMAT PARQUET)")
    return con
