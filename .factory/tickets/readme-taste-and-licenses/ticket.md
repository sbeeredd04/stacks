---
id: readme-taste-and-licenses
title: "README leads with a short intro and Sri's picks; methodology lives in a generated METHODOLOGY.md; MIT + CC0 license files"
source: "Maintainer request: rework README to lead with taste, picks at the top, short intro, methodology lower or in a linked doc; Sri approved CC0-1.0 for data/text and MIT for scripts"
risk: medium
kind: feature
after: [import-hunter-phase1]
---

# README leads with taste, plus the approved licenses

## Problem

The generated README currently opens like a spec: a long "How to read this ledger" section
with cell and tier tables comes before the work, and Sri's picks sits after that methodology.
The ledger should lead with a short intro and, when takes exist, Sri's picks — short, grouped
by verdict, one line per pick. Methodology belongs in a linked, generated METHODOLOGY.md.
Sri approved a split license: MIT for scripts and code, CC0-1.0 for entries, data, schema and
prose docs. Official license texts only, not paraphrases.

The earlier frozen example `readme-from-entries/accept-picks-slot` required picks to sit
between "How to read" and "Stacks". That layout is replaced here; that example is to be
listed in `tests/superseded_tickets.txt` (ticket/example form), not silently edited.

## Scope

- In: `scripts/build_readme.py` (intro, picks format and placement, METHODOLOGY.md, `--check`
  covers both files, a `--preview-takes` path for the layout preview); `LICENSE`, `LICENSE-DATA`;
  a short license note in the intro; `tests/`; listing the superseded example; a fixture and a
  rendered preview written to `notes/readme-preview-with-picks.md`.
- Out: real `take` values on entries (none to invent); creating or pushing the GitHub repo;
  enabling the weekly workflow; editing any frozen example of a done ticket.
- Touches: `scripts/build_readme.py`, `README.md`, `METHODOLOGY.md`, `LICENSE`, `LICENSE-DATA`,
  `tests/`, `tests/superseded_tickets.txt`, optionally `CONTRIBUTING.md` (command table).

## Acceptance

1. When any entry has a `take`, `## Sri's picks` is the first heading after the title and
   intro, before every evidence table. Grouped by verdict in the usual order; one line per
   pick, name linked to the entry URL, then the take line. No `why` sub-bullets in this section.
   Takes still do not change table order. With no takes, the heading is absent.
2. The intro is short: what the ledger is, why to trust it, links to DISCLOSURES, METHODOLOGY,
   CONTRIBUTING, and the two license files. No "How to read this ledger" section, and no cell
   or tier tables, in README.md. Facts only from the data and DISCLOSURES.md; no invented
   claims about Sri.
3. `METHODOLOGY.md` is generated from `data/taxonomy.yaml` (cells, values, tiers, statuses,
   archive rule, order rule). `python3 scripts/build_readme.py --check` fails if either
   README.md or METHODOLOGY.md is stale.
4. `LICENSE` is the official MIT text with Copyright (c) 2026 Sri Ujjwal Reddy Beereddy,
   covering scripts and code. `LICENSE-DATA` is the official CC0-1.0 legal code, covering
   entries/, data/, schema/ and the prose docs. The README states which file covers what.
5. A fixture with a few illustrative takes renders a preview at
   `notes/readme-preview-with-picks.md` (path is outside this repo).
   The preview is clearly labelled as illustrative, not published opinion.
6. `readme-from-entries/accept-picks-slot` is listed as superseded; that file is not edited.
