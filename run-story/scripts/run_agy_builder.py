#!/usr/bin/env python3
"""Launch one edit-only Antigravity build round from a story's phase worktree."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story", type=Path, help="Story folder in the current Git worktree")
    parser.add_argument("phase", type=int)
    parser.add_argument("round", type=int)
    parser.add_argument("--model", required=True, help="Approved slug from agy models")
    parser.add_argument("--scratch", type=Path, required=True, help="Existing log directory outside the worktree")
    parser.add_argument("--start", help="Concrete first action or relevant phase context")
    args = parser.parse_args()
    if not 0 <= args.phase <= 99 or args.round < 1:
        parser.error("phase must be 00–99 and round must be positive")

    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()).resolve()
    story = args.story.resolve()
    scratch = args.scratch.resolve()
    if not story.is_relative_to(root) or not (story / "Prompt.md").is_file():
        parser.error("story must be in the current worktree and contain Prompt.md")
    if scratch.is_relative_to(root) or not scratch.is_dir():
        parser.error("scratch must be an existing directory outside the worktree")

    phase = f"{args.phase:02d}"
    guides = [path for path in story.glob(f"Phase-{phase}-*.md")
              if "\n## Phase prompt\n" in path.read_text(encoding="utf-8")]
    if len(guides) != 1:
        parser.error(f"expected exactly one Phase-{phase} guide with a Phase prompt section")
    guide = guides[0].relative_to(root).as_posix()
    story = story.relative_to(root).as_posix()
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=root, text=True).strip()
    base = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    if not branch:
        parser.error("run from a named story or phase branch")

    job = "Complete the guide's Implementation and Tests sections in order."
    if args.round > 1:
        job = (f"Read {story}/Phase-{phase}-Test-Result.md and prior Build-Notes. "
               "Do only the numbered fixes for this round.")
    prompt = f"""You are the BUILD worker for Phase {phase}, round {args.round}.
Work only in {root}, on branch {branch}, at base {base}. Use built-in file tools.
Do not run shell commands, stage, commit, push, merge, or switch branches.

Read {story}/Prompt.md, {guide} (including its phase prompt), and relevant preceding execution reports.
{job}
{args.start or ""}

Reuse the guide's patterns and update all affected callers, tests and fixtures. Follow the
existing code when it disagrees with the guide, note the discrepancy, and stop if it changes
an approved contract or crosses an architecture boundary. Do not generate or apply migrations,
add unapproved dependencies, weaken or skip tests, add suppressions, or write secrets. Tests use
fakes unless the guide requires a tagged disposable fixture; never contact live services.
Verification commands are deferred to the independent tester. Do not tick CheckList or write
the execution report.

Append a `## Round {args.round}` block to {story}/Phase-{phase}-Build-Notes.md with
Files:, Done:, Fixes:, Unsure:, and Migrations needed:. List all changed paths and record
that verification is deferred. Return exactly one line:
`BUILD: done — <summary>` or `BUILD: blocked — <specific question>`.
"""

    logs = Path(tempfile.mkdtemp(prefix=f"phase-{phase}-r{args.round}-", dir=scratch))
    (logs / "prompt.md").write_text(prompt, encoding="utf-8")
    result_path = logs / "result.json"
    error_path = logs / "stderr.log"
    print(f"Antigravity logs: {logs}", file=sys.stderr, flush=True)
    with result_path.open("w", encoding="utf-8") as output, error_path.open("w", encoding="utf-8") as errors:
        try:
            result = subprocess.run(
                ["agy", "-p", prompt, "--model", args.model, "--mode", "accept-edits",
                 "--disable-slash-commands", "--print-timeout", "25m", "--output-format", "json"],
                cwd=root, stdout=output, stderr=errors,
            )
        except OSError as error:
            sys.exit(f"Could not launch agy: {error}")

    try:
        payload = json.loads(result_path.read_text(encoding="utf-8"))
    except ValueError:
        sys.exit(f"No Antigravity result; see {error_path}")
    response = (payload.get("response") or "").strip()
    if (result.returncode or payload.get("status") != "SUCCESS" or payload.get("denied_actions")
            or "no output produced" in error_path.read_text(encoding="utf-8")):
        sys.exit(f"Antigravity did not complete cleanly; see {result_path} and {error_path}")
    if len(response.splitlines()) != 1 or not response.startswith(("BUILD: done — ", "BUILD: blocked — ")):
        sys.exit(f"Missing build status line; see {result_path}")
    print(response)


if __name__ == "__main__":
    main()
