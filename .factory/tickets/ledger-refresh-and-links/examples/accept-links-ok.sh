#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check_links.py
printf '# t\n[a](%s/ok) and <%s/ok#frag>\n' "$API" "$API" > "$TMP/r.md"
python3 scripts/check_links.py "$TMP/r.md" || { echo "expected exit 0"; exit 1; }
