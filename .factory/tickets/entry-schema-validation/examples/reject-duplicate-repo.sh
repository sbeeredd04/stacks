#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/reject-duplicate-repo.sh
. "$(dirname "$0")/lib.sh"
valid_entry one https://github.com/Example-Org/Thing > "$TMP/one.yaml"
valid_entry two https://github.com/example-org/thing/ > "$TMP/two.yaml"
expect_fail "duplicate repo" "one.yaml" "two.yaml"
