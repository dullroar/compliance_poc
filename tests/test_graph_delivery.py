"""Protected acceptance tests of plan langgraph-trial: the pins, the test image and the documents of the LangGraph engine.

A step of the plan must not change this file.
"""
import os
import re
import sys
import unittest
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = os.getenv("COMPLIANCE_REQUIRE_LANGGRAPH") == "1"
DIRECT = {"langgraph": "1.3.0", "langgraph-checkpoint-sqlite": "3.1.3"}
PIN = re.compile(r"^([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)$")


def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def lines(name):
    return [line.strip() for line in text(name).splitlines() if line.strip() and not line.strip().startswith("#")]


def lock():
    return dict(PIN.match(line).groups() for line in lines("requirements-langgraph.lock"))


class PinTests(unittest.TestCase):
    def test_the_optional_requirements_name_two_exact_packages_and_the_lock(self):
        found = lines("requirements-langgraph.txt")
        self.assertIn("-c requirements-langgraph.lock", found)
        self.assertEqual(sorted(line for line in found if not line.startswith("-")), sorted(f"{name}=={pin}" for name, pin in DIRECT.items()))

    def test_every_lock_line_is_an_exact_pin_and_holds_the_direct_packages(self):
        for line in lines("requirements-langgraph.lock"):
            self.assertRegex(line, PIN)
        pins = lock()
        self.assertGreaterEqual(len(pins), 15)
        for name, pin in DIRECT.items():
            self.assertEqual(pins[name], pin)

    def test_the_base_requirements_do_not_pull_in_langgraph(self):
        for name in ("requirements.txt", "requirements-mcp.lock"):
            self.assertNotIn("lang", text(name).lower(), name)

    def test_the_installed_packages_are_the_locked_versions(self):
        try:
            version("langgraph")
        except PackageNotFoundError:
            if REQUIRED:
                raise
            self.skipTest("the optional LangGraph packages are not installed (requirements-langgraph.txt)")
        for name, pin in lock().items():
            with self.subTest(package=name):
                self.assertEqual(version(name), pin)


class ImageTests(unittest.TestCase):
    """The test image installs the optional packages and does not let their tests be skipped."""

    def test_the_image_copies_and_installs_the_optional_requirements(self):
        docker = text("Dockerfile")
        copies = [line for line in docker.splitlines() if line.startswith("COPY") and "requirements.txt" in line]
        self.assertTrue(copies and all(name in copies[0] for name in ("requirements-langgraph.txt", "requirements-langgraph.lock")), copies)
        installs = [line for line in docker.splitlines() if "pip install" in line and "-r requirements.txt" in line]
        self.assertTrue(installs and "-r requirements-langgraph.txt" in installs[0], installs)

    def test_the_image_requires_the_langgraph_tests(self):
        self.assertRegex(text("Dockerfile"), r"(?m)^ENV\s+(?:\S+\s+)*COMPLIANCE_REQUIRE_LANGGRAPH=1\b")


class DocumentTests(unittest.TestCase):
    GUIDE = "docs/langgraph-engine.md"
    PREMISE = "docs/design/optional-graph-engine.md"

    def test_the_guide_has_the_operator_sections(self):
        guide = text(self.GUIDE)
        self.assertRegex(guide, r'\A---\ngist: "Read (me )?when: [^"\n]+"\n---\n')
        for heading in ("## Install", "## Run", "## Resume", "## What the checkpoint holds", "## Tracing", "## The graph", "## Limits"):
            self.assertIn(f"\n{heading}\n", guide)
        for needed in ("--engine langgraph", "--checkpoint", "--run-id", "--resume", "requirements-langgraph.txt", "LANGSMITH_TRACING"):
            self.assertIn(needed, guide)

    def test_the_diagram_in_the_guide_is_the_diagram_of_the_code(self):
        try:
            from orchestrator import graph_engine
        except ImportError:
            if REQUIRED:
                raise
            self.skipTest("the optional LangGraph packages are not installed (requirements-langgraph.txt)")
        blocks = re.findall(r"```mermaid\n(.*?)```", text(self.GUIDE), re.S)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].strip(), graph_engine.mermaid().strip())

    def test_the_readme_and_the_documents_index_point_to_the_guide(self):
        readme = text("README.md")
        self.assertIn("GETTING_STARTED.md", readme)
        guide = text("GETTING_STARTED.md")
        for needed in ("--engine langgraph", "requirements-langgraph.txt", "docs/langgraph-engine.md"):
            self.assertIn(needed, guide)
        self.assertIn("(./langgraph-engine.md)", text("docs/README.md"))

    def test_the_design_premise_is_recorded_and_indexed(self):
        self.assertRegex(text(self.PREMISE), r'\A---\ngist: "Read (me )?when: [^"\n]+"\n---\n')
        self.assertIn("(./optional-graph-engine.md)", text("docs/design/README.md"))

    def test_checkpoint_files_are_ignored_by_git(self):
        ignored = [line.strip() for line in text(".gitignore").splitlines()]
        for pattern in ("*.sqlite", "*.sqlite-wal", "*.sqlite-shm", "*.sqlite-journal"):
            self.assertIn(pattern, ignored)


if __name__ == "__main__":
    sys.exit(unittest.main())
