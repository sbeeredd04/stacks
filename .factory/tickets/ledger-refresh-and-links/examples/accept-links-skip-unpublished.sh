#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check_links.py
printf 'repo: sbeeredd04/stacks\npublished: false\n' > "$TMP/site.yaml"
printf '[self](https://github.com/sbeeredd04/stacks) [a](%s/ok)\n' "$API" > "$TMP/r.md"
out="$(python3 scripts/check_links.py --site "$TMP/site.yaml" "$TMP/r.md" 2>&1)" || { echo "own unpublished repo URL was checked: $out"; exit 1; }
echo "$out" | grep -qi "skipped" || { echo "skip not reported: $out"; exit 1; }
