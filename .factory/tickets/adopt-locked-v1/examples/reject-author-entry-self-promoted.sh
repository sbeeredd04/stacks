#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1/examples/reject-author-entry-self-promoted.sh
. "$(dirname "$0")/lib.sh"
mutate mine 'd["disclosures"] = ["author-entry"]; d["maintainer_handles"] = ["me"]; d["reviewed_by"] = [{"handle": "me", "date": "2026-12-03", "scope": "tier-promotion"}]; d["ledger"] = {k: dict(v, self_scored=True) for k, v in d["ledger"].items()}'
expect_fail "author-entry"
