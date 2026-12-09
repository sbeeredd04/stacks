#!/usr/bin/env bash
# Sync upstream entries (default: ../entries) into this repo's entries/.
#
#   bash scripts/sync_entries.sh
#   bash scripts/sync_entries.sh --force          # bypass the Dec 15 / FREEZE guard
#   bash scripts/sync_entries.sh --dry-run
#   bash scripts/sync_entries.sh --no-commit --no-refresh --skip-gate
#
# Validates the source first. On any error, entries/ is left untouched.
# Re-applies repo-side overlays (gstack path: null). Preserves repo_facts for
# slugs already in the dest; refreshes only new or still-null GitHub entries.
# Regenerates README.md and METHODOLOGY.md, runs the gate, and commits on dev
# when something changed. A second run with no changes is a no-op.
# Never deletes or overwrites skills/: dest must not be the repo root or anything
# under skills/. Never writes data/picks.yaml. Never drops a dest take with by: sri.
#
# Freeze: refuses on or after 2026-12-15, or when .factory/FREEZE exists,
# unless --force is passed. Tests may set LEDGER_TODAY=YYYY-MM-DD and
# LEDGER_FREEZE_FILE to a fake freeze path.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
# Serialize with check.sh via flock in scripts/ledger_lock.sh.
# Nested check.sh at the end inherits LEDGER_LOCK_HELD.
. "$ROOT/scripts/ledger_lock.sh"

SOURCE="$ROOT/../entries"
DEST="$ROOT/entries"
AS_OF="${AS_OF:-}"
FORCE=0
DRY=0
NO_COMMIT=0
NO_REFRESH=0
SKIP_GATE=0
FREEZE_DATE="2026-12-15"
FREEZE_FILE="${LEDGER_FREEZE_FILE:-$ROOT/.factory/FREEZE}"
TODAY="${LEDGER_TODAY:-$(date +%F)}"
PY="${PYTHON:-python3}"

usage() { sed -n '2,16p' "$0"; }

while [ $# -gt 0 ]; do
  case "$1" in
    --source) SOURCE="$2"; shift 2 ;;
    --dest) DEST="$2"; shift 2 ;;
    --as-of) AS_OF="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY=1; shift ;;
    --no-commit) NO_COMMIT=1; shift ;;
    --no-refresh) NO_REFRESH=1; shift ;;
    --skip-gate) SKIP_GATE=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

SOURCE="$(cd "$SOURCE" && pwd)"

die() { echo "sync_entries: $*" >&2; exit 1; }

# Resolve DEST without creating it, then refuse the repo root and anything under skills/.
if [ -d "$DEST" ]; then
  DEST="$(cd "$DEST" && pwd)"
else
  parent="$(dirname "$DEST")"
  [ -d "$parent" ] || die "dest parent does not exist: $parent"
  DEST="$(cd "$parent" && pwd)/$(basename "$DEST")"
fi
ROOT_ABS="$(cd "$ROOT" && pwd)"
if [ "$DEST" = "$ROOT_ABS" ]; then
  die "refusing to sync into the repo root (would mix entries with skills/)"
