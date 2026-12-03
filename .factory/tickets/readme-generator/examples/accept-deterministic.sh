#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/accept-deterministic.sh
. "$(dirname "$0")/lib.sh"
make_entry one E1 2 none
make_entry two E0 0 none
echo "{\"schema\": 1, \"entries\": {$(health_record one 3 2026-12-01)}}" > "$TMP/health.json"
render || exit 1
cp "$TMP/README.md" "$TMP/first.md"
render || exit 1
cmp "$TMP/first.md" "$TMP/README.md" || { echo "two renders differ"; exit 1; }
render --check || { echo "--check failed on a fresh render"; exit 1; }
