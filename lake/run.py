"""Orchestrate bronze -> silver -> gold -> year card + README.

    python -m lake.run                       # real run (needs GITHUB_TOKEN)
    python -m lake.run --root /tmp/x --skip-fetch --today 2026-11-29   # offline dry run
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from lake.bronze import fetch_bronze, prune_bronze
from lake.config import BRONZE_KEEP_DAYS, Config, get_token
from lake.gold import build_gold, write_gold
from lake.render_card import render_card
from lake.render_readme import render_readme
from lake.silver import build_silver


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, help="output root (default: repo root)")
    ap.add_argument("--today", type=date.fromisoformat, help="UTC date override (YYYY-MM-DD)")
    ap.add_argument("--skip-fetch", action="store_true",
                    help="use existing bronze/<today>/ instead of calling the GitHub API")
    args = ap.parse_args(argv)

    kwargs = {k: v for k, v in {"root": args.root, "today": args.today}.items() if v is not None}
    cfg = Config(**kwargs)

    if args.skip_fetch:
        if not cfg.bronze_today.exists():
            print(f"bronze: {cfg.bronze_today} not found", file=sys.stderr)
            return 1
        print(f"bronze: using existing {cfg.bronze_today}")
    else:
        token = get_token()
        if not token:
            print("bronze: GITHUB_TOKEN is not set", file=sys.stderr)
            return 1
        print(f"bronze: wrote {fetch_bronze(cfg, token)}")

    con = build_silver(cfg)
    print(f"silver: wrote {cfg.silver_dir}")
    gold = build_gold(con, cfg)
    print(f"gold:   wrote {write_gold(gold, cfg)}")
    print(f"card:   wrote {render_card(gold, cfg)}")
    print(f"readme: wrote {render_readme(gold, cfg)}")
    removed = prune_bronze(cfg, BRONZE_KEEP_DAYS)
    print(f"bronze: pruned {len(removed)} old folder(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
