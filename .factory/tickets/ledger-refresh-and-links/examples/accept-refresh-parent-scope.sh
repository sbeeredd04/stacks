#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need refresh.py
seed hello https://github.com/octo/hello skills/one
python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" || exit 1
python3 - "$TMP/entries/hello.yaml" <<'PY' || exit 1
import sys; sys.path.insert(0, "scripts"); import ledgerlib as l
rf = l.load_yaml(sys.argv[1])["repo_facts"]
assert rf["stars"]["scope"] == "parent-repo", rf["stars"]
assert rf["last_commit"]["scope"] == "path", rf["last_commit"]
PY
grep -q "path=skills" "$LOG" || grep -q "path=skills%2Fone" "$LOG" || { echo "commit query was not limited to the path"; exit 1; }
