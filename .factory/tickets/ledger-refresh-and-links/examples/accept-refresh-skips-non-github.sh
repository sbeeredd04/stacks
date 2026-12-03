#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need refresh.py
seed other https://example.com/not-github
cp "$TMP/entries/other.yaml" "$TMP/before.yaml"
python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" || exit 1
cmp "$TMP/before.yaml" "$TMP/entries/other.yaml" || { echo "non-github entry was modified"; exit 1; }
[ ! -s "$LOG" ] || { echo "server was called for a non-github repo"; exit 1; }
