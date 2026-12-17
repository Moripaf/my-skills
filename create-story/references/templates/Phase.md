# Story {{NNN}} / Phase {{NN}} — {{Title}}

Mode: {{worker|interactive}}
Depends on: {{none|02, 03}}
Attended: {{no|yes}}
Roles: {{orchestrator, builder, verifier|orchestrator}}
Risk: {{low|normal|high}}

## Goal

{{One or two sentences: the state of the code when this phase is done.}}

## Implementation

{{For the builder. State the allowed changes, excluded boundaries and concrete first action. For decisions only, describe the orchestrator's deliverable.}}

1. {{What to change, naming the real file and type (roughly where, no line numbers), the pattern to copy, and the decision it relies on.}}
2. {{Next step.}}

## Tests

{{For the builder. Name each test and what it proves, including a failure case. Give a focused check to run while iterating.}}

## Verification

{{For the verifier. Omit this section for orchestrator-only phases.}}

Commands:

- `{{test <dir>: <test command narrowed to this phase, e.g. uv run pytest tests/test_<area>.py>}}`
- `{{lint <dir>: <lint command from settings>}}`

Review points:

1. {{Something the verifier can confirm or refute with a test or the diff.}}
2. {{An edge case or invariant that a plausible wrong implementation would miss.}}

## Exit criteria

{{What must be true for PASS and the evidence for each outcome.}}

## Phase prompt

> Run only Phase {{NN}} of Story {{NNN}}. {{One or two sentences on the outcome.}}
