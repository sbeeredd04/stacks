---
id: contrib-docs-and-draft-workflow
title: "A contributor can add an entry from CONTRIBUTING.md alone, the author disclosure is public, and the weekly refresh workflow exists as a draft that cannot run"
source: "prompt: CONTRIBUTING.md and a drafted weekly GitHub Actions workflow (file only, never enabled); Maintainer request: author entry unranked, disclosure public"
risk: low
kind: feature
after: [ledger-refresh-and-links]
---

# Contributor docs and a draft workflow

## Problem

The ledger is only trustworthy if outsiders can add and dispute entries by the same rules as
the maintainer, and if its bot never pushes to main. CONTRIBUTING.md gives the steps and the
evidence bar; DISCLOSURES.md states that the maintainer authors Software Factory and that its
entry is unranked and cannot be promoted by him. The weekly refresh workflow is written but
lives in `.github/workflow-drafts/` so GitHub never runs it until the owner moves it.

## Scope

- In: `CONTRIBUTING.md`, `DISCLOSURES.md`, `.github/workflow-drafts/refresh.yml`, README links to both docs.
- Out: enabling any workflow, creating the repo, a site view.

## Acceptance

1. The draft workflow parses as YAML, starts with a DRAFT header, runs weekly plus manually, is
   guarded to the owner's repository, and lives outside `.github/workflows/`.
2. It never pushes to main, opens a pull request from a `refresh/` branch, and runs the generator and the gate.
3. CONTRIBUTING.md names the repo, the commands, the evidence bar, the correction path and the author rule.
4. DISCLOSURES.md states the authorship and the unranked rule.
5. The generated README links both documents.
