#!/usr/bin/env bash
# run: expects refresh to exit 1, name the repo, and leave the file untouched
. "$(dirname "$0")/lib.sh"; need refresh.py
seed gone https://github.com/octo/missing
cp "$TMP/entries/gone.yaml" "$TMP/before.yaml"
out="$(python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" 2>&1)"; code=$?
[ "$code" -eq 1 ] || { echo "expected exit 1, got $code: $out"; exit 1; }
echo "$out" | grep -q "octo/missing" || { echo "error output does not name the repo: $out"; exit 1; }
cmp "$TMP/before.yaml" "$TMP/entries/gone.yaml" || { echo "file changed despite the error"; exit 1; }
