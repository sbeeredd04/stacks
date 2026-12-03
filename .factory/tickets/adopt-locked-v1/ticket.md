---
id: adopt-locked-v1
title: "Entries follow Product's locked v1 schema and are validated by the vendored locked validator plus a duplicate-repo check"
source: "prompt: per-entry data files with a JSON Schema, validation (schema + duplicate checks), 2-3 seeds; teammate decisions win (Product locked v1 after the first intake)"
risk: medium
kind: feature
after: []
---

# Entries follow Product's locked v1 schema and are validated by the vendored locked validator plus a duplicate-repo check

## Problem

Product locked entry schema v1 (`schema_version 1`, `taxonomy_version 1`) after the Builder's
first schema was already merged locally. The first schema and its validator disagree with it
(different fields, no evidence list, tier rules, repo facts inside the entry). Two schemas must
not exist. The repo must carry the locked schema and taxonomy as synced copies, validate with
the locked rules, add the one check the locked validator lacks (two entries for the same repo
URL), and hold three real seed entries in the v1 shape. Serves I1, I3, I8. Replaces tickets adopt-locked-v1-entries (fixture stale after meets_e2 became meets_bar) and adopt-locked-v1-schema (an example failed for the wrong reason).

## Scope

- In: `schema/entry.schema.json` and `data/taxonomy.yaml` (copies of the locked files);
  `scripts/validate.py` (the locked validator, vendored, plus duplicate repo/url check);
  `scripts/selftest.py` with `tests/fixtures/` (the locked self-test); `scripts/ledgerlib.py`
  reduced to loaders; three seeds `entries/{gstack,superpowers,spec-kit}.yaml`; removal of the
  first schema, `data/tags.yaml`, the mini schema checker and its tests.
- Out: README rendering, link checking, refresh (later tickets). Changing the locked rules.
- Touches: `schema/`, `data/`, `scripts/`, `entries/`, `tests/`, `requirements.txt`.

## Acceptance

1. **A valid v1 entry passes**
   Given a directory with one entry that matches the locked schema and rules
   When `python3 scripts/validate.py --as-of 2026-12-03 <dir>` runs
   Then it exits 0 and prints `0 error(s)`
   Example: `examples/accept-valid-entry.sh`
2. **Two entries for one repo are refused**
   Given two entries with different slugs and names but the same repo URL (case, trailing
   slash and `.git` do not make them different)
   When validate runs
   Then it exits 1 and the output says `duplicate repo` and names both files
   Example: `examples/reject-duplicate-repo.sh`
3. **A value outside the closed vocabulary is refused**
   Given an entry whose `layers` holds a value not in `data/taxonomy.yaml`
   When validate runs
   Then it exits 1 and the output points at `layers`
   Example: `examples/reject-unknown-layer.sh`
4. **A filled cell needs a link**
   Given an entry whose cell L6 is `●` with `link: null`
   When validate runs
   Then it exits 1
   Example: `examples/reject-filled-cell-without-link.sh`
5. **The slug must equal the file name**
   Given a valid entry saved under another file name
   When validate runs
   Then it exits 1 and says the slug differs from the file name
   Example: `examples/reject-slug-mismatch.sh`
6. **The author's own entry cannot promote itself**
   Given an `author-entry` at tier `E2` reviewed only by a handle in its own `maintainer_handles`
   When validate runs
   Then it exits 1
   Example: `examples/reject-author-entry-self-promoted.sh`
7. **The locked self-test passes in this repo**
   Given the vendored `scripts/selftest.py` and its fixtures
   When it runs
   Then it exits 0
   Example: `examples/accept-vendored-selftest.sh`
8. **The three seeds validate and are unreviewed**
   Given `entries/` with the seeds
   When `python3 scripts/validate.py --as-of 2026-12-03 entries` runs
   Then it exits 0 for 3 files, and no seed has a `reviewed_by` item with scope `entry`
   Example: `examples/accept-seed-entries.sh`
