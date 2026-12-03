#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-picks-slot.sh
. "$(dirname "$0")/lib.sh"
entry zz-top E2 1 1 2026-12-01 'd["take"] = {"by": "sri", "verdict": "skip", "uses_it": False, "line": "Illustrative test line.", "date": "2026-12-03"}'
entry aa-plain E0 0 1 2026-12-01
check_valid
render || exit 1
grep -q "^## Sri's picks" "$TMP/README.md" || { echo "no picks section"; exit 1; }
h="$(grep -n '^## How to read' "$TMP/README.md" | cut -d: -f1)"; p="$(grep -n "^## Sri's picks" "$TMP/README.md" | cut -d: -f1)"; s="$(grep -n '^## Stacks' "$TMP/README.md" | cut -d: -f1)"
[ "$h" -lt "$p" ] && [ "$p" -lt "$s" ] || { echo "picks must sit between How to read and Stacks ($h $p $s)"; exit 1; }
picks="$(awk "NR>$p && NR<$s" "$TMP/README.md")"
grep -q "Name zz-top" <<<"$picks" || { echo "take entry missing from picks"; exit 1; }
grep -q "Illustrative test line." <<<"$picks" || { echo "take line missing"; exit 1; }
grep -q "Name aa-plain" <<<"$picks" && { echo "entry without a take is in picks"; exit 1; }
[ "$(names '^## Stacks' | tr '\n' ' ')" = "zz-top aa-plain " ] || { echo "take changed the order: $(names '^## Stacks' | tr '\n' ' ')"; exit 1; }
grep '^| \[Name zz-top\]' "$TMP/README.md" | grep -q "Illustrative test line" && { echo "take text is inside the evidence table"; exit 1; }
# with no takes the heading is gone
rm "$TMP/entries/zz-top.yaml"; entry zz-top E2 1 1 2026-12-01; render || exit 1
grep -q "Sri's picks" "$TMP/README.md" && { echo "picks heading shown with no takes"; exit 1; }
exit 0
