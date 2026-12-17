# Story contract

`create-story` writes stories in this shape, `run-story` executes them, and `scripts/check_story.py` enforces it. Change all three together.

## Folder

`docs/stories/Story-NNN-Title-In-Kebab-Case/`

- `NNN` is the highest existing story number plus one (`001` for the first). Never reuse a number.
- English, Markdown, no `<div dir="rtl">` wrappers. Every diagram is a fenced `mermaid` block with quoted labels and no brackets or parentheses inside labels (use `·` and `<br/>`).

## Tiers

| Tier | When | Files |
|---|---|---|
| small | One module, no new schema or cutover, 1–4 phases | `Prompt.md`, `Plan.md`, `CheckList.md`, phase guides |
| large | New module, data or schema migration, cross-module contract changes, a cutover, or more than 4 phases | the above plus `PRD.md`; Phase 00 is a discovery/decisions phase (`Mode: interactive`); the last phase is a cutover/cleanup/docs phase (`Mode: interactive`, `Attended: yes`) |

`Prompt.md` declares the tier on its own line right under the H1: `Tier: small` or `Tier: large`.

## Files

### `Prompt.md`

```
# Story NNN — Title

Tier: small | large

## How to run
<one paragraph: what exists today, what the story changes>
Read these first:
1. Applicable repository instructions … (numbered; story docs; module docs; last item is always every `Phase-XX-Execution-Report.md` in this folder)
<run-one-phase rule; record minor differences, stop on contract changes>
<report rule: what goes into Phase-XX-Execution-Report.md, then tick the CheckList>

## Fixed rules
- bullet list of hard rules (migrations, module boundaries, contracts, branches)
- the "How we build" rules from the template: reuse before you build, right-sized design, smallest complete change, and the AI and secrets lines
```

### `PRD.md` (large only)

Sections: `## Problem`, `## Goals`, `## Non-goals`, `## Decisions` (table `Topic | Decision`), `## Reused tools` (table `Capability | Tool | Use as is / customize / built here | Why`), a scope or ownership table, the behaviour spec of anything new, `## Acceptance criteria`.

### `Plan.md`

1. Optional `## Target shape` with a Mermaid diagram.
2. `## Phase order`: numbered list of links, one per phase: `1. [Phase 00 — Title](Phase-00-Title.md)`.
3. A Mermaid `flowchart` of phase dependencies. Nodes are `P00`, `P01`, … and every edge `PXX --> PYY` means "YY depends on XX". The edges equal the phase headers' `Depends on` exactly.
4. The waves table:

   ```
   | Wave | Phases | Start when |
   |---|---|---|
   | 1 | 00 | Now |
   | 2 | 01, 02 | Phase 00 is merged |
   ```

   A wave lists phases that may run **in parallel**. Sequential phases go in separate waves. Every phase is in exactly one wave, and a wave comes after the waves of all its dependencies.
4b. `## Dependency schedule`: a table `| Phase | Starts when merged |`. Each row has one or more phases (`12, 15, 16`) and the phases that must be merged first, or `Now`. Every phase appears exactly once, and its row equals its `Depends on` header. Then a line `Critical path: 00 → 01 → …`, naming the longest dependency chain. `run-story` uses this table when it runs in dependency mode, and the waves table in wave mode. Older stories without this section can only run by waves (`check_story.py` warns).
5. The session start line: `> Read \`docs/stories/<folder>/Prompt.md\` and run Phase NN.`
6. If any two phases can run at the same time, in a wave or in the dependency schedule: the shared files parallel phases touch, and "only append, keep both sides on conflict".
7. Shared recipes, guardrails, stop conditions (as needed).

### `CheckList.md`

```
# CheckList — Story NNN: Title

Nothing is assumed done. Next to each tick, note the test or file that proves it.

## Phase NN — <short name>
- [ ] <provable outcome>

## Every phase
- [ ] build, tests and lint green · migrations listed in the report · …
```

One `## Phase NN` section per phase, then `## Every phase`.

### `Phase-NN-Title-In-Kebab-Case.md`

```
# Story NNN / Phase NN — Title

Mode: worker
Depends on: none
Attended: no
Roles: orchestrator, builder, verifier
Risk: normal

## Goal
## Implementation
## Tests
## Verification
## Exit criteria
## Phase prompt

> Run only Phase NN of Story NNN. <one or two sentences>.
```

| Field | Values | Meaning |
|---|---|---|
| `Mode` | `worker`, `interactive` | `interactive`: the orchestrator settles decisions with the user before any code. `worker`: ready to build |
| `Depends on` | `none` or `02, 03` | Phases that must be merged first |
| `Attended` | `no`, `yes` | `yes`: never start without the user's go-ahead (production steps, maintainer work) |
| `Roles` | `orchestrator, builder, verifier` or `orchestrator` | All three for every worker phase and any interactive phase with implementation. Orchestrator alone only for interactive decisions or maintainer steps without a build |
| `Risk` | `low`, `normal`, `high` | Low: mechanical edits or docs. Normal: bounded feature or fix. High: security, data integrity, concurrency, cutover, cross-module contracts; spell out the failure mode and check in the guide |

These are responsibilities and risk, not model assignments. Only `run-story` maps roles to available models, tools and effort at execution time. Never put executor IDs, costs, agent names or launcher commands in the plan or guides. Application models required by the feature are separate.

Legacy `Worker:` or paired `Builder:` / `Tester:` headers still validate with a warning. `none` (both for a pair) means orchestrator only; otherwise use all three roles. Ignore old pins and infer risk from the work. Never mix formats in one guide.

### Who reads which section

The orchestrator owns decisions, dispatch, integration and reporting. The builder implements and runs focused checks. The verifier checks the result without editing code or tests, returning PASS, actionable fixes or BLOCKED. Each step must work from disk without the design chat:

| Section | Read by | Write it as |
|---|---|---|
| `Goal` | both | One or two sentences on the end state |
| `Implementation` | builder | Scope, first action and numbered steps: which file, type, library, API, pattern and decision apply. No unresolved design choices |
| `Tests` | builder | The tests to write: project, class, the behaviours each test proves |
| `Verification` | verifier | Required with a builder. Exact commands, one per line as `` `<build|test|lint> <dir>: <command>` `` from `docs/stories/settings.md`, then 2–6 review points backed by the diff or tests, e.g. "a duplicate insert raises `OrderExists`". For docs without commands specify manual evidence and still run the rule scan |
| `Exit criteria` | verifier or orchestrator for decisions | What must be true for PASS, with evidence |

Guides point at real files ("roughly where"), not line numbers. They never contain run output. `run-story` writes these files next to each guide:

| File | Written by | Content |
|---|---|---|
| `Phase-NN-Build-Notes.md` | builder, one `## Round N` block appended per round | base commit, status, changed files, focused checks, fixes, uncertainties and migrations |
| `Phase-NN-Test-Result.md` | verifier, overwritten each round | `VERDICT: PASS`, `FAIL` or `BLOCKED`, round, base, `verify_phase.py` summary, review evidence, numbered fixes on FAIL |
| `Phase-NN-Execution-Report.md` | orchestrator after acceptance | the phase report described in `Prompt.md` |
| `Learn/Wave-N.md`, `Learn/Overview.md` | orchestrator or a docs-only builder after each checkpoint / the last checkpoint | learning docs in the settings' docs language; outside the contract, `check_story.py` ignores `Learn/` |

`docs/stories/settings.md` (shared by all stories) holds the docs language, the developer's level, `Learning mode: on|off`, the projects with their build/test/lint commands, and the concepts the learning docs already explained.
