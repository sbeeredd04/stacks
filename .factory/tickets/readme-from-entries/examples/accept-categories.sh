#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-categories.sh
. "$(dirname "$0")/lib.sh"
entry astack E0 0 1 2026-12-01
entry askill E0 0 1 2026-12-01 'd["category"] = "skill"'
check_valid
render || exit 1
[ "$(names '^## Stacks' | tr '\n' ' ')" = "astack " ] || { echo "stacks section wrong"; exit 1; }
[ "$(names '^## Skills' | tr '\n' ' ')" = "askill " ] || { echo "skills section wrong"; exit 1; }
s="$(grep -n '^## Stacks' "$TMP/README.md" | head -1 | cut -d: -f1)"; k="$(grep -n '^## Skills' "$TMP/README.md" | head -1 | cut -d: -f1)"
[ "$s" -lt "$k" ] || { echo "Stacks must come before Skills"; exit 1; }
