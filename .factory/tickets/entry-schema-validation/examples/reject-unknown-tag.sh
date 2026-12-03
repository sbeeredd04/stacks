#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/reject-unknown-tag.sh
. "$(dirname "$0")/lib.sh"
valid_entry badtag https://github.com/example-org/badtag | sed 's/tags: \[planning,/tags: [vibes,/' > "$TMP/badtag.yaml"
expect_fail "vibes"
