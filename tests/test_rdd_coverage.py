"""Exercise the inventory against isolated synthetic mutations."""

import ast
import csv
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.check_rdd_coverage import structural_structured_candidates, draft_structural_receipt, check_structural_receipt, structural_python_candidates, python_candidates, digest, ROOT, inventory, draft_poc_receipt, check_poc_receipt, readers_for_settings


class StructuralOccurrenceTest(unittest.TestCase):
    def test_structured_schema_scope(self):
        path = "compliance_common/example.schema.json"
        schema = {"type": "object", "properties": {"x": {"type": "number", "default": "number"}},
                  "if": {"type": "string"}, "default": {"type": "boolean"}}
        cohort = structural_structured_candidates(path, schema)
        self.assertEqual(cohort[(path, "structured_leaf", digest("object"))], 1)
        self.assertEqual(cohort[(path, "structured_leaf", digest("number"))], 1)
        self.assertEqual(cohort[(path, "structured_leaf", digest("string"))], 0)
        self.assertEqual(cohort[(path, "structured_leaf", digest("boolean"))], 0)
        self.assertFalse(structural_structured_candidates("compliance_common/settings.json", schema))

    def test_structural_receipt_missing_and_stale(self):
        lock = {"bundle_id": "bundle", "manifest_sha256": "manifest"}
        cohort = Counter({("compliance_common/example.py", "python_literal", digest(None)): 1})
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(ValueError):
                check_structural_receipt(root, lock, cohort)
            path = root / "docs/rdd-evidence/rdd-structural-plumbing.json"
            path.parent.mkdir(parents=True)
            receipt = draft_structural_receipt(lock, cohort)
            path.write_text(json.dumps(receipt))
            check_structural_receipt(root, lock, cohort)
            receipt["occurrences"] += 1
            path.write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError, "stale structural"):
                check_structural_receipt(root, lock, cohort)

    def test_comparison_guards_and_near_misses(self):
        path = "compliance_common/example.py"
        cases = {
            "value is None": True,
            "None is not value": True,
            "len(items) == 0": True,
            "0 == len(items)": True,
            "value == None": False,
            "value > 0": False,
            "len(items) >= 0": False,
            "len(items) == 1": False,
            "len(load()) == 0": False,
            "config.get('key', len(items) == 0)": False,
            "isinstance(value, str) == True": False,
        }
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                tree = ast.parse(expression)
                comparisons = [n for n in ast.walk(tree) if isinstance(n, ast.Compare)]
                key = (path, "python_comparison", digest(ast.dump(comparisons[0], include_attributes=False)))
                self.assertEqual(bool(structural_python_candidates(path, expression)[key]), expected)
        # isinstance is a call, not a comparison candidate in the frozen census.
        self.assertFalse(python_candidates(path, "isinstance(value, str)"))

    def test_type_guards_field_lookups_and_exception_fragments(self):
        path = "compliance_common/example.py"
        cases = {
            "type(value) is str": True,
            "str is not type(value)": True,
            "type(value) == int": True,
            "type(value) is custom": False,
            "type(load()) is str": False,
            "type(value) > int": False,
            "row.get('field') == 100": False,
            "row.get('field', type(value) is str)": False,
        }
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                comparison = next(n for n in ast.walk(ast.parse(expression)) if isinstance(n, ast.Compare))
                key = (path, "python_comparison", digest(ast.dump(comparison, include_attributes=False)))
                self.assertEqual(bool(structural_python_candidates(path, expression)[key]), expected)
        shadowed = "str = custom\ntype(value) is str\n"
        self.assertFalse(any(kind == "python_comparison" for _, kind, _ in structural_python_candidates(path, shadowed)))
        source = """
value = row.get('field')
value_direct = {'other': 47}.get('field')
value2 = row.get('field', 30)
value3 = row.get('2027-03-01')
value4 = row.get('some.key')
raise ValueError(f'bad field: {value}')
raise ValueError(f'limit 36: {value}')
raise ValueError(f'{row.get("field", 30)}')
"""
        all_rows = python_candidates(path, source)
        structural = structural_python_candidates(path, source)
        field = (path, "python_literal", digest("field"))
        self.assertEqual(all_rows[field], 4)
        self.assertEqual(structural[field], 1)
        self.assertEqual(structural[(path, "python_literal", digest(30))], 0)
        self.assertEqual(structural[(path, "python_literal", digest("2027-03-01"))], 0)
        self.assertEqual(structural[(path, "python_literal", digest("some.key"))], 0)
        self.assertEqual(structural[(path, "python_literal", digest("bad field: "))], 1)
        self.assertEqual(structural[(path, "python_literal", digest("limit 36: "))], 0)

    def test_receipt_counts_reserve_ambiguous_occurrences(self):
        path = "compliance_common/example.py"
        source = "len(items) == 0\nlimit = 0\n"
        actual = python_candidates(path, source)
        structural = structural_python_candidates(path, source)
        zero = (path, "python_literal", digest(0))
        self.assertEqual(actual[zero], 2)
        self.assertEqual(structural[zero], 1)
        self.assertEqual((structural - Counter({zero: 1}))[zero], 0)

    def test_mixed_occurrences_and_fallbacks(self):
        path = "compliance_common/example.py"
        source = """
'''Module documentation.'''
row = {'shared': 42}
value = 'shared'
empty = None
fallback = row.get('shared', None)
raise ValueError('bad input')
"""
        all_rows = python_candidates(path, source)
        structural = structural_python_candidates(path, source)
        shared = (path, "python_literal", digest("shared"))
        threshold = (path, "python_literal", digest(42))
        sentinel = (path, "python_literal", digest(None))
        self.assertEqual(all_rows[shared], 3)
        self.assertEqual(structural[shared], 1)
        self.assertEqual(structural[threshold], 0)
        self.assertEqual(all_rows[sentinel], 2)
        self.assertEqual(structural[sentinel], 1)
        self.assertEqual(structural[(path, "python_literal", digest("bad input"))], 1)


