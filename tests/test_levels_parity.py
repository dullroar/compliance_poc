"""Keep the offline full level in sync with the required hosted workflow."""

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ".github/workflows/context.yml"
RUN = re.compile(r"^(?: {6}- | {8})run:[ \t]+([^\n]+)", re.MULTILINE)


def command_diff(full, workflow):
    # Two jobs run some of the same commands. The local level runs each once.
    hosted = {command.strip() for command in RUN.findall(workflow)}
    declared = set(full["commands"]) | set(full["ci_only"])
    return sorted(hosted - declared), sorted(declared - hosted)


class TestLevelsParity(unittest.TestCase):
    def test_full_level_matches_required_workflow(self):
        full = tomllib.loads((ROOT / "test-levels.toml").read_text(encoding="utf-8"))["levels"]["full"]
        self.assertEqual(full["ci_workflow"], WORKFLOW)
        self.assertEqual(full["ids"], "unittest-verbose")
        workflow = (ROOT / WORKFLOW).read_text(encoding="utf-8")
        self.assertEqual(command_diff(full, workflow), ([], []))

    def test_command_diff_detects_workflow_and_declaration_drift(self):
        full = {"commands": ["bash scripts/test_docker.sh", "python3 scripts/check_context.py"], "ci_only": []}
        workflow = """
      - name: Build and test in Docker
        run: bash scripts/test_docker.sh
      - run: python3 scripts/plan_preflight.py --all
"""
        missing, extra = command_diff(full, workflow)
        self.assertEqual(missing, ["python3 scripts/plan_preflight.py --all"])
        self.assertEqual(extra, ["python3 scripts/check_context.py"])
