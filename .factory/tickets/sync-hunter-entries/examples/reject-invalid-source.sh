#!/usr/bin/env bash
# Invalid upstream is refused and the dest tree is not touched.
. "$(dirname "$0")/lib.sh"
need scripts/sync_entries.sh
mkdir -p "$TMP/src" "$TMP/dst"
make_entry "$TMP/src" one
# break the source
echo "this is not an entry" > "$TMP/src/one.yaml"
printf 'slug: kept\n' > "$TMP/dst/kept.yaml"
cp "$TMP/dst/kept.yaml" "$TMP/before.yaml"
out="$(bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate 2>&1)" || true
echo "$out" | grep -qiE "invalid|error" || { echo "expected a validation error: $out"; exit 1; }
cmp "$TMP/before.yaml" "$TMP/dst/kept.yaml" || { echo "dest was modified after an invalid source"; exit 1; }
[ -f "$TMP/dst/one.yaml" ] && { echo "invalid entry was copied"; exit 1; }
exit 0
