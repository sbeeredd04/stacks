#!/usr/bin/env bash
# run: bash .factory/tickets/sync-spec-v1-1/examples/reject-contradicts-without-contested.sh
. "$(dirname "$0")/lib.sh"
mutate nocontest 'd["evidence"].append({"id": "ev2", "kind": "third-party-measurement", "url": "https://example.com/other", "date": "2026-12-03", "scopes": ["other"], "finding": "contradicts", "meets_bar": False})'
expect_fail "contested"
