---
id: add-retro-skill
title: "Ship Sri's public retro skill under skills/retro, with a data-driven From Sri line"
source: "Maintainer request: copy the public retro skill source/ into repo/skills/retro/ after a privacy check; MIT LICENSE stays in that folder; README license note lists CC0 data/text, MIT scripts, MIT skills/; From Sri line near picks from data, not hardcoded; no take, no tier, not in ledger tables; tools must not treat or overwrite skills/"
risk: medium
kind: feature
after: [sri-takes-and-picks]
---

# Ship the public retro skill

## Problem

Sri asked to ship his public retro skill inside the stacks repo. The source is
`the public retro skill source/` (SKILL.md, README.md, MIT LICENSE). It belongs
at `skills/retro/`, linked from a short From Sri line near the picks, and it is
not a ledger entry: no take, no tier, and not in the tables. Licenses must list
three scopes: data/text CC0, scripts MIT, and skills/ MIT.

A privacy check of the source must pass before any copy. If anything private
about an identifying customer, person, or internal system shows
up, stop and report; do not scrub.

## Scope

- In: privacy scan of the source (including hidden files); copy into `skills/retro/` keeping its LICENSE; README
  license note; a data-driven From Sri line (e.g. `data/picks.yaml`); updates so
  validate, the leak guard, the link checker, and `sync_entries.sh` handle
  `skills/` correctly (`sync_entries.sh` must never delete or overwrite
  `skills/`); tests; `check.sh`.
- Out: inventing a take or tier for the skill; putting it in a ledger table;
  scrubbing source files; creating or pushing the GitHub repo.
- Touches: `skills/retro/`, `data/picks.yaml`, `data/picks.schema.json`,
  `scripts/build_readme.py`, `scripts/sync_entries.sh`, `scripts/check_links.py`,
  `scripts/check_picks_leak.py` if needed, `README.md`, `CONTRIBUTING.md`, `tests/`.

## Acceptance

1. The privacy check is recorded. If it was not clean, nothing was copied.
2. `skills/retro/` contains SKILL.md, README.md, and the upstream MIT LICENSE
   (copyright line left as in the source).
3. The README license note lists three linked scopes: data and text under
   [CC0 1.0](LICENSE-DATA), scripts under [MIT](LICENSE), and skills/ under
   [MIT](skills/retro/LICENSE).
4. A short From Sri line near the picks links to `skills/retro/` and says it is
   Sri's own skill, with no take, no tier, and not in the ledger tables. The
   skill name, path, and line come from a data file, not hardcoded in the
   generator.
5. The skill is absent from evidence tables. `sync_entries.sh` refuses a dest
   under `skills/` and leaves `skills/` unchanged when syncing entries.
6. `bash scripts/check.sh` is green. Relative README links to `skills/retro/`
   and the license files resolve.
