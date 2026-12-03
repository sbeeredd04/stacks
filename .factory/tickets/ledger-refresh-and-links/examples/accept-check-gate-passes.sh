#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; need check.sh
bash scripts/check.sh --offline >"$TMP/out.txt" 2>&1 || { echo "gate failed on a clean tree"; tail -20 "$TMP/out.txt"; exit 1; }
