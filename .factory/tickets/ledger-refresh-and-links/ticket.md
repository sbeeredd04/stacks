---
id: ledger-refresh-and-links
title: "Stars, last commit and links are refreshed by scripts that never touch anything but repo_facts, and a link checker fails on dead links"
source: "prompt: weekly refresh of stars/evidence, validation and link checker; seeds have repo_facts left for the refresh script"
risk: medium
kind: feature
after: [readme-from-entries]
---

# Refresh facts and check links

## Problem

Seed entries carry `repo_facts` with nulls on purpose: a person typing star counts would invent
or stale them. `scripts/refresh.py` reads the GitHub REST API and rewrites only the `repo_facts`
block of each entry whose `repo` is a github.com URL (token from `GITHUB_TOKEN` or `GH_TOKEN`
in the environment only, never printed or written). `scripts/check_links.py` fails on dead
links in README.md and entries. A weekly workflow (drafted separately, not enabled) will run
the refresh and open a PR. Serves I1, I8.

## Scope

- In: `scripts/refresh.py` (`--api-base --as-of --dry-run --jobs`, paths), `scripts/check_links.py`
  (`--offline --strict --site`, paths), `scripts/check.sh` (the one gate).
- Out: the workflow file, CONTRIBUTING.md.
- Touches: `scripts/`, `tests/`, `entries/*.yaml` (repo_facts block only), `README.md` (regenerated).

## Acceptance

1. refresh fills `repo_facts` from the API: stars (scope repo, or parent-repo when `path` is set),
   last commit date on the default branch, archived; the result still passes the validator.
2. refresh changes nothing outside the `repo_facts` block (byte-identical elsewhere) and is
   idempotent for a fixed `--as-of`.
3. refresh leaves the file untouched and exits 1 when the API returns an error for a repo.
4. the token is sent as a bearer header and never appears in output or in entry files.
5. refresh skips entries whose `repo` is not a github.com URL.
6. check_links exits 0 when every link answers, 1 on a 404 and names the URL, and treats 403/429
   as unverified (warning) unless `--strict`.
7. check_links skips the project's own not-yet-published repo URL while `published: false`.
8. check_links `--offline` checks only URL syntax and fails on a placeholder URL.
9. check.sh runs self-test, pytest, validator, generator `--check` and offline link syntax and fails if any fails.
