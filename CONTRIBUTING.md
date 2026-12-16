# Contributing to Stacks Ledger

The repository is [sbeeredd04/stacks](https://github.com/sbeeredd04/stacks). The ledger records
what projects have published, with a link per cell. It has no composite score. Everyone,
including the maintainer, follows the same rules; see [DISCLOSURES.md](DISCLOSURES.md).

## Add an entry

1. Pick a slug (lower-case, dashes) and copy a similar file in `entries/` to `entries/<slug>.yaml`.
2. Fill every required field. Fields are defined in `schema/entry.schema.json`, values in
   `data/taxonomy.yaml`. Leave `repo_facts` as null: the refresh script fills it from the API.
3. Score ledger cells L1 to L8 only from sources you link. Use `?` for anything you did not check.
   A `●` needs a link to a published measurement.
   Give each entry 1 to 5 `topics` from the list in `data/taxonomy.yaml` (required with `taxonomy_version: 2`).
   Do not add `tags`: it is derived (category, topics, shapes, hosts, primary use case) and the validator refuses it.
4. Run the gate: `bash scripts/check.sh` (`--offline` skips the network link check).
5. Regenerate the README and METHODOLOGY.md: `python3 scripts/build_readme.py`, and the skill index: `python3 scripts/build_skill_index.py`. Never edit any of them by hand.
6. Open a pull request. Entries are seeded and checked by the author. There is no outside reviewer yet, so a new entry stays marked `seed`.

Setup: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`.

## The evidence bar

At launch the highest assigned tier is E1. E2 and E3 are defined below for later use; they are
not assigned to any entry, and there is no outside reviewer.

- `E3` reproduced by an independent party on a shared harness; `E2` the project published its own
  measured evaluation with method and caveats;
  `E1` a lab, mechanism, anecdotes or others' papers, no verified headline result;
  `E0` no measurement found in the sources checked. `E0` is not a claim that none exist.
- Stars, recency and popularity are shown but never rank anything.
- The validator enforces these rules: `python3 scripts/validate.py --as-of YYYY-MM-DD entries`.

## Correct or dispute an entry

Open an issue or pull request with the source. If a source contradicts a claim, add it as
evidence with `finding: contradicts`; the entry is then shown as **Contested** with neutral
wording and the sources listed. A contested entry keeps its tier until the evidence changes it.

## Author entries

If you author the project you add, set `disclosures: [author-entry]`, tier NR and `self_scored`
on every cell. It is listed unranked. At launch there is no outside reviewer, so it stays NR.

## Commands

| Command | What it does |
|---|---|
| `bash scripts/check.sh` | the whole gate: self-test, tests, validator, README and skill index freshness, links |
| `python3 scripts/build_readme.py [--check]` | render README.md and METHODOLOGY.md, or fail if either is stale |
| `python3 scripts/build_skill_index.py [--check]` | write skills/stacks/index.tsv, or fail if it is stale |
| `sh scripts/install-skill.sh --claude --codex [--link]` | install skills/stacks for Claude Code and/or Codex |
| `python3 scripts/validate.py --as-of DATE entries` | schema, taxonomy and duplicate checks |
| `python3 scripts/check_links.py [--offline]` | dead-link check |
| `python3 scripts/refresh.py` | refresh stars, last commit and archived (token via `GITHUB_TOKEN`) |

No tokens or secrets belong in any file in this repository.


## Licenses

- Data, entries, schema, and the prose docs: [CC0 1.0](LICENSE-DATA).
- Scripts and other code: [MIT](LICENSE).
- Skills in `skills/`: MIT, each with its own license file (see [skills/retro/LICENSE](skills/retro/LICENSE)).

## Sri's skills

Files under `skills/` are Sri's own skills shipped with this repo. They are not ledger
entries: they have no take, no tier, and must not appear in the evidence tables. Link
them from `data/picks.yaml` (`own_skills`) so the README "From Sri" line stays data-driven.
`scripts/sync_entries.sh` must never delete or overwrite `skills/`.

## Sri's picks and preview fixtures

Real `take` fields belong only on entries, and only with `take.by: sri`. They are Sri's
opinions. Non-entry lines (daily setup, never-tried notes, and Sri's own skills) live in
`data/picks.yaml`. Daily setup and never-tried notes must quote his words. A leftover layout fixture is `tests/fixtures/picks-preview-takes.yaml`
(illustrative only, withdrawn from `notes/`). Never copy fixture wording into `entries/`, `skills/`, or the live `README.md`.

`python3 scripts/check_picks_leak.py` (run by `scripts/check.sh`) fails if preview take
lines appear in `entries/`, `README.md`, or `skills/`, or if an entry has a `take` whose `by` is not
`sri`. The preview reuses real slugs, so a slug match is not treated as a leak; the
illustrative wording is.

## Syncing the upstream entry tree

Until 15 December 2026, `bash scripts/sync_entries.sh` copies `../entries` into `entries/`
after validating the source, reapplies repo-side overlays, refreshes new GitHub facts,
regenerates the README and METHODOLOGY.md, runs the gate, and commits on `dev` when
something changed. On or after that date, or if `.factory/FREEZE` exists, the script
refuses unless `--force` is passed. A second run with no changes is a no-op. The script refuses a dest under `skills/`
or at the repo root, and never deletes or overwrites `skills/`.

