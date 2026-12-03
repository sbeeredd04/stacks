#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-entries/examples/accept-seed-entries.sh
cd "$(git rev-parse --show-toplevel)" || exit 2
out="$(python3 scripts/validate.py --as-of 2026-12-03 entries 2>&1)"; code=$?
[ "$code" -eq 0 ] && grep -q "^3 file(s), 0 error(s)" <<<"$out" || { echo "$out"; exit 1; }
python3 - <<'PY' || exit 1
import glob, yaml
files = sorted(glob.glob("entries/*.yaml"))
assert [f.split("/")[-1] for f in files] == ["gstack.yaml", "spec-kit.yaml", "superpowers.yaml"], files
for f in files:
    d = yaml.safe_load(open(f))
    assert not [r for r in d["reviewed_by"] if r["scope"] == "entry"], f"{f} already has an entry review"
PY
