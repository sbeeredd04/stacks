#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/reject-invalid-entries.sh
. "$(dirname "$0")/lib.sh"
entry one E1 0 1 2026-12-01
entry two E1 0 1 2026-12-01 'd["repo"] = "https://example.com/ONE/"'
out="$(render 2>&1)"; code=$?
[ "$code" -eq 1 ] || { echo "expected exit 1, got $code"; exit 1; }
[ ! -e "$TMP/README.md" ] || { echo "README was written for invalid input"; exit 1; }
grep -qi "duplicate repo" <<<"$out" || { echo "$out"; exit 1; }
