#!/usr/bin/env python3
"""Fail if Sri's-picks preview fixtures leak into live entries or the README.

    python3 scripts/check_picks_leak.py
    python3 scripts/check_picks_leak.py --readme README.md --entries entries

Rules (also in CONTRIBUTING.md):
- Preview takes and the rendered preview live only under tests/ or notes/.
- An entry may have a `take` only when take.by is `sri`. Fixture authors are not allowed.
- The preview fixture's take `line` and `why` strings must not appear in entries/, README.md, or skills/.
  (The preview reuses real slugs, so slugs themselves are not a leak signal.)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledgerlib as lib  # noqa: E402

PREVIEW_TAKES = lib.ROOT / "tests" / "fixtures" / "picks-preview-takes.yaml"
FORBIDDEN_SNIPPETS = [
    "Illustrative preview — not a published take.",
    "Fixture reason, not a real opinion.",
    "PREVIEW ONLY",
    "These are not Sri's published opinions",
]


def preview_phrases(takes_path: Path) -> list[str]:
    phrases = list(FORBIDDEN_SNIPPETS)
    if takes_path.exists():
        data = lib.load_yaml(takes_path) or {}
        if isinstance(data, dict):
            for take in data.values():
                if not isinstance(take, dict):
                    continue
                if take.get("line"):
                    phrases.append(str(take["line"]))
                phrases.extend(str(w) for w in (take.get("why") or []))
    # unique, longest first so reports are specific
    seen: list[str] = []
    for p in phrases:
        if p and p not in seen:
            seen.append(p)
    return seen


def check(readme: Path, entries_dir: Path, takes_path: Path) -> list[str]:
    errors: list[str] = []
    phrases = preview_phrases(takes_path)
    texts: list[tuple[str, str]] = []
    if readme.exists():
        texts.append((readme.as_posix(), readme.read_text(encoding="utf-8")))
    if entries_dir.exists():
        for path, entry in lib.load_entries(entries_dir):
            texts.append((path.as_posix(), path.read_text(encoding="utf-8")))
            take = entry.get("take")
            if take is None:
                continue
            if not isinstance(take, dict) or take.get("by") != "sri":
                who = take.get("by") if isinstance(take, dict) else type(take).__name__
                errors.append(f"{path.name}: take.by must be 'sri' (found {who!r})")
    skills_dir = lib.ROOT / "skills"
    if skills_dir.is_dir():
        for path in sorted(skills_dir.rglob("*")):
            if path.is_file() and path.suffix.lower() in {".md", ".yaml", ".yml", ".txt"}:
                texts.append((path.as_posix(), path.read_text(encoding="utf-8")))
    for where, text in texts:
        for phrase in phrases:
            if phrase in text:
                errors.append(f"{where}: leaked preview text: {phrase!r}")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--readme", type=Path, default=lib.ROOT / "README.md")
    ap.add_argument("--entries", type=Path, default=lib.ENTRIES_DIR)
    ap.add_argument("--preview-takes", type=Path, default=PREVIEW_TAKES)
    args = ap.parse_args(argv)
    errors = check(args.readme, args.entries, args.preview_takes)
    if errors:
        for e in errors:
            print(f"FAIL {e}", file=sys.stderr)
        print(f"{len(errors)} picks-leak check(s) failed", file=sys.stderr)
        return 1
    print("ok: no preview takes leaked into entries/, README.md, or skills/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
