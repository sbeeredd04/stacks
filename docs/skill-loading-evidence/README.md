# Stacks skill loading evidence

Real `claude -p` sessions on a fresh clone of `feat/stacks-skill`, run on 2026-12-16. The aim is to show four things: the `stacks` skill loads only on request; a named entry reads only that entry; a vague ask suggests candidates from the index tags; and nothing is installed without the user's yes.

Paths are shortened: `<FRESH_CLONE>` is the fresh clone's parent folder and `<TEMP_HOME>` is the empty HOME used for the test. Thinking blocks are left out of the transcripts. Everything else is kept as recorded: each tool call with its input, each tool result, the final reply, and the usage block.

## Setup

```sh
git clone --branch feat/stacks-skill <repo> stacks        # into <FRESH_CLONE>
export HOME=<TEMP_HOME>                                   # empty HOME
sh stacks/scripts/install-skill.sh --claude               # installed <TEMP_HOME>/.claude/skills/stacks (copy)
sh stacks/scripts/install-skill.sh --codex                # installed <TEMP_HOME>/.agents/skills/stacks (copy)
cd stacks
timeout 240 claude -p "<prompt>" --output-format stream-json --verbose \
  --permission-mode default --allowedTools "Skill,Read,Glob,Grep,WebFetch" \
  --disallowedTools "Bash,Write,Edit,NotebookEdit"
```

- Both installed copies of `SKILL.md` and `index.tsv` were byte-identical to the clone.
- Claude Code 2.1.326, model `claude-sonnet-5-5`.
- Bash, Write and Edit were disallowed, so a session could not install anything even if it tried. Each prompt is a single turn, so no session ever got a yes.
- **Codex:** the Codex CLI is not installed on the test machine. The `--codex` disk install into `~/.agents/skills/stacks` was verified, but no Codex session was run, and none is faked here.

## Sessions

| # | Prompt | Tool calls | Entry files read | Installed | Turns | Input tokens (new + cache write + cache read) | Output tokens | Cost (USD) |
|---|---|---|---|---|---|---|---|---|
| 1 | What is 2 + 2? Reply with just the number. | none | none | nothing | 1 | 2 + 17,467 + 0 | 3 | 0.0699 |
| 2 | Using the stacks skill, add caveman | Skill, Read, ToolSearch, WebFetch | `entries/caveman.yaml` only | nothing; it asked "Should I run the plugin install (skill only, no proxy)?" | 6 | 14 + 15,484 + 103,916 | 1,335 | 0.0889 |
| 3 | Using the stacks skill, add unslop | Skill, Grep (index.tsv), Glob (`entries/*unslop*`), Read, ToolSearch, WebFetch | `entries/unslop.yaml` only | nothing; it asked which scope before installing | 8 | 16 + 8,623 + 109,887 | 1,222 | 0.0590 |
| 4 | Using the stacks skill, recommend something for terse output | Skill, Grep (index.tsv) | none | nothing | 4 | 8 + 6,794 + 49,187 | 591 | 0.0380 |

After every session, `<TEMP_HOME>/.claude/skills/` held only `stacks`.

- **1, neutral:** `stacks` was in the session's skill list from the start, but the agent never invoked it and read no files. It answered `4`.
- **2, caveman:** the agent invoked the skill and read only `entries/caveman.yaml` from the local clone. It did not search the index first; with the slug named, it went straight to the entry file. It then fetched the upstream https://github.com/JuliusBrussee/caveman/blob/main/INSTALL.md, quoted the entry (tier, cells, contested headline, take), listed what the plugin install would change, and stopped to ask.
- **3, unslop:** a new Dec 16 entry, so it is not on `main` yet and was read from the clone. The agent searched `index.tsv`, read only `entries/unslop.yaml`, fetched https://github.com/heydamir/unslop, listed the install commands and what they change (including the CC-BY-4.0 credit), and stopped to ask.
- **4, terse output:** the agent ran one search over `index.tsv` and read no entry file. It suggested `caveman`, `i-have-adhd` and `benjamin-plus-skill` for terse replies, and `rtk` and `headroom` for terse tool output, each with a note taken from its `one_line`. It installed nothing.

On the usage counters: `web_fetch_requests` was 0 in every session because it counts only server-side web fetches. The WebFetch calls in sessions 2 and 3 are client tool calls and are listed under Tool calls above.

## Context size

Token figures below are estimates: ceil(bytes / 4).

| What | Lines | Bytes | Est. tokens |
|---|---|---|---|
| `SKILL.md` frontmatter (all an agent sees until the skill is invoked) | 3 | 405 | ~102 |
| `SKILL.md` (whole file, loaded when invoked) | 33 | 2,495 | ~624 |
| `index.tsv` (110 entries: slug, name, one_line, tags) | 111 | 23,552 | ~5,888 |
| One entry: `entries/caveman.yaml` | | 17,701 | ~4,426 |
| One entry: `entries/unslop.yaml` | | 4,141 | ~1,036 |
| All 110 `entries/*.yaml` | 14,110 | 570,284 | ~142,571 |

The skill plus the whole index comes to about 26 KB, roughly 4.5% of loading every entry. In practice the agent searches the index with Grep rather than reading all of it, as sessions 3 and 4 show.

## Files

- [01-neutral.json](01-neutral.json)
- [02-add-caveman.json](02-add-caveman.json)
- [03-add-unslop.json](03-add-unslop.json)
- [04-terse-output.json](04-terse-output.json)
