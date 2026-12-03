#!/usr/bin/env bash
# run: bash .factory/tickets/sync-spec-v1-1/examples/accept-resync-is-idempotent.sh
. "$(dirname "$0")/lib.sh"
[ -d "${SPEC:-../spec}" ] || { echo "no ../spec folder: this check runs only in the Stacks Ledger working folder"; exit 1; }
git diff --quiet -- scripts schema data tests/fixtures || { echo "synced files have uncommitted changes; commit first"; exit 1; }
bash scripts/sync_from_spec.sh >/dev/null || exit 1
git diff --quiet -- scripts schema data tests/fixtures || { echo "second sync changed files"; git status --short; exit 1; }
python3 scripts/selftest.py >/dev/null || { echo "selftest failed"; exit 1; }
mutate one 'd["repo"] = "https://github.com/o/t"; d["url"] = d["repo"]; d["sources"] = [d["url"]]'
mutate two 'd["repo"] = "https://github.com/O/T/"; d["url"] = "https://example.com/two"; d["sources"] = [d["url"]]'
expect_fail "duplicate repo"
