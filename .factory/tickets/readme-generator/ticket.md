---
id: readme-generator
title: "README.md is generated from entries and health data, ordered by evidence tier and never by stars"
source: "prompt: generator script that renders README.md from the per-entry data"
risk: low
kind: feature
after: [entry-schema-validation]
---

# README.md is generated from entries and health data, ordered by evidence tier and never by stars

## Problem

The README is the product, but hand-edited tables rot and can be bent by whoever edits them.
It must be rendered from `entries/*.yaml` and `data/health.json` by one script, in one fixed
order that popularity cannot change, and a check must fail when the committed file differs from
a fresh render. Serves I1, I2, I3.

## Scope

- In: `scripts/build_readme.py` (render, `--check`, `--entries`, `--data`, `--health`, `--out`,
  `--as-of`); the rendered `README.md`; a missing health record shows `not refreshed`.
- Out: refreshing health data (`refresh-health-weekly` ticket), link checking, a web site view.
- Touches: `scripts/build_readme.py`, `README.md`, `tests/`.

## Acceptance

1. **Order is tier, then filled cells, then name; stars never count**
   Given entries of tiers E2, E1 and E0 where the E0 entry has the most stars
   When the generator renders
   Then table rows come out E2 (more ● first), E1 (alphabetical), E0 last
   Example: `examples/accept-order.sh`
2. **Missing health data is shown as unknown**
   Given an entry with no record in the health file
   When the generator renders
   Then its stars cell reads `not refreshed` and contains no number
   Example: `examples/accept-no-health.sh`
3. **Status comes from the last commit date, not from a tag**
   Given health records whose last commits are 10, 60 and 200 days before the as-of date, and
   one archived repo
   When the generator renders
   Then the rows show `active`, `slow`, `stale` and `archived`
   Example: `examples/accept-status.sh`
4. **Seeds and the author entry are labelled and kept apart**
   Given a seed entry and an `author-entry` entry
   When the generator renders
   Then the README says seeds are unreviewed drafts, marks the seed row `seed`, and lists the
   author entry in its own "Author's entry" section below the ranked table
   Example: `examples/accept-labels.sh`
5. **Rendering is deterministic and `--check` agrees**
   Given the same inputs rendered twice
   When `--check` runs against the second output
   Then the two files are byte-identical and `--check` exits 0
   Example: `examples/accept-deterministic.sh`
6. **A stale README fails the check**
   Given a README that was edited by hand after rendering
   When `--check` runs
   Then it exits 1 and says the README is out of date
   Example: `examples/reject-stale-readme.sh`
7. **Invalid entries are not rendered**
   Given an entries directory with a duplicate repo
   When the generator runs
   Then it exits 1 and writes no README
   Example: `examples/reject-invalid-entries.sh`
