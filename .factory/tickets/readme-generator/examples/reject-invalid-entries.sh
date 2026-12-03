#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/reject-invalid-entries.sh
. "$(dirname "$0")/lib.sh"
make_entry one E1 0 none
make_entry two E1 0 none
sed -i 's#example-org/two#example-org/one#' "$TMP/entries/two.yaml"
echo '{"schema": 1, "entries": {}}' > "$TMP/health.json"
out="$(render 2>&1)"; code=$?
[ "$code" -eq 1 ] || { echo "expected exit 1, got $code"; exit 1; }
[ ! -e "$TMP/README.md" ] || { echo "README was written for invalid input"; exit 1; }
grep -qi "duplicate repo" <<<"$out" || { echo "$out"; exit 1; }
