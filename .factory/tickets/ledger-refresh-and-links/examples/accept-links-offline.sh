#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check_links.py
printf '[a](https://example.org/x)\n' > "$TMP/good.md"
python3 scripts/check_links.py --offline "$TMP/good.md" || { echo "good syntax rejected"; exit 1; }
printf '[a](https://example.org/<repo>) [b](https://TODO)\n' > "$TMP/bad.md"
python3 scripts/check_links.py --offline "$TMP/bad.md" >/dev/null 2>&1 && { echo "placeholder URL accepted"; exit 1; }
exit 0
