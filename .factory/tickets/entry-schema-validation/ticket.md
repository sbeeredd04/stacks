---
id: entry-schema-validation
title: "An entry file is checked against a JSON Schema and the ledger rules, and three real seed entries pass"
source: "prompt: draft the first local scaffold of the Stacks Ledger repo (per-entry data files, JSON Schema, validation with duplicate checks, 2-3 seeds)"
risk: low
kind: feature
after: []
---

# An entry file is checked against a JSON Schema and the ledger rules, and three real seed entries pass

## Problem

Contributors and the weekly refresh job edit `entries/<slug>.yaml` files. Nothing stops a
typo, a duplicate, an invented tag or a filled evidence cell with no link. The ledger's value
is that every cell can be opened by a stranger, so a file that breaks the rules must fail a
check before it is merged. Serves I1, I2, I3.

## Scope

- In: `schema/entry.schema.json`; `data/tags.yaml` and `data/criteria.yaml` (closed tag set,
  cell and tier definitions); `scripts/ledgerlib.py` (YAML loader that keeps dates as text,
  and a small JSON Schema checker); `scripts/validate.py`; three seed entries under
  `entries/`, each marked `seed: true`.
- Out: rendering the README, link checking, refreshing stars (separate tickets).
- Touches: `schema/`, `data/`, `scripts/`, `entries/`, `tests/`.

## Acceptance

1. **A valid entry passes**
   Given a directory with one entry that matches the schema and the rules
   When `python3 scripts/validate.py --entries <dir>` runs
   Then it exits 0 and prints `ok: 1 entries`
   Example: `examples/accept-valid-entry.sh`
2. **Duplicate repo is refused**
   Given two entry files with different slugs and the same repo URL (case and trailing
   slash do not make them different)
   When validate runs
   Then it exits 1 and the output names both files and the words `duplicate repo`
   Example: `examples/reject-duplicate-repo.sh`
3. **Unknown tag is refused**
   Given an entry with a tag that is not in `data/tags.yaml`
   When validate runs
   Then it exits 1 and names the tag
   Example: `examples/reject-unknown-tag.sh`
4. **A filled cell needs a link**
   Given an entry whose ledger cell is `●` with `link: null`
   When validate runs
   Then it exits 1 and names the cell (for example `L3`)
   Example: `examples/reject-filled-cell-without-link.sh`
5. **A missing required field is refused**
   Given an entry with no `one_line`
   When validate runs
   Then it exits 1 and names the field
   Example: `examples/reject-missing-field.sh`
6. **Slug must match the file name**
   Given a valid entry saved under a file name that differs from its `slug`
   When validate runs
   Then it exits 1 and names the file
   Example: `examples/reject-slug-mismatch.sh`
7. **The author's own entry cannot rank itself**
   Given an entry with `disclosure: author-entry`, tier `E2` and `reviewed_by: []`
   When validate runs
   Then it exits 1 and says the entry needs tier `NR` or a non-author reviewer
   Example: `examples/reject-author-entry-ranked.sh`
8. **The repo's own entries pass**
   Given the three seed entries committed under `entries/`
   When `python3 scripts/validate.py` runs with no arguments
   Then it exits 0, prints `ok: 3 entries`, and every entry has `seed: true`
   Example: `examples/accept-seed-entries.sh`
