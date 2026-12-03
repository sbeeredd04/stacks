# VENDORED from the Stacks Ledger spec (Product, locked): spec/tools/selftest.py. LOCAL: paths only.
#!/usr/bin/env python3
"""Self-test: fixtures must pass; each mutation must fail. Writes only to a temp dir."""
import copy, pathlib, subprocess, sys, tempfile, yaml
HERE = pathlib.Path(__file__).resolve().parent
FIX = HERE.parent / "tests" / "fixtures"  # LOCAL: fixtures live under tests/
def run(d):
    r = subprocess.run([sys.executable, str(HERE / "validate.py"), "--as-of", "2026-12-03", str(d)], capture_output=True, text=True)
    return r.returncode, r.stdout
# LOCAL: only placeholder-*.yaml are entry fixtures; other YAML in this folder is not.
import tempfile as _tmp
with _tmp.TemporaryDirectory() as _t:
    _td = pathlib.Path(_t)
    for _f in sorted(FIX.glob("placeholder-*.yaml")):
        (_td / _f.name).write_bytes(_f.read_bytes())
    rc, out = run(_td); assert rc == 0, out

def pos(name, base, fn):
    d = yaml.safe_load((FIX / f"{base}.yaml").read_text()); fn(d)
    with tempfile.TemporaryDirectory() as t:
        path = pathlib.Path(t) / f"{base}.yaml"; path.write_text(yaml.safe_dump(d, allow_unicode=True))
        rc, out = run(path); print(("PASS " if rc == 0 else "FAIL ") + name + ("" if rc == 0 else "\n"+out)); return rc == 0

def add_contradict(d, with_contested=True, with_claim=True, bad_url=False, extra_source=False, loaded_claim=False, missing_id_mismatch=False):
    ev = {"id": "ev9", "kind": "third-party-measurement", "url": "https://example.com/jetbrains", "date": "2026-07-28",
          "scopes": ["output-size"], "finding": "contradicts", "independent": True, "meets_bar": False}
    d["evidence"].append(ev)
    if with_claim:
        d["claims_checked"].append({"claim": "Advertised token savings.", "source_url": "https://example.com/jetbrains", "status": "contradicted", "date": "2026-12-03", "note": "Illustrative placeholder."})
    if with_contested:
        src = {"url": ("https://example.com/WRONG" if bad_url else "https://example.com/jetbrains"), "evidence_id": "ev9", "note": "Illustrative placeholder."}
        sources = [src]
        if extra_source:
            sources.append({"url": "https://example.com/other", "evidence_id": "ev1"})
        d["contested"] = {"claim": ("The advertised savings are a fraud." if loaded_claim else "The project advertises a token-saving figure; a third-party test measured a smaller figure."), "sources": sources}

def pos_third_party():
    d = yaml.safe_load((FIX / "placeholder-stack-e2.yaml").read_text())
    d["evidence_tier"] = "E1"; d["reviewed_by"] = []
    d["evidence"] = [{"id": "ev1", "kind": "third-party-measurement", "url": "https://example.com/tp", "date": "2026-12-03", "scopes": ["vs-no-stack-baseline"],
        "task_set": "t", "n": 5, "arms": "a", "model_or_host": "m", "method_url": "https://example.com/m", "caveats_published": True, "finding": "null-result", "independent": True, "meets_bar": True}]
    d["ledger"]["L1"] = {"cell": "●", "link": "https://example.com/tp", "source": "third-party-published", "evidence_ids": ["ev1"], "note": "x"}
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "placeholder-stack-e2.yaml"; p.write_text(yaml.safe_dump(d, allow_unicode=True))
        rc, out = run(p); print(("PASS " if rc == 0 else "FAIL ") + "E1 entry may have L1 ● from a third-party measurement (must NOT fail)" + ("" if rc == 0 else out)); return rc == 0
def mut(name, base, fn):
    d = yaml.safe_load((FIX / f"{base}.yaml").read_text())
    if fn is None:
        d["ledger"]["L3"] = {"cell": "●", "link": "https://example.com/t", "source": "project-published", "evidence_ids": ["ev1"], "note": "x"}
        d["evidence"] = [{"id": "ev1", "kind": "enforcement-test", "url": "https://example.com/t", "date": "2026-12-03", "scopes": ["component-behavior"], "meets_bar": False}]
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / f"{base}.yaml"; p.write_text(yaml.safe_dump(d, allow_unicode=True))
            rc, out = run(p); print(("PASS " if rc == 0 else "FAIL ") + name + ("" if rc == 0 else out)); return rc == 0
    fn(d)
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / f"{base}.yaml"; p.write_text(yaml.safe_dump(d, allow_unicode=True))
        rc, out = run(p); ok = rc == 1
        print(("PASS " if ok else "FAIL ") + name); return ok
