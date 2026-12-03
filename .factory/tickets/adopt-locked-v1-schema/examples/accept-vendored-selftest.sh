#!/usr/bin/env bash
# run: bash .factory/tickets/adopt-locked-v1-schema/examples/accept-vendored-selftest.sh
cd "$(git rev-parse --show-toplevel)" || exit 2
out="$(python3 scripts/selftest.py 2>&1)"; code=$?
[ "$code" -eq 0 ] || { echo "$out"; exit 1; }
