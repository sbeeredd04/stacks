#!/usr/bin/env python3
"""Render README.md from entries/*.yaml, data/taxonomy.yaml and data/site.yaml.

    python3 scripts/build_readme.py                 # validate, then write README.md
    python3 scripts/build_readme.py --check         # exit 1 if README.md differs from a fresh render
    python3 scripts/build_readme.py --as-of 2026-12-03

Order (spec/ranking.md): entries are grouped by category; inside a category the order is
evidence tier E3 > E2 > E1 > E0, then number of filled cells, then name. Stars, recency, `take`
and `contested` never change the order. Author entries (tier NR) get their own section.

The output depends only on the inputs and the as-of date, which defaults to the newest
`checked` date found in the entries, so two renders of the same files are byte-identical.

SECTIONS below is the slot list. A section is one function (Ctx) -> str placed in a list; Sri's
picks is one of them and renders nothing when no entry has a `take`. To add a section, write a
function and add it to SECTIONS at the position it should appear.
"""

from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledgerlib as lib  # noqa: E402

README = lib.ROOT / "README.md"
HEADINGS = {
    "stack": "Stacks", "skill": "Skills", "plugin": "Plugins", "prompt-mode": "Prompt modes",
    "harness-tool": "Harness tools", "subagent-pack": "Subagent packs", "hook-pack": "Hook packs",
    "mcp-server": "MCP servers", "rules-template": "Rules templates",
}
TAKE_ORDER = ["daily-driver", "recommended", "situational", "skip"]
TAKE_LABEL = {"daily-driver": "Daily driver", "recommended": "Recommended", "situational": "Situational", "skip": "Skip"}
ACTIVE_DAYS, SLOW_DAYS = 30, 90
OLD_CHECK_DAYS = 45


@dataclass
class Ctx:
    entries: list[dict]
    taxonomy: dict
    site: dict
    as_of: dt.date
    names: dict = field(default_factory=dict)


# --- derived facts ------------------------------------------------------------------------

def _date(text: str | None) -> dt.date | None:
    return dt.date.fromisoformat(text) if text else None


def last_commit(e: dict) -> dt.date | None:
    return _date(((e.get("repo_facts") or {}).get("last_commit") or {}).get("date"))


def age_days(e: dict, as_of: dt.date) -> int | None:
    day = last_commit(e)
    return (as_of - day).days if day else None


def status(e: dict, as_of: dt.date) -> str:
    if (e.get("repo_facts") or {}).get("archived") is True:
        return "archived"
    age = age_days(e, as_of)
    if age is None:
        return "unknown"
    return "active" if age <= ACTIVE_DAYS else "slow" if age <= SLOW_DAYS else "stale"


def is_archived(e: dict, as_of: dt.date, after_days: int) -> bool:
    age = age_days(e, as_of)
    return status(e, as_of) == "archived" or (age is not None and age > after_days)


def filled(e: dict) -> int:
    return sum(1 for c in e["ledger"].values() if c.get("cell") == "●")


def is_seed(e: dict) -> bool:
    """A seed is an entry no reviewer has checked: no reviewed_by item with scope entry."""
    return not any(r.get("scope") == "entry" for r in e.get("reviewed_by") or [])


def sort_key(e: dict):
    return (-lib.TIER_ORDER.get(e["evidence_tier"], -1), -filled(e), e["name"].lower())


def default_as_of(entries: list[dict]) -> dt.date:
    days = []
    for e in entries:
        days.append(e.get("checked_on"))
        facts = e.get("repo_facts") or {}
        days.append((facts.get("stars") or {}).get("checked"))
        days.append((facts.get("last_commit") or {}).get("checked"))
    days = [d for d in days if d]
    return dt.date.fromisoformat(max(days)) if days else dt.date(1970, 1, 1)


# --- cells --------------------------------------------------------------------------------

