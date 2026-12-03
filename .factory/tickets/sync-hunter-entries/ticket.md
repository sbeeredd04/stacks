---
id: sync-hunter-entries
title: "Sync upstream entries into the repo with a freeze date, a leak guard, and a no-op when nothing changed"
source: "Maintainer request: pull the 87 upstream entries, keep syncing until Dec 13 then freeze; never let picks preview fixtures leak; keep repo-side fixes such as gstack path: null"
risk: medium
kind: feature
after: [readme-taste-and-licenses]
---

# Sync entries, freeze on Dec 13, never leak preview takes

## Problem

entry research's tree at `../entries/` has grown past the 50-entry snapshot in `repo/entries/`.
The draft should track it until a freeze on 2026-12-13, then stop. Each sync must
validate the upstream tree first and leave `entries/` untouched on error; keep
repo-side fixes (gstack's `path: null`); refresh new GitHub `repo_facts` from the
API; regenerate README and METHODOLOGY; and run the gate. A second run with no
changes must be a no-op (no commit). Preview takes used to show Sri's picks must
never appear in real entries or the live README.

The import ticket's examples that hard-code a 50-file count compare a snapshot
that this ticket replaces. List them in `tests/superseded_tickets.txt`; do not
edit those frozen files.

## Scope

- In: `scripts/sync_entries.sh`, `scripts/check_picks_leak.py`, a leak step in
  `scripts/check.sh`, a freeze guard (date 2026-12-13 and/or `.factory/FREEZE`),
  documentation of the leak rule, the first sync of the current entry research tree,
  regenerate README/METHODOLOGY, refresh of new entries only.
- Out: creating or pushing the GitHub repo; writing real `take` values; enabling
  the weekly workflow; editing frozen examples of done tickets.
- Touches: `scripts/`, `entries/`, `README.md`, `METHODOLOGY.md`, `tests/`,
  `CONTRIBUTING.md`, `tests/superseded_tickets.txt`.

## Acceptance

1. `bash scripts/sync_entries.sh` validates `../entries` (or `--source`) first;
   on any validator or duplicate slug/url/repo error it exits 1 and does not
   change `entries/`.
2. A successful sync copies the source set, applies repo-side overlays (at least
   `path: null` on gstack when the source omits `path`), preserves existing
   `repo_facts` for slugs already in the repo, and refreshes facts only for new
   (or still-null) GitHub entries. Token from the environment only, never printed.
3. It regenerates README.md and METHODOLOGY.md and runs the gate. On `dev`, it
   commits entries, README, and METHODOLOGY with a clear message when something
   changed, and prints that there is nothing to commit when the tree is unchanged.
4. On or after 2026-12-13, or when `.factory/FREEZE` exists, the script refuses
   unless `--force` is passed. Tests may set `LEDGER_TODAY`.
5. `scripts/check_picks_leak.py` (run from `check.sh`) fails if a preview-fixture
   take line or why-text appears in `entries/` or `README.md`, or if any entry
   `take` is not `by: sri`. Preview fixtures live only under `tests/` or `notes/`.
6. After the first real sync, the validator accepts every file, Sri's picks stays
   hidden (no real takes), and the live README does not contain preview copy.
