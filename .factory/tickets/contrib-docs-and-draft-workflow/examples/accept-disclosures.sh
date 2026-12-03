#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; exists DISCLOSURES.md
for needle in "Software Factory" "sbeeredd04/software-factory" "unranked" "non-author reviewer"; do
  grep -qi -- "$needle" DISCLOSURES.md || { echo "DISCLOSURES.md lacks: $needle"; exit 1; }
done
