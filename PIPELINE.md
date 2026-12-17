# The Insight Lake pipeline

A small medallion pipeline. It turns Herry Vo's GitHub data into `gold/github.json` and renders this profile's `README.md` from it. The [portfolio](https://herryvo06.github.io) no longer reads Gold: its activity section calls the public GitHub API live.

```
GitHub GraphQL API ──▶ BRONZE  bronze/<date>/contributions.json, repos.json, issues_bait.json
                        │  raw responses + fetch metadata, never edited
                        ▼
                      SILVER  silver/*.parquet (DuckDB)
                        │  contributions_daily(date, count)
                        │  repos(name, is_private, is_fork, stars)
                        │  repo_languages(repo, language, bytes)
                        │  bait_issues(number, title, state, labels, closed_at, url)
                        │  rules: UTC dates, dedupe, forks excluded from languages,
                        │         private repos → counts only (names dropped)
                        ▼
                      GOLD    gold/github.json (schema 9.3) + README.md
                              SQL: totals, streaks (gaps-and-islands), active days,
                              weekday & monthly, languages by size / by repo,
                              Tackle Box catches (closed issues labelled `caught`)
```

## Layers

- **Bronze** (`lake/bronze.py`): GraphQL on `user(login: "herryvo06")` for the contribution calendar, totals and owned repositories, plus REST `GET /repos/herryvo06/herryvo06/issues?labels=bait&state=all`. Responses are stored as returned, wrapped with `fetchedAt` and `source`. One folder per UTC day; folders older than 14 days are pruned.
- **Silver** (`lake/silver.py`, `sql/silver_*.sql`): DuckDB reads the bronze JSON and writes typed, deduped Parquet. Also writes `contribution_totals` (one row: commits, pull requests, issues, repos contributed to).
- **Gold** (`lake/gold.py`, `sql/gold_*.sql`): DuckDB SQL computes the metrics; `validate_gold` checks the result against schema 9.3 before anything is written.
- **README** (`lake/render_readme.py`, `templates/README.md.j2`): renders the profile from Gold only.
- **Streaks** (`lake/streaks.py`): pure functions, unit-tested and cross-checked against the SQL.

## Rules

- All dates are UTC. Weekday index 0 is Sunday.
- Duplicates are removed (overlapping calendar weeks, repeated issues).
- Forks are excluded from languages and stars. Language shares cover public, non-fork repos.
- Private repositories contribute counts only. Their names are blanked in Bronze at write time and never reach Silver or Gold, because this repository is public.
- Tackle Box catches are closed issues labelled `caught`. Issues labelled `spam` and pull requests are excluded. `open` counts open `bait` issues.
- A streak is current if it ends today or yesterday.

## Running it

```
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
GITHUB_TOKEN=... .venv/bin/python -m lake.run
```

Offline dry run on fixtures (writes nothing into the repo):

```
D=$(mktemp -d); mkdir -p $D/bronze/2026-11-29; cp tests/fixtures/*.json $D/bronze/2026-11-29/
.venv/bin/python -m lake.run --root $D --skip-fetch --today 2026-11-29
```

## Automation

`.github/workflows/pipeline.yml` runs daily at 06:00 UTC and on demand. It runs `pytest` first, then the pipeline, then commits `bronze/`, `silver/`, `gold/` and `README.md` as `chore(data): refresh lake YYYY-MM-DD`. If tests or schema validation fail, the job fails and the previous Gold stays.

The token is `secrets.LAKE_TOKEN` when set (a read-only fine-grained PAT, needed for private contribution counts), otherwise `secrets.GITHUB_TOKEN`.

## Tackle Box

Visitors open an issue with the `bait.yml` form (label `bait`). Herry answers with a comment, adds the label `caught` and closes the issue. The repository needs the labels `bait`, `caught` and `spam`.