fi
if [ -d "$ROOT_ABS/skills" ]; then
  SKILLS="$(cd "$ROOT_ABS/skills" && pwd)"
  case "$DEST" in
    "$SKILLS"|"$SKILLS"/*) die "refusing to sync into skills/" ;;
  esac
fi
mkdir -p "$DEST"

if [ "$FORCE" -ne 1 ]; then
  if [ -f "$FREEZE_FILE" ]; then
    die "frozen ($FREEZE_FILE exists). Pass --force to override."
  fi
  if [ "$TODAY" \> "$FREEZE_DATE" ] || [ "$TODAY" = "$FREEZE_DATE" ]; then
    die "frozen on $FREEZE_DATE (today is $TODAY). Pass --force to override."
  fi
fi

if [ ! -d "$SOURCE" ]; then
  die "source directory does not exist: $SOURCE"
fi

# --- validate source first; do not touch dest on failure ---
AS_OF_FLAG=()
if [ -n "$AS_OF" ]; then
  AS_OF_FLAG=(--as-of "$AS_OF")
else
  # Let validate.py default to today for age checks, and build_readme.py use the
  # newest checked_on in the entries. Stamping README as of today made --check
  # (which uses default_as_of) fail on any sync after the last checked_on date.
  AS_OF_FLAG=()
fi
val_out="$($PY "$ROOT/scripts/validate.py" "${AS_OF_FLAG[@]}" "$SOURCE")" || die "source is invalid; dest was not changed"$'\n'"$val_out"
echo "$val_out" | grep -q "0 error(s)" || die "source is invalid; dest was not changed"$'\n'"$val_out"

$PY - "$SOURCE" <<'PY' || die "source has duplicate slugs, urls, or repos; dest was not changed"
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, "scripts")
import ledgerlib as l

def norm(u):
    if not u: return None
    u = u.lower().rstrip("/")
    return u[:-4] if u.endswith(".git") else u

rows = l.load_entries(Path(sys.argv[1]))
if not rows:
    print("source has no entries", file=sys.stderr); sys.exit(1)
errors = []
for label, getter in (
    ("slug", lambda e: e["slug"]),
    ("url", lambda e: norm(e.get("url"))),
    ("repo", lambda e: norm(e.get("repo"))),
):
    seen = defaultdict(list)
    for p, e in rows:
        v = getter(e)
        if v is None: continue
        seen[v].append(p.name)
    for v, files in seen.items():
        if len(files) > 1:
            errors.append(f"duplicate {label} {v}: {', '.join(files)}")
    mismatch = [p.name for p, e in rows if label == "slug" and p.stem != e["slug"]]
    if mismatch:
        errors.append("slug/filename mismatch: " + ", ".join(mismatch))
if errors:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
print(f"ok: {len(rows)} unique source entries")
PY

if [ "$DRY" -eq 1 ]; then
  echo "dry-run: source validated ($SOURCE). no files written."
  exit 0
fi

# --- stage the copy, then apply overlays and preserved repo_facts ---
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
STAGE_PROTECTED_HASHES="$STAGE/.protected.sha256"
PROTECTED_PICKS="$ROOT/data/picks.yaml"
PROTECTED_SKILLS="$ROOT/skills"
snapshot_protected() {
  : > "$STAGE_PROTECTED_HASHES"
  if [ -f "$PROTECTED_PICKS" ]; then sha256sum "$PROTECTED_PICKS" >> "$STAGE_PROTECTED_HASHES"; fi
  if [ -d "$PROTECTED_SKILLS" ]; then find "$PROTECTED_SKILLS" -type f -print0 | sort -z | xargs -0 sha256sum >> "$STAGE_PROTECTED_HASHES"; fi
}
assert_protected_unchanged() {
  local now
  now="$(mktemp)"
  if [ -f "$PROTECTED_PICKS" ]; then sha256sum "$PROTECTED_PICKS" >> "$now"; fi
  if [ -d "$PROTECTED_SKILLS" ]; then find "$PROTECTED_SKILLS" -type f -print0 | sort -z | xargs -0 sha256sum >> "$now"; fi
  if ! cmp -s "$STAGE_PROTECTED_HASHES" "$now"; then
    rm -f "$now"
    die "refusing to continue: data/picks.yaml or skills/ changed during the entries sync"
  fi
  rm -f "$now"
}
snapshot_protected
cp "$SOURCE"/*.yaml "$STAGE/"

$PY - "$STAGE" "$DEST" <<'PY'
"""Apply repo-side overlays and preserve dest repo_facts for slugs that already exist."""
import re, sys
from pathlib import Path
sys.path.insert(0, "scripts")
import ledgerlib as l

stage, dest = Path(sys.argv[1]), Path(sys.argv[2])
# Known overlay: gstack keeps an explicit path: null when the source omitted path.
for path in stage.glob("*.yaml"):
    text = path.read_text(encoding="utf-8")
    if path.stem == "gstack" and not re.search(r"^path:", text, re.M):
        if re.search(r"^repo: .*$", text, re.M):
            text = re.sub(r"^(repo: .*)$", r"\1\npath: null", text, count=1, flags=re.M)
        else:
            text = "path: null\n" + text
        path.write_text(text, encoding="utf-8")
        print("overlay: re-applied path: null on gstack")

# Preserve dest repo_facts for overlapping slugs (API values beat Atom-feed facts from entry research).
dest_facts = {}
if dest.is_dir():
    for p, e in l.load_entries(dest):
        dest_facts[e["slug"]] = (p.read_text(encoding="utf-8"), e.get("repo_facts"))

def replace_block(text, facts_from):
    pat = re.compile(r"^repo_facts:[ \t]*\n(?:[ \t].*\n|\n)*", re.M)
    src_m = pat.search(facts_from)
    dst_m = pat.search(text)
    if not src_m or not dst_m:
        return text
    return text[: dst_m.start()] + src_m.group(0) + text[dst_m.end():]

kept = 0
for p, e in l.load_entries(stage):
    if e["slug"] in dest_facts:
        old_text, old_facts = dest_facts[e["slug"]]
        if old_facts:
            p.write_text(replace_block(p.read_text(encoding="utf-8"), old_text), encoding="utf-8")
            kept += 1
if kept:
    print(f"preserved repo_facts for {kept} existing slug(s)")

# Never drop a dest take with by: sri. If the source still has a sri take, the source wins.
import yaml
TAKE_BLOCK = re.compile(r"^take:[ \t]*\n(?:[ \t].*\n)*", re.M)

def upsert_take(text, from_text):
    src = TAKE_BLOCK.search(from_text)
    if not src:
        return text
    block = src.group(0)
    dst = TAKE_BLOCK.search(text)
    if dst:
        return text[: dst.start()] + block + text[dst.end():]
    if not text.endswith("\n"):
        text += "\n"
    return text + block

kept_takes = 0
for pth, e in l.load_entries(stage):
    if e["slug"] not in dest_facts:
        continue
    old_text, _ = dest_facts[e["slug"]]
    old_entry = yaml.safe_load(old_text) or {}
    old_take = old_entry.get("take") if isinstance(old_entry, dict) else None
    new_take = e.get("take")
    if not (isinstance(old_take, dict) and old_take.get("by") == "sri"):
        continue
    if isinstance(new_take, dict) and new_take.get("by") == "sri":
        continue
    pth.write_text(upsert_take(pth.read_text(encoding="utf-8"), old_text), encoding="utf-8")
    kept_takes += 1
    print(f"preserved take.by=sri on {e['slug']}")
if kept_takes:
    print(f"preserved {kept_takes} Sri take(s) the source would have dropped")
PY

# New or still-null GitHub slugs, for the refresh step
NEW_LIST="$STAGE/.new-slugs.txt"
$PY - "$STAGE" "$DEST" "$NEW_LIST" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import ledgerlib as l
stage, dest, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
have = {e["slug"] for _, e in l.load_entries(dest)} if dest.is_dir() else set()
new = []
for p, e in l.load_entries(stage):
    facts = e.get("repo_facts") or {}
    stars = (facts.get("stars") or {}).get("value")
    date = ((facts.get("last_commit") or {}).get("date"))
    is_new = e["slug"] not in have
    nullish = stars is None or date is None or facts.get("archived") is None
    if e.get("repo") and (is_new or nullish):
        new.append(p.name)
out.write_text("\n".join(new) + ("\n" if new else ""))
print(f"to refresh: {len(new)} entry(ies)")
PY

# Swap staged files into dest (add, update, remove extra dest yamls that are not in source)
added=0; updated=0; removed=0
for f in "$STAGE"/*.yaml; do
  base="$(basename "$f")"
  if [ ! -f "$DEST/$base" ]; then
    added=$((added+1))
  elif ! cmp -s "$f" "$DEST/$base"; then
    updated=$((updated+1))
  fi
  cp "$f" "$DEST/$base"
done
for f in "$DEST"/*.yaml; do
  base="$(basename "$f")"
  if [ ! -f "$STAGE/$base" ]; then
    rm -f "$f"
    removed=$((removed+1))
    echo "removed $base (not in source)"
  fi
done
echo "plan applied: +$added ~$updated -$removed"
assert_protected_unchanged

# True no-op: dest YAML is already the desired set. Skip refresh, regenerate, gate, and commit.
if [ "$added" -eq 0 ] && [ "$updated" -eq 0 ] && [ "$removed" -eq 0 ]; then
  echo "no changes"
  exit 0
fi

# Refresh only new / still-null GitHub entries
if [ "$NO_REFRESH" -eq 0 ] && [ -s "$NEW_LIST" ]; then
  files=()
  while IFS= read -r name; do
    [ -n "$name" ] && files+=("$DEST/$name")
  done < "$NEW_LIST"
  if [ ${#files[@]} -gt 0 ]; then
    # Token, if any, comes from the environment. Never print it.
    refresh_flags=("${AS_OF_FLAG[@]}")
    $PY "$ROOT/scripts/refresh.py" "${refresh_flags[@]}" "${files[@]}"
  fi
elif [ "$NO_REFRESH" -eq 0 ]; then
  echo "refresh: nothing new or unfilled"
fi

# Regenerate docs when dest is the live entries dir
LIVE_ENTRIES="$ROOT/entries"
if [ "$DEST" = "$LIVE_ENTRIES" ]; then
  $PY "$ROOT/scripts/build_readme.py" "${AS_OF_FLAG[@]}"
  if [ "$SKIP_GATE" -eq 0 ]; then
    bash "$ROOT/scripts/check.sh" --offline
  fi
fi

# Commit on dev when something changed; no-op otherwise
if [ "$NO_COMMIT" -eq 1 ]; then
  # For --no-commit, still report a no-op when dest (and live docs, if applicable) did not change
  if git -C "$ROOT" diff --quiet -- entries README.md METHODOLOGY.md 2>/dev/null && [ "$DEST" = "$LIVE_ENTRIES" ]; then
    echo "no changes"
  elif [ "$DEST" != "$LIVE_ENTRIES" ]; then
    # dest-only runs: compare the just-written dest to... we already rewrote dest.
    # Second run: cmp handled by the caller. Report no changes if added=updated=removed=0
    # after a second pass the files are identical so added=updated=removed all 0? updated=0 if cmp -s.
    if [ "$added" -eq 0 ] && [ "$updated" -eq 0 ] && [ "$removed" -eq 0 ]; then
      echo "no changes"
    else
      echo "sync written to $DEST (--no-commit)"
    fi
  else
    echo "sync written (--no-commit)"
  fi
  exit 0
fi

branch="$(git -C "$ROOT" branch --show-current)"
if [ "$branch" != "dev" ]; then
  die "refusing to commit: current branch is '$branch', not dev. Pass --no-commit or switch to dev."
fi
if [ -n "$(git -C "$ROOT" remote)" ]; then
  die "refusing to commit: a remote is configured. This sync is local only."
fi

git -C "$ROOT" add entries README.md METHODOLOGY.md
if git -C "$ROOT" diff --cached --quiet -- entries README.md METHODOLOGY.md; then
  echo "no changes"
  exit 0
fi
count="$($PY -c "from pathlib import Path; print(len(list(Path('$DEST').glob('*.yaml'))))")"
git -C "$ROOT" commit -m "chore(entries): sync entries ($count files, as of $TODAY)"
echo "committed $(git -C "$ROOT" rev-parse --short HEAD)"
