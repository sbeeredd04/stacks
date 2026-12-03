#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-status-archive.sh
. "$(dirname "$0")/lib.sh"
entry s-active E0 0 1 2026-11-23
entry s-slow E0 0 1 2026-10-04
entry s-stale E0 0 1 2026-08-25
entry s-old E0 0 1 2026-05-17
entry s-archived E0 0 1 2026-11-23 'd["repo_facts"]["archived"] = True'
check_valid
render || exit 1
row() { grep "^| \[Name $1\]" "$TMP/README.md"; }
grep -q "| active |" <<<"$(row s-active)" || { echo "active: $(row s-active)"; exit 1; }
grep -q "| slow |" <<<"$(row s-slow)" || { echo "slow: $(row s-slow)"; exit 1; }
grep -q "| stale |" <<<"$(row s-stale)" || { echo "stale: $(row s-stale)"; exit 1; }
grep -q "| archived |" <<<"$(row s-archived)" || { echo "archived: $(row s-archived)"; exit 1; }
[ "$(names '^## Archive' | sort | tr '\n' ' ')" = "s-archived s-old " ] || { echo "archive was: $(names '^## Archive' | tr '\n' ' ')"; exit 1; }
[ "$(names '^## Stacks' | sort | tr '\n' ' ')" = "s-active s-slow s-stale " ] || { echo "stacks was: $(names '^## Stacks' | tr '\n' ' ')"; exit 1; }
