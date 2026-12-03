#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-entries/examples/reject-unknown-layer.sh
. "$(dirname "$0")/lib.sh"
mutate badlayer 'd["layers"].append("vibes")'
expect_fail "layers"
