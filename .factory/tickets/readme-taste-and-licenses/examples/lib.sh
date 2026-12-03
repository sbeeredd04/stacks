# Shared helpers. Not an example itself. Fixtures reuse fixture-stack.yaml from the
# earlier README ticket so they stay valid against the locked schema.
EX="$(git rev-parse --show-toplevel)/.factory/tickets/readme-from-entries/examples"
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/entries"

need() { [ -f "$1" ] || { echo "$1 does not exist yet"; exit 1; }; }
first_h2() { grep -m1 -E '^## ' "$1" | sed 's/^## //'; }

# entry <slug> <tier E2|E1|E0|NR> <extra-filled-cells 0-3> <stars|none> <last-commit|none> [python-stmt using d]
entry() {
  python3 - "$EX/fixture-stack.yaml" "$TMP/entries/$1.yaml" "$@" <<'PY'
import sys, yaml
src, dst, slug, tier, extra, stars, last = sys.argv[1:8]
stmt = sys.argv[8] if len(sys.argv) > 8 else "pass"
d = yaml.safe_load(open(src))
d["slug"], d["name"] = slug, "Name " + slug
d["repo"] = d["url"] = f"https://example.com/{slug}"
d["sources"] = [d["url"]]
d["disclosures"] = []
cells = {k: {"cell": "?", "link": None, "note": "Not checked."} for k in ["L1","L2","L3","L4","L5","L6","L7","L8"]}
if tier == "E2":
    cells["L1"] = d["ledger"]["L1"]
elif tier == "E1":
    d["evidence"][0]["meets_bar"] = False
    d["reviewed_by"] = []
else:
    d["evidence"] = []
    d["reviewed_by"] = []
if tier == "NR":
    d["disclosures"] = ["author-entry"]; d["maintainer_handles"] = ["me"]
    for c in cells.values(): c["self_scored"] = True
for k in ["L8", "L7", "L6"][: int(extra)]:
    cells[k] = {"cell": "●", "link": f"https://example.com/{slug}/{k}", "source": "project-published", "note": "Published."}
d["ledger"] = cells
d["evidence_tier"] = tier
if stars == "none":
    d["repo_facts"] = {"stars": {"value": None, "checked": None, "scope": "none"}, "last_commit": {"date": None, "branch": None, "checked": None, "scope": "none"}, "archived": None}
else:
    d["repo_facts"]["stars"] = {"value": int(stars), "checked": "2026-12-03", "scope": "repo"}
    d["repo_facts"]["last_commit"] = {"date": last, "branch": "main", "checked": "2026-12-03", "scope": "default-branch"}
exec(stmt)
yaml.safe_dump(d, open(dst, "w"), allow_unicode=True, sort_keys=False)
PY
}

render() {
  python3 scripts/build_readme.py --entries "$TMP/entries" --data data --out "$TMP/README.md" \
    --methodology "$TMP/METHODOLOGY.md" --as-of 2026-12-03 "$@"
}

names() {
  awk -v h="$1" '/^## /{on = ($0 ~ h)} on && /^\| \[Name /{print}' "$TMP/README.md" | sed 's/^| \[Name \([a-z0-9-]*\)\].*/\1/'
}

check_valid() {
  python3 scripts/validate.py --as-of 2026-12-03 "$TMP/entries" >"$TMP/v.txt" 2>&1 || { echo "fixture invalid:"; cat "$TMP/v.txt"; exit 1; }
}
