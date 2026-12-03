#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
python3 scripts/build_readme.py --check || exit 1
for doc in "(CONTRIBUTING.md)" "(DISCLOSURES.md)"; do
  grep -qF "$doc" README.md || { echo "README does not link $doc"; exit 1; }
done
