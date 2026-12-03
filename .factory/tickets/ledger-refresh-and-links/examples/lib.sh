# Shared helpers. Not an example itself. Starts the fake server and exposes $API, $TMP.
EX="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
TMP="$(mktemp -d)"
export LOG="$TMP/server.log"; : > "$LOG"
python3 "$EX/fakeserver.py" > "$TMP/port" &
SRV=$!
trap 'kill $SRV 2>/dev/null; rm -rf "$TMP"' EXIT
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do [ -s "$TMP/port" ] && break; sleep 0.2; done
PORT="$(cat "$TMP/port")"; API="http://127.0.0.1:$PORT"
need() { [ -f "scripts/$1" ] || { echo "scripts/$1 does not exist yet"; exit 1; }; }
# seed <slug> <repo-url> [path]: copy a repo seed entry into $TMP/entries with the given repo.
seed() {
  mkdir -p "$TMP/entries"
  python3 - "$ROOT/entries/gstack.yaml" "$TMP/entries/$1.yaml" "$1" "$2" "${3:-}" <<'PY'
import sys, re
src, dst, slug, repo, path = sys.argv[1:6]
t = open(src, encoding="utf-8").read()
t = re.sub(r"^slug: .*$", f"slug: {slug}", t, flags=re.M)
t = re.sub(r"^name: .*$", f"name: {slug}", t, flags=re.M)
t = re.sub(r"^repo: .*$", f"repo: {repo}", t, flags=re.M)
t = re.sub(r"^url: .*$", f"url: {repo}", t, flags=re.M)
t = re.sub(r"^path: .*$", f"path: {path}" if path else "path: null", t, flags=re.M)
t = re.sub(r"^(\s*- )https://github\.com/garrytan/gstack$", lambda m: m.group(1) + repo, t, flags=re.M)
open(dst, "w", encoding="utf-8").write(t)
PY
}
export LEDGER_CHECK_SKIP_PYTEST=1   # the gate must not recurse into the test suite that runs these examples
