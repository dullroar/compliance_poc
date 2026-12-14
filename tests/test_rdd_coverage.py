"""Exercise the inventory against isolated synthetic mutations."""

import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.check_rdd_coverage import ROOT, inventory


class CoverageTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        for name in ("inventory/candidates.csv", "inventory/dispositions.csv",
                     "inventory/policy.csv", "inventory/regulatory.csv",
                     "config/lending.json", "catalog/mapping.json"):
            target = self.root / "suite_data" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "suite_data" / name, target)
        (self.root / "docs").mkdir()
        shutil.copyfile(ROOT / "docs/rdd-mapping.csv", self.root / "docs/rdd-mapping.csv")
        # The mutations invalidate the seal; the release verifier has its own tests.
        verifier = patch("compliance_common.suite_data.verify_release")
        verifier.start()
        self.addCleanup(verifier.stop)

    def test_unregistered_regulatory_literal(self):
        source = self.root / "compliance_mcp/fzd/rules.py"
        source.parent.mkdir(parents=True)
        source.write_text((ROOT / "compliance_mcp/fzd/rules.py").read_text()
                          + "\ndef synthetic_regulatory_probe(days):\n    return days > 47\n")
        with self.assertRaisesRegex(ValueError, "unclassified candidate"):
            inventory(self.root)

    def test_dead_setting(self):
        path = self.root / "suite_data/config/lending.json"
        config = json.loads(path.read_text())
        config["settings"].append({"key": "synthetic.dead.setting"})
        path.write_text(json.dumps(config))
        with self.assertRaisesRegex(ValueError, "setting disposition"):
            inventory(self.root)

    def test_wrong_los_reference(self):
        path = self.root / "docs/rdd-mapping.csv"
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, fields = list(reader), reader.fieldnames
        row = next(row for row in rows if row["type"] == "duty" and row["repository"] == "compliance")
        los = [row["id"] for row in rows if row["type"] == "duty" and row["repository"] == "los"]
        row.update(status="resolved", reference=los[1], evidence="proof.json", test="proof.py")
        (self.root / "proof.json").write_text(json.dumps({
            "id": row["id"], "repository": "compliance", "status": "resolved",
            "los_id": los[0], "basis": "Synthetic reviewed relationship."
        }))
        (self.root / "proof.py").write_text(f"# {row['id']} {los[0]} {los[1]}\n")
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaisesRegex(ValueError, "LOS reference"):
            inventory(self.root)

    def test_setting_binding_requires_the_key_in_the_named_reader(self):
        path = self.root / "docs/rdd-mapping.csv"
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, fields = list(reader), reader.fieldnames
        row = next(row for row in rows if row["type"] == "setting")
        reader_path = "compliance_common/reader.py"
        (self.root / "compliance_common").mkdir()
        (self.root / reader_path).write_text("def read():\n    return 'different.setting'\n")
        row.update(status="bound", reference=reader_path + ":read", evidence="proof.json", test="proof.py")
        (self.root / "proof.json").write_text(json.dumps({"setting": row["id"], "reader": row["reference"],
                                                        "basis": "Synthetic reader claim.", "readers": []}))
        (self.root / "proof.py").write_text(f"# {row['id']}\n")
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with patch("scripts.check_rdd_coverage.scan", return_value=Counter()):
            with self.assertRaisesRegex(ValueError, "setting reader is not evidenced"):
                inventory(self.root)

    def test_regenerated_candidate_receipt_is_rejected(self):
        path = self.root / "docs/rdd-mapping.csv"
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, fields = list(reader), reader.fieldnames
        next(row for row in rows if row["type"] == "candidate")["count"] = "99"
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaisesRegex(ValueError, "semantic receipt changed"):
            inventory(self.root)

    def test_reviewed_current_delta_and_missing_receipt(self):
        relative = "compliance_mcp/fzd/rules.py"
        source = self.root / relative
        source.parent.mkdir(parents=True)
        source.write_text((ROOT / relative).read_text() + "\nSYNTHETIC_NOTICE_DAYS = 47\n")
        value_digest = hashlib.sha256(b"47").hexdigest()
        path = self.root / "docs/rdd-mapping.csv"
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, fields = list(reader), reader.fieldnames
        row = {key: "" for key in fields}
        row.update(type="current_delta", repository="compliance", path=relative,
                   kind="python_literal", digest=value_digest, count="1", status="reviewed",
                   owner="synthetic reviewer", reason="Synthetic decision with a reviewed source.",
                   evidence="delta.json", test="delta_test.py")
        (self.root / "delta.json").write_text(json.dumps({
            "path": relative, "kind": "python_literal", "candidate_digest": value_digest,
            "count": 1, "source": "synthetic source", "role": "notice timing",
            "basis": "Synthetic proof of the selected value."
        }))
        (self.root / "delta_test.py").write_text(f"# {value_digest}\n")
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows + [row])
        inventory(self.root)
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaisesRegex(ValueError, "unclassified candidate"):
            inventory(self.root)

    def test_strict_rejects_unresolved_real_inventory(self):
        with self.assertRaisesRegex(ValueError, "strict coverage has unresolved"):
            inventory(self.root, strict=True)


if __name__ == "__main__":
    unittest.main()
