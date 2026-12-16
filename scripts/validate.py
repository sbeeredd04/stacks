#!/usr/bin/env python3
"""VENDORED from the Stacks Ledger spec (Product, locked): spec/tools/validate_entries.py.
Local edits, marked LOCAL: schema path, a duplicate repo/url check, a main() guard.
Re-sync with scripts/sync_from_spec.sh; do not edit the locked rules here.
LOCAL (taxonomy v2): rejects a stored `tags` field. topics and taxonomy_version 1|2 are checked by schema/entry.schema.json.

Validate Stacks Ledger entries against entry.schema.json plus cross-reference rules (schema.md section 4).
Usage: python3 scripts/validate.py [--as-of YYYY-MM-DD] FILE_OR_DIR...
Reads only. Exit 1 if any ERROR. Needs PyYAML and jsonschema."""
import argparse, datetime as dt, json, pathlib, re, sys
import yaml
from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "entry.schema.json").read_text())  # LOCAL: synced copy
CELL_SCOPES = {"L1": {"vs-no-stack-baseline"}, "L2": {"component-behavior", "component-vs-alternative"}, "L3": {"component-behavior"},
               "L4": {"vs-no-stack-baseline", "other"}, "L5": {"cost-footprint", "output-size"}}
HYPE = re.compile(r"\b(best|fastest|ultimate|revolutionary|blazing|game[- ]changing|10x|supercharge[sd]?|world[- ]class|next[- ]gen(eration)?)\b", re.I)

