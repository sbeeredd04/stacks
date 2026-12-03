#!/usr/bin/env python3
"""Refresh repo_facts (stars, last commit, archived) of entries from the GitHub REST API.

    python3 scripts/refresh.py                       # every entries/*.yaml with a github.com repo
    python3 scripts/refresh.py --dry-run entries/gstack.yaml
    python3 scripts/refresh.py --as-of 2026-12-03    # the `checked` date to write (default: today)

Only the `repo_facts:` block of an entry is rewritten, as text, so comments and every other line
stay byte-identical. The token comes from GITHUB_TOKEN or GH_TOKEN in the environment and is never
printed or written. A repo that errors leaves its file untouched and makes the exit code 1.
Entries with a non-GitHub `repo` are skipped. Stdlib plus PyYAML only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledgerlib as lib  # noqa: E402

BLOCK = re.compile(r"^repo_facts:[ \t]*\n(?:[ \t]+\S.*\n)*", re.MULTILINE)
SAFE = re.compile(r"^[A-Za-z0-9._/-]+$")


class ApiError(Exception):
    pass


def api_get(base: str, route: str, token: str | None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "stacks-ledger-refresh"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(base.rstrip("/") + route, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (api base is an argument)
            return json.load(resp)
    except urllib.error.HTTPError as err:
        raise ApiError(f"HTTP {err.code} for {route.split('?')[0]}") from None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
        raise ApiError(f"{type(err).__name__} for {route.split('?')[0]}") from None


def fetch_facts(slug: str, path: str | None, base: str, token: str | None, today: str) -> dict:
    repo = api_get(base, f"/repos/{slug}", token)
    branch = repo["default_branch"]
    query = {"per_page": "1", "sha": branch}
    if path:
        query["path"] = path
    commits = api_get(base, f"/repos/{slug}/commits?{urllib.parse.urlencode(query)}", token)
    if not commits:
        raise ApiError(f"no commits found for {slug}" + (f" at path {path}" if path else ""))
    return {
        "stars": repo["stargazers_count"], "archived": bool(repo["archived"]), "branch": branch,
        "date": commits[0]["commit"]["committer"]["date"][:10], "checked": today,
        "stars_scope": "parent-repo" if path else "repo", "commit_scope": "path" if path else "default-branch",
    }


def scalar(text: str) -> str:
    return text if SAFE.match(text) else json.dumps(text)


def render_block(f: dict, old_block: str) -> str:
    lines = [
        "repo_facts:",
        f"  stars: {{value: {f['stars']}, checked: {f['checked']}, scope: {f['stars_scope']}}}",
        f"  last_commit: {{date: {f['date']}, branch: {scalar(f['branch'])}, checked: {f['checked']}, scope: {f['commit_scope']}}}",
        f"  archived: {'true' if f['archived'] else 'false'}",
    ]
    keep = re.search(r"^  latest_release:.*\n(?:    .*\n)*", old_block, re.MULTILINE)
    text = "\n".join(lines) + "\n"
    return text + (keep.group(0) if keep else "")


def refresh_file(path: Path, base: str, token: str | None, today: str, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")
    data = lib.load_yaml(path)
    slug = lib.github_slug(data.get("repo"))
    if not slug:
        return "skip (no github.com repo)"
    match = BLOCK.search(text)
    if not match:
        raise ApiError("no repo_facts block found")
    facts = fetch_facts(slug, data.get("path"), base, token, today)
    new = text[: match.start()] + render_block(facts, match.group(0)) + text[match.end():]
    if new == text:
        return f"unchanged ({slug}: {facts['stars']} stars)"
    if not dry_run:
        path.write_text(new, encoding="utf-8")
    return f"{'would update' if dry_run else 'updated'} ({slug}: {facts['stars']} stars, last commit {facts['date']})"


def collect(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for item in paths or [str(lib.ENTRIES_DIR)]:
        p = Path(item)
        out += lib.entry_files(p) if p.is_dir() else [p]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*", help="entry files or directories (default: entries/)")
    ap.add_argument("--api-base", default="https://api.github.com")
    ap.add_argument("--as-of", default=dt.date.today().isoformat(), help="the `checked` date to write")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    dt.date.fromisoformat(args.as_of)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None
    failed = 0
    for path in collect(args.paths):
        try:
            print(f"{path.name}: {refresh_file(path, args.api_base, token, args.as_of, args.dry_run)}")
        except ApiError as err:
            failed += 1
            slug = lib.github_slug(lib.load_yaml(path).get("repo")) or path.name
            print(f"{path.name}: ERROR {slug}: {err}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
