#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/reject-missing-field.sh
. "$(dirname "$0")/lib.sh"
valid_entry nofield https://github.com/example-org/nofield | grep -v '^one_line:' > "$TMP/nofield.yaml"
expect_fail "one_line"
