#!/usr/bin/env bash
# A picks.yaml that fails the schema must stop the generator from writing a README.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
need data/picks.schema.json
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
printf 'not: valid\n' > "$TMP/picks.yaml"
cp README.md "$TMP/README.bak"
# write into a temp out so the live README is not touched
out="$(python3 scripts/build_readme.py --picks "$TMP/picks.yaml" --out "$TMP/README.md" --methodology "$TMP/METHODOLOGY.md" --as-of 2026-12-03 --skip-validate 2>&1)" || code=$?
[ "${code:-0}" -eq 1 ] || { echo "expected exit 1 for invalid picks.yaml, got ${code:-0}: $out"; exit 1; }
echo "$out" | grep -qiE "picks.yaml|schema|invalid" || { echo "error did not mention picks.yaml: $out"; exit 1; }
[ ! -s "$TMP/README.md" ] || { echo "README was written despite invalid picks.yaml"; exit 1; }
exit 0
