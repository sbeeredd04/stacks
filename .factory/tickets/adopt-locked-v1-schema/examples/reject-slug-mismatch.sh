#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-schema/examples/reject-slug-mismatch.sh
. "$(dirname "$0")/lib.sh"
mutate actual-slug 'pass'
mv "$TMP/actual-slug.yaml" "$TMP/other-name.yaml"
expect_fail "slug" "other-name"
