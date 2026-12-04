#!/usr/bin/env bash
# --check with no --out still validates the live README and METHODOLOGY.md.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
need README.md
need METHODOLOGY.md
out="$(python3 scripts/build_readme.py --check 2>&1)" || { echo "$out"; exit 1; }
echo "$out" | grep -Eq 'README.md|up to date' || { echo "unexpected --check output: $out"; exit 1; }
cp README.md "$TMP/README.bak"
cp METHODOLOGY.md "$TMP/METHODOLOGY.bak"
trap 'cp "$TMP/README.bak" README.md; cp "$TMP/METHODOLOGY.bak" METHODOLOGY.md; rm -rf "$TMP"' EXIT
echo "hand edit" >> README.md
if python3 scripts/build_readme.py --check >/dev/null 2>&1; then
  echo "--check passed after a live README hand-edit"
  exit 1
fi
cp "$TMP/README.bak" README.md
exit 0
