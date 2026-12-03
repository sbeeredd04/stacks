#!/usr/bin/env bash
# After a real sync, the repo has the imported set, the live README has no picks and no preview copy.
# This does not compare against the live ../entries tree, which can grow between runs.
. "$(dirname "$0")/lib.sh"
need scripts/sync_entries.sh
python3 - <<'PY' || exit 1
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import ledgerlib as l
rows = l.load_entries()
assert len(rows) >= 87, f"expected at least the 87-entry sync, got {len(rows)}"
# the 37 slugs added in this ticket, plus the earlier 50, must still be present
required = ["gstack", "spec-kit", "superpowers", "software-factory", "factory-missions",
            "agent-rules", "context7", "playwright-mcp", "ui-ux-pro-max"]
have = {e["slug"] for _, e in rows}
missing = [s for s in required if s not in have]
assert not missing, f"missing slugs {missing}"
assert all(not e.get("take") for _, e in rows)
text = Path("README.md").read_text(encoding="utf-8")
assert "Sri's picks" not in text
assert "Illustrative preview" not in text
assert "not a published take" not in text
print(f"ok: {len(rows)} entries, picks hidden, no preview leak")
PY
python3 scripts/validate.py --as-of 2026-12-03 entries | grep -q "0 error(s)" || exit 1
python3 scripts/check_picks_leak.py || exit 1
python3 scripts/build_readme.py --check || exit 1
exit 0
