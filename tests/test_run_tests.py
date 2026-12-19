"""The parallel test runner gives one report and does not hide a failure or a lost test."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOOD = "import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n"


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "tests").mkdir()

    def write(self, name, text):
        path = self.root / "tests" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_suite(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts/run_tests.py"), "-j", "2", str(self.root)],
                              capture_output=True, text=True)
        self.assertEqual(len(re.findall(r"(?m)^Ran \d+ tests in ", done.stdout)), 1, done.stdout + done.stderr)
        self.assertEqual(len(re.findall(r"(?m)^(?:OK|FAILED)\b", done.stdout)), 1, done.stdout)
        return done

    def test_passing_files_give_one_merged_report(self):
        self.write("test_one.py", GOOD + "    @unittest.skip('why')\n    def test_b(self): pass\n")
        self.write("test_two.py", GOOD)
        done = self.run_suite()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("test_a (test_one.A.test_a) ... ok\n", done.stdout)
        self.assertIn("test_a (test_two.A.test_a) ... ok\n", done.stdout)
        self.assertRegex(done.stdout, r"Ran 3 tests in [\d.]+s\n\nOK \(skipped=1\)\n")

    def test_a_failure_fails_the_run_and_keeps_its_details(self):
        self.write("test_one.py", GOOD.replace("pass", "self.assertEqual(1, 2)"))
        self.write("test_two.py", GOOD)
        done = self.run_suite()
        self.assertEqual(done.returncode, 1)
        self.assertIn("AssertionError: 1 != 2", done.stdout)
        self.assertIn("FAILED (failures=1)", done.stdout)
        self.assertLess(done.stdout.index("test_two.A.test_a"), done.stdout.index("=" * 70))

    def test_an_import_error_fails_the_run(self):
        self.write("test_one.py", "import a_module_that_does_not_exist\n")
        self.write("test_two.py", GOOD)
        done = self.run_suite()
        self.assertEqual(done.returncode, 1)
        self.assertIn("FAILED (errors=1)", done.stdout)

    def test_a_process_that_stops_early_fails_the_run(self):
        self.write("test_one.py", GOOD.replace("pass", "__import__('os')._exit(0)"))
        self.write("test_two.py", GOOD)
        done = self.run_suite()
        self.assertEqual(done.returncode, 1)
        self.assertIn("test_one.py: stopped before the end, exit code 0", done.stderr)

    def test_a_file_with_no_test_fails_the_run(self):
        self.write("test_one.py", "")
        self.write("test_two.py", GOOD)
        done = self.run_suite()
        self.assertEqual(done.returncode, 1)
        self.assertIn("test_one.py: has no test", done.stderr)

    def test_a_test_in_a_package_is_not_lost(self):
        self.write("test_one.py", GOOD)
        self.write("inner/__init__.py", "")
        self.write("inner/test_deep.py", GOOD)
        done = self.run_suite()
        self.assertEqual(done.returncode, 1)
        self.assertIn("the files hold 1 tests, but one discovery of the folder finds 2", done.stderr)


if __name__ == "__main__":
    unittest.main()
