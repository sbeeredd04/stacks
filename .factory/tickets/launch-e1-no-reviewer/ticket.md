---
id: launch-e1-no-reviewer
title: "Launch wording: E1 max, no outside reviewer, factory entry stays NR"
source: "Maintainer request: launch with evidence level E1 as the maximum, no outside reviewer, software-factory stays NR. README/METHODOLOGY/CONTRIBUTING/DISCLOSURES must not imply a reviewer exists, that entries were reviewed or signed off, or that levels above E1 are in use. Add a short honest line that entries are seeded and checked by the author, with no outside reviewer yet."
risk: medium
kind: feature
after: [add-retro-skill]
---

# Honest launch wording (E1 max, no reviewer)

## Problem

Launch policy is: the highest assigned evidence tier is E1, there is no outside
reviewer, and the Software Factory entry stays NR. Several docs still talk as if
a reviewer will sign seeds, or will promote the author entry, which is not true
at launch. E2 and E3 are defined in the taxonomy but are not assigned to any
entry; the docs should say so instead of reading as if those levels are in use.

Do not edit generated README.md or METHODOLOGY.md by hand. Drive the new lines
from data (for example `data/site.yaml`) and regenerate. Supersede frozen
examples that assert the old reviewer/seed wording; do not edit those examples.

## Scope

- In: `data/site.yaml` (launch flags and the honest line), `scripts/build_readme.py`,
  regenerate README.md and METHODOLOGY.md, `CONTRIBUTING.md`, `DISCLOSURES.md`,
  tests, `tests/superseded_tickets.txt`, confirm `entries/software-factory.yaml`
  is NR with `author-entry`.
- Out: changing entry tiers; promoting or un-NRing software-factory; flipping
  `published`; creating or pushing the GitHub repo; editing locked
  `data/taxonomy.yaml` enum meanings (spec-synced).
- Touches: the paths in Scope, plus any new ticket examples.

## Acceptance

1. The README has a short line that entries are seeded and checked by the author,
   with no outside reviewer yet. It no longer says seeds stay marked until a
   reviewer signs an entry, or that only the drafter has checked them.
2. METHODOLOGY (regenerated) states that at launch the highest assigned tier is
   E1, and that E2 and E3 are defined but not used. The author-entry section
   does not say a non-author reviewer will promote it at launch. Formal E2/E3
   definitions may remain as future bars.
3. CONTRIBUTING.md and DISCLOSURES.md match that policy.
4. `entries/software-factory.yaml` is still `evidence_tier: NR` with
   `disclosures: [author-entry]`. It stays out of the ranked tables.
5. Frozen examples that required the old wording are listed in
   `tests/superseded_tickets.txt`, not edited. New examples cover the new lines.
6. `bash scripts/check.sh` is green. Local commit on `dev` only; no remote, no push.
