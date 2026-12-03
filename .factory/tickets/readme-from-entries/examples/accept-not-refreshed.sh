#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-not-refreshed.sh
. "$(dirname "$0")/lib.sh"
entry nodata E1 0 none none
check_valid
render || exit 1
row="$(grep '^| \[Name nodata\]' "$TMP/README.md")"
grep -q "not refreshed" <<<"$row" || { echo "row: $row"; exit 1; }
# the stars cell is the one that says not refreshed; it must hold no digits
stars_cell="$(awk -F'|' '{for(i=1;i<=NF;i++) if ($i ~ /not refreshed/) {print $i; exit}}' <<<"$row")"
grep -q '[0-9]' <<<"$stars_cell" && { echo "stars cell has a number: $stars_cell"; exit 1; }
exit 0
