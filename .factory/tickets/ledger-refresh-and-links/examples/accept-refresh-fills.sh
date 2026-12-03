#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need refresh.py
seed hello https://github.com/octo/hello
python3 scripts/refresh.py --api-base "$API" --as-of 2026-12-03 "$TMP/entries" || { echo "refresh failed"; exit 1; }
python3 - "$TMP/entries/hello.yaml" <<'PY' || exit 1
import sys; sys.path.insert(0, "scripts"); import ledgerlib as l
rf = l.load_yaml(sys.argv[1])["repo_facts"]
assert rf["stars"] == {"value": 1234, "checked": "2026-12-03", "scope": "repo"}, rf["stars"]
assert rf["last_commit"]["date"] == "2026-11-30" and rf["last_commit"]["branch"] == "main" and rf["last_commit"]["scope"] == "default-branch", rf["last_commit"]
assert rf["last_commit"]["checked"] == "2026-12-03" and rf["archived"] is False, rf
PY
python3 scripts/validate.py --as-of 2026-12-03 "$TMP/entries" >/dev/null || { echo "refreshed entry no longer valid"; exit 1; }
