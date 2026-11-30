"""Configuration: username, date range (UTC), paths."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

USERNAME = "herryvo06"
PROFILE_REPO = "herryvo06/herryvo06"
START_DATE = date(2026, 1, 1)
BRONZE_KEEP_DAYS = 14
SCHEMA_VERSION = 1

PACKAGE_ROOT = Path(__file__).resolve().parent.parent  # sql/ and templates/ live here


def utc_today() -> date:
    return datetime.now(timezone.utc).date()


def get_token() -> str | None:
    """Token comes from the environment only; it is never written to disk."""
    return os.environ.get("GITHUB_TOKEN") or None


@dataclass(frozen=True)
class Config:
    root: Path = PACKAGE_ROOT          # where bronze/ silver/ gold/ README.md are written
    today: date = None                 # type: ignore[assignment]
    start: date = START_DATE

    def __post_init__(self) -> None:
        if self.today is None:
            object.__setattr__(self, "today", utc_today())

    @property
    def sql_dir(self) -> Path:
        return PACKAGE_ROOT / "sql"

    @property
    def template_dir(self) -> Path:
        return PACKAGE_ROOT / "templates"

    @property
    def bronze_dir(self) -> Path:
        return self.root / "bronze"

    @property
    def bronze_today(self) -> Path:
        return self.bronze_dir / self.today.isoformat()

    @property
    def silver_dir(self) -> Path:
        return self.root / "silver"

    @property
    def gold_dir(self) -> Path:
        return self.root / "gold"
