#!/usr/bin/env bash
# The three seed slugs exist once and carry entry research's evidence, not the thinner seed drafts.
. "$(dirname "$0")/lib.sh"
for slug in gstack spec-kit superpowers; do
  [ -f "entries/$slug.yaml" ] || { echo "missing $slug"; exit 1; }
  extras=$(find entries -maxdepth 1 -name "${slug}*.yaml" | wc -l | tr -d ' ')
  [ "$extras" -eq 1 ] || { echo "more than one file for $slug: $extras"; exit 1; }
done
python3 - <<'PY' || exit 1
import sys; sys.path.insert(0, "scripts"); import ledgerlib as l
by = {e["slug"]: e for _, e in l.load_entries()}
sk, sp, gs = by["spec-kit"], by["superpowers"], by["gstack"]
assert sk["evidence_tier"] == "E1" and len(sk["evidence"]) >= 2, (sk["evidence_tier"], len(sk["evidence"]))
assert len(sp["evidence"]) > 1, len(sp["evidence"])
assert gs["evidence_tier"] == "E1" and any(ev.get("url", "").endswith("gstack-evals") or "gstack-evals" in ev.get("url", "") for ev in gs["evidence"])
print("ok: seeds superseded by entry research versions")
PY
