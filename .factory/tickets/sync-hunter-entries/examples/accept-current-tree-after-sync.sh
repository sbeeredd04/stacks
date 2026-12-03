#!/usr/bin/env bash
# After the real sync, the repo set matches entry research and the live README has no picks and no preview copy.
. "$(dirname "$0")/lib.sh"
need scripts/sync_entries.sh
SRC="$(cd "$ROOT/../entries" && pwd)"
[ -d "$SRC" ] || { echo "no ../entries"; exit 1; }
python3 - "$SRC" <<'PY' || exit 1
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import ledgerlib as l
src = {e["slug"] for _, e in l.load_entries(Path(sys.argv[1]))}
dst = {e["slug"] for _, e in l.load_entries()}
if src != dst:
    print("slug set differs; only-repo", sorted(dst-src), "only-source", sorted(src-dst))
    sys.exit(1)
assert all(not e.get("take") for _, e in l.load_entries())
text = Path("README.md").read_text(encoding="utf-8")
assert "Sri's picks" not in text
assert "Illustrative preview" not in text
assert "not a published take" not in text
print(f"ok: {len(dst)} entries, picks hidden, no preview leak")
PY
python3 scripts/validate.py --as-of 2026-12-03 entries | grep -q "0 error(s)" || exit 1
python3 scripts/check_picks_leak.py || exit 1
python3 scripts/build_readme.py --check || exit 1
exit 0
