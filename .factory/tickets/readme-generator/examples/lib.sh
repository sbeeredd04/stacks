# Shared helpers for the examples of this ticket. Not an example itself.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/entries"

# make_entry <slug> <tier> <dots> [disclosure] [extra top-level lines...]
# Writes $TMP/entries/<slug>.yaml. <dots> is how many of L1..L8 are filled (●) with a link.
make_entry() {
  local slug=$1 tier=$2 dots=$3 disclosure=${4:-none} i cells=""
  shift 4 2>/dev/null || shift $#
  for i in 1 2 3 4 5 6 7 8; do
    if [ "$i" -le "$dots" ]; then
      cells="$cells  L$i: {cell: \"●\", link: \"https://example.org/$slug/L$i\"}"$'\n'
    else
      cells="$cells  L$i: {cell: \"?\", link: null}"$'\n'
    fi
  done
  {
    cat <<YAML
slug: $slug
name: Stack $slug
repo: https://github.com/example-org/$slug
one_line: A neutral one-line description of stack $slug.
author: Example Author
license: MIT
tags: [planning, skills-pack]
hosts: [claude-code]
evidence_tier: $tier
ledger:
${cells}notable_feature: Feature of $slug.
known_limits: Limits of $slug.
claims_checked: []
disclosure: $disclosure
reviewed_by: []
YAML
    for line in "$@"; do echo "$line"; done
  } > "$TMP/entries/$slug.yaml"
}

# write_health <slug> <stars> <last-commit-date> [archived=false] [checked=2026-12-03]
health_record() {
  printf '"%s": {"checked": "%s", "stars": %s, "last_commit": {"date": "%s", "branch": "main"}, "archived": %s, "latest_release": null}' \
    "$1" "${5:-2026-12-03}" "$2" "$3" "${4:-false}"
}

# render: run the generator on the temp inputs.
render() {
  python3 scripts/build_readme.py --entries "$TMP/entries" --health "$TMP/health.json" --out "$TMP/README.md" "$@"
}

# table_names: slugs of the ranked table rows, in order (rows are '| [Stack <slug>](...')
table_names() { grep -o '^| \[Stack [a-z0-9-]*\]' "$TMP/README.md" | sed 's/^| \[Stack //; s/\]$//'; }
