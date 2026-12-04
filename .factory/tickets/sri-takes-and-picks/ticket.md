---
id: sri-takes-and-picks
title: "Render Sri's real takes in Sri's picks, plus daily-setup and gstack never-tried lines from a data file"
source: "Maintainer request: Sri's takes are in entries/; source notes/sri-takes-2026-12-03.md; daily setup and gstack never-tried as non-entry lines; author marker on Software Factory; drop fixture preview"
risk: medium
kind: feature
after: [sync-hunter-entries]
---

# Sri's picks from real takes

## Problem

Sri's confirmed takes now live on eight entry research entries. The README must render
them at the top as Sri's picks, after a source check against
`notes/sri-takes-2026-12-03.md`. Two more of his lines are not entry takes: a
daily-setup line and "gstack: never tried". Those belong in `data/picks.yaml`,
not in the generator. Software Factory is his own project: show that in picks,
keep it unranked in the tables. The illustrative preview is withdrawn.

`sync-hunter-entries/accept-current-tree-after-sync` asserts the live README has
no Sri's picks section, and `readme-taste-and-licenses/accept-preview-fixture`
writes the old preview to `notes/`. List both as superseded; do not edit them.

## Scope

- In: source-check of the eight takes; `scripts/sync_entries.sh` of `../entries`;
  `data/picks.yaml` (and a small schema if practical); `scripts/build_readme.py`
  updates; README regenerate; withdraw `notes/readme-preview-with-picks.md`; tests;
  leak-guard still green (takes are `by: sri`, no fixture wording).
- Out: inventing reasons or lines; changing tiers or table order; a `why` field;
  a take on gstack; creating or pushing the GitHub repo.
- Touches: `entries/`, `data/`, `scripts/build_readme.py`, `README.md`, `tests/`,
  `tests/superseded_tickets.txt`, the notes preview file (outside this git repo).

## Acceptance

1. Every synced take matches the notes mapping (`by: sri`, verdict, uses_it, line,
   date, no why). A take that does not trace is not synced and is listed in the
   ticket report. gstack has no take.
2. `## Sri's picks` is the first heading after the intro. One line per pick, grouped
   by verdict. Daily setup and "gstack: never tried" come from `data/picks.yaml` and
   use Sri's words, with no invented reasons.
3. Software Factory's pick is marked as the author's own project. It stays out of
   the ranked tables (Author's entry, tier NR).
4. Takes do not change evidence-table order or cell values (a test compares a
   render with takes to the same entries with takes stripped).
5. The live README and entries/ contain no illustrative preview wording.
   `notes/readme-preview-with-picks.md` is deleted or clearly superseded.
6. `bash scripts/check.sh` is green. The leak guard accepts `by: sri` takes.
