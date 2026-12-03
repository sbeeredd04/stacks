# Shared helpers for the examples of this ticket. Not an example itself.
EX="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# mutate <slug> <python-statement-using-d>: write fixture-stack.yaml as $TMP/<slug>.yaml after editing dict d.
mutate() {
  python3 - "$EX/fixture-stack.yaml" "$TMP/$1.yaml" "$1" "$2" <<'PY'
import sys, yaml
src, dst, slug, stmt = sys.argv[1:5]
d = yaml.safe_load(open(src))
d["slug"] = slug
d["name"] = "Name " + slug
exec(stmt)
yaml.safe_dump(d, open(dst, "w"), allow_unicode=True, sort_keys=False)
PY
}

# expect_fail <needle>...: validate $TMP, require exit 1 and each needle in the output.
expect_fail() {
  out="$(python3 scripts/validate.py --as-of 2026-12-03 "$TMP" 2>&1)"; code=$?
  [ "$code" -eq 1 ] || { echo "expected exit 1, got $code"; echo "$out"; exit 1; }
  for needle in "$@"; do
    grep -qi -- "$needle" <<<"$out" || { echo "output lacks '$needle'"; echo "$out"; exit 1; }
  done
}
