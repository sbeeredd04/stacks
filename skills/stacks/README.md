# stacks

A skill that looks up entries in the Stacks Ledger on demand. It keeps a one-line-per-entry index (`index.tsv`) next to `SKILL.md`, reads a full entry only when you name it, and installs an entry's own skill or plugin only after you confirm.

## Install

From a clone of the ledger:

```sh
sh scripts/install-skill.sh --claude   # ~/.claude/skills/stacks
sh scripts/install-skill.sh --codex    # ~/.agents/skills/stacks
```

Or copy this folder yourself, e.g. `cp -R skills/stacks ~/.claude/skills/stacks`. The folder must contain `SKILL.md` and `index.tsv`.

## Use

```text
what does the stacks ledger have for code review?
tell me about rtk from stacks
add caveman from stacks
```

`index.tsv` is generated from `entries/` by `scripts/build_skill_index.py`. Do not edit it by hand.
