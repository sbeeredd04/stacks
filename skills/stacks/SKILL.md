---
name: stacks
description: Look up or add an entry from the Stacks Ledger (sbeeredd04/stacks), a list of coding-agent stacks, skills, plugins and MCP servers with what each has published. Use only when the user names the stacks ledger or "stacks", or asks to look up, compare or add an entry from it, e.g. "add caveman from stacks". Do not use for general coding questions.
---

# stacks

Find an entry in the Stacks Ledger, read it, and install it from its own source when the user asks.

## Find

1. Search `index.tsv` next to this file. It has one line per entry: `slug`, `name`, `one_line`, tab-separated, sorted by slug. Do not load every entry.
2. If nothing matches, say so and offer the closest slugs. Do not guess.

## Read one entry

Read only the entry the user named:

- in a local clone of the ledger: `entries/SLUG.yaml`
- otherwise the raw file, e.g. https://raw.githubusercontent.com/sbeeredd04/stacks/main/entries/caveman.yaml with the slug in place of `caveman`

Report what the entry says: `one_line`, `evidence_tier`, the cells `L1` to `L8` with their links, `claims_checked`, `known_limits`, and `take` if present. Quote it; add no claims the entry does not make. If the index is older than the repo and a slug is missing, check `entries/` on GitHub.

## Install (only when asked)

When the user asks to add or install a named entry:

1. Open the entry's `repo` (or `url`) and find its documented install: README, INSTALL.md, a skills folder or a plugin manifest. Cite the exact URL you read.
2. Show the user what will change before doing anything: the files or commands, the target directory (for example `~/.claude/skills/NAME` or `~/.agents/skills/NAME`), any config edits, and the license.
3. Install only after the user says yes, and only from the upstream source, never from this ledger. If there is nothing installable, say so and give the documented install link.

Never install anything the user did not name. One confirmation covers one entry.
