"""The regime registry (plan reg-driven-regimes, requirement R9): a regime is registered in one place."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from compliance_common import narrative, regimes
from compliance_common.templates import catalog, examiner

ROOT = Path(__file__).resolve().parents[1]
# The nine regimes of the day the registry was written, in the order of the lists of that day. Later regimes can come between or after.
NINE = ("ybs", "hpml", "trid", "hmda", "ecoa", "vmi", "fzd", "hvcre", "auditor")

# A new process, so that the shared modules are imported with the temporary root and this process keeps the real one.
PROBE = """
import json, sys
from pathlib import Path
from compliance_common import regimes
regimes.ROOT = Path(sys.argv[1])
from compliance_common import narrative
from compliance_common.templates import catalog, examiner
print(json.dumps({"keys": regimes.keys(), "domains": catalog.DOMAINS, "prefix": catalog._PREFIX, "limits": examiner.LIMITS,
                  "notes": narrative.SCOPE_NOTES, "domain_of": catalog.domain_of("DEMO-RULE"),
                  "generic": catalog.resolve_rule("DEMO-RULE").generic}))
"""

DEMO = 'key: demo\nprefix: {prefix}\ntitle: "Demo"\norder: 100\nscope_note: "This review is a demo."\nexaminer_limit: 80\nnarrative_contract: 1\n'


class RegistryTests(unittest.TestCase):
    def temporary_root(self, prefix: str = "DEMO") -> Path:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        for path in regimes.ROOT.glob("*/regime.yaml"):
            (root / path.parent.name).mkdir()
            shutil.copyfile(path, root / path.parent.name / path.name)
        (root / "demo").mkdir()
        (root / "demo" / "regime.yaml").write_text(DEMO.format(prefix=prefix), encoding="utf-8")
        (root / "sources_only" / "pack").mkdir(parents=True)
        return root

    def load_from(self, root: Path) -> tuple[regimes.Regime, ...]:
        original = regimes.ROOT
        regimes.ROOT = root
        regimes.load.cache_clear()
        try:
            return regimes.load()
        finally:
            regimes.ROOT = original
            regimes.load.cache_clear()

    def test_the_nine_regimes_are_registered_in_the_order_of_today(self):
        self.assertEqual(tuple(k for k in regimes.keys() if k in NINE), NINE)

    def test_each_prefix_is_unique(self):
        found = [r.prefix for r in regimes.load()]
        self.assertEqual(len(found), len(set(found)))
        with self.assertRaises(regimes.RegimeError):
            self.load_from(self.temporary_root(prefix="YBS"))

    def test_a_folder_with_no_regime_file_is_ignored(self):
        found = [r.key for r in self.load_from(self.temporary_root())]
        self.assertIn("demo", found)
        self.assertNotIn("sources_only", found)

    def test_each_regime_has_the_marker_1_or_2(self):
        self.assertTrue(regimes.load())
        for regime in regimes.load():
            self.assertIn(regime.narrative_contract, (1, 2), regime.key)

    def test_a_bad_marker_value_is_an_error(self):
        for bad in ("3", "0", "true", '"1"', "1.5"):
            root = self.temporary_root()
            path = root / "demo" / "regime.yaml"
            path.write_text(DEMO.format(prefix="DEMO").replace("narrative_contract: 1", f"narrative_contract: {bad}"), encoding="utf-8")
            with self.assertRaises(regimes.RegimeError, msg=bad):
                self.load_from(root)

    def test_a_missing_marker_is_an_error(self):
        root = self.temporary_root()
        path = root / "demo" / "regime.yaml"
        path.write_text(DEMO.format(prefix="DEMO").replace("narrative_contract: 1\n", ""), encoding="utf-8")
        with self.assertRaises(regimes.RegimeError):
            self.load_from(root)

    def test_each_derived_list_comes_from_the_registry(self):
        self.assertEqual(catalog.DOMAINS, regimes.keys())
        self.assertEqual(catalog._PREFIX, regimes.prefixes())
        self.assertEqual(examiner.LIMITS, regimes.examiner_limits())
        self.assertEqual(narrative.SCOPE_NOTES, regimes.scope_notes())

    def test_a_temporary_tenth_regime_appears_in_each_derived_list(self):
        done = subprocess.run([sys.executable, "-c", PROBE, str(self.temporary_root())], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        got = json.loads(done.stdout)
        self.assertIn("demo", got["keys"])
        self.assertEqual(got["domains"], got["keys"])
        self.assertEqual(got["prefix"]["DEMO"], "demo")
        self.assertEqual(got["limits"]["demo"], 80)
        self.assertEqual(got["notes"]["demo"], "This review is a demo.")
        self.assertEqual((got["domain_of"], got["generic"]), ("demo", True))


if __name__ == "__main__":
    unittest.main()
