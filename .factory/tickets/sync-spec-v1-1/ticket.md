---
id: sync-spec-v1-1
title: "The repo carries Product's locked spec v1.1 (take and contested fields) and the sync is one repeatable command"
source: "prompt: Product locked v1.1 (optional take opinion field, contested marker) after adopt-locked-v1 was merged"
risk: low
kind: feature
after: [adopt-locked-v1]
---

# The repo carries Product's locked spec v1.1 (take and contested fields) and the sync is one repeatable command

## Problem

Product added the optional `take` object and the derived `contested` object, and new validator
and self-test cases, to the locked spec after the first sync. The repo's copies are behind, and
the vendored validator carries local edits that a plain copy would erase. The sync must be one
command that copies the locked files and re-applies the local edits, so the next spec change
costs no hand work. Serves I8.

## Scope

- In: `scripts/sync_from_spec.sh` copies schema, taxonomy, fixtures, validator, self-test and
  re-applies the three local edits; the synced files; `tests/` for `take`.
- Out: rendering `take` (the README ticket), changing any locked rule.
- Touches: `scripts/`, `schema/`, `data/`, `tests/fixtures/`.

## Acceptance

1. **An entry with a valid `take` passes**
   Given a valid entry with a `take` object (verdict `recommended`, `uses_it` true)
   When validate runs
   Then it exits 0
   Example: `examples/accept-valid-take.sh`
2. **A take that contradicts itself is refused**
   Given a `take` with verdict `skip` and `uses_it: true`
   When validate runs
   Then it exits 1
   Example: `examples/reject-skip-but-uses-it.sh`
3. **`contradicts` needs a contested object**
   Given an entry with an evidence item whose `finding` is `contradicts` and no `contested`
   When validate runs
   Then it exits 1 and says `contested`
   Example: `examples/reject-contradicts-without-contested.sh`
4. **The repo's checks still pass after a re-sync**
   Given the synced files
   When the sync script runs a second time with no spec change
   Then `git status` shows no change, the self-test passes and the duplicate repo check still fires
   Example: `examples/accept-resync-is-idempotent.sh`
