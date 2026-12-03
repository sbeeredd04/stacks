#!/usr/bin/env bash
# gstack path: null is re-applied when the source omits path; a second sync is a no-op.
. "$(dirname "$0")/lib.sh"
need scripts/sync_entries.sh
mkdir -p "$TMP/src" "$TMP/dst"
# source: copy real hunter-style gstack if present, else repo gstack with path stripped
if [ -f "$ROOT/../entries/gstack.yaml" ]; then
  cp "$ROOT/../entries/gstack.yaml" "$TMP/src/gstack.yaml"
else
  python3 - "$ROOT/entries/gstack.yaml" "$TMP/src/gstack.yaml" <<'PY'
import re,sys
t=open(sys.argv[1],encoding="utf-8").read()
t=re.sub(r"^path:.*\n","",t,flags=re.M)
open(sys.argv[2],"w",encoding="utf-8").write(t)
PY
fi
grep -q '^path:' "$TMP/src/gstack.yaml" && { echo "source fixture unexpectedly has path"; exit 1; }
# dest starts with the repo gstack (has path: null and refreshed repo_facts)
cp "$ROOT/entries/gstack.yaml" "$TMP/dst/gstack.yaml"
cp "$TMP/dst/gstack.yaml" "$TMP/before.yaml"
bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate || exit 1
grep -q '^path: null$' "$TMP/dst/gstack.yaml" || { echo "path: null was not preserved"; exit 1; }
# existing repo_facts (API branch name, not 'default') kept when not refreshing
python3 - "$TMP/before.yaml" "$TMP/dst/gstack.yaml" <<'PY' || exit 1
import sys; sys.path.insert(0,"scripts"); import ledgerlib as l
a,b=l.load_yaml(sys.argv[1]),l.load_yaml(sys.argv[2])
assert a["repo_facts"]==b["repo_facts"], (a["repo_facts"], b["repo_facts"])
PY
# second run is a no-op (stdout says so; dest bytes unchanged)
cp "$TMP/dst/gstack.yaml" "$TMP/after1.yaml"
out="$(bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate 2>&1)" || { echo "$out"; exit 1; }
echo "$out" | grep -qi "no changes\|nothing to\|no-op" || { echo "second run did not report a no-op: $out"; exit 1; }
cmp "$TMP/after1.yaml" "$TMP/dst/gstack.yaml" || { echo "second run changed the dest"; exit 1; }
exit 0