tests = [
 ("unknown tag value", "placeholder-stack-e2", lambda d: d["layers"].append("vibes")),
 ("prompt-mode without mode_axis", "placeholder-prompt-mode", lambda d: d.pop("mode_axis")),
 ("stack with mode_axis", "placeholder-stack-e2", lambda d: d.update(mode_axis="output-terseness")),
 ("n/a on a cell the category does not allow", "placeholder-stack-e2", lambda d: d["ledger"]["L7"].update(cell="–", na_reason="x")),
 ("● without a link", "placeholder-stack-e2", lambda d: d["ledger"]["L2"].update(cell="●", link=None)),
 ("● in L1 with no evidence id", "placeholder-stack-e2", lambda d: d["ledger"]["L1"].pop("evidence_ids")),
 ("E2 with evidence not meeting E2", "placeholder-stack-e2", lambda d: d["evidence"][0].update(meets_bar=False)),
 ("E2 without reviewer", "placeholder-stack-e2", lambda d: d.update(reviewed_by=[])),
 ("E0 with a ● measurement cell", "placeholder-prompt-mode", lambda d: d["ledger"]["L5"].update(cell="●", link="https://example.com/x", source="project-published")),
 ("E0 with evidence listed", "placeholder-prompt-mode", lambda d: d["evidence"].append({"id":"ev1","kind":"anecdote","url":"https://example.com/a","date":"2026-12-03","scopes":["other"],"meets_bar":False})),
 ("L3 ● on enforcement-test is allowed at E0 (must NOT fail)", "placeholder-prompt-mode", None),
 ("third-party item without finding", "placeholder-stack-e2", lambda d: d["evidence"].append({"id":"ev2","kind":"third-party-measurement","url":"https://example.com/x","date":"2026-12-03","scopes":["other"],"meets_bar":False})),
 ("contradicts finding without a contradicted claim", "placeholder-stack-e2", lambda d: d["evidence"].append({"id":"ev2","kind":"third-party-measurement","url":"https://example.com/x","date":"2026-12-03","scopes":["other"],"meets_bar":False,"finding":"contradicts"})),
 ("cell source does not match evidence publisher", "placeholder-stack-e2", lambda d: d["ledger"]["L1"].update(source="third-party-published")),
 ("author entry promoted by itself", "placeholder-author-entry", lambda d: (d.update(evidence_tier="E2"), d.update(reviewed_by=[{"handle":"list-maintainer","date":"2026-12-03","scope":"tier-promotion"}]))),
 ("NR without author-entry disclosure", "placeholder-author-entry", lambda d: d.update(disclosures=[])),
 ("stars value without checked date", "placeholder-stack-e2", lambda d: d["repo_facts"]["stars"].update(checked=None)),
 ("L1 ● citing evidence of the wrong scope", "placeholder-stack-e2", lambda d: d["evidence"][0].update(scopes=["component-vs-alternative"])),
 ("unknown use case mixed with a real one", "placeholder-stack-e2", lambda d: d["use_cases"].append("unknown")),
 ("missing sources", "placeholder-stack-e2", lambda d: d.pop("sources")),
 ("one_line over 140 chars", "placeholder-stack-e2", lambda d: d.update(one_line="x" * 141)),
 ("slug not matching filename", "placeholder-stack-e2", lambda d: d.update(slug="other-name")),
]
take_and_contested_fail = [
 ("contested without a contradicts finding", "placeholder-stack-e2", lambda d: d.update(contested={"claim": "x", "sources": [{"url": "https://example.com/placeholder-stack/eval", "evidence_id": "ev1"}]})),
 ("contradicts finding without contested object", "placeholder-stack-e2", lambda d: add_contradict(d, with_contested=False, with_claim=True)),
 ("contested source url does not match evidence url", "placeholder-stack-e2", lambda d: add_contradict(d, bad_url=True)),
 ("contested sources do not cover every contradicts item", "placeholder-stack-e2", lambda d: add_contradict(d, extra_source=True)),
 ("contested.claim uses a verdict word", "placeholder-stack-e2", lambda d: add_contradict(d, loaded_claim=True)),
 ("take with unknown author", "placeholder-stack-e2", lambda d: d.update(take={"by": "someone-else", "verdict": "recommended", "uses_it": False, "line": "placeholder", "date": "2026-12-03"})),
 ("take with unknown verdict", "placeholder-stack-e2", lambda d: d.update(take={"by": "sri", "verdict": "must-have", "uses_it": True, "line": "placeholder", "date": "2026-12-03"})),
 ("take.line over 200 chars", "placeholder-stack-e2", lambda d: d.update(take={"by": "sri", "verdict": "recommended", "uses_it": False, "line": "x"*201, "date": "2026-12-03"})),
 ("take daily-driver with uses_it false", "placeholder-stack-e2", lambda d: d.update(take={"by": "sri", "verdict": "daily-driver", "uses_it": False, "line": "placeholder", "date": "2026-12-03"})),
 ("take skip with uses_it true", "placeholder-stack-e2", lambda d: d.update(take={"by": "sri", "verdict": "skip", "uses_it": True, "line": "placeholder", "date": "2026-12-03"})),
]
def pos_contested():
    return pos("valid contested object with contradicts finding and contradicted claim (must NOT fail)", "placeholder-stack-e2", lambda d: add_contradict(d))
def pos_take():
    return pos("valid take object, clearly a placeholder (must NOT fail)", "placeholder-stack-e2",
               lambda d: d.update(take={"by": "sri", "verdict": "situational", "uses_it": False, "line": "Illustrative placeholder take; not Sri's words.", "date": "2026-12-03", "why": ["Placeholder reason."]}))
def pos_take_does_not_change_tier():
    # A skip take on an E2 entry must still be E2; validator must accept it.
    return pos("take is ignored for tiers: E2 entry with skip take stays valid E2 (must NOT fail)", "placeholder-stack-e2",
               lambda d: d.update(take={"by": "sri", "verdict": "skip", "uses_it": False, "line": "Illustrative placeholder; take must not demote the tier.", "date": "2026-12-03"}))
res = [mut(*t) for t in tests] + [mut(*t) for t in take_and_contested_fail] + [pos_third_party(), pos_contested(), pos_take(), pos_take_does_not_change_tier()]
sys.exit(0 if all(res) else 1)
