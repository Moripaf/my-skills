import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StoryChecks(unittest.TestCase):
    def test_phase_roles_and_legacy_headers(self):
        checker = runpy.run_path(str(ROOT / "create-story/scripts/check_story.py"))
        team = "Roles: orchestrator, builder, verifier\nRisk: normal"
        cases = [
            ("worker", team, True, True),
            ("interactive", team, False, False),
            ("interactive", "Roles: orchestrator\nRisk: high", False, True),
            ("worker", "Roles: orchestrator\nRisk: low", True, False),
            ("worker", team + "\nTester: none", True, False),
            ("worker", team + "\nRisk: high", True, False),
            ("worker", "Worker: sonnet/low", False, True),
            ("worker", "Builder: sonnet/low\nTester: haiku/medium", True, True),
            ("interactive", "Builder: none\nTester: none", False, True),
            ("worker", "Builder: sonnet/low\nTester: none", True, False),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Phase-01-Example.md"
            for mode, headers, verify, valid in cases:
                with self.subTest(mode=mode, headers=headers):
                    checker["errors"].clear()
                    checker["warnings"].clear()
                    section = "## Verification\n`test .: pytest`\n" if verify else ""
                    path.write_text(
                        f"# Story 001 / Phase 01 — Example\nMode: {mode}\nDepends on: none\n"
                        f"Attended: no\n{headers}\n## Goal\n## Implementation\n## Tests\n"
                        f"{section}## Exit criteria\n## Phase prompt\n> Run only Phase 01 of Story 001.\n",
                        encoding="utf-8")
                    checker["parse_phase"](path, "001")
                    self.assertEqual(not checker["errors"], valid, checker["errors"])
                    if valid:
                        self.assertEqual(bool(checker["warnings"]), "Roles:" not in headers)

    def test_repo_placeholder_is_one_literal_argument_from_subproject(self):
        with tempfile.TemporaryDirectory(prefix="checkout $ with spaces ") as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=t@example.org",
                            "commit", "-qm", "base", "--allow-empty"], cwd=repo, check=True)
            (repo / "app").mkdir()
            (repo / "app/check.py").write_text(
                "import sys, pathlib\nassert sys.argv[1:] == [str(pathlib.Path.cwd().parent) + ':/w']\n")
            subprocess.run([sys.executable, "-I", ROOT / "run-story/scripts/verify_phase.py",
                            "--base", "HEAD", "--run", "test", "app",
                            f'"{Path(sys.executable).as_posix()}" check.py {{repo}}:/w'], cwd=repo, check=True)
