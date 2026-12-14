"""Check the current issue reconciliation and negative paths."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.check_rdd_issues import check_document

ROOT = next(folder for folder in Path(__file__).resolve().parents if (folder / "suite_data").is_dir())


class IssueLedgerTest(unittest.TestCase):
    def test_current_frozen_snapshot(self):
        rows, seeds = check_document(ROOT)
        self.assertEqual(len(rows), 63 if (ROOT / "plans/rdd-origination").is_dir() else 323)
        self.assertEqual({row["seed_id"] for row in rows}, set(seeds))

    def test_missing_seed_and_unproved_closure_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = "rdd-origination" if (ROOT / "plans/rdd-origination").is_dir() else "rdd-review"
            (root / "plans" / plan).mkdir(parents=True)
            for name in ("suite_data/contracts/issue-disposition.json", "suite_data/inventory/issues.csv",
                         "suite_data/inventory/policy.csv", "docs/rdd-issues.json", "docs/rdd-issues.csv"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            path = root / "docs/rdd-issues.json"
            original = json.loads(path.read_bytes())
            for change, reason in ((lambda rows: rows.pop(), "missing or duplicate"),
                                   (lambda rows: rows[0].update(status="resolved"), "unsupported closure")):
                document = json.loads(json.dumps(original))
                change(document["records"])
                path.write_text(json.dumps(document), encoding="utf-8")
                with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                    check_document(root)
