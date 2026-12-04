#!/usr/bin/env bash
# A picks.yaml with an own_skills path outside skills/ must not write a README.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
need data/picks.schema.json
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
python3 - "$TMP/picks.yaml" <<'PY'
from pathlib import Path
import sys, yaml
sys.path.insert(0, "scripts")
import ledgerlib as l
data = l.load_yaml(l.DATA_DIR / "picks.yaml")
data["own_skills"] = [{"name": "retro", "path": "entries/retro/", "line": "should be rejected"}]
Path(sys.argv[1]).write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
PY
out="$(python3 scripts/build_readme.py --picks "$TMP/picks.yaml" --out "$TMP/README.md" --methodology "$TMP/METHODOLOGY.md" --as-of 2026-12-03 --skip-validate 2>&1)" || code=$?
[ "${code:-0}" -eq 1 ] || { echo "expected exit 1 for own_skills path outside skills/, got ${code:-0}: $out"; exit 1; }
echo "$out" | grep -qiE "picks.yaml|schema|invalid|own_skills|skills/" || { echo "error did not mention the bad picks: $out"; exit 1; }
[ ! -s "$TMP/README.md" ] || { echo "README was written despite invalid own_skills"; exit 1; }
exit 0
