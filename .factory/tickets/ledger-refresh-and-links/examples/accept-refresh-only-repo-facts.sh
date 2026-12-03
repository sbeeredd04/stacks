#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need refresh.py
seed hello https://github.com/octo/hello
cp "$TMP/entries/hello.yaml" "$TMP/before.yaml"
python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" || exit 1
cp "$TMP/entries/hello.yaml" "$TMP/after1.yaml"
python3 - "$TMP/before.yaml" "$TMP/after1.yaml" <<'PY' || exit 1
import re, sys
def split(p):
    t = open(p, encoding="utf-8").read()
    m = re.search(r"^repo_facts:\n(?:[ \t].*\n|\n)*", t, flags=re.M)
    return t[:m.start()], t[m.end():]
a, b = split(sys.argv[1]), split(sys.argv[2])
assert a == b, "text outside repo_facts changed"
PY
python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" || exit 1
cmp "$TMP/after1.yaml" "$TMP/entries/hello.yaml" || { echo "second refresh changed the file"; exit 1; }
