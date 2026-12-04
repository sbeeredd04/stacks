---
id: isolate-example-writes
title: "Isolate frozen examples and tests from the live tree; share a check/sync lock"
source: "Daily sync ran on an old dev tip mid-gate, aborted on 4 pytest failures, and did not commit ~22 entry updates. Causes: leftover gstack-copy.yaml, live METHODOLOGY writes from render(), stale live README, already-superseded accept-disclosures."
risk: medium
kind: feature
after: [launch-e1-no-reviewer]
---

# Isolate example writes from the live tree

## Problem

The daily entry research sync and a mid-gate check shared the same worktree. The gate
failed with four pytest failures; the ~22 entry updates were not committed.
The report pointed at frozen-example isolation bugs:

1. `import-hunter-phase1/reject-duplicate-url` writes `entries/gstack-copy.yaml`
   in the live tree. A leftover copy makes the validator report a duplicate name.
2. `readme-from-entries` `render()` passes `--out` to a temp README but not
   `--methodology`, so `build_readme.py` writes the live `METHODOLOGY.md`.
3. `accept-picks-render-real-takes` then `--check`s the live README and can see
   a file mutated by an earlier example.
4. `accept-disclosures` is already superseded.

Do not edit frozen example scripts of done tickets. Supersede the live-writing
duplicate-url example. Fix the generator so `--out` without `--methodology`
writes `METHODOLOGY.md` next to `--out`. Make the frozen-example runner restore
the live tree after every example. Add a shared `flock` so `check.sh` and
`sync_entries.sh` cannot switch or mutate the worktree under each other.

## Scope

- In: `scripts/build_readme.py` (methodology default), `scripts/check.sh`,
  `scripts/sync_entries.sh`, a small shared lock helper if useful,
  `tests/test_frozen_examples.py`, unit tests, `tests/superseded_tickets.txt`,
  `.gitignore` for the lock file, this ticket's examples.
- Out: editing frozen examples of done tickets; creating or pushing a remote;
  enabling `refresh.yml`; changing entry tiers or Sri's takes.
- Touches: the paths in Scope.

## Acceptance

1. `python3 scripts/build_readme.py --entries TMP/entries --out TMP/README.md`
   (no `--methodology`) writes `TMP/METHODOLOGY.md` and does not change the live
   `METHODOLOGY.md`.
2. `python3 scripts/build_readme.py --check` with no `--out` still checks the
   live `README.md` and `METHODOLOGY.md`.
3. `import-hunter-phase1/reject-duplicate-url` is superseded. A new test or
   example proves a duplicate url is refused, using only a temp directory.
4. After every frozen example, the live tree (README, METHODOLOGY, `entries/`,
   and other watched product files) is restored. A leftover `gstack-copy.yaml`
   cannot leak into `entries/`.
5. `check.sh` and `sync_entries.sh` take the same flock on
   `.factory/ledger.lock` (overridable). A nested `check.sh` from a holder
   does not deadlock. A second caller times out rather than running in
   parallel when the lock is held.
6. `scripts/check.sh` stays green.

## Notes

`accept-seed-author` and `accept-disclosures` stay superseded. Sri's takes must
not be dropped. No remote, no push.
