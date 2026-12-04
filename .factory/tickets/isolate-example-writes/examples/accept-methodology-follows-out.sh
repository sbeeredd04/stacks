#!/usr/bin/env bash
# --out without --methodology writes METHODOLOGY.md next to the README, not the live file.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
need METHODOLOGY.md
need entries/gstack.yaml
mkdir -p "$TMP/entries"
cp entries/gstack.yaml "$TMP/entries/gstack.yaml"
before="$(cksum < METHODOLOGY.md)"
python3 scripts/build_readme.py --entries "$TMP/entries" --out "$TMP/README.md" --as-of 2026-12-03 --skip-validate \
  || { echo "generator failed"; exit 1; }
[ -f "$TMP/README.md" ] || { echo "temp README was not written"; exit 1; }
[ -f "$TMP/METHODOLOGY.md" ] || { echo "methodology was not written next to --out"; exit 1; }
after="$(cksum < METHODOLOGY.md)"
[ "$before" = "$after" ] || { echo "live METHODOLOGY.md changed when --out pointed at a temp dir"; exit 1; }
python3 scripts/build_readme.py --entries "$TMP/entries" --out "$TMP/README.md" --as-of 2026-12-03 --skip-validate --check \
  || { echo "--check failed on the temp pair"; exit 1; }
exit 0
