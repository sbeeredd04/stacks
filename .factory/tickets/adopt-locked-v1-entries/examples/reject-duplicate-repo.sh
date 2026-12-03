#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-entries/examples/reject-duplicate-repo.sh
. "$(dirname "$0")/lib.sh"
mutate one 'd["repo"] = "https://github.com/Example-Org/Thing"; d["url"] = d["repo"]; d["sources"] = [d["url"]]'
mutate two 'd["repo"] = "https://github.com/example-org/thing.git/"; d["url"] = "https://example.com/two"; d["sources"] = [d["url"]]'
expect_fail "duplicate repo" "one.yaml" "two.yaml"
