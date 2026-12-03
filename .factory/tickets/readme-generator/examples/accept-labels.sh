#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/accept-labels.sh
. "$(dirname "$0")/lib.sh"
make_entry seeded E1 0 none "seed: true" "seed_note: Single-person pass; needs a second reviewer."
make_entry mine NR 0 author-entry
make_entry plain E0 0 none
echo '{"schema": 1, "entries": {}}' > "$TMP/health.json"
render || exit 1
grep -qi "seed entries are unreviewed drafts" "$TMP/README.md" || { echo "no seed banner"; exit 1; }
grep '^| \[Stack seeded\]' "$TMP/README.md" | grep -q "seed" || { echo "seed row not marked"; exit 1; }
grep -q "^## Author's entry" "$TMP/README.md" || { echo "no author section"; exit 1; }
# the author entry is not in the ranked table, and its section comes after the table
table_names | grep -q '^mine$' && { echo "author entry is in the ranked table"; exit 1; }
last_table_line="$(grep -n '^| \[Stack ' "$TMP/README.md" | tail -1 | cut -d: -f1)"
author_line="$(grep -n "^## Author's entry" "$TMP/README.md" | cut -d: -f1)"
[ "$author_line" -gt "$last_table_line" ] || { echo "author section before the table"; exit 1; }
grep -q "Stack mine" <(sed -n "${author_line},\$p" "$TMP/README.md") || { echo "author entry missing from its section"; exit 1; }
