# Stacks Ledger

An evidence ledger of agentic dev workflow stacks, skills and tools. It records what each project has published, with a link to every cell. It has no performance ranks and no composite score.

> Draft, local only. The repository [sbeeredd04/stacks](https://github.com/sbeeredd04/stacks) is not published yet.

> Seed entries are unreviewed drafts: nobody except the person who drafted them has checked them. They are marked `seed` and stay marked until a reviewer signs an entry.

This ledger is maintained by sbeeredd04, who also authors Software Factory. An entry for an author's own project is marked `author-entry`, kept unranked and cannot be promoted by the maintainer. See [DISCLOSURES.md](DISCLOSURES.md); to add or dispute an entry, see [CONTRIBUTING.md](CONTRIBUTING.md).

## How to read this ledger

- Entries are grouped by category. Inside a category the order is evidence tier (E3, then E2, E1, E0), then the number of `●` cells, then name. Stars, last commit, status, Sri's take and the Contested marker never change the order. No order exists across categories.
- Each ledger cell is a fact with a link, not a score. Values: `●` measured and published (with a link); `◐` documented mechanism, no measurement found; `○` none found; `?` not checked; `–` not applicable to this category.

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

| Tier | Meaning |
|---|---|
| E3 | Reproduced by us or an independent party on a shared harness |
| E2 | The project published its own measured evaluation with method and caveats |
| E1 | An eval lab or mechanism exists, or only anecdotes or papers by others; no verified headline result is recorded here |
| E0 | No measurement found in the sources we checked. This is not a claim that none exist. |
| NR | Unranked. Used for the author's own entry until published numbers exist and a non-author reviewer signs off. |

Facts were read on the dates shown. Statuses are computed as of 2026-12-03; a `Checked` date more than 45 days older is marked `(old)`.

## Stacks

| Name | Tier | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | Stars | Last commit | Status | Checked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [gstack](https://github.com/garrytan/gstack) · seed | E1 | ◐ | ◐ | ◐ | ? | ◐ | ? | ? | ● | 143,382 | 2026-12-03 | active | 2026-12-03 |
| [Superpowers](https://github.com/obra/superpowers) · seed | E1 | ◐ | ? | ? | ? | ? | ? | ? | ? | 332,226 | 2026-11-03 | active | 2026-12-03 |
| [Spec Kit](https://github.com/github/spec-kit) · seed | E0 | ? | ? | ? | ? | ? | ? | ? | ? | 153,681 | 2026-12-03 | active | 2026-12-03 |

## Entry details

### gstack

Role-based skills for review, QA and shipping, plus a destructive-command guard, for Claude Code and Codex.

- Category: stack; author: Garry Tan; license: MIT
- Layers: build-loop, review, ship; shapes: skills-pack, plugin; hosts: claude-code, codex
- Primary use: review-code; checked on 2026-12-03

| Cell | Value | Source | Note |
|---|---|---|---|
| L1 | ◐ | [link](https://github.com/garrytan/gstack/blob/main/docs/evals/ship-panel-plain-reads-results.md) | The measurement compares the review panel with one plain review, not the whole stack with no stack, so it is not a vs-no-stack lift. Published: 78.9% vs 42.2% planted bugs caught, $1.60 vs $0.66 per run. |
| L2 | ◐ | [link](https://github.com/garrytan/gstack/blob/main/docs/evals/ship-panel-plain-reads-results.md) | Catch rate of the review panel is published, but the README's review flow can also fix issues, so the step is not shown to be unable to edit the work. |
| L3 | ◐ | [link](https://github.com/garrytan/gstack-evals/blob/main/wiki/board/2026-11-21-geva-560-destructive-guard-before-after/README.md) | Destructive-command guard with a published replay: 930 of 948 destructive commands caught (98.1%) in 254,322 commands; the README notes confirmation prompts become warnings in headless runs. |
| L4 | ? |  | Not checked as an unattended run with a stop rule and a cost cap. |
| L5 | ◐ | [link](https://github.com/garrytan/gstack/blob/main/docs/context-bill.md) | README reports about 2,185 tokens of passive frontmatter for the Core-10 skills with a CI-checked table; the panel study reports about 2.4x the cost of one plain read. |
| L6 | ? | [link](https://github.com/garrytan/gstack/blob/main/docs/install.md) | Install docs and a hosts page exist. A second-repo install was not verified here. |
| L7 | ? | [link](https://github.com/garrytan/gstack/blob/main/docs/pr-receipt.md) | An opt-in PR receipt footer is documented. Whether runs start from a schedule, GitHub event or CI failure was not checked. |
| L8 | ● | [link](https://github.com/garrytan/gstack/blob/main/docs/cut-skills.md) | Public cut list of skills removed after evals: /cso (2026-11-25) and /investigate (2026-11-07), each with the test, the numbers and the limits. |

Evidence:
- ev1 (project-eval-report, 2026-11-23): [link](https://github.com/garrytan/gstack/blob/main/docs/evals/ship-panel-plain-reads-results.md) Published numbers: 78.9% (71 of 90) vs 42.2% (38 of 90) planted bugs caught on Claude Opus 5.5, at $1.60 vs $0.66 per run (about 2.4x). It reads as meeting C1-C7, but a reviewer has not confirmed it, so meets_bar stays false. The README says the preregistered primary test was not met and the GPT-6.2 Sol interval crossed zero.
- ev2 (eval-repo, 2026-12-03): [link](https://github.com/garrytan/gstack-evals) Public repo with eval plans and results, including the destructive-guard replay (930 of 948 destructive commands caught, 98.1%) and removal evidence.

Claims checked:
- confirmed (2026-12-03): The /gstack-ship review panel caught 78.9% of planted bugs vs 42.2% for one plain read on Claude Opus 5.5 (n=90 per arm), at about 2.4x the cost. [source](https://github.com/garrytan/gstack)
- confirmed (2026-12-03): The guard caught 98.1% of destructive commands in a 254,322-command replay. [source](https://github.com/garrytan/gstack)
- confirmed (2026-12-03): gstack deletes skills that lose evals. [source](https://github.com/garrytan/gstack/blob/main/docs/cut-skills.md)

### Superpowers

Skills-based methodology: brainstorm, design sign-off, plan, then subagent-driven TDD.

- Category: stack; author: Jesse Vincent; license: MIT
- Layers: planning, build-loop, review; shapes: skills-pack, plugin; hosts: claude-code
- Primary use: build-feature; checked on 2026-12-03

| Cell | Value | Source | Note |
|---|---|---|---|
| L1 | ◐ | [link](https://github.com/prime-radiant-inc/superpowers-evals) | An evals lab exists. No headline result was found in the Superpowers README on 2026-12-03. |
| L2 | ? |  | Not checked. |
| L3 | ? |  | Not checked. |
| L4 | ? |  | Not checked. |
| L5 | ? |  | Not checked. |
| L6 | ? | [link](https://github.com/obra/superpowers) | README documents a plugin install. A second-repo install was not verified here. |
| L7 | ? |  | Not checked. |
| L8 | ? |  | Not checked. |

Evidence:
- ev1 (eval-repo, 2026-12-03): [link](https://github.com/prime-radiant-inc/superpowers-evals) Separate evals lab that the Superpowers README points to. No LICENSE file at its root on 2026-12-03. Contents not read in full.

Claims checked:
- confirmed (2026-12-03): A Superpowers evals lab exists at prime-radiant-inc/superpowers-evals. [source](https://github.com/prime-radiant-inc/superpowers-evals)
- unconfirmed (2026-12-03): Superpowers publishes headline eval results. [source](https://github.com/obra/superpowers)

### Spec Kit

Toolkit for spec-driven development with process templates for building, bug fixing and idea assessment.

- Category: stack; author: GitHub; license: MIT
- Layers: spec, planning; shapes: cli, template; hosts: unknown
- Primary use: write-specs; checked on 2026-12-03

| Cell | Value | Source | Note |
|---|---|---|---|
| L1 | ? |  | Not checked beyond the README description. |
| L2 | ? |  | Not checked. |
| L3 | ? |  | Not checked. |
| L4 | ? |  | Not checked. |
| L5 | ? |  | Not checked. |
| L6 | ? | [link](https://github.com/github/spec-kit) | README describes an installable toolkit with a specify CLI. Install was not verified here. |
| L7 | ? |  | Not checked. |
| L8 | ? |  | Not checked. |

---

Generated by `scripts/build_readme.py` from `entries/` and `data/`. Do not edit by hand: change an entry and run the generator. See CONTRIBUTING.md.
