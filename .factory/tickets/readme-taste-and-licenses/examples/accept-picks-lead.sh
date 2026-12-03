#!/usr/bin/env bash
# Picks is the first H2, one line per pick, grouped by verdict, hidden when empty.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
entry zz-daily E2 1 1 2026-12-01 'd["take"] = {"by": "sri", "verdict": "daily-driver", "uses_it": True, "line": "Illustrative daily line.", "date": "2026-12-03", "why": ["hidden reason"]}'
entry yy-rec E1 1 1 2026-12-01 'd["take"] = {"by": "sri", "verdict": "recommended", "uses_it": True, "line": "Illustrative recommended line.", "date": "2026-12-03"}'
entry aa-plain E0 0 1 2026-12-01
check_valid
render || exit 1
[ "$(first_h2 "$TMP/README.md")" = "Sri's picks" ] || { echo "first H2 is not Sri's picks: $(first_h2 "$TMP/README.md")"; exit 1; }
p="$(grep -n "^## Sri's picks" "$TMP/README.md" | cut -d: -f1)"
s="$(grep -n '^## Stacks' "$TMP/README.md" | cut -d: -f1)"
[ "$p" -lt "$s" ] || { echo "picks must precede Stacks ($p $s)"; exit 1; }
grep -q '^## How to read' "$TMP/README.md" && { echo "methodology heading still in README"; exit 1; }
# one line per pick, name linked, take line present; no why sub-bullet in the picks block
picks="$(awk "NR>=$p && NR<$s" "$TMP/README.md")"
echo "$picks" | grep -q '\[Name zz-daily\](https://example.com/zz-daily) — Illustrative daily line.' || { echo "daily pick line missing or wrong: $picks"; exit 1; }
echo "$picks" | grep -q '\[Name yy-rec\](https://example.com/yy-rec) — Illustrative recommended line.' || { echo "recommended pick line missing"; exit 1; }
echo "$picks" | grep -q 'hidden reason' && { echo "why sub-bullet leaked into picks"; exit 1; }
echo "$picks" | grep -q 'Name aa-plain' && { echo "entry without a take is in picks"; exit 1; }
echo "$picks" | grep -q '^### Daily driver' && echo "$picks" | grep -q '^### Recommended' || { echo "verdict groupings missing"; exit 1; }
# takes do not change table order
[ "$(names '^## Stacks' | tr '\n' ' ')" = "zz-daily yy-rec aa-plain " ] || { echo "take changed the order: $(names '^## Stacks' | tr '\n' ' ')"; exit 1; }
# hidden when no takes
rm "$TMP/entries/zz-daily.yaml" "$TMP/entries/yy-rec.yaml"
entry zz-daily E2 1 1 2026-12-01
entry yy-rec E1 1 1 2026-12-01
render || exit 1
grep -q "Sri's picks" "$TMP/README.md" && { echo "picks heading shown with no takes"; exit 1; }
exit 0