class SettingReaderIndexTest(unittest.TestCase):
    def test_scopes_are_indexed_together_from_current_source_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "compliance_common/policy.py"
            source.parent.mkdir()
            source.write_text(
                'KEY = "alpha"\n'
                'def outer():\n'
                '    async def nested():\n'
                '        return "alpha", "beta"\n'
                '    return "beta"\n',
                encoding="utf-8",
            )
            with patch("scripts.check_rdd_coverage.ast.parse", wraps=ast.parse) as parse:
                index = readers_for_settings(root, ("alpha", "beta", "missing"))
            self.assertEqual(parse.call_count, 1)
            self.assertEqual(index, {
                "alpha": {"compliance_common/policy.py:module", "compliance_common/policy.py:nested"},
                "beta": {"compliance_common/policy.py:outer", "compliance_common/policy.py:nested"},
                "missing": set(),
            })
            stat = source.stat()
            source.write_text(source.read_text(encoding="utf-8").replace('"alpha"', '"omega"'), encoding="utf-8")
            os.utime(source, ns=(stat.st_atime_ns, stat.st_mtime_ns))
            self.assertEqual(source.stat().st_size, stat.st_size)
            self.assertEqual(readers_for_settings(root, ("alpha",)), {"alpha": set()})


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
        # This isolated tree omits real source files and their evidence. Keep
        # the immutable predecessor ledger, but construct current deltas within
        # individual tests so they match the synthetic scan.
        mapping = self.root / "docs/rdd-mapping.csv"
        with mapping.open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, fields = list(reader), reader.fieldnames
        with mapping.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            # The synthetic tree omits actual reader sources and their proofs.
            # Tests below create their own claimed binding where needed.
            for row in rows:
                if row["type"] == "setting" and row["status"] == "bound":
                    row.update(status="hold", reference="", evidence="", test="",
                               owner="synthetic fixture", reason="Reader omitted from synthetic tree.")
                if row["type"] == "duty" and row["status"] == "acceptance_reference":
                    row.update(status="hold", reference="", evidence="", test="",
                               owner="synthetic fixture", reason="Acceptance evidence omitted from synthetic tree.")
                has_duty_proof = row["type"] == "duty" and row["status"] in {"resolved", "one_sided"}
                if has_duty_proof or row["type"] == "candidate_resolution":
                    # Keep the existing dispositions verifiable while these tests
                    # mutate unrelated candidates in the synthetic source tree.
                    for path in (row["evidence"], row["test"]):
                        target = self.root / path
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(ROOT / path, target)
            writer.writerows(row for row in rows if row["type"] != "current_delta")
        # The mutations invalidate the seal; the release verifier has its own tests.
        verifier = patch("compliance_common.suite_data.verify_release")
        verifier.start()
        self.addCleanup(verifier.stop)

    def test_strict_rejects_missing_and_stale_structural_receipt(self):
        key = ("compliance_common/new.py", "python_literal", digest(None))
        cohort = Counter({key: 1})
        lock = {"bundle_id": "bundle", "manifest_sha256": "manifest"}
        with patch("scripts.check_rdd_coverage.scan", return_value=cohort), \
             patch("scripts.check_rdd_coverage.scan_structural", return_value=cohort), \
             patch("compliance_common.suite_data.verify_release", return_value=lock):
            with self.assertRaisesRegex(ValueError, "missing evidence file"):
                inventory(self.root, strict=True)
            path = self.root / "docs/rdd-evidence/rdd-structural-plumbing.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            receipt = draft_structural_receipt(lock, cohort)
            receipt["digest"] = "stale"
            path.write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError, "stale structural"):
                inventory(self.root, strict=True)

    def test_unregistered_regulatory_literal(self):
        source = self.root / "compliance_mcp/fzd/rules.py"
        source.parent.mkdir(parents=True)
        source.write_text((ROOT / "compliance_mcp/fzd/rules.py").read_text()
                          + "\ndef synthetic_regulatory_probe(days):\n    return days > 47\n")
        with self.assertRaisesRegex(ValueError, "unclassified candidate"):
            inventory(self.root)
        with self.assertRaisesRegex(ValueError, "unclassified candidate"):
            inventory(self.root, strict=True)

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

    def test_poc_candidate_holds_are_exact_and_do_not_relax_strict(self):
        additions = Counter({("compliance_mcp/fzd/rules.py", "python_literal", "a" * 64): 2})
        lock = {"bundle_id": "b" * 64}
        receipt = draft_poc_receipt(self.root, lock, additions)
        path = self.root / "docs/rdd-candidate-deltas.json"
        path.write_text(json.dumps(receipt))
        check_poc_receipt(self.root, lock, additions)
        with patch("scripts.check_rdd_coverage.scan", return_value=additions), \
             patch("compliance_common.suite_data.verify_release", return_value=lock):
            report = inventory(self.root, poc=True, quiet=True)
            self.assertEqual(report["strict_status"], "blocked")
            self.assertEqual(report["candidate_additions"], {"identities": 1, "occurrences": 2, "status": "unreviewed"})
            self.assertTrue(report["setting_holds"])
            self.assertTrue(report["duty_holds"])
            with self.assertRaisesRegex(ValueError, "unclassified candidate"):
                inventory(self.root, strict=True)

        for mutate in (
                lambda x: x["groups"][0]["members"].update({"a" * 64: 3}),
                lambda x: x["groups"][0]["members"].update({"c" * 64: 2}),
                lambda x: x["groups"][0].update(path="compliance_mcp/other.py"),
                lambda x: x["groups"][0].update(source="other"),
                lambda x: x["groups"][0].update(role="reviewed"),
                lambda x: x["groups"][0].update(owner=""),
                lambda x: x["witness"].update(semantic_review="complete"),
                lambda x: x["groups"].append(x["groups"][0]),
                lambda x: x["groups"].clear(),
                lambda x: x.update(bundle_id="c" * 64),
        ):
            changed = json.loads(json.dumps(receipt))
            mutate(changed)
            path.write_text(json.dumps(changed))
            with self.subTest(mutation=mutate), self.assertRaisesRegex(ValueError, "PoC candidate receipt differs"):
                check_poc_receipt(self.root, lock, additions)
        path.write_text('{"version":1,"version":1}')
        with self.assertRaisesRegex(ValueError, "duplicate PoC candidate receipt key"):
            check_poc_receipt(self.root, lock, additions)
        changed = draft_poc_receipt(self.root, lock, Counter({("p", "python_literal", "a" * 64): 1}))
        changed["groups"][0]["members"]["a" * 64] = True
        path.write_text(json.dumps(changed))
        with self.assertRaisesRegex(ValueError, "PoC candidate receipt differs"):
            check_poc_receipt(self.root, lock, Counter({("p", "python_literal", "a" * 64): 1}))


if __name__ == "__main__":
    unittest.main()
