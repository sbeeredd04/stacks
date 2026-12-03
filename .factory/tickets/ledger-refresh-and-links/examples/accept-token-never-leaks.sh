#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need refresh.py
seed hello https://github.com/octo/hello
GITHUB_TOKEN="sentinel-token-123" python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" > "$TMP/out.txt" 2>&1 || exit 1
grep -q "auth=Bearer sentinel-token-123" "$LOG" || { echo "token was not sent as a bearer header"; exit 1; }
! grep -rq "sentinel-token-123" "$TMP/out.txt" "$TMP/entries" || { echo "token leaked into output or entries"; exit 1; }
