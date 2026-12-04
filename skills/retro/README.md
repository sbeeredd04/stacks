# retro

A skill that looks back on your Claude Code, Cursor, and Codex sessions and turns the friction into concrete setup edits, so the next session is better.

## Install

Copy this folder into the skills directory of the tool you use:

```sh
# Claude Code
cp -r retro ~/.claude/skills/retro

# Cursor
mkdir -p ~/.cursor/skills
cp -r retro ~/.cursor/skills/retro
# or, for one repo: cp -r retro .cursor/skills/retro

# Codex
cp -r retro ~/.codex/skills/retro
```

The folder you copy must contain `SKILL.md`.

## Use

In a Claude Code, Cursor, or Codex session, ask for a retro:

```text
run retro
/retro
retro the last 7 days for this repo
```

The agent reads local session history, writes a short `RETRO.md`, and proposes edits to files like `CLAUDE.md`, `AGENTS.md`, skills, hooks, or prompts. It should not apply those edits until you say yes.

## Privacy

This skill reads only local files on your machine (Claude Code, Cursor, and Codex session logs). It should never upload transcripts or paste them into web search, issues, or posts. Review `RETRO.md` before you share any of it: session logs can contain prompts, paths, and secrets.

## License

MIT. See `LICENSE`.
