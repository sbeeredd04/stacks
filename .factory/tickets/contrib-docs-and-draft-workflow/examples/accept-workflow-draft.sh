#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; exists "$WF"
head -1 "$WF" | grep -q "DRAFT" || { echo "first line is not a DRAFT header"; exit 1; }
[ ! -e .github/workflows/refresh.yml ] || { echo "workflow is already in .github/workflows"; exit 1; }
python3 - "$WF" <<'PY' || exit 1
import sys, yaml
d = yaml.safe_load(open(sys.argv[1]))
on = d.get("on", d.get(True))
assert "workflow_dispatch" in on, "no manual trigger"
crons = on["schedule"]
assert len(crons) == 1 and len(crons[0]["cron"].split()) == 5, crons
assert d["permissions"]["contents"] == "write" and d["permissions"]["pull-requests"] == "write", d["permissions"]
job = next(iter(d["jobs"].values()))
assert "sbeeredd04/stacks" in job["if"], job["if"]
PY
