---
name: run-story
description: Execute or resume an approved phased software story under docs/stories/. Use when the user asks to "run story NNN", "/run-story", or execute specific story phases. Select models for the orchestrator, builder and verifier at runtime, check each phase, and integrate on a story branch.
compatibility: Requires Git, Python 3.10+ and the companion create-story scripts. Model selection, subagents and external launchers are optional.
---

# Run a story

You are the **orchestrator**. Coordinate the work, settle decisions with the user, check evidence and own Git operations. The **builder** implements a bounded change and writes tests. The **verifier** runs the phase checks and looks for ways the change could be wrong. These are responsibilities, not specific models or agent types.

Input from chat or invocation: `<story number or folder> [from-phase] [to-phase] [--auto]`, e.g. `048 03 05`. Default to all unfinished phases. Apply [unattended mode](#unattended-mode) from the start if requested. Otherwise use the host's question interface or plain chat whenever an answer is needed.

## 1. Load and preflight

1. Resolve exactly one `docs/stories/Story-<NNN>-*` folder. Ask on ambiguity, missing input or an invalid range. Read applicable repository instructions, `Prompt.md`, `Plan.md`, `CheckList.md`, `Run-State.md` if present, previous execution reports and the guide headers. Exclude reports, Build-Notes and Test-Result from guides. Read each full guide before dispatch.
2. Locate scripts relative to their skill directories, not the project. Find `create-story` alongside this skill or via the host's skill registry. Use an available Python 3.10+ interpreter (`python`, `python3` or `py -3`) as `<python>`. Run `<python> -I <create-story>/scripts/check_story.py <folder>`. If the checker is unavailable or reports errors, surface the problem before proceeding. Only for genuinely old guides lacking headers, reconstruct missing facts from the Plan and confirm with the user. Never guess past conflicting headers, invalid schedules or cycles.
3. Read `docs/stories/settings.md`. If missing, use `create-story` step 1 to detect projects and confirm commands and learning language with the run plan. Match guide commands to trusted project commands and inspect deviations before running anything. Ensure paths, imports, container mounts and fixtures target the active checkout. `verify_phase.py` expands `{repo}` to that root; flag fixed checkout paths before dispatch.
4. Build the graph from `Depends on`, with the waves and critical path from the Plan. Check prerequisites even for a requested range: do not skip a dependency or silently widen scope. Determine progress from [resume rules](#resume-rules), then [select models](#2-select-models-at-runtime).
5. Show a short plan: remaining phases, dependencies, modes, risk, actual role assignments or defaults, parallelism and stops. Ask once about unresolved choices:
   - **Schedule:** waves or dependencies. Recommend dependencies when they avoid waiting for unrelated work; waves otherwise. Without a dependency table use waves. Default concurrency cap from `Run-State.md`, then `Max parallel:` in settings, else 4, limited by host and checkout isolation.
   - **Branch:** resume the existing story branch or suggest `story/<NNN>-<slug>` from the default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, else confirm `main` or `master`).
   - **Pause:** after every phase or only on problems (default). Honor attended, interactive and learning gates either way.
6. Inspect `git status` including staged and untracked files before switching branches. Preserve unrelated work; isolate it or ask if it overlaps. Never work directly on the default branch. On a new run, commit only the reviewed plan files and new settings if needed as `story <NNN>: plan` so worktrees can see them. Never sweep interrupted work into a plan commit.

### Resume rules

Inspect the story branch **and** outstanding phase branches/worktrees. Reuse an existing checkout rather than overwriting it. Compare the latest `## Round N` in Build-Notes with Test-Result's `Round` and `Base`. Preserve the original base through repairs. Recover a missing legacy base only from unambiguous Git history.

| Evidence | Next action |
|---|---|
| Phase committed with report, checklist proof and matching PASS for a build | Integrated only once on the story branch and post-merge checks passed. If still on a phase branch, finish integration. For decisions alone require approved decisions, report and ticks. Accept report + ticks for historical completed phases predating handoffs. |
| Completed build, no verdict for this round (including an older verdict) | Verify this round. |
| Matching FAIL with fixes | Start the next builder round, or ask if the retry limit was reached. Do not repeat the same verification on unchanged code. |
| PASS but uncommitted, incomplete report or changed work | Verify current contents before acceptance. Never trust a stale PASS. |
| BLOCKED, partial edits without a completed handoff, inconsistent state or unknown base | Inspect the work and resolve the blocker before continuing. Never infer success from a status line alone. |
| No work yet | Start at round 1. |

Restore any missing checkpoint note before starting the next wave. Recover the base from the previous checkpoint or the parent of the first phase commit for that wave. Recheck uncertain merge results before unlocking dependents.

## 2. Select models at runtime

New guides specify `Mode`, `Depends on`, `Attended`, `Roles` and `Risk` (see the [contract](../create-story/references/story-contract.md)). For legacy `Worker:` or `Builder:` / `Tester:` guides, ignore model and effort labels. `none` means decisions only; otherwise use all three roles. Infer risk from the guide, not the former model. With no mode, decisions, design and approval are interactive; implementation is worker. Ask about ambiguity.

1. Inspect what the current host **permits and exposes**: active session, available models and tool access, supported effort settings, delegation, independent sessions, concurrency and budget. Use host metadata or its model list when available. Do not invent IDs, assume a switch took effect, or enable another provider. Honor explicit user assignments within those limits. If a requested assignment is unavailable, ask rather than silently substitute.
2. Choose the least costly **capable** assignment for each role. Reuse it across similar phases. Upgrade the planned level of scrutiny for concrete risks, even if a guide understates them.

   | Role | Selection rule |
   |---|---|
   | Orchestrator | Prefer strong reasoning, context and coordination for planning, trade-offs and integration. Use the actual session model where the host fixes it. If a different coordinator requires relaunching, tell the user rather than claiming a switch. |
   | Builder | Prefer efficient editing for `low` mechanical work, a capable coding model for `normal` slices and stronger reasoning for `high` changes to persistence, security, concurrency or contracts. Needs scoped writes and focused checks. |
   | Verifier | Prefer a fresh context with command execution and critical diff review. Lightweight for deterministic low-risk checks; strong independent reasoning for high risk. Prefer a different model when comparably capable, not a weaker one just for diversity. |

3. Bind the selections through supported host controls only. Use separate fresh contexts for builder and verifier when permitted, even with the same model. If IDs are hidden, report `host default` rather than guessing. If delegation is unavailable, run serially in distinct passes: finish the builder handoff, then re-read the requirements and actual diff as verifier. Mark `same-session review` in the plan and result; never call that independent. When high risk or the project requires independent review, obtain a fresh reviewer or stop for human review before PASS.
4. Show the role → model/effort mapping, review isolation and any phase exceptions. Record them in `Run-State.md` with `Schedule: waves|dependencies` and `Max parallel: N` at the checkpoint. Re-resolve on resume; prior selections are history, not pins. Surface material changes, permission failures and unexpected fallback. Never change global configuration, escalate after failure or use a paid external launcher without authorization.

Optional adapters only when selected: [Codex workers](references/codex-workers.md), [Antigravity builder](references/agy-builder.md). Native workers just need the prompts below. Discovery and learning docs are tasks within these roles, not extra model assignments.

## 3. Schedule and isolate work

**Waves:** run the next unfinished wave, respecting the cap. Merge its phase branches once all have passed. Check the integrated result before the next wave. Each wave ends at a checkpoint.

**Dependencies:** keep ready phases whose prerequisites are merged, checked and released by any required approvals. Fill free slots by critical path, then most dependents unblocked, then lowest phase number. A phase holds its slot through repairs. Merge and check each passing phase immediately. On failure pause that phase and dependents; unrelated work may continue. Checkpoint when a Plan wave finishes, covering all phases integrated since the previous checkpoint, including early finishes. Don't count a phase twice.

At checkpoints allow switching schedules. To switch to waves, drain in-flight work before starting the earliest unfinished wave. To switch to dependencies, fill available slots from the ready list. Mention switching once; don't pause just to ask. When a pause or stop is due, stop launching new work.

- One phase at a time: use the main checkout on the story branch. If parallel work is possible, start each concurrent phase in a separate worktree **from the current story branch**, outside the repository: `git worktree add ../<repo>-worktrees/s<NNN>-p<XX> -b story/<NNN>-p<XX> <story-branch>`. Never merge into a checkout with a builder still active.
- Parallelize only disjoint phases with isolated environments, outputs, ports and data. Initialize required submodules and use frozen dependencies as needed. If an editable install, shared environment or fixed mount would test another checkout, serialize or fix isolation first. Give each worker its absolute path and branch. Use host completion signals or synchronous calls, not polling.
- **Attended:** obtain explicit go-ahead before starting. **Interactive:** gather facts read-only, discuss unresolved choices and trade-offs, record only approved decisions. If a build is required, run section 4 after approval. Otherwise check the decision deliverables against exit criteria. Always pause for confirmation of the decisions before releasing dependents.

## 4. Build → verify loop

Record `git rev-parse HEAD` in the phase checkout before round 1. Use that base for the entire loop. Fill the [builder and verifier prompts](references/phase-prompts.md) with the absolute checkout, branch, story, guide, phase, round, base, interpreter and script paths. Give each step just one phase. Pass state through files, not accumulated chat. When a worker cannot write the handoff, collect its complete result and persist it verbatim yourself.

1. Dispatch the **builder** (prompt A). It runs focused checks only. Require `BUILD: done`, the corresponding completed Build-Notes block and the expected changes. Investigate empty diffs, missing files, crashes or malformed replies; never advance on an incomplete handoff. On `BUILD: blocked` stop and resolve the question.
2. Dispatch the **verifier** (prompt B). It runs `verify_phase.py` once for this revision and reviews the actual changes, including untracked files. Do not let it edit implementation or tests. Require the finished verdict and corresponding Test-Result, not just a partial file.
3. **PASS** → section 5. **FAIL round 1** → fresh builder for round 2 with only the numbered fixes, then fresh verification of the full phase. **Second FAIL or any BLOCKED** → ask with evidence: another round with a stronger available assignment, user intervention, or stop. Never retry indefinitely. An infrastructure failure is not proof of a code defect.

### Optional Ponytail review

Before first verification, including resume and `--auto`, check once for `ponytail-review` in active skills. Load if available; inline the review instructions for workers without access. Do not install anything. Include assumed load, findings, verdict and limits in Test-Result. Each **Must fix** makes the phase FAIL and becomes a numbered fix. Other findings are advisory unless they fail a story requirement. If unavailable record `Ponytail review: skipped (skill unavailable)` and apply normal gates.

## 5. Accept, commit and integrate

1. For a build, check Test-Result starts with `VERDICT: PASS`, matches the round and base, includes `MECHANICAL: PASS` and evidence for the criteria, and covers the current diff. Compare `git diff --stat <base>` and untracked files to Build-Notes and allowed scope. Resolve unexpected edits before staging. Do not rerun an unchanged verified phase.
2. After acceptance, **you** write `Phase-XX-Execution-Report.md` per `Prompt.md` and tick only this phase's `CheckList.md` items with evidence. Check `Every phase` each time. For interactive phases with implementation require both decision approval and verified code. Respect this division of work even if a legacy prompt asks every worker to report.
3. Commit reviewed paths explicitly as `story <NNN> phase <XX>: <summary>`, one or more commits per phase. Check the resulting status. Only the orchestrator commits. Use the maintainer's attribution conventions; no added co-author or generated-by trailer. Never include unrelated changes. Do not push, open a PR or merge to the default branch without a user request.
4. Merge parallel branches into the story branch one at a time via `git merge --no-ff`. Combine disjoint checklist evidence and declared append-only changes; ask on any other conflict. Record the pre-merge story SHA. After integrating a wave (or each merge in dependency mode), run `verify_phase.py --base <pre-merge SHA>` with the integrated phases' commands once. A failure freezes dependent work: record the failing evidence as numbered fixes and run a repair loop on the story branch against the pre-merge base. Only clean up a phase worktree and branch after successful integration and a clean status.

## 6. Checkpoint and finish

Before each wave, record the story branch SHA; in dependency mode use the previous checkpoint SHA. After integration, follow [prompt C](references/learn-doc.md) yourself or with a fresh docs-only builder. Write `Learn/Wave-<N>.md` in the configured language, update explained concepts and commit the checked doc, settings and Run-State as `story <NNN> wave <N>: learning doc`. Report doc failures without blocking code. Create `Learn/Overview.md` only once the entire story is complete and has at least two waves.

Brief the user: phases, assignments and rounds, changes, actual checks and failures, maintainer migrations, deviations, doc link and next phase. Include in-flight phases and cap for dependency mode. Ask on problems, attended or interactive gates and requested pauses. With `Learning mode: on`, pause after each checkpoint for **Continue** or **Discuss** and answer in the docs language using the actual files. Otherwise continue.

End the requested range with a brief of completed and outstanding phases, open issues, all required migrations, learning docs and branch to review. A fresh session can resume from Git and story files.

## Unattended mode

With `--auto`, never ask live questions. Read `NEEDS-USER.md` first; without an answer stop again. Act on an answer only for the stated question, removing the resolved file in the next commit.

- Use the existing story branch or `story/<NNN>-<slug>` from the default branch. Schedule from Run-State, then settings, else waves. Pause only on problems and required gates. Missing settings, uncertain state, required approvals, unavailable requested models and learning pauses need a user.
- At any such stop, record the question, options and recommendation in `<story folder>/NEEDS-USER.md` and stop dispatch. Preserve partial work. If the folder itself is ambiguous, report that directly without guessing a destination.
- Run one unfinished wave or one dependency checkpoint with its learning doc. Drain already-started work safely before exiting. After the last wave include the Overview if applicable.
- End with exactly one status line: `WAVE DONE`, `ALL WAVES DONE`, or `NEEDS USER`. Never report completion with unresolved blockers.
