# Story workflow

`create-story` records what to build and how to prove it. `run-story` selects the models and tools available **in the executing session**. A story can move between hosts without editing its guides.

```mermaid
flowchart TD
  I["Feature request"] --> D["Read-only discovery · reuse · decisions"]
  D --> A{"Outline approved?"}
  A -->|revise| D
  A -->|yes| C["Write guides · validate with check_story.py"]
  C --> H["Hand off · wait for user to start run-story"]
  H --> O["Orchestrator · inspect host and Git state · map roles"]
  O --> S["Schedule ready phases · waves or dependencies"]
  S --> U{"Interactive or attended?"}
  U -->|yes| Q["Get approval and settle decisions"]
  Q -->|decisions only| R
  Q -->|implementation| B
  U -->|no| B["Builder · change code and tests · focused checks"]
  B -->|done| V["Verifier · verify_phase.py · inspect diff and evidence"]
  V -->|first FAIL| B
  V -->|PASS| R["Orchestrator · report · checklist · scoped commit"]
  B -->|blocked| X["Ask user · NEEDS-USER.md in auto mode"]
  V -->|blocked or second FAIL| X
  R --> M["Integrate · check merged work"]
  M -->|failure| X
  M -->|checkpoint| L["Learning note · brief · Run-State.md"]
  L -->|more work| S
  L -->|complete| F["Final brief · branch for review"]
```

| Phase guide | Meaning |
|---|---|
| `Roles: orchestrator` | Interactive decisions or maintainer work without implementation |
| `Roles: orchestrator, builder, verifier` | Every worker phase and any interactive phase with a build |
| `Risk: low` / `normal` / `high` | Mechanical edit / bounded change / failure-sensitive change. Determines effort and review needs, not a model ID |

Use fresh contexts when possible. A single model can perform all roles. With no delegation, use separate sequential passes and disclose same-session review; high risk requires independent review. Old `Worker` and `Builder`/`Tester` pins are historical hints only.

Parallel work uses isolated worktrees from the story branch. Only verified, integrated dependencies release downstream phases. For restart rules and model selection see [run-story](run-story/SKILL.md); for file formats see the [story contract](create-story/references/story-contract.md).
