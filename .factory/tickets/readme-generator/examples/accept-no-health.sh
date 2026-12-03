#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/accept-no-health.sh
. "$(dirname "$0")/lib.sh"
make_entry nodata E1 0 none
echo '{"schema": 1, "entries": {}}' > "$TMP/health.json"
render || exit 1
row="$(grep '^| \[Stack nodata\]' "$TMP/README.md")"
grep -q "not refreshed" <<<"$row" || { echo "row: $row"; exit 1; }
# no star count and no invented zero in the row
if grep -qE '(^|[^0-9a-zA-Z])[0-9]+( |\|)' <<<"$(sed 's/L[0-9]//g; s/example-org\/nodata//; s/Stack nodata//' <<<"$row")"; then echo "row has a number: $row"; exit 1; fi
