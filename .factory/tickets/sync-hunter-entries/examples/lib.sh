# Shared helpers. Not an example itself.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
need() { [ -f "$1" ] || { echo "$1 does not exist yet"; exit 1; }; }

# A minimal valid entry copied from a real seed, with slug/url rewritten.
make_entry() {
  # make_entry dest-dir slug
  python3 - "$ROOT/entries/gstack.yaml" "$1/$2.yaml" "$2" <<'PY'
import re, sys
src, dst, slug = sys.argv[1:4]
t = open(src, encoding="utf-8").read()
t = re.sub(r"^slug: .*$", f"slug: {slug}", t, flags=re.M)
t = re.sub(r"^name: .*$", f"name: {slug}", t, flags=re.M)
url = f"https://github.com/example/{slug}"
t = re.sub(r"^repo: .*$", f"repo: {url}", t, flags=re.M)
t = re.sub(r"^url: .*$", f"url: {url}", t, flags=re.M)
t = re.sub(r"^(\s*- )https://github\.com/garrytan/gstack$", lambda m: m.group(1) + url, t, flags=re.M)
# keep gstack-evals etc. out of sources uniqueness issues by leaving other urls
open(dst, "w", encoding="utf-8").write(t)
PY
}
