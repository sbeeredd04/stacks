---
id: import-hunter-phase1
title: "entry research's 50 phase-1 entries become the repo data, replacing the three overlapping seeds, and the README hides Sri's picks when no entry has a take"
source: "Maintainer request: use entry research's phase 1 in ../entries/ as the repo data; reconcile with the 3 seeds; avoid duplicates; regenerate README; full gate; refresh facts if a token is available"
risk: medium
kind: feature
after: [contrib-docs-and-draft-workflow]
---

# Import entry research's phase-1 entries

## Problem

The first local draft was scaffolded with three hand-written seeds (gstack, spec-kit, superpowers).
entry research's phase 1 produced 50 v1.1 entries at `../entries/`, including
richer versions of those three (same slugs and repo URLs). The ledger should show the full set,
with one file per slug and no duplicate URLs. Takes are all empty, so "Sri's picks" must stay
hidden. Serves I1, I8.

## Scope

- In: copy the 50 entry research files into `entries/`, replacing the three seeds; regenerate `README.md`;
  refresh `repo_facts` from the GitHub API when a token is available (never invent numbers);
  confirm the picks section is absent.
- Out: editing entry research's evidence or cells, a site view, enabling the weekly workflow, a push or remote.
- Touches: `entries/`, `README.md`, `tests/` (only if a live-set assertion is added).

## Dedupe (locked for this ticket)

The three seeds and the entry research files for the same slugs are the same projects. entry research wins on
the entry body: spec-kit moves from E0 to E1 with two third-party measurements; superpowers
gains four further measurements; gstack adds the destructive-guard report as its own evidence
item and keeps E1. After the copy, `scripts/refresh.py` rewrites only `repo_facts` from the
GitHub API, so Atom-feed placeholders (`branch: default`, slightly stale star counts) are
replaced with API values. `factory-missions` has `repo: null` and stays unrefreshed.

## Acceptance

1. `entries/` contains exactly 50 YAML files; each file's `slug` matches its stem; slugs, urls
   and github repo URLs (normalized) are unique.
2. The slug set equals entry research's phase-1 set at `../entries/` (or the path recorded in the import).
3. The three former seed slugs exist once, with entry research's evidence (spec-kit is E1; superpowers
   has more than one evidence item).
4. The validator accepts every file (`python3 scripts/validate.py --as-of 2026-12-03 entries`).
5. `python3 scripts/build_readme.py --check` passes, and the README has no "Sri's picks" section
   because no entry has a `take`.
6. Software Factory appears under "Author's entry" and not in a ranked category table.
7. Every category that has a live entry has a heading in the README.
