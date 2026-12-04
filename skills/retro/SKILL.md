---
name: retro
description: Run a retrospective on recent coding-agent sessions from Claude Code, Cursor, and Codex. Reads local session transcripts, finds friction, and turns findings into concrete edits to the setup (CLAUDE.md, AGENTS.md, skills, hooks, prompts). Use when the user says retro, /retro, weekly retro, or asks to look back on sessions and improve the setup.
---

# retro

Look back at actual sessions. Fix the prompt, the skill, the hook, the workflow. That loop is the progress, more than chasing the next stack.

You may read local files and draft edits. Do not apply changes, delete anything, or open pull requests until the user says so.

## Data sources

Read only local files on this machine. Never paste session content into web searches, issue trackers, pull requests, shared docs, or posts. If a path is missing, skip it and say so. Prefer sessions for the current repo or workspace, from the last 7 days, unless the user names a different window.

- **Claude Code:** `~/.claude/projects/*/*.jsonl` (one jsonl file per session). Subagent transcripts may live in `~/.claude/projects/<project>/<session-id>/subagents/*.jsonl`.
- **Codex:** `~/.codex/sessions/**/*.jsonl`, usually `~/.codex/sessions/<YYYY>/<MM>/<DD>/rollout-*.jsonl`.
- **Cursor:** `~/.cursor/projects/<project-slug>/agent-transcripts/**/*.jsonl`. This is the readable transcript log. Subagents may sit beside the main file in a `subagents/` folder.

Cursor also keeps a Composer chat index on macOS at `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb`, in the `composerHeaders` table. Use it to list recent chats when the jsonl files are not enough. Do not dump the database into a report.

Start by listing what you found: tool, file count, and date range. Then read the matching transcripts. For large files, read the user turns plus the head and tail rather than the entire log.

## What to look for

Base every finding on the transcript, not on memory. Look for what went wrong, what was slow, and where the setup added friction:

- vague prompts the agent had to guess at
- the same instruction repeated across sessions
- corrections a better first prompt, skill, or rule would have avoided
- permission prompts a hook or rule could remove
- skipped verification, or retries after a sloppy first pass
- threads left hanging, or work that should have been delegated
- long stalls, interrupts, or loops that burned time

Also note what went well, with the same standard of evidence.

Each finding needs at least one piece of evidence: a short quote from the user's prompt or the agent's reply, with the timestamp and the source file name. Do not copy secrets, tokens, or personal data. If something secret-shaped appears, refer to it by kind and file, never by value.

## How to turn findings into setup edits

The point of the retro is a better setup next time. For each finding that survives, propose a concrete edit, for example:

- a rule in `CLAUDE.md` or `AGENTS.md`
- a new or tighter skill
- a hook that removes a permission prompt or catches a repeated mistake
- a better prompt, checklist, or command the user can reuse

Each proposal should name the file, sketch the wording, say what it should prevent, and how to tell next week whether it worked. Give options only when there is a real choice. Do not edit those files until the user approves.

Drop weak findings yourself: wrong quote, missing context, cost overstated, or the user's choice was reasonable given what they knew.

## Output

Write a short retro the user can read in a few minutes. Use plain words, no emojis, no filler. A good shape:

1. **Headline and verdict** in two or three sentences: the arc of the window, the main failure or win, and what to change.
2. **What you read:** tools, session counts, anything skipped.
3. **Episodes:** each surviving finding as a short titled section with the evidence, the cost (time or rework, with the arithmetic when you can), the fair defense, and the setup fix.
4. **What went well,** with evidence.
5. **Setup edits,** numbered so the user can answer "1 yes, 3 no."
6. **Next habits,** at most three, each with a way to measure it.

Save it as `RETRO.md` in the current workspace (or a path the user names). Session quotes stay in this local file. Remind the user to review it before sharing.

## Example

```markdown
# Retro, last 7 days

Verdict: three sessions stalled on the same "don't push to main" reminder.
A rule in AGENTS.md would have saved the repeats.

Read: 11 Claude Code sessions, 4 Cursor transcripts, 2 Codex rollouts.
Skipped Codex files older than the window.

## Repeat the branch rule out loud
In session 3 (2026-12-01 16:12, ~/.claude/projects/my-app/abc123.jsonl)
you had to say "open a PR, don't merge" after the agent opened a
direct commit. Same correction two days later in Cursor.
Fix: add a one-line AGENTS.md rule: "never commit to main; always
open a PR against the integration branch."

## Setup edits
1. AGENTS.md: add the branch rule above. Recommend yes.
```
