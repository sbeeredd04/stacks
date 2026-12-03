#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/reject-slug-mismatch.sh
. "$(dirname "$0")/lib.sh"
valid_entry actual-slug https://github.com/example-org/actual > "$TMP/other-name.yaml"
expect_fail "other-name.yaml" "slug"
