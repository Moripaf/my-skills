# Running a phase step with Codex instead of a subagent

When authorized, use Codex CLI for a builder, verifier or learning-doc task. Use the same prompts A/B from `phase-prompts.md` or C from `learn-doc.md`. Only the launcher changes. Set `MODEL` and `EFFORT` to the runtime selection. The example below includes extra permissions for a specific .NET/Podman setup; omit those overrides unless necessary and authorized.

Checked with `codex-cli 0.167.0` on Linux (Fedora, Podman).

## The command

```bash
codex exec \
  -m "$MODEL" -c model_reasoning_effort="$EFFORT" \
  -C <absolute worktree path> \
  -s workspace-write \
  -c sandbox_workspace_write.network_access=true \
  -c 'sandbox_workspace_write.writable_roots=["/home/<user>/.nuget","/home/<user>/.dotnet","/tmp"]' \
  --ephemeral \
  -o <scratchpad>/pXX-<step>-last.txt \
  - < <scratchpad>/pXX-<step>-prompt.md
```

What each part does:

- `codex exec` runs one task with no TUI and exits when the agent finishes.
- `-m` and `-c model_reasoning_effort=...` select the model and effort. If present, `jq -r '.models[].slug' ~/.codex/models_cache.json` lists cached candidates; check availability and `supported_reasoning_levels` before dispatch.
- `-C` sets the working directory to the phase worktree. The sandbox makes that directory writable.
- `-s workspace-write` lets the agent write only inside the worktree, plus the writable roots below.
- `network_access=true` is needed for Testcontainers. Without it the sandbox blocks the Podman/Docker unix socket, so no Postgres container can start.
- `writable_roots` adds the folders a .NET build writes outside the repo. Without `~/.nuget` the build fails on a read-only file system. `/tmp` is for test runner and container temporary files. Other stacks need their own caches here (`~/.cache/uv`, `~/.npm`, `~/.cargo`, …).
- `--ephemeral` saves no Codex session to disk.
- `-o` writes the agent's last message to a file. The orchestrator reads only that file, which holds the one status line (`BUILD:`, `VERDICT:` or `LEARN:`).
- `- < prompt.md` reads the prompt from stdin, so a long prompt needs no shell quoting.

All settings are `-c` overrides on this one call. `~/.codex/config.toml` stays unchanged, so interactive Codex keeps its own defaults.

## Quota: what a Codex builder runs

A Codex step re-sends its whole context on every shell call, so a builder that loops on full builds empties a small plan quickly. Story 002 of integra (2 phases, 13 `terra` medium runs, 2026-11-09) used about 53M input tokens and 150k output, most of a $20 plan's 5-hour window. The details and the general rules are in `delegate-codex/SKILL.md`, "Keep the quota down". For run-story:

- **The builder runs only the narrow checks**: the one or two projects it changed, with a `--filter` for its tests.
- **The verifier runs `verify_phase.py` once** per revision. A mechanical failure comes back as a numbered fix.
- **One Codex builder per phase, in sequence.** Don't split a phase into parallel workers to save time unless the user asks for it. Every worker re-reads the same guides, and the shared files (`<M>Module.cs`, csproj files, Build-Notes) need extra rounds to merge.
- **Prompts name what is allowed, not only what is forbidden.** For example: "no new NuGet package; a ProjectReference that follows the module rules is fine". An ambiguous ban made two workers stop as BLOCKED.
- **No log polling.** Any long command runs in the foreground with output to a file, and the worker reads only the summary lines.

## How the orchestrator runs it

1. Fill the prompt exactly as for a subagent and write it to a scratchpad file.
2. Run the command synchronously or use the host's background completion notification.
3. Read the `-o` file for the status line. Never read Codex's full output: it would flood the orchestrator's context.
4. Go on with the loop as for a subagent: a fresh `codex exec` per round, never `codex exec resume`.

Keep the memory rules in the prompt as for any agent (`MSBUILDDISABLENODEREUSE=1`, `-nodeReuse:false`, `dotnet build-server shutdown`). Count a Codex step against `Max parallel` like any other.

## Check the sandbox first, without a model

`codex sandbox` runs a plain command inside the same sandbox and calls no model, so it costs no quota. Use it once per machine or stack before the first real run:

```bash
cd <worktree>
codex sandbox -c sandbox_mode=\"workspace-write\" \
  -c sandbox_workspace_write.network_access=true \
  -c 'sandbox_workspace_write.writable_roots=["/home/<user>/.nuget","/home/<user>/.dotnet","/tmp"]' \
  -- sh -c 'curl -s --unix-socket /run/user/1000/podman/podman.sock http://d/_ping; echo; dotnet test tests/<a Postgres test project> --filter "Category=Postgres" -nodeReuse:false | tail -3'
```

Results on the reference machine:

| Check inside the sandbox | Result |
|---|---|
| Podman socket, default settings | blocked (curl exit 7) |
| Podman socket, `network_access=true` | `OK` |
| Write to `~/.nuget` without `writable_roots` | read-only file system |
| `dotnet build Integra.slnx` with the roots | 0 errors |
| Postgres tests (`Integra.Data.Schema.Tests`) | 8 passed, 26 s |

## Limits

- `network_access=true` opens the whole network, not only the container socket. The verifier prompt still forbids tests that reach the network.
- Avoid `--dangerously-bypass-approvals-and-sandbox`. It removes the sandbox entirely, and the settings above are enough.
- The `-o` file holds only the last message. If Codex stops early (quota, crash), the file may be missing or hold no status line. Treat that as a failed step and check the handoff files before you start another round.
- `/goal` is plain text under `codex exec` on the tested version. Require a completed Build-Notes block, actual edits and focused check results before handing off to the verifier.
- Before the first real run, check that the account can reach the chosen model. Codex's default model in `config.toml` may differ from it.
