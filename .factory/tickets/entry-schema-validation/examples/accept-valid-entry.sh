#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/accept-valid-entry.sh
. "$(dirname "$0")/lib.sh"
valid_entry good https://github.com/example-org/good > "$TMP/good.yaml"
out="$(python3 scripts/validate.py --entries "$TMP" 2>&1)"; code=$?
[ "$code" -eq 0 ] && grep -q "ok: 1 entries" <<<"$out" || { echo "$out"; exit 1; }
