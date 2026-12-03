#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check.sh
[ -f README.md ] || { echo "README.md missing"; exit 1; }
cp README.md "$TMP/README.bak"
trap 'cp "$TMP/README.bak" README.md; kill $SRV 2>/dev/null; rm -rf "$TMP"' EXIT
echo "hand edit" >> README.md
out="$(bash scripts/check.sh --offline 2>&1)"; code=$?
[ "$code" -ne 0 ] || { echo "gate passed with a stale README"; exit 1; }
echo "$out" | grep -qi "out of date" || { echo "gate did not report the stale README: $out"; exit 1; }
