#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check_links.py
printf '[a](%s/limited)\n' "$API" > "$TMP/r.md"
out="$(python3 scripts/check_links.py "$TMP/r.md" 2>&1)" || { echo "429 must be a warning, got failure: $out"; exit 1; }
echo "$out" | grep -qi "unverified" || { echo "no unverified warning: $out"; exit 1; }
python3 scripts/check_links.py --strict "$TMP/r.md" >/dev/null 2>&1 && { echo "--strict should fail on 429"; exit 1; }
exit 0
