#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
python3 - <<'PY' || exit 1
import copy, datetime as dt, sys
sys.path.insert(0, "scripts")
import build_readme as br, ledgerlib as l
as_of = dt.date(2026, 12, 3)
entries = [e for _, e in l.load_entries()]
tax, site = l.load_yaml(l.DATA_DIR / "taxonomy.yaml"), l.load_yaml(l.DATA_DIR / "site.yaml")
assert any(isinstance(e.get("take"), dict) for e in entries), "no takes loaded; sync first"
plain = copy.deepcopy(entries)
for e in plain:
    e.pop("take", None)
def tables(text):
    # ranked + archive + author rows, name and cells only (not the section chrome)
    return [l for l in text.splitlines() if l.startswith("| [")]
with_t = br.render(entries, tax, site, as_of)
without = br.render(plain, tax, site, as_of)
assert tables(with_t) == tables(without), "takes changed an evidence table"
# Software Factory still NR / author section
assert "## Author's entry" in with_t
print("ok: tables identical with and without takes")
PY
exit 0
