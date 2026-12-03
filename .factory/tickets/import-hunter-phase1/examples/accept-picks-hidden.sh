#!/usr/bin/env bash
# No entry has a take, so the generated README must not contain a Sri's picks section.
. "$(dirname "$0")/lib.sh"
[ "$(entries_count)" -eq 50 ] || { echo "expected 50 entries before checking picks/README, got $(entries_count)"; exit 1; }
python3 scripts/build_readme.py --check || exit 1
python3 - <<'PY' || exit 1
import sys; sys.path.insert(0, "scripts")
import ledgerlib as l, build_readme as br, datetime as dt
entries = [e for _, e in l.load_entries()]
assert all(not e.get("take") for e in entries), [e["slug"] for e in entries if e.get("take")]
text = br.README.read_text(encoding="utf-8")
assert "Sri's picks" not in text, "picks section present despite no takes"
assert "BMad Method" in text and "Caveman" in text, "README does not reflect the imported set"
assert "## Author's entry" in text and "Software Factory" in text
# author entry is not a ranked row
ranked = [line for line in text.splitlines() if line.startswith("| [") and "Software Factory" in line]
# it may appear in the author table, which is fine; it must not appear before that heading
before = text.split("## Author's entry")[0]
assert "Software Factory" not in before or before.count("Software Factory") == 0 or "| [Software Factory]" not in before
assert "| [Software Factory]" not in before, "author entry listed in a ranked table"
print("ok: picks hidden, author section present")
PY
