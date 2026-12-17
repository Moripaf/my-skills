# Optional Antigravity builder

Only when the user selects Antigravity, resolve an allowed model via `delegate-agy` or `agy models`. Use a user-approved alternative if unavailable. From the named phase worktree, use an existing scratch directory outside the checkout:

```bash
python -I "$RUN_STORY/scripts/run_agy_builder.py" \
  docs/stories/Story-002-Example 05 1 --model "$AGY_MODEL" --scratch "$SCRATCH" \
  --start "Start with the manuscript aggregate in guide step 1."
```

`RUN_STORY` and `DELEGATE_AGY` are the respective skill directories. For code, set `COMPILE` to a narrow build or focused test that compiles the changes (no `--no-build`). Generate scoped permissions with `AGY_SETTINGS=$(python -I "$DELEGATE_AGY/scripts/agy_settings.py" emit --extra "command($COMPILE)")` and add `--compile "$COMPILE" --settings "$AGY_SETTINGS"` to the launcher. Edit-only mode is for docs.

The launcher checks the compile command before accepting a completed build. Confirm the expected edits and Build-Notes, then use the selected verifier. On permission failure use an authorized worktree or stop; do not bypass restrictions.
