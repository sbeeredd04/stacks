#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-entries/examples/accept-valid-entry.sh
. "$(dirname "$0")/lib.sh"
mutate good 'pass'
out="$(python3 scripts/validate.py --as-of 2026-12-03 "$TMP" 2>&1)"; code=$?
[ "$code" -eq 0 ] && grep -q "0 error(s)" <<<"$out" || { echo "$out"; exit 1; }
