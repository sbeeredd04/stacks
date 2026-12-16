#!/usr/bin/env python3
"""Render README.md from entries/*.yaml, data/taxonomy.yaml and data/site.yaml.

    python3 scripts/build_readme.py                 # validate, then write README.md and METHODOLOGY.md
    python3 scripts/build_readme.py --check         # exit 1 if either file differs from a fresh render
    python3 scripts/build_readme.py --as-of 2026-12-03
    python3 scripts/build_readme.py --preview-takes tests/fixtures/picks-preview-takes.yaml --out PATH

Order (spec/ranking.md): entries are grouped by category; inside a category the order is
evidence tier E3 > E2 > E1 > E0, then number of filled cells, then name. Stars, recency, `take`
and `contested` never change the order. Author entries (tier NR) get their own section.

The output depends only on the inputs and the as-of date, which defaults to the newest
`checked` date found in the entries, so two renders of the same files are byte-identical.

SECTIONS below is the slot list for README.md. A section is one function (Ctx) -> str placed in
a list; Sri's picks is the first heading after the intro and renders nothing when no entry has
a `take`. Methodology is a separate generated file, METHODOLOGY.md, not a README section.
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
METHODOLOGY = lib.ROOT / "METHODOLOGY.md"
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
    picks: dict = field(default_factory=dict)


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


def license_note(ctx: Ctx) -> str:
    """Three-scope license line, with skills/ links taken from data/picks.yaml."""
    parts = [
        "Data and text are [CC0 1.0](LICENSE-DATA).",
        "Scripts are [MIT](LICENSE).",
    ]
    licenses = []
    for item in (ctx.picks or {}).get("own_skills") or []:
        path = (item.get("path") or "").rstrip("/")
        if path:
            loc = f"{path}/LICENSE"
            if loc not in licenses:
                licenses.append(loc)
    if len(licenses) == 1:
        parts.append(f"Skills in `skills/` are [MIT]({licenses[0]}).")
    elif licenses:
        linked = ", ".join(f"[MIT]({loc})" for loc in licenses)
        parts.append(f"Skills in `skills/` are {linked}.")
    return " ".join(parts)



def launch_flags(ctx: Ctx) -> dict:
    """Launch policy from taxonomy.yaml (rubric § 6), with site.yaml as fallback."""
    policy = (ctx.taxonomy or {}).get("launch_policy") or {}
    site = ctx.site or {}
    return {
        "max_tier": policy.get("max_tier") or site.get("launch_max_tier"),
        "outside_reviewer": policy.get("outside_reviewer") if "outside_reviewer" in policy else site.get("outside_reviewer"),
        "policy": policy,
    }


def render_intro(ctx: Ctx) -> str:
    """Short opener: what this is, why to trust it, and the links. No rubric tables."""
    site = ctx.site
    url = f"https://github.com/{site['repo']}"
    out = [f"# {site['title']}", "",
           "What each project has published, with a link in every cell. No composite scores, no paid listings.", "",
           f"Maintained by {site['maintainer']}, who also authors Software Factory. "
           "An entry for the maintainer's own project is unranked and cannot be promoted by him. "
           f"The repository is [{site['repo']}]({url}). "
           "[Disclosures](DISCLOSURES.md) · [Methodology](METHODOLOGY.md) · [Contributing](CONTRIBUTING.md)", "",
           license_note(ctx), ""]
    if not site.get("published"):
        out += [f"> Draft, local only. The repository [{site['repo']}]({url}) is not published yet.", ""]
    # Launch wording comes from data/site.yaml so it stays honest and data-driven.
    honest = (ctx.site or {}).get("author_check_line")
    if honest:
        if any(is_seed(e) for e in ctx.entries):
            out += [f"> {honest} They are marked `seed` in the tables for that reason.", ""]
        else:
            out += [f"> {honest}", ""]
    elif any(is_seed(e) for e in ctx.entries):
        out += ["> Entries are marked `seed` when no reviewer has signed them.", ""]
    out += [f"Statuses and checked dates are as of {ctx.as_of}. A `Checked` date more than "
            f"{OLD_CHECK_DAYS} days older is marked `(old)`."]
    return "\n".join(out).rstrip()


def is_author_entry(e: dict) -> bool:
    return "author-entry" in (e.get("disclosures") or []) or e.get("evidence_tier") == "NR"


def load_picks(path: Path | None = None) -> dict:
    """Load and schema-check data/picks.yaml. Empty dict if the file is absent."""
    import jsonschema
    path = path or (lib.DATA_DIR / "picks.yaml")
    if not path.exists():
        return {}
    data = lib.load_yaml(path) or {}
    schema_path = lib.DATA_DIR / "picks.schema.json"
    if schema_path.exists():
        schema = lib.load_yaml(schema_path) if schema_path.suffix == ".yaml" else None
        if schema is None:
            import json
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
        try:
            jsonschema.validate(data, schema)
        except jsonschema.ValidationError as err:
            raise ValueError(f"invalid {path}: {err.message}") from err
    return data


def render_picks(ctx: Ctx) -> str:
    """Sri's picks: short, opinionated, one line per pick. Hidden when empty."""
    taken = [e for e in ctx.entries if isinstance(e.get("take"), dict)]
    extras = ctx.picks or {}
    daily = (extras.get("daily_setup") or {}).get("line")
    never = extras.get("never_tried") or []
    own = extras.get("own_skills") or []
    if not taken and not daily and not never and not own:
        return ""
    out = ["## Sri's picks", "",
           "Sri's opinions. They do not change any tier, order, or evidence cell.", ""]
    if daily:
        out += [f"**Daily setup:** {daily}", ""]
    for verdict in TAKE_ORDER:
        group = sorted((e for e in taken if e["take"].get("verdict") == verdict), key=lambda e: e["name"].lower())
        if not group:
            continue
        out += [f"### {TAKE_LABEL[verdict]}", ""]
        for e in group:
            line = e["take"].get("line") or ""
            mark = " *(author's own project)*" if is_author_entry(e) else ""
            out.append(f"- [{esc(e['name'])}]({e['url']}) — {line}{mark}")
        out.append("")
    if never:
        # Non-entry "haven't used" lines. Keep "{name}: {line}" intact so
        # "gstack: never tried" stays verbatim; link the repo after if present.
        by_slug = {e["slug"]: e for e in ctx.entries}
        out += ["### Haven't used", ""]
        for item in never:
            name = item.get("name") or item.get("slug") or ""
            line = item.get("line") or ""
            entry = by_slug.get(item.get("slug") or "")
            if entry:
                out.append(f"- {esc(name)}: {line} ([{esc(entry['name'])}]({entry['url']}))")
            else:
                out.append(f"- {esc(name)}: {line}")
        out.append("")
    if own:
        rendered = []
        for item in own:
            name = item.get("name") or ""
            path = item.get("path") or ""
            line = item.get("line") or ""
            link = f"[{esc(name)}]({path})" if path else esc(name)
            rendered.append(f"{link} — {line}")
        if len(rendered) == 1:
            out += [f"**From Sri:** {rendered[0]}", ""]
        else:
            out += ["**From Sri:**", ""] + [f"- {r}" for r in rendered] + [""]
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
    if launch_flags(ctx)["outside_reviewer"] is False:
        blurb = ("Unranked (NR): the maintainer's own project. It stays out of the ranked tables. "
                 "At launch there is no outside reviewer to promote it.")
    else:
        blurb = ("Unranked (NR): the maintainer's own project. It stays out of the ranked tables until published "
                 "numbers exist and a non-author reviewer promotes it.")
    return "\n".join(["## Author's entry", "",
                      blurb, "",
                      table(sorted(mine, key=lambda e: e["name"].lower()), ctx)])


