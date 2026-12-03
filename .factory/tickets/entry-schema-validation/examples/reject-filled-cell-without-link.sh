#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/reject-filled-cell-without-link.sh
. "$(dirname "$0")/lib.sh"
valid_entry nolink https://github.com/example-org/nolink | sed 's/  L3: {cell: "?", link: null}/  L3: {cell: "●", link: null}/' > "$TMP/nolink.yaml"
expect_fail "L3" "link"
