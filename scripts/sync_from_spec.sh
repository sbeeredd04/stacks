#!/usr/bin/env bash
# Copy Product's locked files into this repo, then run the gate. Only meaningful inside the
# Stacks Ledger working folder, where ../spec exists. Not used by CI.
set -euo pipefail
cd "$(dirname "$0")/.."
SPEC="${SPEC:-../spec}"
cp "$SPEC/entry.schema.json" schema/entry.schema.json
cp "$SPEC/taxonomy.yaml" data/taxonomy.yaml
cp "$SPEC/tools/fixtures/"*.yaml tests/fixtures/
echo "synced schema, taxonomy and fixtures from $SPEC"
echo "validator and selftest are vendored with LOCAL edits: diff them by hand against $SPEC/tools/"
