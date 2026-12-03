#!/usr/bin/env bash
# A fixture with a few takes renders, and the preview path (outside the repo) is labelled illustrative.
. "$(dirname "$0")/lib.sh"
need tests/fixtures/picks-preview-takes.yaml
need scripts/build_readme.py
prev="notes/readme-preview-with-picks.md"
python3 scripts/build_readme.py --preview-takes tests/fixtures/picks-preview-takes.yaml --out "$prev" --as-of 2026-12-03 || { echo "preview render failed"; exit 1; }
[ -f "$prev" ] || { echo "preview was not written to $prev"; exit 1; }
grep -qi "illustrative" "$prev" || { echo "preview is not labelled illustrative"; exit 1; }
grep -q "^## Sri's picks" "$prev" || { echo "preview has no picks section"; exit 1; }
[ "$(grep -m1 -E '^## ' "$prev" | sed 's/^## //')" = "Sri's picks" ] || { echo "preview does not lead with picks"; exit 1; }
# the live README (no takes) was not overwritten
python3 scripts/build_readme.py --check || { echo "live README is no longer current after the preview render"; exit 1; }
grep -q "Sri's picks" README.md && { echo "live README now has picks; preview overwrite?"; exit 1; }
exit 0
