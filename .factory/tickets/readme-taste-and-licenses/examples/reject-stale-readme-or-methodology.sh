#!/usr/bin/env bash
# --check must fail if the committed README or METHODOLOGY.md is hand-edited.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
need README.md
need METHODOLOGY.md
cp README.md "$TMP/README.bak"
cp METHODOLOGY.md "$TMP/METHODOLOGY.bak"
trap 'cp "$TMP/README.bak" README.md; cp "$TMP/METHODOLOGY.bak" METHODOLOGY.md; rm -rf "$TMP"' EXIT
echo "hand edit" >> README.md
python3 scripts/build_readme.py --check >/dev/null 2>&1 && { echo "--check passed with a stale README"; exit 1; }
cp "$TMP/README.bak" README.md
echo "hand edit" >> METHODOLOGY.md
python3 scripts/build_readme.py --check >/dev/null 2>&1 && { echo "--check passed with a stale METHODOLOGY.md"; exit 1; }
exit 0
