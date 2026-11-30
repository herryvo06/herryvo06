"""Bronze: GitHub GraphQL + REST -> bronze/YYYY-MM-DD/*.json.

Each file wraps the raw response with fetch metadata. Responses are stored untouched except
for one privacy rule: the names of private repositories are blanked at write time, because
bronze is committed to a public repository.
"""
from __future__ import annotations

import json
import shutil
from datetime import date, datetime, timezone
from pathlib import Path

import requests

from lake.config import PROFILE_REPO, USERNAME, Config

GRAPHQL_URL = "https://api.github.com/graphql"
REST_URL = f"https://api.github.com/repos/{PROFILE_REPO}/issues"

CONTRIBUTIONS_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    login
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}
"""

REPOS_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, first: 100) {
      nodes {
        name isPrivate isFork stargazerCount
        languages(first: 10) { edges { size node { name } } }
      }
    }
  }
}
"""


def _headers(token: str | None) -> dict:
    h = {"Accept": "application/vnd.github+json", "User-Agent": "herryvo06-lake"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _graphql(query: str, variables: dict, token: str | None) -> dict:
    r = requests.post(GRAPHQL_URL, json={"query": query, "variables": variables},
                      headers=_headers(token), timeout=30)
    r.raise_for_status()
    body = r.json()
    if body.get("errors"):
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    return body


def _rest_issues(token: str | None) -> list[dict]:
    out: list[dict] = []
    page = 1
    while True:
        r = requests.get(REST_URL, params={"labels": "bait", "state": "all", "per_page": 100, "page": page},
                         headers=_headers(token), timeout=30)
        r.raise_for_status()
        batch = r.json()
        out.extend(batch)
        if len(batch) < 100:
            return out
        page += 1


def redact_private(repos_response: dict) -> dict:
    """Blank private repo names so they never reach the public repository."""
    for node in repos_response["data"]["user"]["repositories"]["nodes"]:
        if node.get("isPrivate"):
            node["name"] = None
    return repos_response


def _wrap(source: str, response) -> dict:
    return {"fetchedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source": source, "response": response}


def _write(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def fetch_bronze(cfg: Config, token: str | None) -> Path:
    out = cfg.bronze_today
    out.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    contributions = _graphql(CONTRIBUTIONS_QUERY, {
        "login": USERNAME,
        "from": f"{cfg.start.isoformat()}T00:00:00Z",
        "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }, token)
    repos = redact_private(_graphql(REPOS_QUERY, {"login": USERNAME}, token))
    issues = _rest_issues(token)
    _write(out / "contributions.json", _wrap("github-graphql", contributions))
    _write(out / "repos.json", _wrap("github-graphql", repos))
    _write(out / "issues_bait.json", _wrap("github-rest", issues))
    return out


def prune_bronze(cfg: Config, keep_days: int) -> list[Path]:
    """Delete bronze/<date> folders older than keep_days. Returns removed paths."""
    removed: list[Path] = []
    if not cfg.bronze_dir.exists():
        return removed
    for d in sorted(cfg.bronze_dir.iterdir()):
        try:
            day = date.fromisoformat(d.name)
        except ValueError:
            continue
        if d.is_dir() and (cfg.today - day).days > keep_days:
            shutil.rmtree(d)
            removed.append(d)
    return removed
