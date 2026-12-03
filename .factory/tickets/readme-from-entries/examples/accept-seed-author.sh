#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-seed-author.sh
. "$(dirname "$0")/lib.sh"
entry seeded E1 0 1 2026-12-01
entry reviewed E1 0 1 2026-12-01 'd["reviewed_by"] = [{"handle": "someone", "date": "2026-12-03", "scope": "entry"}]'
entry mine NR 0 1 2026-12-01
check_valid
render || exit 1
grep -qi "seed entries are unreviewed drafts" "$TMP/README.md" || { echo "no seed banner"; exit 1; }
grep '^| \[Name seeded\]' "$TMP/README.md" | grep -q "seed" || { echo "seed row not marked"; exit 1; }
grep '^| \[Name reviewed\]' "$TMP/README.md" | grep -q "seed" && { echo "reviewed row marked seed"; exit 1; }
grep -q "^## Author's entry" "$TMP/README.md" || { echo "no author section"; exit 1; }
names '^## Stacks' | grep -q '^mine$' && { echo "author entry is in the ranked table"; exit 1; }
[ "$(names "^## Author's entry")" = "mine" ] || { echo "author entry missing from its section"; exit 1; }
a="$(grep -n "^## Author's entry" "$TMP/README.md" | cut -d: -f1)"; t="$(grep -n '^## Stacks' "$TMP/README.md" | cut -d: -f1)"
[ "$a" -gt "$t" ] || { echo "author section must follow the tables"; exit 1; }
