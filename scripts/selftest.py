#!/usr/bin/env python3
"""VENDORED from the Stacks Ledger spec (Product, locked v1) 2026-12-03: spec/tools/selftest.py (LOCAL: paths).
Self-test: fixtures must pass; each mutation must fail. Writes only to a temp dir."""
import copy, pathlib, subprocess, sys, tempfile, yaml
HERE = pathlib.Path(__file__).resolve().parent
FIX = HERE.parent / "tests" / "fixtures"  # LOCAL: fixtures live under tests/
def run(d):
    r = subprocess.run([sys.executable, str(HERE / "validate.py"), "--as-of", "2026-12-03", str(d)], capture_output=True, text=True)
    return r.returncode, r.stdout
rc, out = run(FIX); assert rc == 0, out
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
res = [mut(*t) for t in tests] + [pos_third_party()]
sys.exit(0 if all(res) else 1)
