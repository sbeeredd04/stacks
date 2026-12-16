#!/usr/bin/env python3
"""Build skills/stacks/index.tsv from entries/*.yaml: one line per entry, for the stacks skill.

    python3 scripts/build_skill_index.py           # write skills/stacks/index.tsv
    python3 scripts/build_skill_index.py --check   # exit 1 if the file differs from a fresh build

Columns: slug, name, one_line, tags (tab-separated, header first, sorted by slug). tags is derived,
never stored: category, then topics, shapes, hosts and primary_use_case, comma-separated, first
occurrence kept. The text comes from
the entry: `one_line`, or when that is missing the first sentence of `summary`, cut at 120
characters. Whitespace is collapsed so each entry stays on one line. Stdlib plus PyYAML only.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledgerlib as lib  # noqa: E402

INDEX = lib.ROOT / "skills" / "stacks" / "index.tsv"
HEADER = "slug\tname\tone_line\ttags"
MAX_FALLBACK = 120


def one_line(e: dict) -> str:
    """The entry's own one-liner; else its summary's first sentence, truncated."""
    text = " ".join(str(e.get("one_line") or "").split())
    if text:
        return text
    summary = " ".join(str(e.get("summary") or "").split())
    first = re.split(r"(?<=[.!?])\s", summary, maxsplit=1)[0]
    if len(first) > MAX_FALLBACK:
        first = first[: MAX_FALLBACK - 3].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return first


def tags(e: dict) -> list[str]:
    """Derived tags: category + topics + shapes + hosts + primary_use_case, deduplicated, in that order."""
    out: list[str] = []
    values = [e.get("category"), *(e.get("topics") or []), *(e.get("shapes") or []),
              *(e.get("hosts") or []), e.get("primary_use_case")]
    for v in values:
        v = cell(v) if v is not None else ""
        if v and v not in out:
            out.append(v)
    return out


def cell(text: str) -> str:
    return " ".join(str(text).split())


def render(entries: list[dict]) -> str:
    rows = sorted((cell(e["slug"]), cell(e["name"]), one_line(e), ",".join(tags(e))) for e in entries)
    return "\n".join([HEADER, *("\t".join(r) for r in rows)]) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entries", type=Path, default=lib.ENTRIES_DIR)
    ap.add_argument("--out", type=Path, default=INDEX)
    ap.add_argument("--check", action="store_true", help="exit 1 if the index differs from a fresh build")
    args = ap.parse_args(argv)
    text = render([e for _, e in lib.load_entries(args.entries)])
    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.exists() else None
        if current != text:
            sys.stderr.write(f"out of date: {args.out}. run python3 scripts/build_skill_index.py\n")
            return 1
        print(f"ok: {args.out.name} is up to date ({text.count(chr(10)) - 1} entries)")
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(f"wrote {args.out} ({text.count(chr(10)) - 1} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
