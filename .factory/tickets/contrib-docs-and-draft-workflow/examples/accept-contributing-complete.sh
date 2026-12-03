#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; exists CONTRIBUTING.md
for needle in "sbeeredd04/stacks" "entries/" "scripts/check.sh" "scripts/build_readme.py" "scripts/validate.py" "evidence bar" "author-entry" "Contested" "DISCLOSURES.md"; do
  grep -qi -- "$needle" CONTRIBUTING.md || { echo "CONTRIBUTING.md lacks: $needle"; exit 1; }
done
! grep -nE 'TODO|TBD|<repo>|lorem' CONTRIBUTING.md || { echo "placeholder text in CONTRIBUTING.md"; exit 1; }
