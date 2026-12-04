#!/usr/bin/env bash
# A second copy of a seed (same url, different slug) fails the validator. Writes stay in $TMP.
. "$(dirname "$0")/lib.sh"
need scripts/validate.py
need entries/gstack.yaml
mkdir -p "$TMP/entries"
cp entries/gstack.yaml "$TMP/entries/gstack.yaml"
python3 -c "
from pathlib import Path
src = Path(r'''$TMP/entries/gstack.yaml''')
dst = Path(r'''$TMP/entries/gstack-copy.yaml''')
dst.write_text(src.read_text(encoding='utf-8').replace('slug: gstack', 'slug: gstack-copy', 1), encoding='utf-8')
"
out="$(python3 scripts/validate.py --as-of 2026-12-03 "$TMP/entries" 2>&1)" || code=$?
[ "${code:-0}" -ne 0 ] || { echo "validator accepted a duplicate url: $out"; exit 1; }
echo "$out" | grep -qi 'duplicate' || { echo "validator failed without a duplicate message: $out"; exit 1; }
[ ! -f entries/gstack-copy.yaml ] || { echo "leftover entries/gstack-copy.yaml in the live tree"; exit 1; }
exit 0
