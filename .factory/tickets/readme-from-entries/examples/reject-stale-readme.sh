#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/reject-stale-readme.sh
. "$(dirname "$0")/lib.sh"
entry one E1 0 1 2026-12-01
check_valid
render || exit 1
echo "hand edit" >> "$TMP/README.md"
out="$(render --check 2>&1)"; code=$?
[ "$code" -eq 1 ] && grep -qi "out of date" <<<"$out" || { echo "code=$code out=$out"; exit 1; }
