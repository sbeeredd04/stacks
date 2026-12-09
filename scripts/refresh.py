#!/usr/bin/env python3
"""Refresh repo_facts (stars, last commit, archived) of entries from the GitHub REST API.

    python3 scripts/refresh.py                       # every entries/*.yaml with a github.com repo
    python3 scripts/refresh.py --dry-run entries/gstack.yaml
    python3 scripts/refresh.py --as-of 2026-12-03    # the `checked` date to write (default: today in Los Angeles)

Only the `repo_facts:` block of an entry is rewritten, as text, so comments and every other line
stay byte-identical. The block is merged, not replaced: the refreshed fields (stars value, last
commit date and branch, archived, the checked dates and scopes) change, while every other field in
it, such as a last_commit `note` or `latest_release`, is kept. Dates are America/Los_Angeles dates
(the commit's UTC timestamp is converted; the default --as-of is today in Los Angeles). After the
rewrite the file is parsed again: if anything outside repo_facts changed, in particular a `take`
(by: sri or anyone else), the refresh stops with an error and the file is left untouched. The token comes from GITHUB_TOKEN or GH_TOKEN in the environment and is never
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
from zoneinfo import ZoneInfo

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledgerlib as lib  # noqa: E402

PT = ZoneInfo("America/Los_Angeles")
BLOCK = re.compile(r"^repo_facts:[ \t]*\n(?:[ \t]+\S.*\n)*", re.MULTILINE)
SAFE = re.compile(r"^[A-Za-z0-9._/-]+$")


class ApiError(Exception):
    pass


class GuardError(ApiError):
    """The refresh would have changed something it must never touch (a take, or any non-repo_facts key)."""


def pt_date(timestamp: str) -> str:
    """The America/Los_Angeles calendar date of a GitHub ISO timestamp (UTC, `...Z` or with an offset)."""
    when = dt.datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if when.tzinfo is None:
        when = when.replace(tzinfo=dt.timezone.utc)
    return when.astimezone(PT).date().isoformat()


def today_pt() -> str:
    return dt.datetime.now(PT).date().isoformat()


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
        "date": pt_date(commits[0]["commit"]["committer"]["date"]), "checked": today,
        "stars_scope": "parent-repo" if path else "repo", "commit_scope": "path" if path else "default-branch",
    }


def scalar(text: str) -> str:
    return text if SAFE.match(text) else json.dumps(text)


def _value(v) -> str:
    if isinstance(v, str):
        return v if SAFE.match(v) else json.dumps(v, ensure_ascii=False)
    return json.dumps(v, ensure_ascii=False)


def _mapping(name: str, base: list[tuple[str, str]], extra: dict) -> str:
    """`name: {a: 1, b: 2}` when there are no extra keys; a block mapping when there are (e.g. a note)."""
    if not extra:
        return f"  {name}: {{" + ", ".join(f"{k}: {v}" for k, v in base) + "}\n"
    lines = [f"  {name}:"] + [f"    {k}: {v}" for k, v in base]
    lines += [f"    {k}: {_value(v)}" for k, v in extra.items()]
    return "\n".join(lines) + "\n"


def _old_facts(old_block: str) -> dict:
    try:
        data = yaml.load(old_block, Loader=lib._TextDateLoader)  # noqa: S506 (safe subclass)
    except yaml.YAMLError:
        return {}
    facts = data.get("repo_facts") if isinstance(data, dict) else None
    return facts if isinstance(facts, dict) else {}


def render_block(f: dict, old_block: str) -> str:
    """Merge the fresh facts into the old block. Refreshed fields change; everything else is kept."""
    old = _old_facts(old_block)
    old_stars = old.get("stars") if isinstance(old.get("stars"), dict) else {}
    old_commit = old.get("last_commit") if isinstance(old.get("last_commit"), dict) else {}
    stars_extra = {k: v for k, v in old_stars.items() if k not in ("value", "checked", "scope")}
    commit_extra = {k: v for k, v in old_commit.items() if k not in ("date", "branch", "checked", "scope")}
    text = "repo_facts:\n"
    text += _mapping("stars", [("value", str(f["stars"])), ("checked", f["checked"]), ("scope", f["stars_scope"])],
                     stars_extra)
    text += _mapping("last_commit", [("date", f["date"]), ("branch", scalar(f["branch"])), ("checked", f["checked"]),
                                     ("scope", f["commit_scope"])], commit_extra)
    text += f"  archived: {'true' if f['archived'] else 'false'}\n"
    other = {k: v for k, v in old.items() if k not in ("stars", "last_commit", "archived", "latest_release")}
    if other:
        text += "".join("  " + line + "\n" for line in
                        yaml.safe_dump(other, sort_keys=False, allow_unicode=True).rstrip("\n").splitlines())
    keep = re.search(r"^  latest_release:.*\n(?:    .*\n)*", old_block, re.MULTILINE)
    return text + (keep.group(0) if keep else "")


def guard_untouched(old_text: str, new_text: str) -> None:
    """Refuse if anything outside repo_facts changed, a `take` above all. Nothing is written on failure."""
    old = yaml.load(old_text, Loader=lib._TextDateLoader)  # noqa: S506 (safe subclass)
    new = yaml.load(new_text, Loader=lib._TextDateLoader)  # noqa: S506
    if (old or {}).get("take") != (new or {}).get("take"):
        who = ((old or {}).get("take") or {}).get("by", "none")
        raise GuardError(f"refusing to change the take (by: {who}); refresh only touches repo_facts")
    for key in sorted(set(old or {}) | set(new or {})):
        if key != "repo_facts" and (old or {}).get(key) != (new or {}).get(key):
            raise GuardError(f"refusing to change `{key}`; refresh only touches repo_facts")
    old_commit = ((old or {}).get("repo_facts") or {}).get("last_commit") or {}
    new_commit = ((new or {}).get("repo_facts") or {}).get("last_commit") or {}
    if "note" in old_commit and new_commit.get("note") != old_commit["note"]:
        raise GuardError("refusing to drop or change the last_commit note")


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
    guard_untouched(text, new)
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
    ap.add_argument("--as-of", default=today_pt(),
                    help="the `checked` date to write (default: today, America/Los_Angeles)")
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
