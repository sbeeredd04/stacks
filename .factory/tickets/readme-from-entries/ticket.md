---
id: readme-from-entries
title: "README.md is generated from entries, grouped by category and ordered by evidence tier, never by stars, with a slot for Sri's picks"
source: "prompt: generator script that renders README.md from the per-entry data; Maintainer request: picks section must slot in later, optional take must not break anything; repo name sbeeredd04/stacks"
risk: medium
kind: feature
after: [sync-spec-v1-1]
---

# README.md is generated from entries, grouped by category and ordered by evidence tier, never by stars, with a slot for Sri's picks

## Problem

The README is the product. Hand-edited tables rot and can be bent by whoever edits them, so
`scripts/build_readme.py` renders it from `entries/*.yaml` and `data/taxonomy.yaml`, in the
order Product locked in `spec/ranking.md`: inside each category, tier E3 > E2 > E1 > E0, then
number of `●` cells, then name; stars and recency never order. A check must fail when the
committed README differs from a fresh render. Product's v1.1 adds an optional `take` per
entry and a "Sri's picks" section; the generator renders that section from takes when any
exist, shows nothing when none exist, and keeps takes out of every order and every evidence
table. Serves I1, I3, I8.

## Scope

- In: `scripts/build_readme.py` (`--entries --data --out --as-of --check --skip-validate`);
  `data/site.yaml` (repo name `sbeeredd04/stacks`, `published: false`); section registry so a
  section is one function; the rendered `README.md`.
- Out: filling stars (refresh ticket), link checking, a site view.
- Touches: `scripts/`, `data/site.yaml`, `README.md`, `tests/`.

## Acceptance

1. **Order inside a category is tier, then filled cells, then name; stars never count**
   Given stack entries of tiers E2 (2 and 1 filled cells beyond the measured one), E1 (two
   names) and E0 with by far the most stars
   When the generator renders
   Then rows in the Stacks table come out E2 more-cells, E2, E1 alphabetical, E0
   Example: `examples/accept-order.sh`
2. **Categories are separate sections**
   Given a stack and a skill
   When it renders
   Then each appears only under its own category heading and Stacks comes before Skills
   Example: `examples/accept-categories.sh`
3. **Missing repo facts are shown as unknown**
   Given an entry whose stars are `null`
   When it renders
   Then the row says `not refreshed` and shows no star number
   Example: `examples/accept-not-refreshed.sh`
4. **Status comes from dates; old and archived entries move to Archive**
   Given last commits 10, 60 and 100 days before the as-of date, one 200 days before, and one
   archived repo
   When it renders with that as-of date
   Then the rows show active, slow, stale; the 200-day and archived rows sit under Archive and
   the others do not
   Example: `examples/accept-status-archive.sh`
5. **Seeds and the author entry are labelled and kept apart**
   Given an entry with no entry review, and an `author-entry` with tier NR
   When it renders
   Then the README says seed entries are unreviewed drafts, marks that row `seed`, and lists
   the author entry in its own "Author's entry" section after the tables
   Example: `examples/accept-seed-author.sh`
6. **Sri's picks slot in, apart from the evidence, and change no order**
   Given one entry with a `take` (verdict `skip`, an E2 entry) and one without
   When it renders
   Then a "Sri's picks" section appears after "How to read" and before the first category table,
   lists only the entry with a take, and the E2 entry is still first in its table; and with no
   takes at all the heading does not appear
   Example: `examples/accept-picks-slot.sh`
7. **The contested marker is shown and changes no position**
   Given an entry with a `contested` object
   When it renders
   Then its row carries the word `Contested` and its position equals the position without it
   Example: `examples/accept-contested.sh`
8. **Rendering is deterministic and `--check` agrees; the repo name is used**
   Given the same inputs rendered twice
   When `--check` runs on the second output
   Then the files are byte-identical, `--check` exits 0, and the README links
   `https://github.com/sbeeredd04/stacks`
   Example: `examples/accept-deterministic.sh`
9. **A stale README fails the check**
   Given a README edited by hand after rendering
   When `--check` runs
   Then it exits 1 and says the README is out of date
   Example: `examples/reject-stale-readme.sh`
10. **Invalid entries are not rendered**
    Given an entries directory with a duplicate repo
    When the generator runs
    Then it exits 1 and writes no README
    Example: `examples/reject-invalid-entries.sh`