def render_install(ctx: Ctx) -> str:
    """How to install the stacks skill (skills/stacks). The commands are the ones tests run."""
    repo = ctx.site["repo"]
    return "\n".join([
        "## Install the stacks skill", "",
        f"`skills/stacks` is an agent skill for this ledger. It carries a one-line index of all {len(ctx.entries)} entries "
        "and reads a full entry only when you name one. It installs an entry's own skill or plugin only after you confirm, "
        "and only from that entry's source repository. MIT, like everything in `skills/`.", "",
        "Claude Code:", "",
        "```sh",
        f"git clone https://github.com/{repo}.git",
        "sh stacks/scripts/install-skill.sh --claude   # copies skills/stacks to ~/.claude/skills/stacks",
        "```", "",
        "Codex, from the same clone:", "",
        "```sh",
        "sh stacks/scripts/install-skill.sh --codex    # copies skills/stacks to ~/.agents/skills/stacks",
        "```", "",
        "Add `--link` to symlink instead, so a `git pull` keeps the index current. Without the script: "
        "`mkdir -p ~/.claude/skills && cp -R stacks/skills/stacks ~/.claude/skills/stacks`. "
        "Then ask, for example, \"what does the stacks ledger have for code review?\" or \"add caveman from stacks\".", "",
        "The index, `skills/stacks/index.tsv`, is generated from `entries/` by `scripts/build_skill_index.py`; "
        "`scripts/check.sh` fails when it is stale.",
    ])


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


