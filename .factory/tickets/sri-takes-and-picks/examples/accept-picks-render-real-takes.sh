#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
need README.md
need data/picks.yaml
python3 scripts/build_readme.py --check || exit 1
[ "$(first_h2 README.md)" = "Sri's picks" ] || { echo "first H2 is not Sri's picks: $(first_h2 README.md)"; exit 1; }
# Superpowers line is Sri's words
grep -F "Tried Superpowers, wasn't that great. BMad is a lot better." README.md || { echo "Superpowers line missing"; exit 1; }
# non-entry lines from data/picks.yaml, Sri's words
grep -F "plain Claude Code, his software factory, Cursor" README.md || { echo "daily setup line missing"; exit 1; }
grep -E 'gstack: never tried' README.md || { echo "gstack never-tried line missing"; exit 1; }
# author marker and unranked
python3 - <<'PY' || exit 1
from pathlib import Path
text = Path("README.md").read_text(encoding="utf-8")
picks, rest = text.split("## Stacks", 1)
assert "Software Factory" in picks and "author's own project" in picks.lower().replace("’","'")
# ranked tables (before Author's entry) must not contain a Software Factory row
ranked = rest.split("## Author's entry")[0]
assert "| [Software Factory]" not in ranked, "Software Factory is in a ranked table"
assert "## Author's entry" in text and "| [Software Factory]" in text.split("## Author's entry", 1)[1]
# no fixture wording
for phrase in ("Illustrative preview", "not a published take", "Fixture reason", "PREVIEW ONLY"):
    assert phrase not in text, phrase
print("ok: picks render")
PY
# the two non-entry lines are driven by data/picks.yaml, not hardcoded only in the generator
python3 - <<'PY' || exit 1
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
import ledgerlib as l
picks = l.load_yaml(l.DATA_DIR / "picks.yaml")
gen = Path("scripts/build_readme.py").read_text(encoding="utf-8")
line = picks["daily_setup"]["line"]
assert line == "plain Claude Code, his software factory, Cursor"
assert line not in gen, "daily setup line is hardcoded in the generator"
print("ok: picks.yaml drives the extra lines")
PY
exit 0
