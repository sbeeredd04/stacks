#!/usr/bin/env python3
"""Check that links in README.md, entries/*.yaml, and skills/ resolve.

    python3 scripts/check_links.py                 # README.md + entries/ + skills/, online
    python3 scripts/check_links.py --offline       # URL syntax and placeholders only, no network
    python3 scripts/check_links.py --strict FILE   # treat 403/429/timeouts as failures too

Exit 1 on a dead link (404/410/other 4xx/5xx after retries, DNS or connection failure). 403, 429 and
timeouts are "unverified" warnings unless --strict. URLs under the project's own repository are
skipped while data/site.yaml says `published: false`. Fragments are ignored. Stdlib plus PyYAML only.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledgerlib as lib  # noqa: E402

URL = re.compile(r"https?://[^\s<>()\[\]\"'`,]+")
PLACEHOLDER = re.compile(r"<[^>]*>|\{[^}]*\}|\bTODO\b|\bTBD\b|example\.invalid|your-?(user|org|repo)", re.IGNORECASE)
SOFT = {403, 429}


def extract(text: str) -> list[str]:
    """URLs in text, trailing punctuation and Markdown closers stripped, fragments dropped."""
    found = []
    for raw in re.findall(r"https?://[^\s\"'`]+", text):
        url = raw
        # a Markdown link target ends at the first ')' or '>' that is not part of the URL
        url = re.split(r"[)>\]]", url)[0].rstrip(".,;:*_")
        found.append(url.split("#")[0])
    return [u for u in found if u]


def extract_relative(text: str) -> list[str]:
    """Markdown link targets that are repo-relative paths (not http(s), mailto, or fragments)."""
    found = []
    for match in re.finditer(r"!?\[([^\]]*)\]\(([^)]+)\)", text):
        raw = match.group(2).strip()
        if not raw or raw.startswith("<"):
            continue
        target = raw.split()[0].strip("<>")
        if not target or target.startswith(("#", "mailto:", "http://", "https://")):
            continue
        found.append(target.split("#")[0])
    return [u for u in found if u]


def missing_relative(path: Path, target: str) -> str | None:
    """Return an error if a relative Markdown target does not exist on disk."""
    dest = (path.parent / target).resolve()
    root = lib.ROOT.resolve()
    try:
        dest.relative_to(root)
    except ValueError:
        return "path escapes the repository"
    if not dest.exists():
        return "missing file or folder"
    return None


def syntax_error(url: str) -> str | None:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return "not an http(s) URL"
    if PLACEHOLDER.search(url) or PLACEHOLDER.search(urllib.request.unquote(url)):
        return "placeholder in URL"
    return None


def fetch(url: str, timeout: float, retries: int = 2) -> tuple[str, str]:
    """('ok'|'dead'|'unverified', detail)."""
    detail = ""
    for attempt in range(retries + 1):
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "stacks-ledger-linkcheck"})
            try:
                with urllib.request.urlopen(req, timeout=timeout):  # noqa: S310
                    return "ok", ""
            except urllib.error.HTTPError as err:
                detail = f"HTTP {err.code}"
                if method == "HEAD" and err.code in (400, 403, 405, 501):
                    continue  # some hosts refuse HEAD; try GET
                if err.code in SOFT:
                    return "unverified", detail
                if err.code in (500, 502, 503, 504) and attempt < retries:
                    break
                return "dead", detail
            except (urllib.error.URLError, TimeoutError, OSError) as err:
                detail = type(err).__name__ + (f": {err.reason}" if getattr(err, "reason", None) else "")
                if "timed out" in detail.lower() or isinstance(err, TimeoutError):
                    return "unverified", detail
                break
        time.sleep(0.5 * (attempt + 1))
    return "dead", detail


def own_prefix(site_path: Path) -> str | None:
    if not site_path.exists():
        return None
    site = lib.load_yaml(site_path) or {}
    if site.get("published") is False and site.get("repo"):
        return f"https://github.com/{site['repo']}".lower()
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*", help="files or directories (default: README.md and entries/)")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--site", type=Path, default=lib.DATA_DIR / "site.yaml")
    ap.add_argument("--timeout", type=float, default=15.0)
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args(argv)

    targets: list[Path] = []
    default = [str(lib.ROOT / "README.md"), str(lib.ENTRIES_DIR)]
    skills = lib.ROOT / "skills"
    if skills.is_dir():
        default.append(str(skills))
    for item in args.files or default:
        p = Path(item)
        if p.is_dir():
            targets += sorted(p.rglob("*.yaml")) + sorted(p.rglob("*.md"))
        else:
            targets.append(p)
    where: dict[str, str] = {}
    for path in targets:
        for url in extract(path.read_text(encoding="utf-8")):
            where.setdefault(url, path.name)

    prefix = own_prefix(args.site)
    skipped = [u for u in where if prefix and u.lower().rstrip("/").startswith(prefix)]
    urls = [u for u in where if u not in skipped]
    for u in skipped:
        print(f"skipped (own repo, not published): {u}")

    failures = 0
    bad = {u: syntax_error(u) for u in urls}
    for u, why in bad.items():
        if why:
            failures += 1
            print(f"FAIL {u} ({where[u]}): {why}")
    urls = [u for u in urls if not bad[u]]

    unverified = 0
    if not args.offline:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(lambda u: fetch(u, args.timeout), urls))
        for u, (state, detail) in zip(urls, results):
            if state == "dead" or (state == "unverified" and args.strict):
                failures += 1
                print(f"FAIL {u} ({where[u]}): {detail}")
            elif state == "unverified":
                unverified += 1
                print(f"unverified {u} ({where[u]}): {detail}")
    rel_count = 0
    for path in targets:
        if not path.is_file():
            continue
        for target in extract_relative(path.read_text(encoding="utf-8")):
            rel_count += 1
            why = missing_relative(path, target)
            if why:
                failures += 1
                print(f"FAIL {target} ({path}): {why}")

    mode = "offline syntax" if args.offline else "online"
    print(f"{len(where)} links ({mode}): {failures} failed, {unverified} unverified, {len(skipped)} skipped; {rel_count} relative")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
