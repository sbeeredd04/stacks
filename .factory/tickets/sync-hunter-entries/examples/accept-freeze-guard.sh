#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
need scripts/sync_entries.sh
mkdir -p "$TMP/src" "$TMP/dst"
make_entry "$TMP/src" one
# date freeze
out="$(LEDGER_TODAY=2026-12-13 bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate 2>&1)" || code=$?
[ "${code:-0}" -eq 1 ] || { echo "expected exit 1 on freeze date, got ${code:-0}: $out"; exit 1; }
echo "$out" | grep -q "2026-12-13" || { echo "freeze message does not name the date: $out"; exit 1; }
[ ! -f "$TMP/dst/one.yaml" ] || { echo "copy happened despite the freeze"; exit 1; }
# --force bypasses the date
LEDGER_TODAY=2026-12-13 bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate --force || { echo "force did not bypass the date freeze"; exit 1; }
[ -f "$TMP/dst/one.yaml" ] || { echo "force sync did not copy"; exit 1; }
# file freeze
rm -f "$TMP/dst/one.yaml"
: > "$TMP/FREEZE"
out="$(LEDGER_TODAY=2026-12-01 LEDGER_FREEZE_FILE="$TMP/FREEZE" bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate 2>&1)" || code=$?
[ "${code:-0}" -eq 1 ] || { echo "expected exit 1 when FREEZE file exists, got ${code:-0}: $out"; exit 1; }
exit 0
