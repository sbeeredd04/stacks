#!/usr/bin/env bash
# The public retro skill is shipped under skills/retro, licensed MIT, linked
# from a From Sri line, and called out in the three-scope license note.
. "$(dirname "$0")/lib.sh"
need skills/retro/SKILL.md
need skills/retro/README.md
need skills/retro/LICENSE
need README.md
need data/picks.yaml
grep -q "MIT License" skills/retro/LICENSE || { echo "skills/retro/LICENSE is not MIT"; exit 1; }
grep -q "Copyright (c) 2026 Sri Ujjwal Reddy Beereddy" skills/retro/LICENSE || { echo "unexpected copyright line"; exit 1; }
# skill body is present
grep -q "^name: retro" skills/retro/SKILL.md || { echo "SKILL.md missing name: retro"; exit 1; }
python3 scripts/build_readme.py --check || exit 1
[ "$(first_h2 README.md)" = "Sri's picks" ] || { echo "first H2 is not Sri's picks"; exit 1; }
# license note: three linked scopes
grep -E '\[CC0 1\.0\]\(LICENSE-DATA\)' README.md || { echo "CC0 license link missing"; exit 1; }
grep -E '\[MIT\]\(LICENSE\)' README.md || { echo "scripts MIT license link missing"; exit 1; }
grep -E '\[MIT\]\(skills/retro/LICENSE\)' README.md || { echo "skills MIT license link missing"; exit 1; }
# From Sri line near the picks, before the ledger tables
python3 - <<'PY' || exit 1
from pathlib import Path
text = Path("README.md").read_text(encoding="utf-8")
picks, rest = text.split("## Stacks", 1)
assert "From Sri" in picks, "From Sri line is not near the picks"
assert "[retro](skills/retro/)" in picks, "From Sri does not link to skills/retro/"
assert "own skill" in picks.lower()
for phrase in ("no take", "no tier"):
    assert phrase in picks.lower(), phrase
assert "ledger tables" in picks.lower() or "the tables" in picks.lower()
# not a table row, not a take/verdict heading about the skill
assert "| [retro]" not in rest and "| [Retro]" not in rest
assert "### " + "retro" not in picks.lower()
print("ok: retro skill in README, not in tables")
PY
# listing is driven by data/picks.yaml
python3 - <<'PY' || exit 1
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
import ledgerlib as l
picks = l.load_yaml(l.DATA_DIR / "picks.yaml")
skills = picks.get("own_skills") or []
assert skills, "own_skills missing from data/picks.yaml"
item = next(s for s in skills if s.get("name") == "retro")
assert item["path"] == "skills/retro/"
assert item["line"]
gen = Path("scripts/build_readme.py").read_text(encoding="utf-8")
assert item["line"] not in gen, "From Sri line is hardcoded in the generator"
assert item["path"] not in gen or "own_skills" in gen
print("ok: From Sri is data-driven")
PY
exit 0
