#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/accept-status.sh
. "$(dirname "$0")/lib.sh"
for s in s-active s-slow s-stale s-archived; do make_entry "$s" E1 0 none; done
echo "{\"schema\": 1, \"entries\": {$(health_record s-active 1 2026-11-23), $(health_record s-slow 1 2026-10-04), $(health_record s-stale 1 2026-05-17), $(health_record s-archived 1 2026-11-23 true)}}" > "$TMP/health.json"
render --as-of 2026-12-03 || exit 1
for pair in active:active slow:slow stale:stale archived:archived; do
  s=${pair%%:*}; want=${pair##*:}
  row="$(grep "^| \[Stack s-$s\]" "$TMP/README.md")"
  grep -q "| $want |" <<<"$row" || { echo "s-$s: $row"; exit 1; }
done
