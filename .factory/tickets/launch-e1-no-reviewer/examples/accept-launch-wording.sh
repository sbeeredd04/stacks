#!/usr/bin/env bash
# Launch docs are honest: author-checked seeds, no outside reviewer, E1 max, factory entry stays NR.
. "$(dirname "$0")/lib.sh"
need README.md
need METHODOLOGY.md
need CONTRIBUTING.md
need DISCLOSURES.md
need data/site.yaml
need entries/software-factory.yaml
python3 scripts/build_readme.py --check || exit 1

python3 - <<'PY' || exit 1
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
import ledgerlib as l
import yaml

site = l.load_yaml(l.DATA_DIR / "site.yaml")
assert site.get("launch_max_tier") == "E1", site.get("launch_max_tier")
assert site.get("outside_reviewer") is False
line = site.get("author_check_line") or ""
assert "seeded and checked by the author" in line.lower()
assert "no outside reviewer yet" in line.lower()

readme = Path("README.md").read_text(encoding="utf-8")
meth = Path("METHODOLOGY.md").read_text(encoding="utf-8")
contrib = Path("CONTRIBUTING.md").read_text(encoding="utf-8")
disc = Path("DISCLOSURES.md").read_text(encoding="utf-8")

# Honest line present; old "a reviewer will sign" wording gone from live docs.
for name, text in ("README", readme), ("METHODOLOGY", meth), ("CONTRIBUTING", contrib), ("DISCLOSURES", disc):
    assert "seeded and checked by the author" in text.lower() or name != "README"
    for banned in (
        "stay marked until a reviewer signs an entry",
        "stay marked until a reviewer signs",
        "unreviewed drafts: nobody except the person who drafted them",
        "until published numbers exist and a non-author reviewer signs",
        "until published numbers exist and a non-author reviewer promotes",
        "a non-author reviewer may promote it once published numbers exist",
        "until a reviewer who is not the author signs it",
    ):
        assert banned not in text.lower(), f"{name} still has: {banned}"

assert "seeded and checked by the author" in readme.lower()
assert "no outside reviewer yet" in readme.lower()
assert "## Launch policy" in meth
assert "maximum published tier is **E1**" in meth
assert "No entry is promoted to E2" in meth
assert "Software Factory entry stays **NR**" in meth
assert "no non-author reviewer" in meth.lower()

# Live tables do not assign E2 or E3
for p, e in l.load_entries():
    assert e["evidence_tier"] not in ("E2", "E3"), e["slug"]
    if e["slug"] == "software-factory":
        assert e["evidence_tier"] == "NR"
        assert "author-entry" in (e.get("disclosures") or [])

# Author entry stays out of ranked tables
ranked, _, rest = readme.partition("## Author's entry")
assert "## Author's entry" in readme
assert "| [Software Factory]" not in ranked
assert "| [Software Factory]" in rest
print("ok: launch wording")
PY

# The honest line is driven by data/site.yaml, not only hardcoded in the generator.
python3 - <<'PY' || exit 1
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
import ledgerlib as l
site = l.load_yaml(l.DATA_DIR / "site.yaml")
line = site["author_check_line"]
gen = Path("scripts/build_readme.py").read_text(encoding="utf-8")
assert line not in gen, "author_check_line is hardcoded in the generator"
print("ok: site.yaml drives the honest line")
PY
exit 0
