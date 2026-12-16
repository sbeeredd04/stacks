# How this ledger is scored

This page is generated from `data/taxonomy.yaml`. It is the scoring and ordering rule; the [README](README.md) is the ledger. Sri's picks, stars, last commit, status and the Contested marker never change a tier or an order.

## Order

Entries are grouped by category. Inside a category the order is evidence tier (E3, then E2, E1, E0), then the number of `●` cells, then name. There is no order across categories. Author entries (tier NR) have their own section and stay unranked.

Archived repositories, and entries with no commit for more than 180 days, are listed under Archive, using the same order rule.

## Cells

Each ledger cell is a fact with a link, not a score. Values:

- `●` measured and published (with a link)
- `◐` documented mechanism, no measurement found
- `○` none found
- `?` not checked
- `–` not applicable to this category

| Cell | What it records |
|---|---|
| L1 | Measured lift vs no-stack baseline |
| L2 | Independent verification |
| L3 | Deterministic enforcement |
| L4 | Unattended run quality |
| L5 | Cost and context footprint |
| L6 | Install and portability |
| L7 | Event-driven operation |
| L8 | Claims traceable, losers deleted |

## Tiers

| Tier | Meaning |
|---|---|
| E3 | Reproduced by us or an independent party on a shared harness |
| E2 | The project published its own measured evaluation with method and caveats |
| E1 | An eval lab or mechanism exists, or only anecdotes or papers by others; no verified headline result is recorded here |
| E0 | No measurement found in the sources we checked. This is not a claim that none exist. |
| NR | Unranked. Used for the author's own entry. At launch it stays NR; there is no outside reviewer to promote it. |

## Launch policy

At launch there is no non-author reviewer (Sri, Linear SRI-11, 2026-12-04, "go ahead with recommended"; matches his 2026-12-03 "no reviewer needed now"). Consequences for launch only:

- The maximum published tier is **E1**. No entry is promoted to E2 (or E3).
- The author's Software Factory entry stays **NR**.
- The admission rules for E2 and E3 in sections 2.2–2.3 are unchanged. They simply cannot be applied until a reviewer is named.

Source: rubric.md § 6 (LOCKED v1.2).

## Topics and tags

Taxonomy v2 adds `topics`: 1 to 5 values per entry from this controlled list, describing what the entry is about. It is required for entries with `taxonomy_version: 2` and optional for `taxonomy_version: 1`.

| Topic | Meaning |
|---|---|
| `web-dev` | Building for the web in general |
| `frontend` | Browser UI code |
| `backend` | Servers, APIs and services |
| `testing` | Writing or running tests |
| `code-review` | Reviewing code changes |
| `planning` | Planning and scoping work before building |
| `spec-driven` | Spec-driven development |
| `docs` | Writing or maintaining documentation |
| `refactoring` | Restructuring existing code |
| `debugging` | Finding and fixing bugs |
| `security` | Security review or hardening |
| `memory` | Memory and lessons carried across sessions |
| `context-management` | Managing what goes into the model's context |
| `token-efficiency` | Cutting token use |
| `output-style` | How much or how the agent writes back |
| `multi-agent` | Several agents working together |
| `orchestration` | Scheduling and coordinating agent runs |
| `git-workflow` | Branches, commits and pull requests |
| `ci-cd` | Continuous integration and delivery |
| `design-ui` | Visual and interface design |
| `data` | Data, databases and analytics |
| `mobile` | Mobile apps |
| `devops` | Deployment, infrastructure and operations |
| `research` | Research and investigation |
| `prompting` | Prompts and prompt design |
| `mcp-servers` | Model Context Protocol servers |
| `browser-automation` | Driving a browser |
| `evals` | Evals and benchmarks for agents |
| `catalog` | Curated lists or directories of other tools |
| `observability` | Tracing, logging and cost or usage reporting for agent runs |

`tags` is never stored in an entry. It is derived as category, then topics, shapes, hosts and primary use case, keeping the first occurrence of each value. The stacks skill index (`skills/stacks/index.tsv`) carries it as a comma-separated column, so an agent can match a vague ask without reading every entry.

## Status

Statuses are computed from the last default-branch (or path) commit, as of the date shown on the README (2026-12-16):

- `active` Default-branch (or path) commit within the last 30 days
- `slow` Last such commit 31 to 90 days ago
- `stale` Last such commit more than 90 days ago
- `archived` The repository is archived on GitHub
- `now-built-in` Anthropic (or the host platform) shipped an equivalent; link the changelog or official plugin (stored as now_built_in object)
- `unknown` {'description': 'No repo or no readable commit date (e.g. closed product)', 'proposed': True}

A `Checked` date more than 45 days older than that as-of date is marked `(old)`.

## Disclosures

- `author-entry` Maintained or authored by the maintainer of this list
- `vendor-submitted` Submitted or substantially written by the vendor or author of the stack
- `affiliated-reviewer` A reviewer had a disclosed affiliation with the stack

See also [DISCLOSURES.md](DISCLOSURES.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

---

Generated by `scripts/build_readme.py`. Do not edit by hand.
