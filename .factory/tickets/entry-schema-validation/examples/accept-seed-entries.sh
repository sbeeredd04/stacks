#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/accept-seed-entries.sh
. "$(dirname "$0")/lib.sh"
out="$(python3 scripts/validate.py 2>&1)"; code=$?
[ "$code" -eq 0 ] && grep -q "ok: 3 entries" <<<"$out" || { echo "$out"; exit 1; }
count="$(grep -l '^seed: true' entries/*.yaml | wc -l)"
[ "$count" -eq 3 ] || { echo "expected 3 seed entries, found $count"; exit 1; }