def topics_section(tax: dict) -> list[str]:
    """Topics (taxonomy v2) and the derived tags column of the stacks skill index."""
    topics = tax.get("topics") or {}
    if not topics:
        return []
    q = chr(96)
    return ["", "## Topics and tags", "",
            f"Taxonomy v2 adds {q}topics{q}: 1 to 5 values per entry from this controlled list, describing what "
            f"the entry is about. It is required for entries with {q}taxonomy_version: 2{q} and optional for "
            f"{q}taxonomy_version: 1{q}.", "",
            "| Topic | Meaning |", "|---|---|"] + \
           [f"| {q}{k}{q} | {esc(desc(v))} |" for k, v in topics.items()] + \
           ["", f"{q}tags{q} is never stored in an entry. It is derived as category, then topics, shapes, hosts "
            f"and primary use case, keeping the first occurrence of each value. The stacks skill index "
            f"({q}skills/stacks/index.tsv{q}) carries it as a comma-separated column, so an agent can match "
            "a vague ask without reading every entry."]


def render_methodology(ctx: Ctx) -> str:
    """Standalone methodology page, generated from data/taxonomy.yaml."""
    tax = ctx.taxonomy
    out = ["# How this ledger is scored", "",
           "This page is generated from `data/taxonomy.yaml`. It is the scoring and ordering rule; "
           "the [README](README.md) is the ledger. Sri's picks, stars, last commit, status and the "
           "Contested marker never change a tier or an order.", "",
           "## Order", "",
           "Entries are grouped by category. Inside a category the order is evidence tier "
           "(E3, then E2, E1, E0), then the number of `●` cells, then name. There is no order "
           "across categories. Author entries (tier NR) have their own section and stay unranked.", "",
           f"Archived repositories, and entries with no commit for more than "
           f"{tax.get('archive_section_after_days', 180)} days, are listed under Archive, using the same order rule.", "",
           "## Cells", "",
           "Each ledger cell is a fact with a link, not a score. Values:", ""]
    out += [f"- `{k}` {desc(v).split(' (only')[0]}" for k, v in tax["cell_values"].items()]
    out += ["", "| Cell | What it records |", "|---|---|"]
    out += [f"| {k} | {esc(desc(v))} |" for k, v in tax["ledger_cells"].items()]
    out += ["", "## Tiers", "", "| Tier | Meaning |", "|---|---|"]
    flags = launch_flags(ctx)
    for k, v in tax["evidence_tiers"].items():
        meaning = desc(v)
        # Keep the locked enum text in data/; show a launch-honest NR line when no reviewer exists.
        if k == "NR" and flags["outside_reviewer"] is False:
            meaning = ("Unranked. Used for the author's own entry. At launch it stays NR; "
                       "there is no outside reviewer to promote it.")
        out += [f"| {k} | {esc(meaning)} |"]
    policy = flags["policy"]
    if policy:
        heading = policy.get("heading") or "Launch policy"
        out += ["", f"## {heading}", ""]
        prose = (policy.get("prose") or "").strip()
        if prose:
            out += [prose, ""]
        for bullet in policy.get("bullets") or []:
            out.append(f"- {bullet}")
        if policy.get("source"):
            out += ["", f"Source: {policy['source']}."]
    out += topics_section(tax)
    out += ["", "## Status", "",
            f"Statuses are computed from the last default-branch (or path) commit, as of the date "
            f"shown on the README ({ctx.as_of}):", ""]
    out += [f"- `{k}` {v}" for k, v in tax["statuses"].items()]
    out += ["", f"A `Checked` date more than {OLD_CHECK_DAYS} days older than that as-of date is marked `(old)`.",
            "", "## Disclosures", ""]
    out += [f"- `{k}` {v}" for k, v in tax["disclosures"].items()]
    out += ["", "See also [DISCLOSURES.md](DISCLOSURES.md) and [CONTRIBUTING.md](CONTRIBUTING.md).",
            "", "---", "",
            "Generated by `scripts/build_readme.py`. Do not edit by hand."]
    return "\n".join(out) + "\n"


def render_footer(ctx: Ctx) -> str:
    return ("---\n\nGenerated by `scripts/build_readme.py` from `entries/` and `data/`. "
            "Do not edit README.md or METHODOLOGY.md by hand: change an entry or `data/taxonomy.yaml` "
            "and run the generator. See CONTRIBUTING.md.")


# Slot list: the order here is the order in the README. Picks comes right after the intro.
SECTIONS: list[tuple[str, Callable[[Ctx], str]]] = [
    ("intro", render_intro),       # short title, trust line, links, draft/seed banners
    ("picks", render_picks),       # Sri's picks; first heading when takes or extras exist
    ("ledger", render_ledger),     # one evidence table per category
    ("archive", render_archive),
    ("author", render_author),
    ("install", render_install),   # how to install skills/stacks
    ("details", render_details),
    ("footer", render_footer),
]


