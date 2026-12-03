#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-entries/examples/reject-filled-cell-without-link.sh
. "$(dirname "$0")/lib.sh"
mutate nolink 'd["ledger"]["L6"] = {"cell": "●", "link": None, "source": "project-published", "note": "x"}'
expect_fail "L6"
