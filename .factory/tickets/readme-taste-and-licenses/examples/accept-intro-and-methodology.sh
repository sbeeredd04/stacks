#!/usr/bin/env bash
# Short intro, methodology in a generated METHODOLOGY.md, --check covers both.
. "$(dirname "$0")/lib.sh"
need scripts/build_readme.py
entry one E1 0 1 2026-12-01
check_valid
render || exit 1
# README has no methodology tables or "How to read" heading
grep -q '^## How to read' "$TMP/README.md" && { echo "How to read still in README"; exit 1; }
grep -q '| Cell | What it records |' "$TMP/README.md" && { echo "cell legend still in README"; exit 1; }
grep -q '| Tier | Meaning |' "$TMP/README.md" && { echo "tier table still in README"; exit 1; }
# intro links
for needle in "(DISCLOSURES.md)" "(METHODOLOGY.md)" "(CONTRIBUTING.md)" "(LICENSE)" "(LICENSE-DATA)"; do
  grep -qF "$needle" "$TMP/README.md" || { echo "README lacks link $needle"; exit 1; }
done
# methodology file is generated next to the README (or in TMP if --methodology is passed)
# render() in the old lib may only write README; require the generator to accept --methodology
[ -f "$TMP/METHODOLOGY.md" ] || [ -f METHODOLOGY.md ] || { echo "METHODOLOGY.md was not written"; exit 1; }
meth="$TMP/METHODOLOGY.md"
[ -f "$meth" ] || meth="METHODOLOGY.md"
for needle in "E3" "E2" "E1" "E0" "NR" "L1" "Measured lift" "archive" "●"; do
  grep -q "$needle" "$meth" || { echo "METHODOLOGY.md lacks $needle"; exit 1; }
done
# --check fails if methodology is stale
cp "$meth" "$TMP/meth.bak"
echo "hand edit" >> "$meth"
python3 scripts/build_readme.py --entries "$TMP/entries" --data data --out "$TMP/README.md" --methodology "$meth" --as-of 2026-12-03 --check >/tmp/chk.txt 2>&1 && { echo "--check passed with a stale METHODOLOGY.md"; exit 1; }
grep -qi "out of date\|stale\|METHODOLOGY" /tmp/chk.txt || { echo "--check did not mention the stale methodology: $(cat /tmp/chk.txt)"; exit 1; }
cp "$TMP/meth.bak" "$meth"
python3 scripts/build_readme.py --entries "$TMP/entries" --data data --out "$TMP/README.md" --methodology "$meth" --as-of 2026-12-03 --check || { echo "--check failed on a fresh pair"; exit 1; }
exit 0
