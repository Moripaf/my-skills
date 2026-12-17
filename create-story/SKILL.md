---
name: create-story
description: Plan a software feature as an approved phased story in docs/stories/ for run-story. Use for "/create-story", "write a story for …" or a request for a phased implementation story. Discover, discuss, get outline approval, then write and validate the guides.
compatibility: Requires repository access and Python 3 for the bundled scripts.
---

# Create a story

Turn the user's idea (invocation arguments or chat) into a story folder that `run-story` can execute in a different session or harness. If the goal is missing or too vague to search for, ask first. Plan read-only with the user. Write project files only after explicit outline approval.

The shape of every file is fixed by [references/story-contract.md](references/story-contract.md). Read it first. The templates in [references/templates/](references/templates/) are the starting point for each file. `scripts/check_story.py` (in this skill's folder) enforces the contract.

Describe the work in terms of **orchestrator**, **builder** and **verifier**. Only `run-story` selects models, effort and execution tools. Settle the design here:

1. **Reuse before you build.** Most features already exist somewhere: in this repo, in the standard library, in an installed package, or as a mature open-source library or tool. Find it first and use it as is or customize it. Writing it ourselves is the last option and needs a stated reason. This avoids repeated work and saves tokens in every later phase.
2. **Right-sized design.** Follow normal software-engineering practice and the architecture the repo already has: one responsibility per module, function and class; clear boundaries; dependencies pointing inward; external services (model APIs, vector stores, queues) behind one thin adapter. Use a design pattern when it solves a problem the story really has (an Adapter around a vendor SDK, a Strategy once two real variants exist, a Factory where the configuration picks the implementation), never for a variant that might come later. Neither over-built (layers, interfaces or base classes with a single use, config nobody sets) nor under-built (business logic in route handlers, one function doing several jobs, copy-pasted near-duplicates).
3. **Smallest complete change.** Each phase builds the smallest version that fully does its job, including the callers, tests and fixtures it touches, and nothing nobody asked for.

## 1. Load context

1. Use a read-only planning mode if available; otherwise keep the outline in chat. Ask through the host's question interface or plain chat. No specific tools, model selectors, web access or subagents are required.
2. Read applicable repository instructions and the contract. For style, sample one relevant prior story if available. Use the current templates over older conventions.
3. Load `docs/stories/settings.md`, shared by all stories. If it exists, use it and ask nothing. If it doesn't, set it up once, as cheaply as possible:
   - Run `<python> -I <this skill's folder>/scripts/detect_project.py --repo <repo root>`. It reads only manifest files (`pyproject.toml`, `package.json`, `*.sln`, `go.mod`, `pom.xml`, `composer.json`, `Cargo.toml`, …) at the root and two folders down, and prints a table of projects with their build, test and lint commands. `<python>` is `python`, else `python3`, else `py -3` (on Windows `python3` is often only the Microsoft Store stub).
   - Fill gaps from the README, CI, Makefile and scripts. Confirm commands against actual manifests or CI; detection is a suggestion.
   - Ask together: **Docs language** (فارسی / English for learning docs) and **Projects** (show the table and ask for confirmation or corrections).
   - Note the result in the outline and write the file in step 5 with the story:

   ```markdown
   # Story settings

   Docs language: fa
   Level: Intermediate-Advanced
   Learning mode: off

   ## Projects
   | Dir | Stack | Build | Test | Lint |
   |---|---|---|---|---|
   | `Code` | python | - | `uv run pytest -q` | `uv run ruff check .` |

   ## Explained concepts
   None yet.
   ```

   Several commands in one cell are separated by ` ; ` and run one by one. `Intermediate-Advanced`: the reader knows the language and the basics; the learning docs explain the design, patterns, trade-offs and failure modes, and define only project or domain terms. `Learning mode: on` makes you ask for the user's approach on consequential design questions (below) and makes `run-story` pause after each wave; off, the docs are still written and nothing pauses. Never overwrite an existing settings file; the user changes it by hand.
4. Work out the story number: highest `Story-NNN` in `docs/stories/` plus one (`001` if none). Never reuse one.

## 2. Discovery

Trace one real path from entry point to observable outcome. Do focused searches yourself; for large independent areas, parallelize reads or delegate read-only discovery if available and permitted. Ask for paths and short evidence, not file dumps. Cover:

- the owning package's internals: models, services, functions, classes, routes or CLI commands, settings, background jobs;
- everything outside it that imports or calls those parts, and the entry points (app factory, `__main__`, CLI, settings, dependency injection);
- docs and tests: README and `docs/`, the test files and fixtures that cover the area (and how they fake model APIs and the network), helpers in the repo that a phase can reuse, and any earlier story in `docs/stories/` that did something similar.

Check existing helpers, standard APIs, manifests and locks first. Research external solutions only for a real gap, when permitted. Compare up to three serious candidates on coverage, compatibility, maintenance, license and code avoided. If offline, flag unknowns rather than guessing or installing packages.

Confirm key facts in the actual files. Identify the smallest check that distinguishes current from desired behavior, including a failure path where relevant.

## 3. Decide with the user

With `Learning mode: on`, first explain an unfamiliar concept briefly in the user's language, ask how they would approach it, and wait. Give feedback and include their idea if viable. In either mode, batch only consequential unresolved questions, give your recommendation first and explain the trade-offs. Cover, as applicable:

- scope (what is in, what is explicitly out);
- behaviour semantics (what happens exactly, edge cases, idempotency, concurrency);
- data: migration, backfill, starting empty, rollback path;
- public contract changes (functions, routes, JSON, CLI flags, settings, exceptions);
- naming of new packages, modules, tables and settings;
- **reuse or build**, one question per capability where a real candidate exists: use the library as is, use it and customize it (a thin adapter or subclass in our code), or build it ourselves. Put the candidate's maturity and license in the description. Building ourselves needs a stated reason (no mature option, license, size of the dependency against what we use, a hard constraint);
- the design shape where the code doesn't already decide it: where each responsibility lives, and the pattern for it, with the reason;
- AI-specific behaviour, as it applies: which model or provider, prompts and where they live, structured-output validation, retries, timeouts and cost limits, and how tests fake the model (no real API calls in tests; evals against real models go in an attended phase);
- rollout (one cutover or flagged, which phases must be attended).

Resolve conventions from repository instructions and existing code. Follow free-text corrections; ask again only for remaining ambiguity. Questions that require new evidence become Phase 00 discovery with a decision gate before dependent implementation.

## 4. Outline and approval

Pick the tier from the contract (small or large) and say why. Present:

- **Context**: the problem and the outcome.
- **Decisions**: a table, marking which ones the user made and which you made.
- **Reused tools**: per capability, the library or tool chosen (or "built here" with the reason), the version range, and whether it is already installed.
- **Key design points**: the parts a worker would otherwise get wrong, including the structure and the design pattern for each new part and why it is the right size.
- **Skipped on purpose**: features, options and flexibility left out to keep the story the smallest version that does the core job, one line each.
- **Phases**: No, Title, Mode, Depends on, Attended, Roles, Risk, scope and proof. Size each around one independently verifiable outcome. Split by behavior, not by technical layer.
  - The orchestrator owns decisions and integration. Use `Mode: interactive` and `Roles: orchestrator` for decisions alone. Production and maintainer steps are `Attended: yes`.
  - Use `Roles: orchestrator, builder, verifier` for every `worker` phase and any interactive phase with a build after approval. The builder implements and tests; the verifier independently checks the result against the approved criteria.
  - Set `Risk: low|normal|high` per the contract. For high risk, name the concrete failure mode and how to catch it.
  - Parallelize only disjoint work. Name shared append-only files. Encode conflicting edits as dependencies, even across waves.
- **Schedules**: write both, because `run-story` lets the user pick either one and switch between them as it runs:
  - **waves**: a wave holds phases that run in parallel; sequential phases go in separate waves. They are simple to follow and give natural review points;
  - **dependency schedule**: each phase starts as soon as its `Depends on` phases are merged. Name the critical path (the longest chain). This is faster when a wave holds phases with very different dependencies, because no phase waits for an unrelated phase of the wave before it.
- **Files to write**: the file list for the story folder.

Ask explicitly for outline approval using the host's approval flow or chat, then wait. Revise and request approval again after material changes. No project writes before approval.

## 5. Write the story

Create `docs/stories/Story-NNN-Title-In-Kebab-Case/` and write each file from its template. Write `docs/stories/settings.md` too if step 1 set it up:

- Replace every `{{placeholder}}`. Drop optional sections that don't apply instead of leaving them empty.
- Write in English. Diagrams are Mermaid only. The phase-dependency flowchart uses nodes `P00`, `P01`, …, and its edges equal the `Depends on` headers.
- Each phase guide is written for two readers who know nothing but the guide, `Prompt.md` and the code:
  - `## Implementation` (builder): numbered steps naming real files, functions and classes ("roughly where", no line numbers), the existing helper, library or pattern to reuse, and the decision each step relies on, spelled out rather than referenced ("per D3" is not enough; say what D3 means here). When a step uses a library, name the package, the exact API to call, and the dependency line to add if it is new; the builder adds no dependency the guide doesn't name. When a step introduces a pattern, name it and say what goes where ("`LLMClient` in `app/llm/client.py` is the only module that imports `anthropic`"). Write the smallest steps that fully do the job;
  - `## Tests` (builder): the test file, the test functions or class, the fixtures to reuse, how model APIs and the network are faked, and the behaviour each test proves;
  - `## Verification` (verifier): exact commands, one per line as `` `<kind> <dir>: <command>` `` from settings. Split cells at ` ; `; no shell operators. Build and test must exit zero; only lint issues on changed lines count. Narrow tests where possible (`test Code: uv run pytest tests/test_orders.py`, `test .: dotnet test tests/Orders.Tests`, `test web: npm test -- orders`). Use project-relative paths or `{repo}` for the active checkout in container mounts, never a fixed checkout path. Include 2–6 falsifiable review points, e.g. "a duplicate insert raises `OrderExists`". For docs without commands specify manual evidence;
  - `## Exit criteria`: what must hold for PASS;
  - a phase prompt starting `> Run only Phase NN of Story NNN.`
- Check cited paths exist or are explicitly created by this story.
- The CheckList has provable items per phase ("proved by" a test name or a file), plus `## Every phase`.
- Don't write execution reports or the `Build-Notes` / `Test-Result` handoff files. `run-story` writes those.
- Carry the repo's hard rules into `Fixed rules`: no migrations by agents, package boundaries, contracts kept, applicable repo instructions, branches never merged into the default branch mid-story. Keep the template's "How we build" block and fill its AI lines when the story touches model calls.

## 6. Check

Run `<python> -I <this skill's folder>/scripts/check_story.py docs/stories/<folder>`. Fix errors and warnings and rerun. Exceptions: paths the story creates and command-free docs with explicit manual checks. Trace each approved outcome to a phase, a check and a checklist item; structural validation alone cannot prove coverage.

## 7. Hand off

End with a short message:

- the folder and the tier;
- checker result, phase table (No, Title, Mode, Attended, Roles, Risk), waves, critical path and any gain from dependency scheduling;
- the migrations the story expects the maintainer to create;
- the decisions the user made, and separately the choices you made on your own;
- the reused tools per capability, and what was built here and why;
- what was skipped on purpose, and any risk the user must know;
- `run-story` selects models at runtime, offers both schedules and writes learning docs in `Learn/` (Overview for multiple waves, pauses in learning mode);
- how to start in a fresh session: `run story NNN` or `/run-story NNN` where supported. Don't start it yourself.

Don't commit unless the user asks.