def esc(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def desc(value) -> str:
    """Taxonomy values are plain strings or mappings with meaning/description/name."""
    if isinstance(value, dict):
        return str(value.get("meaning") or value.get("description") or value.get("name") or "")
    return str(value)


def stars_cell(e: dict) -> str:
    stars = (e.get("repo_facts") or {}).get("stars") or {}
    if stars.get("value") is None:
        return "not refreshed" if e.get("repo") else "n/a (no repo)"
    suffix = " (parent repo)" if stars.get("scope") == "parent-repo" else ""
    return f"{stars['value']:,}{suffix}"


def name_cell(e: dict) -> str:
    bits = [f"[{esc(e['name'])}]({e['url']})"]
    if is_seed(e):
        bits.append("seed")
    if e.get("contested"):
        bits.append("Contested")
    if e.get("now_built_in"):
        bits.append("now built in")
    return " · ".join(bits)


def row(e: dict, ctx: Ctx) -> str:
    cells = [e["ledger"][k].get("cell", "?") for k in lib.CELL_KEYS]
    commit = last_commit(e)
    checked = e["checked_on"]
    old = (ctx.as_of - dt.date.fromisoformat(checked)).days > OLD_CHECK_DAYS
    parts = [name_cell(e), e["evidence_tier"], *cells, stars_cell(e),
             str(commit) if commit else "not refreshed", status(e, ctx.as_of),
             checked + (" (old)" if old else "")]
    return "| " + " | ".join(parts) + " |"


def table(entries: list[dict], ctx: Ctx) -> str:
    head = ["Name", "Tier", *lib.CELL_KEYS, "Stars", "Last commit", "Status", "Checked"]
    lines = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    lines += [row(e, ctx) for e in entries]
    return "\n".join(lines)


# --- sections -----------------------------------------------------------------------------

def render_intro(ctx: Ctx) -> str:
    site = ctx.site
    url = f"https://github.com/{site['repo']}"
    out = [f"# {site['title']}", "",
           "An evidence ledger of agentic dev workflow stacks, skills and tools. It records what each "
           "project has published, with a link to every cell. It has no performance ranks and no "
           "composite score.", ""]
    if not site.get("published"):
        out += [f"> Draft, local only. The repository [{site['repo']}]({url}) is not published yet.", ""]
    else:
        out += [f"Repository: [{site['repo']}]({url})", ""]
    if any(is_seed(e) for e in ctx.entries):
        out += ["> Seed entries are unreviewed drafts: nobody except the person who drafted them has "
                "checked them. They are marked `seed` and stay marked until a reviewer signs an entry.", ""]
    out += [f"This ledger is maintained by {site['maintainer']}, who also authors Software Factory. "
            "An entry for an author's own project is marked `author-entry`, kept unranked and cannot be "
            "promoted by the maintainer. See [DISCLOSURES.md](DISCLOSURES.md); to add or dispute an entry, "
            "see [CONTRIBUTING.md](CONTRIBUTING.md).", ""]
    out += ["## How to read this ledger", "",
            "- Entries are grouped by category. Inside a category the order is evidence tier "
            "(E3, then E2, E1, E0), then the number of `●` cells, then name. Stars, last commit, "
            "status, Sri's take and the Contested marker never change the order. No order exists across categories.",
            "- Each ledger cell is a fact with a link, not a score. Values: "
            + "; ".join(f"`{k}` {desc(v).split(" (only")[0]}" for k, v in ctx.taxonomy["cell_values"].items()) + ".", ""]
    out += ["| Cell | What it records |", "|---|---|"]
    out += [f"| {k} | {esc(desc(v))} |" for k, v in ctx.taxonomy["ledger_cells"].items()]
    out += ["", "| Tier | Meaning |", "|---|---|"]
    out += [f"| {k} | {esc(desc(v))} |" for k, v in ctx.taxonomy["evidence_tiers"].items()]
    out += ["", f"Facts were read on the dates shown. Statuses are computed as of {ctx.as_of}; "
            f"a `Checked` date more than {OLD_CHECK_DAYS} days older is marked `(old)`."]
    return "\n".join(out)


def render_picks(ctx: Ctx) -> str:
    """Sri's picks: opinion, apart from the ledger. Omitted when no entry has a take."""
    taken = [e for e in ctx.entries if isinstance(e.get("take"), dict)]
    if not taken:
        return ""
    out = ["## Sri's picks", "",
           "These are Sri's opinions. They do not change any tier or order; the evidence cells below are the ledger.", ""]
    for verdict in TAKE_ORDER:
        group = sorted((e for e in taken if e["take"].get("verdict") == verdict), key=lambda e: e["name"].lower())
        if not group:
            continue
        out += [f"### {TAKE_LABEL[verdict]}", ""]
        for e in group:
            t = e["take"]
            uses = "uses it" if t.get("uses_it") else "does not use it"
            out.append(f"- [{esc(e['name'])}]({e['url']}): {t.get('line', '')} ({uses}, {t.get('date', '')})")
            out += [f"  - {why}" for why in t.get("why") or []]
        out.append("")
    return "\n".join(out).rstrip()


def _grouped(ctx: Ctx):
    after = ctx.taxonomy.get("archive_section_after_days", 180)
    ranked = [e for e in ctx.entries if e["evidence_tier"] != "NR"]
    live = [e for e in ranked if not is_archived(e, ctx.as_of, after)]
    old = [e for e in ranked if is_archived(e, ctx.as_of, after)]
    return live, old, [e for e in ctx.entries if e["evidence_tier"] == "NR"]


def render_ledger(ctx: Ctx) -> str:
    live, _, _ = _grouped(ctx)
    out = []
    for cat in ctx.taxonomy["categories"]:
        group = sorted((e for e in live if e["category"] == cat), key=sort_key)
        if group:
            out += [f"## {HEADINGS.get(cat, cat)}", "", table(group, ctx), ""]
    return "\n".join(out).rstrip()


def render_archive(ctx: Ctx) -> str:
    _, old, _ = _grouped(ctx)
    if not old:
        return ""
    after = ctx.taxonomy.get("archive_section_after_days", 180)
    return "\n".join(["## Archive", "",
                      f"Archived repositories, and entries with no commit for more than {after} days. Same order rule.", "",
                      table(sorted(old, key=lambda e: (e["category"], *sort_key(e))), ctx)])


def render_author(ctx: Ctx) -> str:
    _, _, mine = _grouped(ctx)
    if not mine:
        return ""
    return "\n".join(["## Author's entry", "",
                      "Unranked (NR): the maintainer's own project. It stays out of the ranked tables until published "
                      "numbers exist and a non-author reviewer promotes it.", "",
                      table(sorted(mine, key=lambda e: e["name"].lower()), ctx)])


def render_details(ctx: Ctx) -> str:
    live, old, mine = _grouped(ctx)
    ordered = []
    for cat in ctx.taxonomy["categories"]:
        ordered += sorted((e for e in live if e["category"] == cat), key=sort_key)
    ordered += sorted(old, key=lambda e: (e["category"], *sort_key(e))) + sorted(mine, key=lambda e: e["name"].lower())
    out = ["## Entry details", ""]
    for e in ordered:
        out += [f"### {esc(e['name'])}", "", e["one_line"], "",
                f"- Category: {e['category']}; author: {e['author']}; license: {e['license']}",
                f"- Layers: {', '.join(e['layers'])}; shapes: {', '.join(e['shapes'])}; hosts: {', '.join(e['hosts'])}",
                f"- Primary use: {e['primary_use_case']}; checked on {e['checked_on']}"]
        if isinstance(e.get("take"), dict):
            t = e["take"]
            out += ["", f"> Sri's take ({TAKE_LABEL.get(t.get('verdict'), t.get('verdict'))}, {t.get('date')}): {t.get('line')}"]
        if e.get("contested"):
            c = e["contested"]
            links = ", ".join(f"[{s['evidence_id']}]({s['url']})" for s in c["sources"])
            out += ["", f"Contested: {c['claim']} Sources: {links}"]
        out += ["", "| Cell | Value | Source | Note |", "|---|---|---|---|"]
        for k in lib.CELL_KEYS:
            c = e["ledger"][k]
            link = f"[link]({c['link']})" if c.get("link") else ""
            out.append(f"| {k} | {c.get('cell')} | {link} | {esc(c.get('note', ''))} |")
        if e["evidence"]:
            out += ["", "Evidence:"]
            out += [f"- {ev['id']} ({ev['kind']}, {ev['date']}): [link]({ev['url']}){' ' + esc(ev['note']) if ev.get('note') else ''}"
                    for ev in e["evidence"]]
        if e["claims_checked"]:
            out += ["", "Claims checked:"]
            out += [f"- {c['status']} ({c['date']}): {esc(c['claim'])} [source]({c['source_url']})" for c in e["claims_checked"]]
        out.append("")
    return "\n".join(out).rstrip()


def render_footer(ctx: Ctx) -> str:
    return ("---\n\nGenerated by `scripts/build_readme.py` from `entries/` and `data/`. Do not edit by hand: "
            "change an entry and run the generator. See CONTRIBUTING.md.")


# Slot list: the order here is the order in the README. Add a section by adding a function.
SECTIONS: list[tuple[str, Callable[[Ctx], str]]] = [
    ("intro", render_intro),       # title, draft and seed banners, how to read
    ("picks", render_picks),       # Sri's picks (optional take); renders nothing without takes
    ("ledger", render_ledger),     # one table per category
    ("archive", render_archive),
    ("author", render_author),
    ("details", render_details),
    ("footer", render_footer),
]


def render(entries: list[dict], taxonomy: dict, site: dict, as_of: dt.date) -> str:
    ctx = Ctx(entries=entries, taxonomy=taxonomy, site=site, as_of=as_of)
    blocks = [fn(ctx) for _, fn in SECTIONS]
    return "\n\n".join(b for b in blocks if b) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entries", type=Path, default=lib.ENTRIES_DIR)
    ap.add_argument("--data", type=Path, default=lib.DATA_DIR)
    ap.add_argument("--out", type=Path, default=README)
    ap.add_argument("--as-of", help="YYYY-MM-DD; default: newest checked date in the entries")
    ap.add_argument("--check", action="store_true", help="exit 1 if --out differs from a fresh render")
    ap.add_argument("--skip-validate", action="store_true", help="tests only: skip the validator")
    args = ap.parse_args(argv)

    taxonomy = lib.load_yaml(args.data / "taxonomy.yaml")
    site = lib.load_yaml(args.data / "site.yaml")
    entries = [e for _, e in lib.load_entries(args.entries)]
    as_of = dt.date.fromisoformat(args.as_of) if args.as_of else default_as_of(entries)

    if not args.skip_validate:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve().parent / "validate.py"), "--as-of", str(as_of), str(args.entries)],
            capture_output=True, text=True)
        if result.returncode != 0:
            sys.stderr.write(result.stdout + result.stderr)
            sys.stderr.write("entries are invalid; README not written\n")
            return 1

    text = render(entries, taxonomy, site, as_of)
    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.exists() else None
        if current != text:
            sys.stderr.write(f"{args.out} is out of date: run python3 scripts/build_readme.py\n")
            return 1
        print(f"ok: {args.out.name} is up to date")
        return 0
    args.out.write_text(text, encoding="utf-8")
    print(f"wrote {args.out} ({len(entries)} entries, as of {as_of})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
