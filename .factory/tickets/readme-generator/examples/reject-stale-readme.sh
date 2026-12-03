#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/reject-stale-readme.sh
. "$(dirname "$0")/lib.sh"
make_entry one E1 0 none
echo '{"schema": 1, "entries": {}}' > "$TMP/health.json"
render || exit 1
echo "hand edit" >> "$TMP/README.md"
out="$(render --check 2>&1)"; code=$?
[ "$code" -eq 1 ] && grep -qi "out of date" <<<"$out" || { echo "code=$code out=$out"; exit 1; }
