#!/usr/bin/env bash
# run: bash .factory/tickets/sync-spec-v1-1/examples/accept-valid-take.sh
. "$(dirname "$0")/lib.sh"
mutate withtake 'd["take"] = {"by": "sri", "verdict": "recommended", "uses_it": True, "line": "Illustrative test line.", "date": "2026-12-03"}'
out="$(python3 scripts/validate.py --as-of 2026-12-03 "$TMP" 2>&1)"; code=$?
[ "$code" -eq 0 ] || { echo "$out"; exit 1; }
