#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"
need scripts/check_picks_leak.py
# live tree must be clean
python3 scripts/check_picks_leak.py || { echo "live tree already fails the leak guard"; exit 1; }
# planting preview take text in a temp copy of README must fail
cp README.md "$TMP/README.md"
echo 'Illustrative preview — not a published take.' >> "$TMP/README.md"
python3 scripts/check_picks_leak.py --readme "$TMP/README.md" --entries entries >/tmp/leak.txt 2>&1 && { echo "leak guard missed preview text in README"; exit 1; }
grep -qi "illustrative preview" /tmp/leak.txt || { echo "error did not name the preview text"; cat /tmp/leak.txt; exit 1; }
# planting a take not by sri in a temp entry must fail
mkdir -p "$TMP/entries"
cp entries/gstack.yaml "$TMP/entries/gstack.yaml"
python3 - "$TMP/entries/gstack.yaml" <<'PY'
from pathlib import Path
p=Path(__import__("sys").argv[1])
t=p.read_text()
t=t.rstrip()+"\ntake:\n  by: not-sri\n  verdict: recommended\n  uses_it: true\n  line: A leaked fixture take.\n  date: 2026-12-03\n"
p.write_text(t)
PY
python3 scripts/check_picks_leak.py --readme README.md --entries "$TMP/entries" >/tmp/leak2.txt 2>&1 && { echo "leak guard missed a non-sri take"; exit 1; }
grep -qi "not-sri\|by:" /tmp/leak2.txt || { echo "error did not name the author: $(cat /tmp/leak2.txt)"; exit 1; }
exit 0