def render(entries: list[dict], taxonomy: dict, site: dict, as_of: dt.date, picks: dict | None = None) -> str:
    ctx = Ctx(entries=entries, taxonomy=taxonomy, site=site, as_of=as_of, picks=picks if picks is not None else load_picks())
    blocks = [fn(ctx) for _, fn in SECTIONS]
    return "\n\n".join(b for b in blocks if b) + "\n"


def render_docs(entries: list[dict], taxonomy: dict, site: dict, as_of: dt.date, picks: dict | None = None) -> tuple[str, str]:
    picks = picks if picks is not None else load_picks()
    ctx = Ctx(entries=entries, taxonomy=taxonomy, site=site, as_of=as_of, picks=picks)
    return render(entries, taxonomy, site, as_of, picks), render_methodology(ctx)


PREVIEW_BANNER = """<!-- PREVIEW ONLY. Illustrative takes for layout. These are not Sri's published opinions. Do not copy them into entries/. -->

> **Preview, not published.** The picks below are fixture data used to show how this page will look once real takes land. They are not Sri's opinions.

"""


def apply_preview_takes(entries: list[dict], takes_path: Path) -> list[dict]:
    overlay = lib.load_yaml(takes_path) or {}
    out = []
    for e in entries:
        item = dict(e)
        if e["slug"] in overlay:
            item["take"] = overlay[e["slug"]]
        out.append(item)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entries", type=Path, default=lib.ENTRIES_DIR)
    ap.add_argument("--data", type=Path, default=lib.DATA_DIR)
    ap.add_argument("--out", type=Path, default=None,
                    help="README path (default: repo README.md)")
    ap.add_argument("--methodology", type=Path, default=None,
                    help="METHODOLOGY.md path (default: next to --out, or the repo file)")
    ap.add_argument("--as-of", help="YYYY-MM-DD; default: newest checked date in the entries")
    ap.add_argument("--check", action="store_true", help="exit 1 if README.md or METHODOLOGY.md differs from a fresh render")
    ap.add_argument("--skip-validate", action="store_true", help="tests only: skip the validator")
    ap.add_argument("--preview-takes", type=Path, help="YAML map of slug -> take; write a labelled preview to --out only")
    ap.add_argument("--picks", type=Path, default=None, help="non-entry picks YAML (default: data/picks.yaml)")
    args = ap.parse_args(argv)
    # An explicit --out without --methodology must not write the live METHODOLOGY.md.
    # Frozen examples that pass only --out rely on this (do not edit those scripts).
    if args.out is None:
        args.out = README
        if args.methodology is None:
            args.methodology = METHODOLOGY
    elif args.methodology is None:
        args.methodology = args.out.parent / "METHODOLOGY.md"

    taxonomy = lib.load_yaml(args.data / "taxonomy.yaml")
    site = lib.load_yaml(args.data / "site.yaml")
    entries = [e for _, e in lib.load_entries(args.entries)]
    as_of = dt.date.fromisoformat(args.as_of) if args.as_of else default_as_of(entries)
    try:
        picks = load_picks(args.picks if args.picks is not None else args.data / "picks.yaml")
    except ValueError as err:
        sys.stderr.write(str(err) + "\n")
        return 1

    if not args.skip_validate:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve().parent / "validate.py"), "--as-of", str(as_of), str(args.entries)],
            capture_output=True, text=True)
        if result.returncode != 0:
            sys.stderr.write(result.stdout + result.stderr)
            sys.stderr.write("entries are invalid; README not written\n")
            return 1

    if args.preview_takes:
        entries = apply_preview_takes(entries, args.preview_takes)
        text, _ = render_docs(entries, taxonomy, site, as_of, picks)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(PREVIEW_BANNER + text, encoding="utf-8")
        print(f"wrote preview {args.out} ({len(entries)} entries, as of {as_of}; illustrative takes)")
        return 0

    text, methodology = render_docs(entries, taxonomy, site, as_of, picks)
    if args.check:
        stale = []
        current = args.out.read_text(encoding="utf-8") if args.out.exists() else None
        if current != text:
            stale.append(str(args.out))
        meth = args.methodology.read_text(encoding="utf-8") if args.methodology.exists() else None
        if meth != methodology:
            stale.append(str(args.methodology))
        if stale:
            sys.stderr.write("out of date: " + ", ".join(stale) + ". run python3 scripts/build_readme.py\n")
            return 1
        print(f"ok: {args.out.name} and {args.methodology.name} are up to date")
        return 0
    args.out.write_text(text, encoding="utf-8")
    args.methodology.write_text(methodology, encoding="utf-8")
    print(f"wrote {args.out} and {args.methodology} ({len(entries)} entries, as of {as_of})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
