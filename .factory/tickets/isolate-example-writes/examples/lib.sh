#!/usr/bin/env bash
# Shared helpers. Not an example itself.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
need() { [ -e "$1" ] || { echo "$1 does not exist yet"; exit 1; }; }
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
# The gate must not recurse into the test suite that runs these examples.
export LEDGER_CHECK_SKIP_PYTEST=1
