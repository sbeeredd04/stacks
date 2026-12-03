#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
need LICENSE
need LICENSE-DATA
# Official MIT, with the approved copyright line only as the allowed substitution.
grep -q '^MIT License$' LICENSE || { echo "LICENSE is not headed MIT License"; exit 1; }
grep -q 'Copyright (c) 2026 Sri Ujjwal Reddy Beereddy' LICENSE || { echo "LICENSE missing the approved copyright line"; exit 1; }
grep -q 'Permission is hereby granted, free of charge' LICENSE || { echo "LICENSE missing MIT grant"; exit 1; }
grep -q 'THE SOFTWARE IS PROVIDED "AS IS"' LICENSE || { echo "LICENSE missing MIT disclaimer"; exit 1; }
# Official CC0 1.0 legal code, verbatim.
grep -q 'CC0 1.0 Universal' LICENSE-DATA || { echo "LICENSE-DATA is not CC0 1.0"; exit 1; }
grep -q 'Statement of Purpose' LICENSE-DATA || { echo "LICENSE-DATA missing Statement of Purpose"; exit 1; }
grep -q 'Creative Commons Legal Code' LICENSE-DATA || { echo "LICENSE-DATA missing CC legal-code header"; exit 1; }
# README says which file covers what
python3 scripts/build_readme.py --check >/dev/null || exit 1
for needle in "LICENSE" "LICENSE-DATA" "MIT" "CC0"; do
  grep -q "$needle" README.md || { echo "README license note lacks $needle"; exit 1; }
done
grep -qi 'scripts' README.md && grep -qiE 'entries|data' README.md || { echo "README does not say which paths each license covers"; exit 1; }
exit 0