def check(path, as_of):
    errs, warns = [], []
    d = yaml.safe_load(path.read_text())
    if not isinstance(d, dict):
        return [f"{path}: not a mapping"], []
    # LOCAL (taxonomy v2, 2026-12-16): tags is derived from category, topics, shapes, hosts and
    # primary_use_case (see scripts/build_skill_index.py) and is never stored in an entry.
    if "tags" in d:
        return [f"{path.name}: tags is derived and must not be stored; use topics instead"], []
    for e in sorted(Draft202012Validator(SCHEMA).iter_errors(json.loads(json.dumps(d, default=str))), key=lambda e: list(e.absolute_path)):
        errs.append("schema: " + "/".join(map(str, e.absolute_path)) + ": " + e.message[:200])
    if errs:
        return errs, warns
    if d["slug"] != path.stem: errs.append(f"slug '{d['slug']}' != filename '{path.stem}'")
    if d["url"] not in d["sources"]: errs.append("sources must include url")
    if d["primary_use_case"] not in d["use_cases"]: errs.append("primary_use_case must be one of use_cases")
    ev = {e["id"]: e for e in d["evidence"]}
    if len(ev) != len(d["evidence"]): errs.append("duplicate evidence ids")
    for e in d["evidence"]:
        if e["meets_bar"] and e["kind"] not in ("project-eval-report", "third-party-measurement", "reproduction"):
            errs.append(f"{e['id']}: meets_bar allowed only for project-eval-report, third-party-measurement or reproduction")
        if e.get("finding") == "contradicts" and not any(c["source_url"] == e["url"] and c["status"] == "contradicted" for c in d["claims_checked"]):
            errs.append(f"{e['id']}: finding 'contradicts' needs a claims_checked entry with source_url = this url and status contradicted")
        if e["kind"] == "project-eval-report" and e.get("independent"): errs.append(f"{e['id']}: project-eval-report cannot be independent")
        if e["kind"] == "reproduction" and not e.get("independent") and "author-entry" in d["disclosures"]:
            errs.append(f"{e['id']}: reproduction of the author entry must be independent")
    for c, cell in d["ledger"].items():
        for i in cell.get("evidence_ids", []):
            if i not in ev: errs.append(f"{c}: evidence id {i} not in evidence list")
        if cell["cell"] == "●" and c in ("L1", "L2", "L3", "L4", "L5"):
            ids = cell.get("evidence_ids", [])
            ok = CELL_SCOPES[c]
            for i in ids:
                if i in ev and not set(ev[i]["scopes"]) & ok:
                    errs.append(f"{c}: evidence {i} scopes {ev[i]['scopes']} do not fit this cell (needs one of {sorted(ok)}); use ◐ and put the number in the note")
            good = lambda i: ev.get(i, {}).get("meets_bar") or (c == "L3" and ev.get(i, {}).get("kind") == "enforcement-test")
            pub = {"project-eval-report": "project-published", "third-party-measurement": "third-party-published", "reproduction": "reproduced-by-reviewer", "enforcement-test": "project-published"}
            if ids and len({pub.get(ev[i]["kind"]) for i in ids if i in ev}) > 1: errs.append(f"{c}: evidence_ids mix publishers; split into separate evidence or pick one")
            elif ids and all(i in ev for i in ids) and cell.get("source") != pub.get(ev[ids[0]]["kind"]): errs.append(f"{c}: source '{cell.get('source')}' does not match the cited evidence ({pub.get(ev[ids[0]]['kind'])})")
            if not ids or not all(good(i) for i in ids):
                errs.append(f"{c}: ● in L1-L5 needs evidence_ids that all have meets_bar: true" + (" or kind enforcement-test" if c == "L3" else "") + " (else use ◐)")
    t = d["evidence_tier"]
    kinds_ok = [e for e in d["evidence"] if e["meets_bar"]]
    if t in ("E2", "E3") and not any(e["kind"] == "project-eval-report" and e["meets_bar"] for e in d["evidence"]) and t == "E2":
        errs.append("E2 needs a project-eval-report with meets_bar: true")
    tier_items = [e for e in d["evidence"] if e["kind"] != "enforcement-test"]
    if t == "E0" and tier_items: errs.append("E0 means no measurement found; only enforcement-test items may be listed (use E1)")
    if t == "E1" and not tier_items: errs.append("E1 needs at least one evidence item other than enforcement-test")
    if t == "E1" and any(e["meets_bar"] and e["kind"] == "project-eval-report" for e in d["evidence"]):
        warns.append("E1 declared but a project-eval-report meets the bar; promote to E2 if a reviewer agrees")
    if "author-entry" in d["disclosures"] and t in ("E2", "E3"):
        non_author = [r for r in d["reviewed_by"] if r["scope"] == "tier-promotion" and r["handle"] not in d.get("maintainer_handles", [])]
        if not non_author: errs.append("author-entry at E2/E3 needs a tier-promotion review by a handle not in maintainer_handles")
    if "author-entry" in d["disclosures"] and t not in ("NR", "E2", "E3"):
        warns.append("author-entry normally stays NR until promoted (rubric.md)")
    if d["evidence_tier"] not in ("NR",) and "author-entry" in d["disclosures"] and t in ("E0", "E1"):
        errs.append("author-entry must be NR until a non-author reviewer promotes it to E2/E3")
    # --- contested is DERIVED (LOCKED v1.1) ---
    contradicting = [e for e in d["evidence"] if e.get("finding") == "contradicts"]
    has_c = "contested" in d and d["contested"] is not None
    if contradicting and not has_c:
        errs.append("finding 'contradicts' on " + ", ".join(e["id"] for e in contradicting) + " requires a contested object (derived; see schema.md 2.6)")
    if has_c and not contradicting:
        errs.append("contested is present but no evidence item has finding 'contradicts'; remove contested or fix the finding")
    if has_c and contradicting:
        c = d["contested"]
        ids = [src["evidence_id"] for src in c["sources"]]
        urls = [src["url"] for src in c["sources"]]
        expected_ids = {e["id"] for e in contradicting}
        if set(ids) != expected_ids:
            errs.append("contested.sources evidence_ids " + str(sorted(ids)) + " must equal the contradicting evidence ids " + str(sorted(expected_ids)))
        for src in c["sources"]:
            ev_item = ev.get(src["evidence_id"])
            if ev_item and src["url"] != ev_item["url"]:
                errs.append("contested source " + src["evidence_id"] + " url must equal that evidence item's url")
        for e in contradicting:
            if not any(cl["source_url"] == e["url"] and cl["status"] == "contradicted" for cl in d["claims_checked"]):
                errs.append(e["id"] + ": contested requires a claims_checked entry with this url and status contradicted")
        # Neutral wording: the claim field states the project's headline, not a verdict.
        if any(w in c["claim"].lower() for w in ("debunked", "exposed", "lie", "fraud", "fake", "scam", "proves they")):
            errs.append("contested.claim must be neutral: state the project's headline, not a verdict word")

    # --- take is optional opinion and never feeds evidence (LOCKED v1.1) ---
    if "take" in d and d["take"] is not None:
        take = d["take"]
        if take.get("verdict") == "daily-driver" and take.get("uses_it") is not True:
            errs.append("take.verdict daily-driver requires uses_it: true")
        if take.get("verdict") == "skip" and take.get("uses_it") is True:
            errs.append("take.verdict skip cannot have uses_it: true")
        # The field is ignored for tiers, cells and order. Only a warning if someone
        # tries to treat it as evidence (no structural way to do that). Leave it so.
    if HYPE.search(d["one_line"]): warns.append("one_line contains marketing wording; edit to neutral")
    if d.get("repo") and d["repo"].startswith("https://github.com/") and d["repo_facts"]["stars"]["value"] is None:
        warns.append("GitHub repo but stars not recorded (fetch live and record the date)")
    age = (as_of - dt.date.fromisoformat(str(d["checked_on"]))).days
    if age > 45: warns.append(f"checked_on is {age} days old (>45: flagged stale, plan 2.6)")
    return [f"{path.name}: {e}" for e in errs], [f"{path.name}: {w}" for w in warns]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("paths", nargs="+"); ap.add_argument("--as-of", default=dt.date.today().isoformat())
    a = ap.parse_args(); as_of = dt.date.fromisoformat(a.as_of)
    files = []
    for p in map(pathlib.Path, a.paths):
        files += sorted(p.glob("*.y*ml")) if p.is_dir() else [p]
    E = W = 0; slugs = {}; names = {}; repos = {}  # LOCAL: repos
    for f in files:
        e, w = check(f, as_of); E += len(e); W += len(w)
        for m in e: print("ERROR", m)
        for m in w: print("WARN ", m)
        slugs.setdefault(f.stem, []).append(f)
        try:
            nm = str(yaml.safe_load(f.read_text()).get("name", "")).strip().lower()
            if nm and nm in names: print("ERROR duplicate name", nm, f.name, names[nm]); E += 1
            names.setdefault(nm, f.name)
        except Exception: pass
    # LOCAL: two entries for the same repo (or the same url when there is no repo) are one stack listed twice.
    for f in files:
        try:
            d = yaml.safe_load(f.read_text())
            link = d.get("repo") or d.get("url")
            if not link: continue
            key = link.strip().lower().rstrip("/")
            key = key[:-4] if key.endswith(".git") else key
            key = key.rstrip("/") + (f"#{d['path']}" if d.get("path") else "")
            if key in repos:
                print("ERROR duplicate repo", link, f.name, repos[key]); E += 1
            repos.setdefault(key, f.name)
        except Exception: pass
    for s, fs in slugs.items():
        if len(fs) > 1: print("ERROR duplicate slug", s); E += 1
    print(f"{len(files)} file(s), {E} error(s), {W} warning(s)")
    sys.exit(1 if E else 0)
if __name__ == "__main__":
    main()
