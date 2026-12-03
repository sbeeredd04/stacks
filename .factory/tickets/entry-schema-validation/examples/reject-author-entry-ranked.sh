#!/usr/bin/env bash
# run: bash .factory/tickets/entry-schema-validation/examples/reject-author-entry-ranked.sh
. "$(dirname "$0")/lib.sh"
valid_entry mine https://github.com/example-org/mine \
  | sed -e 's/^disclosure: none/disclosure: author-entry/' -e 's/^evidence_tier: E0/evidence_tier: E2/' > "$TMP/mine.yaml"
expect_fail "author-entry" "NR"
