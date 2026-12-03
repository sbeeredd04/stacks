#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-deterministic.sh
. "$(dirname "$0")/lib.sh"
entry one E1 2 3 2026-12-01
entry two E0 0 none none
check_valid
render || exit 1
cp "$TMP/README.md" "$TMP/first.md"
render || exit 1
cmp "$TMP/first.md" "$TMP/README.md" || { echo "two renders differ"; exit 1; }
render --check || { echo "--check failed on a fresh render"; exit 1; }
grep -q "https://github.com/sbeeredd04/stacks" "$TMP/README.md" || { echo "repo name link missing"; exit 1; }
