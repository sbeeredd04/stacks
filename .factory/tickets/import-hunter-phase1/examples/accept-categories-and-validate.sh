#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
python3 scripts/validate.py --as-of 2026-12-03 entries | tee /tmp/val.txt | grep -q "50 file(s), 0 error(s)" || { echo "validator failed"; cat /tmp/val.txt; exit 1; }
python3 - <<'PY' || exit 1
import sys; sys.path.insert(0, "scripts")
import ledgerlib as l, build_readme as br
tax = l.load_yaml(l.DATA_DIR / "taxonomy.yaml")
entries = [e for _, e in l.load_entries()]
text = br.README.read_text(encoding="utf-8")
# live (non-NR, not archived-section) categories must have a heading
from datetime import date
as_of = date(2026, 12, 3)
after = tax.get("archive_section_after_days", 180)
live_cats = {e["category"] for e in entries if e["evidence_tier"] != "NR" and not br.is_archived(e, as_of, after)}
for cat in live_cats:
    heading = "## " + br.HEADINGS.get(cat, cat)
    assert heading in text, f"missing heading {heading}"
print("ok: all live categories headed")
PY
