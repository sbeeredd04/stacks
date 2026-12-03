#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-contested.sh
. "$(dirname "$0")/lib.sh"
CONTEST='d["evidence"].append({"id": "ev2", "kind": "third-party-measurement", "url": "https://example.com/c/study", "date": "2026-12-03", "scopes": ["other"], "finding": "contradicts", "meets_bar": False}); d["claims_checked"].append({"claim": "Illustrative headline claim.", "source_url": "https://example.com/c/study", "status": "contradicted", "date": "2026-12-03"}); d["contested"] = {"claim": "Illustrative headline claim.", "sources": [{"url": "https://example.com/c/study", "evidence_id": "ev2"}]}'
entry aa E1 0 1 2026-12-01
entry bb E1 0 1 2026-12-01 "$CONTEST"
check_valid
render || exit 1
grep '^| \[Name bb\]' "$TMP/README.md" | grep -q "Contested" || { echo "no contested marker"; exit 1; }
grep '^| \[Name aa\]' "$TMP/README.md" | grep -q "Contested" && { echo "marker on wrong row"; exit 1; }
[ "$(names '^## Stacks' | tr '\n' ' ')" = "aa bb " ] || { echo "contested changed position"; exit 1; }
grep -q "https://example.com/c/study" "$TMP/README.md" || { echo "contested source link missing"; exit 1; }
