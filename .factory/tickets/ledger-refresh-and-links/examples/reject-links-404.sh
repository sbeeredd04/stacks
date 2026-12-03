#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check_links.py
printf '[a](%s/ok) [b](%s/gone)\n' "$API" "$API" > "$TMP/r.md"
out="$(python3 scripts/check_links.py "$TMP/r.md" 2>&1)"; code=$?
[ "$code" -eq 1 ] || { echo "expected exit 1, got $code: $out"; exit 1; }
echo "$out" | grep -q "/gone" || { echo "dead URL not named: $out"; exit 1; }
! echo "$out" | grep -q "FAIL.*/ok" || { echo "live URL reported as dead"; exit 1; }
