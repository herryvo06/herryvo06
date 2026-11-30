"""Gold: DuckDB SQL metrics -> gold/github.json (schema 9.3)."""
from __future__ import annotations

import json
from datetime import datetime, timezone

import duckdb

from lake.config import SCHEMA_VERSION, Config


def _run(con, cfg: Config, name: str):
    sql = (cfg.sql_dir / f"{name}.sql").read_text()
    params = {k: v for k, v in {"start": cfg.start.isoformat(), "today": cfg.today.isoformat()}.items()
              if f"${k}" in sql}
    return con.execute(sql, params)


def _streak(row) -> dict:
    if row is None:
        return {"days": 0, "start": None, "end": None}
    return {"days": int(row[0]), "start": row[1].isoformat(), "end": row[2].isoformat()}


def build_gold(con: duckdb.DuckDBPyConnection, cfg: Config, now: datetime | None = None) -> dict:
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    _run(con, cfg, "gold_calendar")

    cur = _run(con, cfg, "gold_totals")
    totals = dict(zip([d[0] for d in cur.description], cur.fetchone()))

    streak_rows = {r[0]: r[1:] for r in _run(con, cfg, "gold_streaks").fetchall()}
    active, total = _run(con, cfg, "gold_activity").fetchone()

    return {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "range": {"from": cfg.start.isoformat(), "to": cfg.today.isoformat()},
        "calendar": [{"date": d.isoformat(), "count": c}
                     for d, c in con.execute("SELECT date, count FROM calendar ORDER BY date").fetchall()],
        "totals": totals,
        "streaks": {"current": _streak(streak_rows.get("current")),
                    "longest": _streak(streak_rows.get("longest"))},
        "activeDays": {"active": active, "total": total},
        "weekday": [c for _, c in _run(con, cfg, "gold_weekday").fetchall()],
        "monthly": [{"month": m, "count": c} for m, c in _run(con, cfg, "gold_monthly").fetchall()],
        "languages": {
            "bySize": [{"name": n, "pct": float(p)} for n, p in _run(con, cfg, "gold_languages_by_size").fetchall()],
            "byRepo": [{"name": n, "pct": float(p)} for n, p in _run(con, cfg, "gold_languages_by_repo").fetchall()],
        },
        "tackleBox": {
            "catches": [{"title": t, "url": u, "answeredAt": a}
                        for t, u, a in _run(con, cfg, "gold_tacklebox_catches").fetchall()],
            "open": _run(con, cfg, "gold_tacklebox_open").fetchone()[0],
        },
    }


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _check_keys(obj, keys: list[str], where: str) -> None:
    if not isinstance(obj, dict) or list(obj.keys()) != keys:
        raise ValueError(f"{where}: expected keys {keys}, got {list(obj) if isinstance(obj, dict) else type(obj)}")


def _check_streak(s, where: str) -> None:
    _check_keys(s, ["days", "start", "end"], where)
    if not _is_int(s["days"]) or s["days"] < 0:
        raise ValueError(f"{where}.days must be a non-negative int")
    if (s["days"] == 0) != (s["start"] is None and s["end"] is None):
        raise ValueError(f"{where}: start/end must be null exactly when days is 0")


def validate_gold(g: dict) -> None:
    """Strict check against DESIGN.md 9.3; raises ValueError on any deviation."""
    _check_keys(g, ["schemaVersion", "generatedAt", "range", "calendar", "totals", "streaks",
                    "activeDays", "weekday", "monthly", "languages", "tackleBox"], "gold")
    if g["schemaVersion"] != 1:
        raise ValueError("schemaVersion must be 1")
    datetime.strptime(g["generatedAt"], "%Y-%m-%dT%H:%M:%SZ")
    _check_keys(g["range"], ["from", "to"], "range")
    for c in g["calendar"]:
        _check_keys(c, ["date", "count"], "calendar[]")
        datetime.strptime(c["date"], "%Y-%m-%d")
        if not _is_int(c["count"]) or c["count"] < 0:
            raise ValueError("calendar count must be a non-negative int")
    _check_keys(g["totals"], ["contributions", "commits", "pullRequests", "issues",
                              "reposContributedTo", "starsEarned"], "totals")
    if not all(_is_int(v) and v >= 0 for v in g["totals"].values()):
        raise ValueError("totals must be non-negative ints")
    _check_keys(g["streaks"], ["current", "longest"], "streaks")
    _check_streak(g["streaks"]["current"], "streaks.current")
    _check_streak(g["streaks"]["longest"], "streaks.longest")
    _check_keys(g["activeDays"], ["active", "total"], "activeDays")
    if not (_is_int(g["activeDays"]["active"]) and _is_int(g["activeDays"]["total"])):
        raise ValueError("activeDays must be ints")
    if len(g["weekday"]) != 7 or not all(_is_int(v) for v in g["weekday"]):
        raise ValueError("weekday must be 7 ints")
    for m in g["monthly"]:
        _check_keys(m, ["month", "count"], "monthly[]")
        datetime.strptime(m["month"], "%Y-%m")
    _check_keys(g["languages"], ["bySize", "byRepo"], "languages")
    for k in ("bySize", "byRepo"):
        for item in g["languages"][k]:
            _check_keys(item, ["name", "pct"], f"languages.{k}[]")
            if not isinstance(item["name"], str) or not isinstance(item["pct"], float):
                raise ValueError(f"languages.{k}[] types")
    _check_keys(g["tackleBox"], ["catches", "open"], "tackleBox")
    for c in g["tackleBox"]["catches"]:
        _check_keys(c, ["title", "url", "answeredAt"], "tackleBox.catches[]")
    if not _is_int(g["tackleBox"]["open"]):
        raise ValueError("tackleBox.open must be int")


def write_gold(g: dict, cfg: Config):
    validate_gold(g)
    cfg.gold_dir.mkdir(parents=True, exist_ok=True)
    path = cfg.gold_dir / "github.json"
    path.write_text(json.dumps(g, indent=2, ensure_ascii=False) + "\n")
    return path
