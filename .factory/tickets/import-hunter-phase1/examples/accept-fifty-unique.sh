#!/usr/bin/env bash
# After the import, entries/ is exactly entry research's 50 files, one per slug, no duplicate urls/repos.
. "$(dirname "$0")/lib.sh"
[ "$(entries_count)" -eq 50 ] || { echo "expected 50 entries, got $(entries_count)"; exit 1; }
python3 - "$HUNTER" <<'PY' || exit 1
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import ledgerlib as l

def norm(u):
    if not u: return None
    u = u.lower().rstrip("/")
    return u[:-4] if u.endswith(".git") else u

ours = l.load_entries()
if len(ours) != 50:
    print(f"load_entries returned {len(ours)}"); sys.exit(1)
bad = [p.name for p, e in ours if e["slug"] + ".yaml" != p.name]
if bad:
    print("slug/filename mismatch:", bad); sys.exit(1)
for key, getter in (("slug", lambda e: e["slug"]), ("url", lambda e: norm(e.get("url"))),
                    ("repo", lambda e: norm(e.get("repo")))):
    seen = {}
    for p, e in ours:
        v = getter(e)
        if v is None: continue
        if v in seen:
            print(f"duplicate {key} {v}: {seen[v]} and {p.name}"); sys.exit(1)
        seen[v] = p.name
hunter = {e["slug"] for _, e in l.load_entries(Path(sys.argv[1]))}
have = {e["slug"] for _, e in ours}
if hunter != have:
    print("slug set differs from entry research; only-ours", have - hunter, "only-hunter", hunter - have)
    sys.exit(1)
print("ok: 50 unique entries match entry research")
PY
