# Shared helpers for the examples of this ticket. Not an example itself.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# valid_entry <slug> <repo-url>: print a minimal entry that satisfies schema and rules.
valid_entry() {
cat <<YAML
slug: $1
name: Example $1
repo: $2
one_line: A neutral one-line description of the example stack.
author: Example Author
license: MIT
tags: [planning, skills-pack, claude-code]
hosts: [claude-code]
evidence_tier: E0
ledger:
  L1: {cell: "?", link: null, note: Not checked.}
  L2: {cell: "?", link: null}
  L3: {cell: "?", link: null}
  L4: {cell: "?", link: null}
  L5: {cell: "?", link: null}
  L6: {cell: "?", link: null}
  L7: {cell: "?", link: null}
  L8: {cell: "?", link: null}
notable_feature: Example feature.
known_limits: Example limits.
claims_checked: []
disclosure: none
reviewed_by: []
YAML
}

# expect_fail <needle>...: run validate on \$TMP, require exit 1 and every needle in the output.
expect_fail() {
  out="$(python3 scripts/validate.py --entries "$TMP" 2>&1)"; code=$?
  if [ "$code" -ne 1 ]; then echo "expected exit 1, got $code"; echo "$out"; exit 1; fi
  for needle in "$@"; do
    if ! grep -qi -- "$needle" <<<"$out"; then echo "output lacks '$needle'"; echo "$out"; exit 1; fi
  done
}
