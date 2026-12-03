#!/usr/bin/env bash
# run: bash .factory/tickets/sync-spec-v1-1/examples/reject-skip-but-uses-it.sh
. "$(dirname "$0")/lib.sh"
mutate badtake 'd["take"] = {"by": "sri", "verdict": "skip", "uses_it": True, "line": "Illustrative test line.", "date": "2026-12-03"}'
expect_fail "uses_it"
