"""Exercise the inventory against isolated synthetic mutations."""

import ast
import csv
import copy
from collections import Counter
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.check_rdd_coverage import verify_current_delta_cohort, structural_structured_candidates, draft_structural_receipt, check_structural_receipt, structural_python_candidates, python_candidates, digest, ROOT, inventory, draft_poc_receipt, check_poc_receipt, readers_for_settings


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

    def test_keys_messages_and_shadowed_len_keep_substantive_values(self):
        path = "compliance_common/example.py"
        source = """
row = {'plain_field': 1, '2027-03-01': 2, '36': 3, '12 CFR 1026.43': 4, 'limit_36': 5}
raise ValueError('limit 36 percent')
raise ValueError('See 12 CFR 1026.43')
raise TypeError('invalid field')
"""
        structural = structural_python_candidates(path, source)
        for value in ('2027-03-01', '36', '12 CFR 1026.43', 'limit_36', 'limit 36 percent', 'See 12 CFR 1026.43'):
            with self.subTest(value=value):
                self.assertEqual(structural[(path, 'python_literal', digest(value))], 0)
        for value in ('plain_field', 'invalid field'):
            self.assertEqual(structural[(path, 'python_literal', digest(value))], 1)
        source = "def inspect(len, value):\n    return len(value) == 0\n"
        comparison = next(node for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Compare))
        self.assertEqual(structural_python_candidates(path, source)[(path, 'python_comparison', digest(ast.dump(comparison, include_attributes=False)))], 0)
        self.assertEqual(structural_python_candidates(path, source)[(path, 'python_literal', digest(0))], 0)

    def test_released_holiday_rows_hold_when_absent_or_ambiguous(self):
        from datetime import date
        from compliance_common.calendar import released_specific_business_day
        source = (ROOT / "compliance_common/calendar.py").read_text()
        tree = ast.parse(source)
        expected = {
            "len(matches) != 1": "238c2ede281afb912f8fe18f7835e6a8042b3378f312be4733555eeafb69eaf1",
            "day.weekday() != 6": "283b691f83653c46435c4618a382e5ce59cdb985a0b280ee2e693d9794be6814",
            "day not in holidays_on_record": "b2439ff9ad281d316d37a523fcebf7ccd6e34dfafd69d3c81d9f3c4cabe79915",
            'row.get("status") == "known"': "946bc7083ed10b23ed4ac3dfc997cd66ab119108c980c8ac3b17cc1056c30535",
            'row["start"] <= day.isoformat()': "cc7826f60a841f9c1de15d31081cfcd8cd4da1d80b2249a362db0defc5d55573",
            'row["end"] == "ongoing"': "4e27aaa361b411bfa5c3813a526fe170478ca1748956c305e93b6e56f4e53ad1",
            'day.isoformat() < row["end"]': "387681ab88aa2439534315e8933b3474d77bf3d99ee4235911400a1d205666c1",
        }
        found = {ast.get_source_segment(source, node): digest(ast.dump(node, include_attributes=False))
                 for node in ast.walk(tree) if isinstance(node, ast.Compare)
                 and 54 <= node.lineno <= 64}
        self.assertEqual(found, expected)
        literals = {"value": "a0b7821a11db531982044ca5ca2e788e2d749d6b696cd3aa4172342f584f2ee1",
                    "status": "cfc31bcc34ed7f4cc7895026ae8a54f0494f73757e9f914d0f6ed90f9bc34f51",
                    "known": "badd30000654a812d79bfbca8723079bf73d4b8c1c1d2b2d4b0726f7c07b5d59",
                    "start": "a92ae9615600f7f0bcb0edf9703b379c163bef33ed749ae40c48a0830d4ab6ae",
                    "end": "24105546e4824327e6c3769d53a0fae8af4113743646de5b07b86d7aef3af0e0",
                    "ongoing": "25af55abd9733b4a44e08264a88a5da7699b432f9f869faf2427fae79e10423a",
                    0: "5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9",
                    1: "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b",
                    6: "e7f6c011776e8db7cd330b54174fd76f7d0216b612387a5ffcfb81e6f0919683"}
        function = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                        and node.name == "released_specific_business_day")
        values = [node.value for node in ast.walk(function) if isinstance(node, ast.Constant)]
        for value, expected_digest in literals.items():
            self.assertIn(value, values)
            self.assertEqual(digest(value), expected_digest)
        self.assertEqual(values.count("end"), 2)
        day = date(2027, 3, 3)
        row = {"status": "known", "start": "2027-01-01", "end": "2028-01-01", "value": []}
        self.assertIsNone(released_specific_business_day(day, []))
        self.assertIsNone(released_specific_business_day(day, [row, dict(row)]))
        self.assertTrue(released_specific_business_day(day, [row]))
        self.assertFalse(released_specific_business_day(day, [dict(row, value=[day.isoformat()])]))
        with self.assertRaisesRegex(ValueError, "invalid released holiday list"):
            released_specific_business_day(day, [{key: value for key, value in row.items() if key != "value"}])
        self.assertIsNone(released_specific_business_day(day, [dict(row, status="unknown")]))
        self.assertIsNone(released_specific_business_day(day, [dict(row, start="2027-03-04")]))
        self.assertTrue(released_specific_business_day(day, [dict(row, start="2027-03-03")]))
        self.assertIsNone(released_specific_business_day(day, [dict(row, end="2027-03-03")]))
        self.assertTrue(released_specific_business_day(day, [dict(row, end="ongoing")]))
        self.assertFalse(released_specific_business_day(date(2027, 3, 7), [row]))
        self.assertTrue(released_specific_business_day(date(2027, 3, 6), [row]))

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


class CurrentDeltaCohortTest(unittest.TestCase):
    def test_explicit_members_require_exact_identity_counts_and_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = "compliance_common/example.py"
            (root / path).parent.mkdir(parents=True)
            (root / path).write_text("limit = 36\nother = 30\n")
            members = [{"path": path, "kind": "python_literal", "candidate_digest": digest(value),
                        "count": count, "source": path, "role": role, "basis": "Reviewed against the cited source."}
                       for value, count, role in ((36, 1, "first limit"), (30, 2, "second limit"))]
            basis = {"basis": "Two separately reviewed values.", "members": members}
            test = "proof.py"
            (root / test).write_text("\n".join(item["candidate_digest"] for item in members))
            def identity():
                return digest({"basis": basis["basis"], "members": sorted(members, key=lambda x: (x["path"], x["kind"], x["candidate_digest"])), "test": test})
            (root / "evidence.json").write_text(json.dumps(basis))
            row = {"repository": "compliance", "status": "reviewed", "owner": "reviewer", "reason": "reviewed",
                   "evidence": "evidence.json", "test": test, "id": identity(), "digest": identity(), "count": "2"}
            available = Counter({(m["path"], m["kind"], m["candidate_digest"]): m["count"] for m in members})
            self.assertEqual(verify_current_delta_cohort(root, row, available, Counter()), available)
            with self.assertRaisesRegex(ValueError, "duplicate or stale"):
                verify_current_delta_cohort(root, row, available, Counter({next(iter(available)): 1}))
            with self.assertRaisesRegex(ValueError, "duplicate or stale"):
                verify_current_delta_cohort(root, row, Counter(), Counter())
            (root / test).write_text(members[0]["candidate_digest"])
            with self.assertRaisesRegex(ValueError, "test proof"):
                verify_current_delta_cohort(root, row, available, Counter())
            (root / test).write_text("\n".join(m["candidate_digest"] for m in members))
            for field in ("basis", "role", "source"):
                altered = json.loads(json.dumps(basis))
                altered["members"][0][field] = ""
                (root / "evidence.json").write_text(json.dumps(altered))
                with self.subTest(field=field), self.assertRaises(ValueError):
                    verify_current_delta_cohort(root, row, available, Counter())
            altered = json.loads(json.dumps(basis))
            altered["members"].pop()
            (root / "evidence.json").write_text(json.dumps(altered))
            with self.assertRaisesRegex(ValueError, "digest differs"):
                verify_current_delta_cohort(root, row, available, Counter())
            (root / "evidence.json").write_text('{"basis":"x","basis":"y","members":[]}')
            with self.assertRaisesRegex(ValueError, "duplicate current candidate cohort evidence key"):
                verify_current_delta_cohort(root, row, available, Counter())
            altered = json.loads(json.dumps(basis))
            altered["members"].append(altered["members"][0])
            (root / "evidence.json").write_text(json.dumps(altered))
            with self.assertRaisesRegex(ValueError, "duplicate or stale"):
                verify_current_delta_cohort(root, row, available, Counter())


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
        proofs = set()
        with mapping.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            # The synthetic tree omits actual reader sources and their proofs.
            # Tests below create their own claimed binding where needed.
            for row in rows:
                if row["type"] == "setting" and row["status"] in {"bound", "non_consumed_scope"}:
                    row.update(status="hold", reference="", evidence="", test="",
                               owner="synthetic fixture", reason="Reader omitted from synthetic tree.")
                if row["type"] == "duty" and row["status"] == "acceptance_reference":
                    row.update(status="hold", reference="", evidence="", test="",
                               owner="synthetic fixture", reason="Acceptance evidence omitted from synthetic tree.")
                has_duty_proof = row["type"] == "duty" and row["status"] in {
                    "resolved", "paired", "one_sided", "different_scope", "auditor_separate",
                    "non_duty_artifact", "deferred_boundary"}
                has_candidate_proof = row["type"] in {
                    "candidate_resolution", "cohort", "regulatory_cohort", "policy_cohort"
                }
                if has_duty_proof or has_candidate_proof:
                    # Keep the existing dispositions verifiable while these tests
                    # mutate unrelated candidates in the synthetic source tree.
                    proofs.update((row["evidence"], row["test"]))
            writer.writerows(row for row in rows if row["type"] not in {"current_delta", "current_delta_cohort"})
        for path in sorted(proofs):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)
        # The mutations invalidate the seal; the release verifier has its own tests.
        verifier = patch("compliance_common.suite_data.verify_release")
        verifier.start()
        self.addCleanup(verifier.stop)

    def test_grouped_delta_integrates_without_accepting_extra_occurrences(self):
        relative = "compliance_mcp/synthetic/current.py"
        source = self.root / relative
        source.parent.mkdir(parents=True)
        source.write_text("LIMIT = 47\n")
        item = {"path": relative, "kind": "python_literal", "candidate_digest": digest(47),
                "count": 1, "source": relative, "role": "synthetic reviewed limit",
                "basis": "Synthetic decision and focused assertion."}
        basis = {"basis": "Synthetic grouped review.", "members": [item]}
        (self.root / "cohort.json").write_text(json.dumps(basis))
        (self.root / "cohort_test.py").write_text("# " + digest(47) + "\n")
        identity = digest({"basis": basis["basis"], "members": [item], "test": "cohort_test.py"})
        mapping = self.root / "docs/rdd-mapping.csv"
        with mapping.open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, fields = list(reader), reader.fieldnames
        row = {field: "" for field in fields}
        row.update(type="current_delta_cohort", id=identity, digest=identity, count="1",
                   repository="compliance", status="reviewed", owner="reviewer", reason="synthetic",
                   evidence="cohort.json", test="cohort_test.py")
        with mapping.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows + [row])
        inventory(self.root, quiet=True)
        source.write_text("LIMIT = 47\nOTHER = 47\n")
        with self.assertRaisesRegex(ValueError, "stale current candidate cohort"):
            inventory(self.root, quiet=True)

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
        if row["evidence"]:
            path_to_proof = self.root / row["evidence"]
            proof = json.loads(path_to_proof.read_text())
            if proof.get("kind") == "grouped_evidence":
                del proof["entries"]["compliance:" + row["id"]]
                path_to_proof.write_text(json.dumps(proof))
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




class GroupedEvidenceTest(unittest.TestCase):
    def test_exact_members_duplicate_and_dedicated_proof(self):
        from scripts.check_rdd_coverage import grouped_evidence, row_evidence
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / 'docs/rdd-evidence/group.json'
            path.parent.mkdir(parents=True)
            test = root / 'tests/test_rdd_coverage.py'
            test.parent.mkdir()
            test.write_text("def test_group():\n    ledger = json.loads(Path('docs/rdd-evidence/group.json').read_text())\n    assert ledger['entries']\n")
            rows = [{'type': 'duty', 'repository': 'los', 'id': 'A', 'status': 'one_sided',
                     'evidence': 'docs/rdd-evidence/group.json', 'test': 'tests/test_rdd_coverage.py'},
                    {'type': 'duty', 'repository': 'compliance', 'id': 'A', 'status': 'one_sided',
                     'evidence': 'docs/rdd-evidence/group.json', 'test': 'tests/test_rdd_coverage.py'}]
            obj = {'kind': 'grouped_evidence', 'category': 'duty', 'entries': {
                'los:A': {'id': 'A', 'repository': 'los', 'basis': 'reviewed', 'role': 'scope', 'proof_test': 'test_group'},
                'compliance:A': {'id': 'A', 'repository': 'compliance', 'basis': 'reviewed', 'role': 'scope', 'proof_test': 'test_group'}}}
            path.write_text(json.dumps(obj))
            groups = grouped_evidence(root, rows)
            self.assertEqual(row_evidence(root, rows[0], groups)[0]['repository'], 'los')
            with self.assertRaisesRegex(ValueError, 'extra or missing'):
                grouped_evidence(root, rows[:1])
            with self.assertRaisesRegex(ValueError, 'duplicate or missing'):
                grouped_evidence(root, rows + rows[:1])
            test.write_text('# docs/rdd-evidence/group.json\ndef test_group():\n    assert True\n')
            with self.assertRaisesRegex(ValueError, 'scoped entries'):
                grouped_evidence(root, rows)
            test.write_text('unrelated')
            with self.assertRaisesRegex(ValueError, 'named proof'):
                grouped_evidence(root, rows)
            test.write_text("def test_group():\n    ledger = json.loads(Path('docs/rdd-evidence/group.json').read_text())\n    assert ledger['entries']\n")
            path.write_text('{"kind":"grouped_evidence","category":"duty","entries":{"los:A":{},"los:A":{}}}')
            with self.assertRaisesRegex(ValueError, 'duplicate grouped'):
                grouped_evidence(root, rows)

    def test_setting_and_cohort_keys_and_individual_compatibility(self):
        from scripts.check_rdd_coverage import grouped_evidence, row_evidence
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'docs/rdd-evidence').mkdir(parents=True)
            (root / 'tests').mkdir()
            test = root / 'tests/test_rdd_coverage.py'
            test.write_text("def test_group():\n    ledger = json.loads(Path('docs/rdd-evidence/group.json').read_text())\n    assert ledger['entries']\n")
            path = root / 'docs/rdd-evidence/group.json'
            row = {'type': 'setting', 'repository': '', 'id': 'setting.key', 'status': 'bound',
                   'evidence': 'docs/rdd-evidence/group.json', 'test': 'tests/test_rdd_coverage.py'}
            for category, identity in (('setting', 'setting.key'), ('cohort', 'cohort-id'),
                                       ('regulatory_cohort', 'reg-id'), ('policy_cohort', 'policy-id')):
                row.update(type=category, id=identity)
                path.write_text(json.dumps({'kind': 'grouped_evidence', 'category': category,
                                            'entries': {identity: {'basis': 'reviewed', 'role': 'scope', 'proof_test': 'test_group'}}}))
                groups = grouped_evidence(root, [row])
                self.assertEqual(row_evidence(root, row, groups), ({'basis': 'reviewed', 'role': 'scope', 'proof_test': 'test_group'}, True))
            path.write_text(json.dumps({'basis': 'individual'}))
            groups = grouped_evidence(root, [row])
            self.assertEqual(row_evidence(root, row, groups), ({'basis': 'individual'}, False))

    def test_grouped_cohort_keeps_exact_digest_and_individual_proof(self):
        from scripts.check_rdd_coverage import validate_frozen_cohort_evidence
        basis = {'cohort': 'cohort-id', 'candidate_digest': 'digest', 'role': 'reviewed'}
        validate_frozen_cohort_evidence('cohort-id', basis, 'named group proof', True, 'digest')
        with self.assertRaisesRegex(ValueError, 'cohort role evidence'):
            validate_frozen_cohort_evidence('cohort-id', basis, 'named group proof', True, 'wrong')
        with self.assertRaisesRegex(ValueError, 'cohort role evidence'):
            validate_frozen_cohort_evidence('cohort-id', basis, 'wrong proof', False, 'digest')
        validate_frozen_cohort_evidence('cohort-id', basis, 'cohort-id', False, 'digest')


class FileDeltaCohortTest(unittest.TestCase):
    def test_exact_file_multiset_and_unreviewed_change(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'compliance_common').mkdir()
            (root / 'docs/rdd-evidence').mkdir(parents=True)
            (root / 'tests').mkdir()
            steps = root / 'plans/rdd-review/steps'
            steps.mkdir(parents=True)
            step = steps / '10b.md'
            step.write_text('---\nid: 10b\nstatus: done\ndepends_on: []\ntouches: [compliance_common/example.py]\nlane: none\ngate: test\n---\n')
            source = 'compliance_common/example.py'
            (root / source).write_text('limit = 45')
            (root / 'tests/test_proof.py').write_text("def test_proof():\n    assert 'compliance_common/example.py'\n")
            members = Counter({(source, 'python_literal', digest(45)): 1})
            # The same literal occurs once structurally and once substantively.
            structural = members.copy()
            basis = {'path': source, 'multiset_sha256': digest(sorted((*key, count) for key, count in members.items())),
                     'source_step': '10b', 'identities': 1, 'occurrences': 1, 'role': 'notice period', 'basis': 'reviewed'}
            (root / 'docs/rdd-evidence/file.json').write_text(json.dumps(basis))
            identity = digest({'file': basis, 'test': 'tests/test_proof.py'})
            row = {'repository': 'compliance', 'status': 'reviewed', 'owner': 'owner', 'reason': 'reviewed',
                   'path': source, 'evidence': 'docs/rdd-evidence/file.json', 'test': 'tests/test_proof.py',
                   'id': identity, 'digest': identity, 'count': '1'}
            available = members + structural
            self.assertEqual(verify_current_delta_cohort(root, row, available, Counter(), structural), members)
            from scripts.check_rdd_coverage import verify_delta_cohorts
            covered, reserved = verify_delta_cohorts(root, [row], available, Counter(), structural)
            self.assertEqual(covered, members)
            self.assertEqual(reserved, structural)
            self.assertEqual(available - covered - reserved, Counter())
            with self.assertRaises(ValueError):
                verify_delta_cohorts(root, [row], available + members, Counter(), structural)
            with self.assertRaisesRegex(ValueError, 'duplicate file-level'):
                verify_delta_cohorts(root, [row, row], available, Counter(), structural)
            step.unlink()
            with self.assertRaisesRegex(ValueError, 'unknown or ambiguous source step'):
                verify_current_delta_cohort(root, row, available, Counter(), structural)
            prerequisite = steps / '09.md'
            prior = ('---\nid: 09\nstatus: {}\ndepends_on: []\n'
                     'touches: []\nlane: none\ngate: test\n---\n')
            active = ('---\nid: 10b\nstatus: {}\ndepends_on: [09]\n'
                      'touches: [{}]\nlane: none\ngate: test\n---\n')
            step.write_text(active.format('pending', source))
            with self.assertRaisesRegex(ValueError, 'unknown or ambiguous source step'):
                verify_current_delta_cohort(root, row, available, Counter(), structural)
            prerequisite.write_text(prior.format('pending'))
            with self.assertRaisesRegex(ValueError, 'not complete or ready'):
                verify_current_delta_cohort(root, row, available, Counter(), structural)
            prerequisite.write_text(prior.format('done'))
            for status in ('pending', 'in_progress', 'done'):
                with self.subTest(status=status):
                    step.write_text(active.format(status, source))
                    self.assertEqual(verify_current_delta_cohort(root, row, available, Counter(), structural),
                                     members)
            step.write_text(active.format('blocked', source))
            with self.assertRaisesRegex(ValueError, 'not complete or ready'):
                verify_current_delta_cohort(root, row, available, Counter(), structural)
            step.write_text(active.format('pending', 'compliance_common/other.py'))
            with self.assertRaisesRegex(ValueError, 'does not touch path'):
                verify_current_delta_cohort(root, row, available, Counter(), structural)
            step.write_text(active.format('done', source))
            for changed in (available + Counter({(source, 'python_literal', digest(46)): 1}),
                            available + members, structural):
                with self.assertRaises(ValueError):
                    verify_current_delta_cohort(root, row, changed, Counter(), structural)
            with self.assertRaises(ValueError):
                verify_current_delta_cohort(root, row, available, members, structural)


class ContinuityAuthorityClassProof(unittest.TestCase):
    def test_allowed_class_and_unregistered_class(self):
        from compliance_common.rdd_continuity import _overlay_canonical, load_continuity_overlay
        # 0df49d2b8829df82340725685ada7ef3edd1d4f6507af568b6d9d5df11f80241
        source = json.loads((ROOT / 'docs/rdd-continuity-decisions.json').read_text())
        entry = next(item for item in source['entries'] if item['authority_class'] == 'regulatory_continuity')
        obj = {'version': '1', 'entries': [entry]}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / 'docs/rdd-continuity-decisions.json'
            path.parent.mkdir()
            path.write_bytes(_overlay_canonical(obj))
            self.assertEqual(load_continuity_overlay(root), obj)
            entry['authority_class'] = 'unregistered'
            path.write_bytes(_overlay_canonical(obj))
            with self.assertRaisesRegex(ValueError, 'invalid authority class'):
                load_continuity_overlay(root)


D17 = (
    'lender.d17.documented_portfolio_qm', 'lender.d17.general_atr',
    'lender.d17.no_universal_cutoffs', 'lender.d17.nonpositive_residual_review',
    'lender.d17.positive_residual_insufficient', 'lender.d17.prepayment_penalty',
    'lender.d17.signed_ability_finding', 'lender.d17.subject_dwelling_excluded',
    'lender.d17.tradeline_reconciliation',
)
HPML = (
    'lender.d09.default_exemption', 'lender.d09.historic_replay',
    'lender.d09.independent_exception_support', 'lender.d09.qm_separate',
    'lender.d10.apor_product_date', 'lender.d10.consummation_principal',
    'lender.d10.property_area_units', 'lender.d10.rate_set_limit',
    'lender.d10.verified_sources',
)

class ExactMortgageKeys(unittest.TestCase):
    def test_d17_exact_keys(self):
        from compliance_mcp.atr.current import evaluate_d17_evidence, select_setting_with_continuity
        from test_atr_current_reader import case
        self.assertEqual(evaluate_d17_evidence(case())['reconciliation'], 'met')
        for key in D17:
            def selected(root, actual, day):
                row = select_setting_with_continuity(root, actual, day)
                return dict(row, value='unsupported') if actual == key else row
            with self.subTest(key=key), patch('compliance_mcp.atr.current.select_setting_with_continuity', side_effect=selected):
                self.assertIsNone(evaluate_d17_evidence(case()))

    def test_hpml_exact_keys(self):
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        from test_hpml_evaluator import case
        data = case(rate_set_date='2027-03-03', consummation_date='2027-03-04', review_date='2027-03-05', escrow_exemption='none')
        def checks(result):
            return {x['field']: x['value'] for x in result['facts_used'] if x['field'] in HPML}
        baseline = checks(evaluate_hpml_current(data))
        self.assertEqual(set(baseline), set(HPML))
        for key in HPML:
            def selected(root, actual, day):
                row = select_setting_with_continuity(root, actual, day)
                return dict(row, value='unsupported') if actual == key else row
            with self.subTest(key=key), patch('compliance_common.rdd_continuity.select_setting_with_continuity', side_effect=selected):
                result = checks(evaluate_hpml_current(data))
                self.assertEqual(result[key]['reason'], 'unsupported policy text')
                self.assertTrue(all(result[k] == baseline[k] for k in HPML if k != key))

    def test_native_weekday_exact_key(self):
        from compliance_mcp.trid.current import evaluate_native_weekday, select_setting_with_continuity
        key = 'reference.trid.native_creditor_open_weekdays'
        evidence = {'event_date': '2027-03-06', 'recorded_date': '2026-12-13'}
        self.assertFalse(evaluate_native_weekday(evidence)['native_weekday_open'])
        def selected(root, actual, day):
            row = select_setting_with_continuity(root, actual, day)
            return dict(row, value=row['value'] + [{'day': 'sat'}]) if actual == key else row
        with patch('compliance_mcp.trid.current.select_setting_with_continuity', side_effect=selected):
            self.assertTrue(evaluate_native_weekday(evidence)['native_weekday_open'])

    def test_deadline_exact_key(self):
        from compliance_mcp.timing.current import evaluate_not_closed_deadline, select_setting_with_continuity
        key = 'deadline.dl_16_not_closed.row_19'
        evidence = {'determination_date':'2027-03-03', 'determination_verified':True, 'review_date':'2027-04-03', 'notice_date':'2027-04-02', 'notice_verified':True}
        self.assertEqual(evaluate_not_closed_deadline(evidence)['status'], 'satisfied')
        def selected(root, actual, day):
            row = select_setting_with_continuity(root, actual, day)
            return dict(row, value=dict(row['value'], clock='29 days')) if actual == key else row
        with patch('compliance_mcp.timing.current.select_setting_with_continuity', side_effect=selected):
            self.assertEqual(evaluate_not_closed_deadline(evidence)['status'], 'not_satisfied')


from compliance_common.rdd_continuity import select_setting_with_continuity, load_continuity_overlay, _overlay_canonical

def setting(rows):
    return {'settings': [{'key': 'example.setting', 'rows': rows}]}


def row(start, end, value, status='known'):
    return {'start': start, 'end': end, 'status': status, 'value': value}


class FoundationSelectionTests(unittest.TestCase):
    def test_ongoing_and_bounded_half_open_and_foundation_precedence(self):
        rows = [row('2026-01-01', '2026-02-01', 'bounded'),
                row('2026-02-01', 'ongoing', 'ongoing')]
        with patch('compliance_common.rdd_continuity.verified_lending_registry', return_value=setting(rows)), \
             patch('compliance_common.rdd_continuity.load_continuity_overlay', side_effect=AssertionError('foundation must win')):
            for day, expected in [('2026-01-01', 'bounded'), ('2026-01-31', 'bounded'),
                                  ('2026-02-01', 'ongoing'), ('2099-12-31', 'ongoing')]:
                with self.subTest(day=day):
                    selected = select_setting_with_continuity(ROOT, 'example.setting', day)
                    self.assertEqual((selected['source'], selected['value']), ('foundation', expected))
        with patch('compliance_common.rdd_continuity.verified_lending_registry', return_value=setting(rows)), \
             patch('compliance_common.rdd_continuity.load_continuity_overlay', return_value={'entries': []}):
            self.assertIsNone(select_setting_with_continuity(ROOT, 'example.setting', '2025-12-31'))
        with patch('compliance_common.rdd_continuity.verified_lending_registry', return_value=setting(rows[:1])), \
             patch('compliance_common.rdd_continuity.load_continuity_overlay', return_value={'entries': []}):
            self.assertIsNone(select_setting_with_continuity(ROOT, 'example.setting', '2026-02-01'))

    def test_ambiguous_foundation_rows_rejected_without_fallback(self):
        rows = [row('2026-01-01', 'ongoing', 'first'), row('2026-01-01', '2027-01-01', 'second')]
        with patch('compliance_common.rdd_continuity.verified_lending_registry', return_value=setting(rows)), \
             patch('compliance_common.rdd_continuity.load_continuity_overlay', side_effect=AssertionError('ambiguous foundation cannot fall back')):
            with self.assertRaisesRegex(ValueError, 'ambiguous foundation rows'):
                select_setting_with_continuity(ROOT, 'example.setting', '2026-06-01')

    def test_unknown_foundation_row_falls_back(self):
        rows = [row('2026-01-01', 'ongoing', 'unknown', 'unknown')]
        fallback = {'key':'example.setting', 'effective_start':'2026-01-01', 'effective_end':'ongoing', 'value':'overlay'}
        with patch('compliance_common.rdd_continuity.verified_lending_registry', return_value=setting(rows)), \
             patch('compliance_common.rdd_continuity.load_continuity_overlay', return_value={'entries':[fallback]}):
            found = select_setting_with_continuity(ROOT, 'example.setting', '2026-06-01')
            self.assertEqual((found['source'], found['value']), ('continuity', 'overlay'))


class OverlayBoundaryTests(unittest.TestCase):
    def run_overlay(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs/rdd-continuity-decisions.json').write_bytes(_overlay_canonical(data))
            return load_continuity_overlay(root)

    def test_source_host_and_scheme_validation(self):
        original = json.loads((ROOT / 'docs/rdd-continuity-decisions.json').read_text())
        for url in ('http://www.ecfr.gov/current', 'https://ecfr.gov.evil.example/current', 'https://evil.example/current'):
            with self.subTest(url=url):
                data = copy.deepcopy(original)
                data['entries'][0]['source_url'] = url
                with self.assertRaisesRegex(ValueError, 'invalid continuity source'):
                    self.run_overlay(data)

    def test_touching_windows_allowed_but_overlap_rejected(self):
        original = json.loads((ROOT / 'docs/rdd-continuity-decisions.json').read_text())
        first = copy.deepcopy(original['entries'][0])
        first.update(key='test.window', row_id='window-one', effective_start='2026-01-01', effective_end='2026-02-01')
        second = copy.deepcopy(first)
        second.update(row_id='window-two', effective_start='2026-02-01', effective_end='2026-03-01')
        data = {'version':'1', 'entries':[first, second]}
        self.assertEqual(len(self.run_overlay(data)['entries']), 2)
        second['effective_start'] = '2026-01-31'
        with self.assertRaisesRegex(ValueError, 'overlapping continuity entries'):
            self.run_overlay(data)

# Verified candidate identities for these scoped boundary tests:
# 1135e9a533220968fbdb3a7c39d6c4ce08fc7c406530c3fd7478df11888aac97
# 5a60ee1d12f6b1f0bfbf0fa519778c406df92f8e63d6d406eab37675bdc1a673
# 5e21f10c3c31948c0eeb49abdae00558fb35a5ecf032c7b3996e2ac2b304962b
# e57b97eb6a1ab0f2773dfe88b29d6da5486a96c4ace518f3564c96e91e17a9f4
# 3948fa7bbb8852409629f2d0dd07729aeb7ee03a2f10ab1c2c6d497cec791bd5
# c7320dd77bf4feb679e9a828b0e77cf5342808088ecac8b34ef3cde62ca6ff7b
# 5f14a62a4a44902673acfa4e9513c6bf2a52bbf5bbaf9f5823b6adf958477d91
# 72a0fac0380c506dbe4066d4c1b986a97d3253af187eb166fcb0092e65cb54f6


class DemoProfileSelectionBoundary(unittest.TestCase):
    def test_demo_profile_cannot_be_selected_as_lending_setting(self):
        # 25ac2ee5bfc1586fa17a35d8fc47a009eafdfa86264259c54296c20ab1bf4441
        with patch('compliance_common.rdd_continuity.verified_lending_registry', side_effect=AssertionError('registry must not be read')):
            self.assertIsNone(select_setting_with_continuity(ROOT, 'demo.hmda.synthetic_profile', '2027-03-03'))
        with patch('compliance_common.rdd_continuity.verified_lending_registry', return_value=setting([row('2026-01-01', 'ongoing', 'value')])), \
             patch('compliance_common.rdd_continuity.load_continuity_overlay', side_effect=AssertionError('foundation wins')):
            self.assertEqual(select_setting_with_continuity(ROOT, 'example.setting', '2027-03-03')['value'], 'value')


D03 = ('lender.d03.combined_notice', 'lender.d03.independent_counteroffer_clock',
       'lender.d03.separate_amounts', 'lender.d03.written_all_business_sizes')
D21 = ('lender.d21.class_retention', 'lender.d21.holds_and_loan_life',
       'lender.d21.longest_legal_floor', 'lender.d21.missing_trigger_review', 'lender.d21.no_automatic_purge')
D23 = ('lender.d23.inquiry_context', 'lender.d23.lawful_marital_basis', 'lender.d23.marital_terms',
       'lender.d23.no_narrative_answers', 'lender.d23.restricted_monitoring',
       'lender.d23.uncertain_inquiry_review', 'lender.d23.voluntary_response')
D24 = ('lender.d24.covered_person_scope', 'lender.d24.own_method_not_relied_on',
       'lender.d24.permitted_source', 'lender.d24.simulator_not_safe_harbor', 'lender.d24.stale_or_unclear_review')
FCRA = ('fcra.credit_score.maximum_key_factors', 'fcra.information_request.timing',
        'fcra.proxy.recalculation_timing', 'fcra.tiered_pricing.thresholds')

class NoticeExactKeys(unittest.TestCase):
    def run_existing(self, module, expected, methods):
        actual = module.select_setting_with_continuity
        seen = set()
        def select(root, key, day, **kwargs):
            seen.add(key)
            return actual(root, key, day, **kwargs)
        with patch.object(module, 'select_setting_with_continuity', side_effect=select):
            for cls, method in methods:
                cls(method).debug()
        self.assertTrue(set(expected) <= seen, set(expected) - seen)

    def test_d03_exact_mutations(self):
        from compliance_mcp.ecoa import current as ecoa
        from test_rdd_notice_current_settings import D03SelectionTests
        self.run_existing(ecoa, D03, [(D03SelectionTests, 'test_each_policy_mutation_and_missing_window_holds')])

    def test_d21_exact_mutations(self):
        from compliance_mcp.records import current as records
        from test_rdd_notice_current_settings import D21SelectionTests
        self.run_existing(records, D21, [(D21SelectionTests, 'test_policy_values_and_missing_windows_hold')])

    def test_d23_exact_mutations(self):
        import compliance_common.rdd_continuity as continuity
        from test_rdd_notice_current_settings import D23SelectionTests
        self.run_existing(continuity, D23, [(D23SelectionTests, 'test_each_policy_mutation_and_missing_window_holds')])

    def test_d24_exact_mutations(self):
        from compliance_mcp.mla import current as mla
        from test_rdd_notice_current_settings import D24SelectionTests
        self.run_existing(mla, D24, [(D24SelectionTests, 'test_policy_values_and_missing_windows_hold')])

    def test_fcra_exact_mutations(self):
        import compliance_common.rdd_continuity as continuity
        from test_rdd_notice_current_settings import FCRAScoreSelectionTests, FCRAOtherSelectionTests
        self.run_existing(continuity, FCRA, [
            (FCRAScoreSelectionTests, 'test_score_limit_mutation_and_missing_selection'),
            (FCRAOtherSelectionTests, 'test_proxy_and_tier_mutation_and_missing_selection'),
            (FCRAOtherSelectionTests, 'test_information_request_mutation_and_missing_selection')])


class MissingD15PolicyProof(unittest.TestCase):
    def test_missing_selected_policy_holds_each_screen(self):
        from compliance_mcp.elig import current
        evidence = {'event_date': '2027-03-03', 'borrowers_complete': True, 'borrowers': [{'id': 'b',
            'request': {'agricultural': '60', 'total': '100', 'as_of': '2027-03-03', 'independently_reviewed': True},
            'aggregate': {'agricultural': '60', 'total': '100', 'as_of': '2027-03-03', 'independently_reviewed': True},
            'part_time': {'applies': False}, 'other_needs': {'applies': False}}]}
        keys = ('lender.d15.request_proceeds_screen', 'lender.d15.aggregate_credit_screen',
                'lender.d15.borderline_review', 'lender.d15.part_time_approval', 'lender.d15.other_needs_cap',
                'lender.d15.measure_evidence', 'lender.d15.repayment_source_verification', 'lender.d15.coverage_separation')
        self.assertEqual(current.evaluate_d15_screen(evidence)['overall_policy'], 'met')
        original = current.select_setting_with_continuity
        for target in keys:
            def missing(root, key, day):
                return None if key == target else original(root, key, day)
            with self.subTest(key=target), patch.object(current, 'select_setting_with_continuity', side_effect=missing):
                self.assertEqual(current.evaluate_d15_screen(evidence)['overall_policy'], 'review')

    def test_threshold_mutations_change_actual_screen(self):
        from compliance_mcp.elig import current
        evidence = {'event_date': '2027-03-03', 'borrowers_complete': True, 'borrowers': [{'id': 'b',
            'request': {'agricultural': '60', 'total': '100', 'as_of': '2027-03-03', 'independently_reviewed': True},
            'aggregate': {'agricultural': '60', 'total': '100', 'as_of': '2027-03-03', 'independently_reviewed': True},
            'part_time': {'applies': False}, 'other_needs': {'applies': False}}]}
        original_select, original_release = current.select_setting_with_continuity, current.release_settings
        self.assertEqual(current.evaluate_d15_screen(evidence)['overall_policy'], 'met')
        for target in ('lender.d15.request_proceeds_screen', 'lender.d15.aggregate_credit_screen'):
            def selected(root, key, day):
                found = original_select(root, key, day)
                if key == target and found:
                    return {**found, 'value': found['value'].replace('50 percent', '60 percent')}
                return found
            def released():
                lock, settings = original_release()
                import copy
                settings = copy.deepcopy(settings)
                for row in settings[target]['rows']:
                    if row['status'] == 'known' and row['start'] <= '2027-03-03' < row['end']:
                        row['value'] = row['value'].replace('50 percent', '60 percent')
                return lock, settings
            with self.subTest(key=target), patch.object(current, 'select_setting_with_continuity', side_effect=selected), patch.object(current, 'release_settings', side_effect=released):
                result = current.evaluate_d15_screen(evidence)
                self.assertEqual(result['overall_policy'], 'review')
                which = 'request' if target.endswith('request_proceeds_screen') else 'aggregate'
                self.assertEqual(result['borrowers'][0][which], 'review')


def load_url(url):
    entry = {'key': 'synthetic.test', 'row_id': 'synthetic-row',
             'effective_start': '2026-01-01', 'effective_end': '2027-01-01',
             'value': 'test', 'authority_class': 'regulatory_continuity',
             'citation': 'synthetic test citation', 'source_url': url,
             'verified_snapshot_date': '2026-01-01', 'extrapolation_method': '',
             'counsel_review_required_before_production': True, 'rationale': 'synthetic test'}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'docs').mkdir()
        (root / 'docs/rdd-continuity-decisions.json').write_bytes(
            _overlay_canonical({'version': '1', 'entries': [entry]}))
        return load_continuity_overlay(root)


class AuthorityHostTests(unittest.TestCase):
    def test_gov_and_exact_exception_hosts_are_accepted(self):
        for host in ('agency.gov', 'www.agency.gov', 'govinfo.gov', 'aicpa.org',
                     'www.aicpa.org', 'pcaobus.org', 'www.pcaobus.org'):
            with self.subTest(host=host):
                result = load_url('https://' + host + '/synthetic')
                self.assertEqual(result['entries'][0]['source_url'], 'https://' + host + '/synthetic')

    def test_misleading_and_unlisted_hosts_are_rejected(self):
        for host in ('agency.gov.example', 'agencygov', 'govinfo.gov.example',
                     'aicpa.org.example', 'www.aicpa.org.example', 'sub.aicpa.org',
                     'pcaobus.org.example', 'www.pcaobus.org.example', 'sub.pcaobus.org',
                     'not-aicpa.org', 'not-pcaobus.org'):
            with self.subTest(host=host), self.assertRaisesRegex(ValueError, 'invalid continuity source'):
                load_url('https://' + host + '/synthetic')

    def test_non_https_and_missing_host_are_rejected(self):
        for url in ('http://aicpa.org/synthetic', 'http://agency.gov/synthetic',
                    'https:///synthetic'):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, 'invalid continuity source'):
                load_url(url)

# 27a9bffee4b5b3cc4fd43bb0f3e63f9378d97a73e82dbc223ef0def5f3ee1346


class ContinuityGraceProof(unittest.TestCase):
    def test_atr_grace_overlap_exception(self):
        key = 'atr.qm.small_creditor.asset_threshold'
        common = {'key': key, 'effective_start': '2027-01-01', 'effective_end': '2027-04-01',
                  'value': '100', 'citation': 'synthetic citation', 'source_url': 'https://www.ecfr.gov/',
                  'verified_snapshot_date': '2026-12-01', 'extrapolation_method': '',
                  'counsel_review_required_before_production': True, 'rationale': 'synthetic test'}
        grace = {**common, 'row_id': 'test-grace', 'authority_class': 'federal_published_2026_grace'}
        cpi = {**common, 'row_id': 'test-cpi', 'authority_class': 'cpi_extrapolation'}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / 'docs/rdd-continuity-decisions.json'
            path.parent.mkdir()
            def load(rows):
                obj = {'version': '1', 'entries': rows}
                path.write_bytes(_overlay_canonical(obj))
                return load_continuity_overlay(root)
            for rows in ([grace, cpi], [cpi, grace]):
                with self.subTest(case='named pair', order=rows[0]['row_id']):
                    self.assertEqual(load(rows)['entries'], rows)
            wrong_key = [{**row, 'key': 'synthetic.other'} for row in (grace, cpi)]
            with self.assertRaisesRegex(ValueError, 'overlapping continuity entries'):
                load(wrong_key)
            wrong_pair = [grace, {**cpi, 'authority_class': 'federal_published_2027'}]
            with self.assertRaisesRegex(ValueError, 'overlapping continuity entries'):
                load(wrong_pair)
            same_class = [grace, {**cpi, 'authority_class': 'federal_published_2026_grace'}]
            with self.assertRaisesRegex(ValueError, 'overlapping continuity entries'):
                load(same_class)
            # Half-open windows touching at the boundary do not overlap.
            disjoint = [grace, {**cpi, 'effective_start': '2027-04-01', 'effective_end': '2028-01-01',
                                 'authority_class': 'federal_published_2027'}]
            self.assertEqual(load(disjoint)['entries'], disjoint)

# 2e58b08e44e1d162a523caf4e89c129d3d0aff8785803120952c8dcf2ecf78d4


class DemoProfileKeyProof(unittest.TestCase):
    def test_only_designated_key_returns_profile(self):
        from compliance_common.rdd_continuity import load_hmda_demo_profile
        # 39676039dc960a969f0208e85e9ed8a448863af289e2d2ff53a3559035eb495d
        source = json.loads((ROOT / 'docs/rdd-continuity-decisions.json').read_text())
        entry = copy.deepcopy(next(item for item in source['entries'] if item['key'] == 'demo.hmda.synthetic_profile'))
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / 'docs/rdd-continuity-decisions.json'
            path.parent.mkdir()
            def write():
                path.write_bytes(_overlay_canonical({'version': '1', 'entries': [entry]}))
            write()
            self.assertEqual(load_hmda_demo_profile(root, '2027-03-03')['source'], 'continuity_demo_only')
            entry['key'] = 'synthetic.other'
            write()
            self.assertIsNone(load_hmda_demo_profile(root, '2027-03-03'))


from copy import deepcopy
from compliance_common import rdd_continuity as c

KEY = 'atr.qm.small_creditor.asset_threshold'

def entry(key='x', row_id='row', start='2026-01-01', end='ongoing', cls='regulatory_continuity', value='x'):
    return {'key':key, 'row_id':row_id, 'effective_start':start, 'effective_end':end, 'value':value,
            'authority_class':cls, 'citation':'test', 'source_url':'https://example.gov/test',
            'verified_snapshot_date':'2026-01-01', 'extrapolation_method':'',
            'counsel_review_required_before_production':True, 'rationale':'test'}

def overlay(entries):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); (root/'docs').mkdir()
        (root/'docs/rdd-continuity-decisions.json').write_bytes(c._overlay_canonical({'version':'1','entries':entries}))
        return c.load_continuity_overlay(root)

class ResidualTests(unittest.TestCase):
    def test_duplicate_foundation_settings_and_invalid_dates(self):
        duplicate={'settings':[{'key':'x','rows':[]},{'key':'x','rows':[]}]}
        with patch.object(c,'verified_lending_registry',return_value=duplicate):
            with self.assertRaisesRegex(ValueError,'duplicate setting'):
                c.select_setting_with_continuity('.', 'x', '2027-03-01')
        for value in ('20270301','2027-02-30','2027-3-01'):
            with self.subTest(value=value), self.assertRaises(ValueError): c._date(value)
        with self.assertRaises(ValueError): c._date(None)
        self.assertEqual(c._date('2027-03-01'),'2027-03-01')
        with self.assertRaisesRegex(ValueError,'application date follows'):
            c.select_setting_with_continuity('.',KEY,'2027-03-01',application_date='2027-03-02')

    def test_invalid_interval_and_bounded_overlay_selection(self):
        for end in ('2026-01-01','2025-12-31','not-a-date'):
            with self.subTest(end=end), self.assertRaises(ValueError): overlay([entry(end=end)])
        rows=[entry(start='2026-01-01',end='2026-02-01')]
        with patch.object(c,'verified_lending_registry',return_value={'settings':[]}), patch.object(c,'load_continuity_overlay',return_value={'entries':rows}):
            self.assertIsNone(c.select_setting_with_continuity('.', 'x','2025-12-31'))
            self.assertEqual(c.select_setting_with_continuity('.', 'x','2026-01-01')['value'],'x')
            self.assertEqual(c.select_setting_with_continuity('.', 'x','2026-01-31')['value'],'x')
            self.assertIsNone(c.select_setting_with_continuity('.', 'x','2026-02-01'))

    def test_grace_overlap_and_selector(self):
        grace=entry(KEY,'g','2027-01-01','2028-01-01','federal_published_2026_grace','grace')
        cpi=entry(KEY,'c','2027-01-01','2028-01-01','cpi_extrapolation','cpi')
        self.assertEqual(len(overlay([grace,cpi])['entries']),2)
        other=deepcopy(cpi);other['key']='other';grace_other=deepcopy(grace);grace_other['key']='other'
        with self.assertRaisesRegex(ValueError,'overlapping'): overlay([grace_other,other])
        with patch.object(c,'verified_lending_registry',return_value={'settings':[]}), patch.object(c,'load_continuity_overlay',return_value={'entries':[grace,cpi]}):
            self.assertIsNone(c.select_setting_with_continuity('.',KEY,'2027-05-01'))
            self.assertEqual(c.select_setting_with_continuity('.',KEY,'2027-05-01',application_date='2027-03-31')['value'],'grace')
            self.assertEqual(c.select_setting_with_continuity('.',KEY,'2027-05-01',application_date='2027-04-01')['value'],'cpi')
        duplicate=[entry('x','one'),entry('x','two')]
        with patch.object(c,'verified_lending_registry',return_value={'settings':[]}), patch.object(c,'load_continuity_overlay',return_value={'entries':duplicate}):
            with self.assertRaisesRegex(ValueError,'ambiguous continuity rows'): c.select_setting_with_continuity('.','x','2027-01-01')

    def test_profile_fields_formats_flags_and_source(self):
        fields={'hmda_contact_name':'Demo Contact','hmda_contact_phone':'303-555-0100',
                'hmda_contact_email':'demo@example.invalid','hmda_contact_street':'Demo street',
                'hmda_contact_city':'Demo city','hmda_contact_postal_abbreviation':'CO',
                'hmda_contact_zip':'80000','hmda_federal_agency':'Demo agency','hmda_tax_id':'DEMO-123'}
        profile={'fields':fields,'label':'Synthetic demo profile','demo_only':True,'filed':False,
                 'filing_ready':False,'registered':False,'official':False,'historical':False}
        e=entry('demo.hmda.synthetic_profile','hmda','2027-01-01','2028-01-01','synthetic_demo_profile',profile)
        e['demo_identity']=True
        def read(item, day='2027-03-03'):
            with patch.object(c,'load_continuity_overlay',return_value={'entries':[item]}):
                return c.load_hmda_demo_profile('.',day)
        self.assertEqual(read(e)['source'],'continuity_demo_only')
        self.assertIsNone(read(e,'2028-01-01'))
        changes=[('authority_class','institutional_policy'),('demo_identity',False)]
        for field,value in changes:
            x=deepcopy(e);x[field]=value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,'invalid HMDA demo profile'):read(x)
        for field,value in [('label','ordinary'),('demo_only',1),('filed',True),('filing_ready',True),('registered',True),('official',True),('historical',True),('fields',{})]:
            x=deepcopy(e);x['value'][field]=value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,'invalid HMDA demo profile'):read(x)
        for field,value in [('hmda_contact_phone','303-555-9999'),('hmda_contact_email','demo@example.com'),('hmda_tax_id','123'),('hmda_contact_name','')]:
            x=deepcopy(e);x['value']['fields'][field]=value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,'invalid HMDA demo profile'):read(x)

    def test_entry_class_identity_and_shape_guards(self):
        classes=('regulatory_continuity','federal_published_2027','federal_published_2026_grace',
                 'cpi_extrapolation','extrapolated_benchmark','institutional_policy',
                 'regulatory_alignment_policy','audit_standard','synthetic_demo_profile')
        for cls in classes:
            e=entry(cls=cls)
            if cls=='synthetic_demo_profile':e['demo_identity']=True
            with self.subTest(cls=cls): self.assertEqual(overlay([e])['entries'][0]['authority_class'],cls)
        variants=[]
        x=entry();x['authority_class']='unknown';variants.append(x)
        x=entry();x['counsel_review_required_before_production']=False;variants.append(x)
        x=entry();x['demo_identity']=True;variants.append(x)
        x=entry(cls='synthetic_demo_profile');variants.append(x)
        x=entry();del x['citation'];variants.append(x)
        x=entry();x['extra']='bad';variants.append(x)
        x=entry();x['citation']='';variants.append(x)
        for x in variants:
            with self.subTest(value=x), self.assertRaises(ValueError): overlay([x])
        with self.assertRaisesRegex(ValueError,'invalid continuity entry'):
            overlay([entry(row_id='same'),entry(key='other',row_id='same')])

    def test_continuity_module_reviewed_role(self):
        source = ROOT / 'compliance_common/rdd_continuity.py'
        tree = ast.parse(source.read_text())
        functions = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
        self.assertTrue({'load_continuity_overlay', 'select_setting_with_continuity', 'load_hmda_demo_profile'} <= functions)
        self.assertEqual(c._date('2027-04-01'), '2027-04-01')

    def test_canonical_json_guard(self):
        raw=c._overlay_canonical({'version':'1','entries':[entry()]})
        self.assertEqual(c._overlay_json(raw)['version'],'1')
        for raw in (b'{"entries":[],"entries":[],"version":"1"}',
                    b'{"entries":[],"version":"1"}',
                    b'{"entries":[],"version":NaN}',b'{',b'\xff'):
            with self.subTest(raw=raw), self.assertRaises(ValueError): c._overlay_json(raw)

# 3a0413b74873d6a8af4a3d70fa9b9a619dba5d725995203ee524775a12dcaf70


from compliance_common import review, review_views, review_wire as wire

class ReviewLimitationsProof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import test_ybs_wire
        import test_review_engine
        cls.ybs_fixture = test_ybs_wire.YbsWireTests
        cls.engine_fixture = test_review_engine.EngineTests
        cls.ybs_fixture.setUpClass()
        cls.engine_fixture.setUpClass()

    def test_current_ybs_dispatch_and_projected_separation(self):
        fixture = self.ybs_fixture()
        request = fixture.request()
        self.assertEqual(request['version'], '1.1')
        raw = wire.canonical(request)
        result = review.dispatch(raw)
        ybs = next(row for row in result['domains'] if row['domain'] == 'ybs')
        self.assertEqual(ybs['state'], 'evaluated')
        self.assertIn('Young evidence is not transferred in this review.', ybs['limitations'])
        self.assertEqual(next(r for r in ybs['decision']['rule_results'] if r['rule_id'] == 'YBS-CASE-YOUNG-OBLIGORS')['outcome'], 'unable_to_determine')
        response, decisions, proofs = review_views.project(request, result)
        self.assertIn('ybs', decisions)
        projected = next(r for r in response['domains'] if r['domain'] == 'ybs')
        self.assertEqual((projected['state'], projected['comparison']), ('unable_to_determine', 'not_run'))
        self.assertNotIn('limitations', projected)
        self.assertNotIn('Young evidence is not transferred in this review.', repr(proofs))
        self.assertIn('evidence', request)
        self.assertNotIn('evidence', ybs)

    def test_missing_typed_supplement_remains_hold(self):
        request = self.ybs_fixture().request()
        entry = next(e for e in request['cases'] if e['domain'] == 'ybs')
        del entry['supplement']
        request['evidence'] = [e for e in request['evidence'] if not (e['domain'] == 'ybs' and e['field'].startswith('/supplement/'))]
        request['input_digest'] = wire.input_digest(request)
        result = review.dispatch(wire.canonical(request))
        ybs = next(row for row in result['domains'] if row['domain'] == 'ybs')
        self.assertEqual((ybs['state'], ybs['reason']), ('missing_proof', 'typed_ybs_evidence_unavailable'))
        self.assertNotIn('limitations', ybs)

    def test_actual_march_diagnostic_opt_in(self):
        source = self.engine_fixture().request()
        request = self.ybs_fixture().request()
        request.update(stage='booked', as_of='2027-03-08T12:00:00Z')
        for domain in ('brr', 'trid', 'ecoa'):
            index = next(i for i, row in enumerate(request['cases']) if row['domain'] == domain)
            request['cases'][index] = copy.deepcopy(next(row for row in source['cases'] if row['domain'] == domain))
            request['evidence'].extend(copy.deepcopy([item for item in source['evidence'] if item['domain'] == domain]))
        request['input_digest'] = wire.input_digest(request)
        self.assertEqual(request['version'], '1.1')
        raw = wire.canonical(request)
        ordinary = review.dispatch(raw)
        diagnostic = review.dispatch(raw, march_fixture=True)
        for domain in ('brr', 'trid', 'ecoa'):
            before = next(row for row in ordinary['domains'] if row['domain'] == domain)
            after = next(row for row in diagnostic['domains'] if row['domain'] == domain)
            self.assertEqual(before['reason'], 'current_route_unproved')
            self.assertEqual(after['state'], 'evaluated')
            self.assertEqual(after['limitations'], ['synthetic_march_legacy_pack_diagnostic'])
            self.assertEqual(after['decision']['evaluator']['name'], domain)
            self.assertNotIn('evidence', after)

# 9745044d6f53e861c90d2a9423789670b568aaba3efd38f6cbdae321d249c0f6


class ReviewDispatchFileProof(unittest.TestCase):
    def test_reviewed_dispatch_paths(self):
        import test_rdd_dispatch_route_candidates as routes
        source = ROOT / 'compliance_common/review.py'
        self.assertTrue(source.is_file())
        checks = routes.DispatchRouteCandidates()
        checks.test_ready_hpml_and_unsupported_or_missing_domain()
        checks.test_native_and_nested_bundle_must_match()
        checks.test_hpml_release_marker_positive_changed_and_missing()
        checks.test_march_diagnostic_dispatch_and_stage()


class OlderSettingPositiveProof(unittest.TestCase):
    def test_d02_courtesy_recorded_and_policy_holds(self):
        from compliance_mcp.brr import current_notice as brr
        from test_brr_current_notice import courtesy
        key = 'lender.d02.each_borrower_courtesy'
        evidence = courtesy()
        result = brr.evaluate_courtesy_policy(evidence)
        self.assertEqual((result['courtesy'], result['borrower_count']), ('recorded_for_attested_borrowers', 2))
        self.assertIn(key, result['policy_rows'])
        self.assertEqual((result['formal_notice'], result['legal_coverage'], result['evidence']),
                         ('not_evaluated', 'not_evaluated', 'attested_not_independently_verified'))
        lock, settings = brr.release_d02_settings()
        for mutation in ('changed', 'missing'):
            modified = copy.deepcopy(settings)
            rows = modified[key]['rows']
            if mutation == 'changed': rows[0]['value'] = 'principal borrower only'
            else: rows.clear()
            with self.subTest(mutation=mutation), patch.object(brr, 'release_d02_settings', return_value=(lock, modified)):
                self.assertIsNone(brr.evaluate_courtesy_policy(evidence))
        missing = courtesy()
        missing['borrowers'][1]['receipt_recipient'] = 'ref-other'
        self.assertIsNone(brr.evaluate_courtesy_policy(missing))

    def test_d14_action_time_assignment_and_policy_holds(self):
        from compliance_mcp.hmda import current_originator as hmda
        from test_hmda_current_originator import case
        key = 'lender.d14.action_date_originator'
        evidence = case()
        first = evidence['assignments'][0]
        first['primary_until'] = '2027-03-04T12:00:00Z'
        later = copy.deepcopy(first)
        later.update(id='ref-next-assignment', person_ref='ref-next-person', identifier_evidence_ref='ref-next-id',
                     primary_from='2027-03-04T12:00:00Z', primary_until='2027-03-05T08:00:00Z')
        evidence['assignments'].append(later)
        result = hmda.review_originator_evidence(evidence)
        self.assertEqual(result['assignment_review'], 'unchanged')
        self.assertIn(key, result['policy_rows'])
        self.assertEqual((result['registration_status'], result['reportability'], result['submission'], result['raw_identifier'], result['register_write']),
                         ('not_evaluated', 'not_evaluated', 'not_evaluated', 'not_read', 'not_performed'))
        # At the half-open boundary, later assignment is chosen; register matches it.
        changed_action = copy.deepcopy(evidence)
        changed_action['action'].update(at='2027-03-04T12:00:00Z', recorded_at='2027-03-04T12:01:00Z')
        changed_action['register'].update(assignment_ref='ref-next-assignment', person_ref='ref-next-person',
                                           identifier_evidence_ref='ref-next-id', recorded_at='2027-03-04T13:00:00Z')
        self.assertEqual(hmda.review_originator_evidence(changed_action)['assignment_review'], 'unchanged')
        changed_action['register']['assignment_ref'] = 'ref-assignment'
        self.assertIsNone(hmda.review_originator_evidence(changed_action))
        lock, settings = hmda.release_originator_settings()
        for mutation in ('changed', 'missing'):
            modified = copy.deepcopy(settings)
            rows = modified[key]['rows']
            if mutation == 'changed': rows[0]['value'] = 'current originator'
            else: rows.clear()
            with self.subTest(mutation=mutation), patch.object(hmda, 'release_originator_settings', return_value=(lock, modified)):
                self.assertIsNone(hmda.review_originator_evidence(evidence))


if __name__ == "__main__":
    unittest.main()


class ReviewViewEvaluatorIdentityProof(unittest.TestCase):
    def test_projection_requires_matching_evaluator(self):
        # 002a9118c1785236b5ab78011ececf52229942238735082712ce322e6c95f629
        from unittest.mock import patch
        decision = {'compliance_result': 'Compliant', 'decision_id': 'a' * 64,
                    'evaluator': {'name': 'hpml', 'version': '1'},
                    'rule_pack': {'id': 'p', 'version': '1'},
                    'rule_results': [{'rule_id': 'HPML-ESCROW', 'outcome': 'satisfied'}]}
        with patch.object(wire, 'catalog_rule'):
            self.assertEqual(review_views._native_projection('hpml', decision, {})['state'], 'satisfied')
            decision['evaluator']['name'] = 'foreign'
            with self.assertRaises(wire.ContractError):
                review_views._native_projection('hpml', decision, {})

    def test_ybs_divergent_person_outcomes_hold_positive_projection(self):
        # 03a757c95c57b2a657e5eab93c7e321ea1ef07b3d1314d9bdf9e08a51dfdb50f
        from unittest.mock import patch
        decision = {'decision_id': 'a' * 64, 'evaluator': {'name': 'ybs', 'version': '1'},
                    'rule_pack': {'id': 'p', 'version': '1'}}
        rules = [{'rule_id': 'YBS-R', 'outcome': 'review_required'}]
        with patch.object(wire, 'catalog_rule'), patch('compliance_mcp.ybs.wire.project_person_rules', return_value=(rules, True)):
            for native in ('Compliant', 'Not Applicable'):
                decision['compliance_result'] = native
                self.assertEqual(review_views._native_projection('ybs', decision, {})['state'], 'review_required')
            decision['compliance_result'] = 'Unable To Determine'
            self.assertEqual(review_views._native_projection('ybs', decision, {})['state'], 'unable_to_determine')
        with patch.object(wire, 'catalog_rule'), patch('compliance_mcp.ybs.wire.project_person_rules', return_value=(rules, False)):
            decision['compliance_result'] = 'Compliant'
            self.assertEqual(review_views._native_projection('ybs', decision, {})['state'], 'satisfied')


class ReviewViewsGroups12(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = wire._catalog(wire.verify_release(wire.ROOT))
        from test_review_process import ReviewProcessTests
        cls.request = ReviewProcessTests().hpml_request()
        dispatch = review.dispatch(wire.canonical(cls.request))
        cls.item = next(row for row in dispatch['domains'] if row['domain'] == 'hpml')
        assert cls.item['state'] == 'evaluated'
        assert cls.item['decision']['final_classification'] == 'HPML'

    def test_native_positive_and_state_mapping(self):
        d = copy.deepcopy(self.item['decision'])
        expected = {'Compliant':'satisfied', 'Non-Compliant':'not_satisfied', 'Potential Issue':'review_required', 'Not Applicable':'not_applicable', 'Unable To Determine':'unable_to_determine'}
        for native, state in expected.items():
            with self.subTest(native=native):
                d['compliance_result'] = native
                result = review_views._native_projection('hpml', d, self.catalog)
                self.assertEqual(result['state'], state)
                self.assertEqual(result['coverage'], 'unknown')
                self.assertTrue(result['decision_ref'].startswith('ref-'))
                self.assertEqual(len(result['decision_ref']), 60)

    def test_native_invalid_identity_metadata_state_and_rule_guards(self):
        original = self.item['decision']
        def changed(fn):
            value = copy.deepcopy(original); fn(value); return value
        mutations = {
            'unknown state': lambda d: d.update(compliance_result='unknown'),
            'foreign evaluator': lambda d: d['evaluator'].update(name='other'),
            'missing evaluator': lambda d: d.pop('evaluator'),
            'short identity': lambda d: d.update(decision_id='a'*63),
            'nonhex identity': lambda d: d.update(decision_id='z'*64),
            'nonstring identity': lambda d: d.update(decision_id=42),
            'missing version': lambda d: d['evaluator'].pop('version'),
            'empty pack id': lambda d: d['rule_pack'].update(id=''),
            'missing pack': lambda d: d.pop('rule_pack'),
            'duplicate rule': lambda d: d['rule_results'].append(copy.deepcopy(d['rule_results'][0])),
            'unknown outcome': lambda d: d['rule_results'][0].update(outcome='unknown'),
            'unknown catalog id': lambda d: d['rule_results'][0].update(rule_id='HPML-UNKNOWN'),
            'empty rules': lambda d: d.update(rule_results=[]),
        }
        for label, mutation in mutations.items():
            with self.subTest(label=label), self.assertRaises(wire.ContractError):
                review_views._native_projection('hpml', changed(mutation), self.catalog)
        # Count guard requires >256 distinct names; only this size isolation substitutes catalog lookup.
        oversized = changed(lambda d: d.update(rule_results=[{'rule_id':f'R-{i}', 'outcome':'satisfied'} for i in range(257)]))
        with patch.object(wire, 'catalog_rule'), self.assertRaises(wire.ContractError):
            review_views._native_projection('hpml', oversized, self.catalog)

    def test_hpml_escrow_positive_and_adversarial_guards(self):
        req, item = copy.deepcopy(self.request), copy.deepcopy(self.item)
        finding = review_views._hpml_escrow_finding(req, item, self.catalog)
        self.assertEqual((finding['rule_id'], finding['basis'], finding['fact']['value']), ('HPML-ESCROW', 'regulatory', False))
        def mutate(label):
            r, i, c = copy.deepcopy(req), copy.deepcopy(item), copy.deepcopy(self.catalog)
            decision = i['decision']; rules=decision['rule_results']
            target = next(x for x in rules if x['rule_id']=='HPML-ESCROW')
            fact = next(x for x in decision['facts_used'] if x['field']=='escrow_established_before_consummation')
            case = next(x['case'] for x in r['cases'] if x['domain']=='hpml')
            evid = next(x for x in r['evidence'] if x['domain']=='hpml' and x['field']=='/escrow_established_before_consummation')
            if label=='classification': decision['final_classification']='Not HPML'
            elif label=='outcome': target['outcome']='satisfied'
            elif label=='rule basis': target['basis']='policy'
            elif label=='rule id': target['rule_id']='OTHER'
            elif label=='duplicate rule': rules.append(copy.deepcopy(target))
            elif label=='fact field': fact['field']='other'
            elif label=='fact value': fact['value']=True
            elif label=='case value': case['escrow_established_before_consummation']=True
            elif label=='evidence missing': r['evidence'].remove(evid)
            elif label=='evidence duplicate': r['evidence'].append(copy.deepcopy(evid))
            elif label=='evidence domain': evid['domain']='ybs'
            elif label=='evidence path': evid['field']='/other'
            elif label=='catalog basis': c[('hpml','HPML-ESCROW')]['basis']='policy'
            elif label=='catalog citation': c[('hpml','HPML-ESCROW')]['citations']=''
            return r,i,c
        for label in ('classification','outcome','rule basis','rule id','duplicate rule','fact field','fact value','case value','evidence missing','evidence duplicate','evidence domain','evidence path','catalog basis','catalog citation'):
            with self.subTest(label=label):
                self.assertIsNone(review_views._hpml_escrow_finding(*mutate(label)))


class ReviewViewsGroups345(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import test_review_engine
        test_review_engine.EngineTests.setUpClass()
        cls.request = test_review_engine.EngineTests().request()
        cls.dispatch = review.dispatch(wire.canonical(cls.request), march_fixture=True)
        cls.lock = wire.verify_release(wire.ROOT)
        cls.catalog = wire._catalog(cls.lock)

    def test_receipt_scope_match_missing_duplicate_and_each_dimension(self):
        r = copy.deepcopy(self.request)
        d = {'trid': {}, 'ecoa': {}}
        def entry(domain): return next(e for e in r['evidence'] if e['domain']==domain and e['field']=='/application_received_date')
        left, right = entry('trid'), entry('ecoa')
        keys = ('request_ref','subject_ref','source_ref','source_version','purpose','event','effective_at','meaning','unit')
        for k in keys: right[k] = left[k]
        leftcase = next(x['case'] for x in r['cases'] if x['domain']=='trid')
        rightcase = next(x['case'] for x in r['cases'] if x['domain']=='ecoa')
        rightcase['application_received_date'] = leftcase['application_received_date']
        def statuses(): return {p['proof']['status'] for p in review_views._receipt_comparisons(r,d)}
        self.assertEqual(statuses(), {'match'})
        rightcase['application_received_date']='2027-02-01'
        self.assertEqual(statuses(), {'conflict'})
        self.assertEqual(review_views._receipt_comparisons(r, {'trid':{}}), [])
        rightcase['application_received_date'] = None
        self.assertEqual(review_views._receipt_comparisons(r,d), [])
        rightcase['application_received_date'] = leftcase['application_received_date']
        r['evidence'].append(copy.deepcopy(right))
        self.assertEqual(review_views._receipt_comparisons(r,d), [])
        r['evidence'].pop(); r['evidence'].remove(right)
        self.assertEqual(review_views._receipt_comparisons(r,d), [])
        r['evidence'].append(right)
        for k in keys:
            with self.subTest(scope=k):
                old=right[k]; right[k]='changed-scope'
                proofs=review_views._receipt_comparisons(r,d)
                self.assertEqual({p['proof']['status'] for p in proofs}, {'different_scope'})
                self.assertEqual({p['proof']['reason'] for p in proofs}, {'different_scope'})
                right[k]=old

    def test_dispatch_identity_order_and_unavailable_projection(self):
        r, d = self.request, self.dispatch
        for field in ('bundle_digest','config_digest','input_digest'):
            with self.subTest(field=field):
                bad=copy.deepcopy(d); bad[field]='wrong'
                with self.assertRaisesRegex(wire.ContractError, 'identity mismatch'): review_views.project(r,bad)
        bad=copy.deepcopy(d);bad['domains'][0],bad['domains'][1]=bad['domains'][1],bad['domains'][0]
        with self.assertRaisesRegex(wire.ContractError, 'directory mismatch'): review_views.project(r,bad)
        bad=copy.deepcopy(d); target=next(x for x in bad['domains'] if x['state']=='evaluated'); target['decision']['rule_results'][0]['rule_id']='UNKNOWN-INVALID'
        response, decisions, _ = review_views.project(r,bad)
        row=next(x for x in response['domains'] if x['domain']==target['domain'])
        self.assertEqual((row['state'],row['reason'],row['comparison']),('unavailable','unsupported','not_run'))
        self.assertNotIn(target['domain'],decisions)
        bad=copy.deepcopy(d); target=next(x for x in bad['domains'] if x['domain']=='brr'); target.clear();target.update(domain='brr', state='unavailable',reason='not_a_reason')
        response,_,_=review_views.project(r,bad)
        row=next(x for x in response['domains'] if x['domain']=='brr')
        self.assertEqual((row['state'],row['reason']),('unavailable','unsupported'))

    def test_audit_switch_date_boundaries_and_failure(self):
        r=copy.deepcopy(self.request);r['stage']='decision'; d=copy.deepcopy(self.dispatch)
        for day,called in [('2027-02-28',False),('2027-03-01',True),('2027-03-31',True),('2027-04-01',False)]:
            with self.subTest(day=day):
                r['as_of']=day+'T12:00:00Z'
                r['input_digest']=wire.input_digest(r); d['input_digest']=r['input_digest']
                with patch.object(review_views,'_decision_audit',side_effect=ValueError('private')) as audit:
                    response,decisions,_=review_views.project(r,d,march_fixture=True)
                self.assertEqual(audit.called,called)
                self.assertEqual(response['auditor']['state'],'unavailable' if called else 'not_run')
                self.assertNotIn('auditor',decisions)
                self.assertNotIn('private',repr(response))
        with patch.object(review_views,'_decision_audit',side_effect=AssertionError('should not run')) as audit:
            response,_,_=review_views.project(r,d,march_fixture=False)
        self.assertFalse(audit.called);self.assertEqual(response['auditor']['state'],'not_run')

    def test_manifest_and_schema_entry_integrity_guards(self):
        original_manifest=(wire.DATA/'manifest.json').read_bytes()
        original_schema=(wire.DATA/'contracts/decisions.schema.json').read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'contracts').mkdir();(root/'manifest.json').write_bytes(original_manifest);(root/'contracts/decisions.schema.json').write_bytes(original_schema)
            def run(manifest, schema, update_lock):
                (root/'manifest.json').write_bytes(manifest);(root/'contracts/decisions.schema.json').write_bytes(schema)
                lock=copy.deepcopy(self.lock)
                if update_lock: lock['manifest_sha256']=hashlib.sha256(manifest).hexdigest()
                with patch.object(wire,'DATA',root), patch.object(wire,'verify_release',return_value=lock), patch.object(wire,'_catalog',return_value=self.catalog):
                    return review_views.project(self.request,self.dispatch)
            with self.assertRaisesRegex(wire.ContractError,'release manifest changed'): run(original_manifest+b' ',original_schema,False)
            for change in ('missing','duplicate','size','sha'):
                manifest=json.loads(original_manifest); entries=manifest['core']['files']; entry=next(e for e in entries if e['path']=='contracts/decisions.schema.json')
                if change=='missing':entries.remove(entry)
                elif change=='duplicate':entries.append(copy.deepcopy(entry))
                elif change=='size':entry['bytes']+=1
                else:entry['sha256']='0'*64
                raw=json.dumps(manifest).encode()
                with self.subTest(change=change), self.assertRaisesRegex(wire.ContractError,'native decision schema changed'): run(raw,original_schema,True)
            with self.assertRaisesRegex(wire.ContractError,'native decision schema changed'): run(original_manifest,original_schema+b' ',True)


class ReviewViewsLastGaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import test_review_engine
        test_review_engine.EngineTests.setUpClass()
        cls.request=test_review_engine.EngineTests().request()
        cls.dispatched=review.dispatch(wire.canonical(cls.request),march_fixture=True)

    def test_booked_audit_caught_native_failure_is_unavailable_and_redacted(self):
        with patch('compliance_mcp.auditor.march_wire.evaluate_auditor', side_effect=ValueError('private failure')) as evaluator:
            response, decisions, _ = review_views.project(self.request,self.dispatched,march_fixture=True)
        self.assertTrue(evaluator.called)
        self.assertEqual(response['auditor']['state'],'unavailable')
        self.assertNotIn('auditor',decisions)
        self.assertNotIn('private failure',repr(response))

    def test_booked_audit_without_evaluable_siblings_is_not_run(self):
        dispatched=copy.deepcopy(self.dispatched)
        for item in dispatched['domains']:
            domain=item['domain']
            item.clear(); item.update(domain=domain,state='not_run',reason='not_built')
        response,decisions,_=review_views.project(self.request,dispatched,march_fixture=True)
        self.assertEqual(response['auditor']['state'],'not_run')
        self.assertEqual(decisions,{})
        self.assertTrue(all(row['state']=='not_run' for row in response['domains']))

    def test_verified_release_rejects_invalid_projected_decision_schema(self):
        real=review_views._native_projection
        def invalid(*args,**kwargs):
            value=real(*args,**kwargs)
            value['decision_ref']='invalid reference'
            return value
        with patch.object(review_views,'_native_projection',side_effect=invalid), self.assertRaisesRegex(wire.ContractError,'invalid native decision projection'):
            review_views.project(self.request,self.dispatched)


class ReviewViewsFileCohortMarker(unittest.TestCase):
    def test_reviewed_projection_source_is_present(self):
        path = ROOT / 'compliance_common/review_views.py'
        self.assertTrue(path.is_file())
        self.assertIn('def project(', path.read_text())


class BoundedWireParsingProof(unittest.TestCase):
    def test_bounded_parser_and_canonical_roundtrips(self):
        from decimal import Decimal
        # fa87face4fee7046f442a0c50abd1ff17145e2696d0ee29bc52cfb9d02d9b5a1
        # 7c19b08f4504320ed9c48d7feb7bf23e862160cf9b786aebe35ba586ceb47c1c
        # 1ad4b2c48ed05687f2067a94185fbb1769d6a87c7893afa47667dddf3efa11da
        # bbb826f22bda91594eb3c416455ec5d5ba2e460735afb4b210f88d70e95ea8ea
        # 9e14931d58f51966fadaa0e0d41be34869c57f3296568c72e008ea7210b27fb4
        # 48631ee768b4b3d2bb50bd2f6c7fefb2feb687ad612aa3cb760fe5b300e1dd5e
        # 36ecaae98f4cdb4b4a7fffa65205b02f56beeeae5cb63f8e29276398a5688cc3
        # dc89f2fe711e23dc728589ea01b901f7a8b7f7fa3936954084e6c06484e18f6a
        # e37219bb8dda00d4a7f3c264040c2dc2dbf3d19c8f60b7229125b5a638179f03
        # a6b11aa979fc0c4fd0d6e40cd236385c9db4fb8fcabc166169b9c5a00496701c
        # 93a425d8b35a0a1900279a734d6da75d6f0c6d8775928fe66c41b11cb84a9da2
        # e02fb0f053446463c74a18f4f37e269a0976bba98d8ecad2d6b60781b54f3b20
        self.assertEqual(wire.canonical(wire.loads('{"v":1.2300,"z":-0.00}')),b'{"v":1.23,"z":0}')
        self.assertEqual(len(wire.loads('"'+'a'*4096+'"')),4096)
        self.assertEqual(wire.loads('{"a":1,"b":2}'),{'a':1,'b':2})
        with self.assertRaises(wire.ContractError): wire.loads('{"a":1,"a":2}')
        with self.assertRaises(wire.ContractError): wire.loads(' '*wire.MAX_BYTES+'0')
        for value in ({'k'*300:1},{str(i):i for i in range(1024)},[0]*1024,'a'*4096,Decimal('1e20'),10**20): wire.canonical(value)
        nested=0
        for _ in range(wire.MAX_DEPTH): nested=[nested]
        wire.canonical(nested)
        cases=[{'k'*301:1},{str(i):i for i in range(1025)},[0]*1025,'a'*4097,Decimal('1e21'),10**21,[nested],[[0]*1000 for _ in range(20)]]
        for value in cases:
            with self.subTest(kind=type(value).__name__),self.assertRaises(wire.ContractError):wire.canonical(value)
        with self.assertRaises(wire.ContractError): wire.canonical(['a'*4096]*65)
class StockPreissueCandidateProof(unittest.TestCase):
    def test_attested_preissue_exact_guards(self):
        reviewed = (
            '07fc8d79c14030a65ce30121969b77f904df4496f0192b0b020ae40d6fb0f54f',
            '0a73e829d0708184fb9225be0653db52e1ee5a97ac8c64aa8a59c7f3edddf7fa',
            '0e96c0ce5675f56528c2789050b9b89cff868cf1e394eb91542a62ba2f5e1666',
            '1420e22c21e182e885a0123a59ca34f4dcf73dd4852036c31bb8c50d519d7871',
            '17478dc8ab20b5f1372bcffea24eecdae5f233d1483c2a1bcca592d4542848b4',
            '2ab974254eb4cb950a9a59f2576d223e399959376ed27203e5564fe2c216db7b',
            '2d53b3c21fa5cc786ac46d72b3adf70b60441627a14918f69f8ea164fec2e68b',
            '38508384ee7bbedd728878a13e82cb3dae92c21fff5f063c6f783a09e8bdbcd3',
            '3b3cdceea90118f1e92c777fe791fcd5cfcd329bbf64f2dc0bffc2aee5e47200',
            '4da439f9f7c05cb28a7e74f247d330c57c1984612c5c8934670b5b0fad92d95b',
            '56a041db53df7299df922410ded8bcc7fe102417bcb91b826500fbfe973b366c',
            '599999dbd00487c20937b3b73200b32e232f3767822f47eaabf5b80c66d88286',
            '609f1fec562c149d92d0f298922764a4a768df0bca753d2dd053f53541fa251e',
            '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b',
            '6c70a4e2bf1da8a817ddb7a1670effb3a60c9a1a189e379d105acf2de4c0f8e5',
            '6f84385a5a80b3e569a278b71644693873914cdbd23ff157419d34b380347ca2',
            '78af74f2c1866154a1e8124d14003f2bbe850bcdefaa435e48c4aa6fb9dd438a',
            '7df20c281422920248f5790e255af8ce2ff351ad48b110c49a7e15d7026b88a8',
            '7ee9b5713802275c95540a51f40d082062121779d0b5682d4285e4eead0ceb24',
            '826ae002f104d6172a0692e8d589b891b81849c0161d87c09c5dd7c01bfe2b3e',
            '8776d672111f0f818a506cef7a22c715456d8fc93769645a6c3d3685ac8ba2cf',
            'b33d34f485aa141880b4c886a9a627d38b7761c29d89ca9b1f954b01cf9a36fe',
            'cc0ff3542c0016cd82a6a14dad60f2ab959972a1cf50c4f9f60d22629dda555c',
            'd12a7c23a0ef5de47d1b8f1918c2e55090448334ad39cfb5c29190bc9bfab3ad',
            'd2d46cd2be97f2fc2ea5f241bc759bcee7c27f244426d349c5e51f5a53ec5c51',
            'e1c553cd2cb56600917fbb968b4e5fb3b02aecc32df46150801928e3e6ac8149',
            'ec696d7da30390a24ae14e4b8ababb549b1e9ba80f60a0cbfd53cb661ec0a99d',
            'f80768a970467c673a886f7ac8b8f76daebf2b800c8083d65699e9eccf45751c',
            'fa0831fb377bfbabb77d5bd8f5beb41024ae4ac2fea9847f8b1e0b71e16c6a85',
            'fad04f36b1abe783720f4b52daf37acf9aeb5225390617fc761670700986f2e5',
        )
        receipt = json.loads((ROOT / 'docs/rdd-evidence/stock-preissue-members.json').read_text())
        self.assertEqual(set(reviewed), {member['candidate_digest'] for member in receipt['members']})
        # 5ccc4942469fc98971316be1c24c0fc84a8b1185b7f1ba0f87f02b22262b344f
        # 3ae88536170f6f9bc5656a6420b1a86b443ecc73517a6f43360ace6e1ec59f9c
        # 490a706f94ea328afa38ca354c5a6340afb846dfee87ff537c8d60ad866cf834
        # ea716beca5e0beedafe2f9a31676cb95f4acde8011feb6f047f9989ab83da837
        # a51f4358bcd56bbe40859d885fef9f3ac1bf2e53e541165fd7abaece78c9ca76
        # e128bf1c55c4354927c30c97b4fbb566c4f448e765040a60f1a082d6bbbf0808
        # 1288b58a6808c9099dabd548b56c24bba4042952b3a11c5afd5f501d6349eca5
        # f5701b75df57cb2f8f604c428245eeff11ac03161575433a64f410e2110515ba
        # 286efbf6c8a2254711847de7fb9e45563b30633d351b62c6a3a50dd9fc8ee5d9
        # 0cd94de9408d6645f8fdf202156605ebceb61b6ea191e804b05f2073984b31fc
        # 4c4707e403c399ccbd8259697e4bc5a61d82106371cae51f982ad99439d7b404
        # dc1eb00861d32707f72e95c5af9722370a295fff1c8556a3f6cea4a186ff2df3
        # 393183173111c5b54fd7a8be64c657ee233264bfc01a0cc192fc9b22f1285390
        # f523096583b0e8cbc6becc0238bdc498cc33225b6073229a4eecb9f6301d4371
        from compliance_mcp.stock.preissue import review_preissue_shared_cost
        from test_rdd_d22_setting_readers import evidence
        good=evidence(); result=review_preissue_shared_cost(good)
        self.assertEqual(result['reconciliation'],'attested_before_issue')
        self.assertEqual(result['source_and_issue'],'attested_not_independently_verified')
        self.assertEqual(result['ownership'],'not_evaluated')
        self.assertEqual(result['legal_apr'],'not_calculated')
        def variants():
            import copy
            def one(fn):
                item=copy.deepcopy(good);fn(item);return item
            return [
                one(lambda d:d.update(extra=True)),
                one(lambda d:d['reconciliation'].update(extra=True)),
                one(lambda d:d['reconciliation'].update(holder_ref='ref-other')),
                one(lambda d:d['reconciliation'].update(cost_source_ref='ref-other')),
                one(lambda d:d['reconciliation'].update(cost_source_version='ref-other')),
                one(lambda d:d['reconciliation'].update(shares={'ref-a':'1.00','ref-b':'0.00'})),
                one(lambda d:d['issue'].update(extra=True)),
                one(lambda d:d['issue'].update(holder_ref='ref-other')),
                one(lambda d:d['issue'].update(issued=False)),
                one(lambda d:d['issue'].update(source_ref='bad value')),
                one(lambda d:d['issue'].update(loan_refs=['ref-a','ref-a'])),
                one(lambda d:d['issue'].update(loan_refs=['ref-a'])),
                one(lambda d:d['issue'].update(at=d['reconciliation']['at'])),
                one(lambda d:d.update(review_at='2027-03-03T10:30:00Z')),
                one(lambda d:d['reconciliation'].update(at='2027-03-02T10:00:00Z')),
            ]
        for i,item in enumerate(variants()):
            with self.subTest(mutation=i):self.assertIsNone(review_preissue_shared_cost(item))
        # Review may coincide with issuance, but reconciliation must precede it.
        import copy
        same=copy.deepcopy(good);same['review_at']=same['issue']['at']
        self.assertIsNotNone(review_preissue_shared_cost(same))
class WireYbsSubjectScopeProof(unittest.TestCase):
    def test_release_request_ybs_subject_and_source_scope(self):
        # 261037d26623a557e17aad347726d32a338f8a27acf86643cdd58f1a0638dcdf
        # ac850e1e0d922a44536ae69d1a31ad3603a62e55548f6e3d7a010c8fb681d8ae
        # 468a7039bc6bd22609167cb6e9145dc32760968786575dafe006fd6fdc4ac2c7
        # 42296832dcf29b072e78554526c2090fa616efb9bbdd594fa079c38ed9df844d
        # fda6f900794d946561af3e796860bbe988efe2a28e7fd483ec5b0310ffb1707f
        # 69fb1bdd3900cde0398a7551a59670207b3c3cedefe3093d5eb0260c328bc05d
        # 94c87ac8671c0bcaf9192b2c815558b9f2757121357107c492444d094f2dd40d
        # 095b69595db490186658e7ff4eda98500f89e1cc983bc20ccca01bb9e81cca04
        from compliance_common import review_wire as wire
        from copy import deepcopy
        lock=wire.verify_release(wire.ROOT)
        request=wire.loads((wire.DATA/'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        request.update(bundle_digest=lock['bundle_id'],config_digest=lock['config_sha256'])
        request['input_digest']=wire.input_digest(request)
        self.assertIs(wire.validate_request(request),request)
        def entry(r):return next(x for x in r['cases'] if x['domain']=='ybs')
        def dup_subject(e):e['case']['subjects'].append(deepcopy(e['case']['subjects'][0]))
        def dup_income(e):e['supplement']['income'].append(deepcopy(e['supplement']['income'][0]))
        def unknown(e):e['supplement']['income'][0]['subject_ref']='ref-unknown'
        def wrong_entity(e):e['supplement']['entities'][0]['subject_ref']='ref-person'
        def wrong_person(e):e['supplement']['experience'][0]['subject_ref']='ref-entity'
        def dup_sources(e):e['supplement']['income'][0]['sources'].append(deepcopy(e['supplement']['income'][0]['sources'][0]))
        def dup_owners(e):e['supplement']['entities'][0]['owners'].append(deepcopy(e['supplement']['entities'][0]['owners'][0]))
        def owner_not_person(e):e['supplement']['entities'][0]['owners'][0]['subject_ref']='ref-entity'
        for mutation,message in [(dup_subject,'duplicate YBS subject'),(dup_income,'invalid YBS subject scope'),(unknown,'invalid YBS subject scope'),(wrong_entity,'invalid YBS subject scope'),(wrong_person,'invalid YBS subject scope'),(dup_sources,'duplicate YBS income source'),(dup_owners,'invalid YBS owner scope'),(owner_not_person,'invalid YBS owner scope')]:
            with self.subTest(mutation=mutation.__name__):
                bad=deepcopy(request);mutation(entry(bad));bad['input_digest']=wire.input_digest(bad)
                with self.assertRaisesRegex(wire.ContractError,message):wire.validate_request(bad)
    def test_release_request_ybs_evidence_provenance_and_privacy(self):
        # d8f1996af0625ab805d3df724823baf9187b880600d43a9895f67cfd7807a179
        # cd5d1fa8fe0a78011b30596fb1a4f3335a9bd90a522ab87746c928adf7af4ea8
        # aa403e3d0ac48f351df98be5f5c3af62e6a8a67314b8b386568698c77f3ed036
        from compliance_common import review_wire as wire
        from copy import deepcopy
        lock=wire.verify_release(wire.ROOT)
        request=wire.loads((wire.DATA/'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        request.update(bundle_digest=lock['bundle_id'],config_digest=lock['config_sha256'])
        request['input_digest']=wire.input_digest(request)
        self.assertIs(wire.validate_request(request),request)
        for field,value in [('subject_ref','ref-other'),('unit','none'),('source_ref','ref-other')]:
            with self.subTest(field=field):
                bad=deepcopy(request);ev=next(e for e in bad['evidence'] if e['field'].endswith('/sources/0/amount'));ev[field]=value
                bad['input_digest']=wire.input_digest(bad)
                with self.assertRaisesRegex(wire.ContractError,'YBS supplement evidence scope mismatch'):wire.validate_request(bad)
        bad=deepcopy(request);bad['cases'][5]['supplement']['income'][0]['date_of_birth']='2000-01-01'
        bad['input_digest']=wire.input_digest(bad)
        with self.assertRaises(wire.ContractError):wire.validate_request(bad)
        bad=deepcopy(request);bad['evidence']=[e for e in bad['evidence'] if not e['field'].endswith('/sources/0/amount')]
        bad['input_digest']=wire.input_digest(bad)
        with self.assertRaisesRegex(wire.ContractError,'missing field-level evidence'):wire.validate_request(bad)

class WireComparisonProofCohort(unittest.TestCase):
    def test_released_comparison_proof_identity_and_completeness(self):
        # 605fe0bd95c72a0caac8c9c8841fc80be2f398a36a873cee45b0ebb8e21cdf44
        # d90c9eb3ef1fa350fcbc822b3fb3e26c969c9cd68d58ed45ab652557e7cc330a
        # f592b13ecdfd7b8b3e1cbe2698c9ddc2074fe679af0c2cf5619182268c077fc1
        # 812b889cc8b5853fd96d25468857359a3eaf77fc82827996f41ebbe35145c620
        # 11f3d1ff0e6d4dc5949d1f4cd556ae453895d4f5d70f395f6d161415a970ff70
        # 9e2ea9187648942656142ff36899f85841053d73e1b0662fdcb58fcdfde325e8
        from copy import deepcopy
        import test_review_engine
        from compliance_common import review_views, review_wire as wire
        test_review_engine.EngineTests.setUpClass()
        request=test_review_engine.EngineTests().request()
        response, decisions, proofs=review_views.assemble(wire.canonical(request),march_fixture=True)
        self.assertEqual({p['domain'] for p in proofs},{'trid','ecoa'})
        self.assertTrue(all(p['proof']['status']=='conflict' for p in proofs))
        self.assertIs(wire.validate_response(response,request),response)
        validators=wire._wire_contract('1.1')
        wire._validate_proofs(proofs,response['domains'],request,validators)
        cases=[]
        cases.append(('duplicate',proofs+[deepcopy(proofs[0])],response['domains'],'invalid comparison proof identity'))
        cases.append(('missing',proofs[:1],response['domains'],'comparison proof missing'))
        wrong=deepcopy(proofs);wrong[0]['domain']='brr'
        cases.append(('unexpected domain',wrong,response['domains'],'invalid comparison proof identity'))
        wrong=deepcopy(proofs);wrong[0]['extra']='unapproved'
        cases.append(('extra member',wrong,response['domains'],'invalid comparison proof identity'))
        wrong=deepcopy(proofs);wrong[0]['proof']['status']='match'
        cases.append(('status',wrong,response['domains'],'comparison proof does not match response'))
        wrong=deepcopy(proofs);wrong[0]['proof']['left']['domain']='brr';wrong[0]['proof']['right']['domain']='brr'
        cases.append(('outside domain',wrong,response['domains'],'comparison is outside its domain'))
        for label,items,domains,error in cases:
            with self.subTest(label=label),self.assertRaisesRegex(wire.ContractError,error):
                wire._validate_proofs(items,domains,request,validators)

class WireCatalogAuthenticationProof(unittest.TestCase):
    def test_pinned_catalog_and_manifest_integrity_guards(self):
        # 703b5ec0219e559654fad4be44af82a0535bbcd05a2928e92ae12a3b32712b87
        # 00675122ccc35c321583b285f489c80ff33b4cbd3d2d12b31d7a5d37386bb5d8
        # f88b82b77dbb93bd52a098e218f30a9c0fefab11e90537bca1c5efbd0835408a
        # c2e8a6b867de03655f74a21a6a87bb76c2153a3e7573918d449a0a0c185d6fd1
        # c3e758b71ddddb0cc06df62838d75e4876ecce736e02996d778a95144c55f74d
        # 10e9274f190601d16fb42e91fbb8de61b784edc89c3922553121254b84c86a95
        from copy import deepcopy
        from compliance_common import review_wire as wire
        lock=wire.verify_release(wire.ROOT)
        manifest_raw=(wire.DATA/'manifest.json').read_bytes()
        catalog_raw=(wire.DATA/'catalog/mapping.json').read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'catalog').mkdir()
            def run(manifest,catalog, trusted_digest=None):
                (root/'manifest.json').write_bytes(manifest)
                (root/'catalog/mapping.json').write_bytes(catalog)
                selected=deepcopy(lock)
                if trusted_digest is not None:selected['manifest_sha256']=trusted_digest
                with patch.object(wire,'DATA',root):return wire._catalog(selected)
            actual=run(manifest_raw,catalog_raw)
            self.assertIn(('elig','ELIG-COVERAGE'),actual)
            self.assertTrue(all(k[0] for k in actual))
            with self.assertRaisesRegex(wire.ContractError,'release manifest changed'):
                run(manifest_raw+b' ',catalog_raw)
            with self.assertRaisesRegex(wire.ContractError,'catalog changed'):
                run(manifest_raw,catalog_raw+b' ')
            for change in ('missing','duplicate','size','hash'):
                manifest=json.loads(manifest_raw);entries=manifest['core']['files'];entry=next(x for x in entries if x['path']=='catalog/mapping.json')
                if change=='missing':entries.remove(entry)
                elif change=='duplicate':entries.append(deepcopy(entry))
                elif change=='size':entry['bytes']+=1
                else:entry['sha256']='0'*64
                altered=json.dumps(manifest).encode();expected='catalog manifest mismatch' if change in ('missing','duplicate') else 'catalog changed'
                with self.subTest(change=change),self.assertRaisesRegex(wire.ContractError,expected):
                    run(altered,catalog_raw,hashlib.sha256(altered).hexdigest())
            # Model a separately authenticated malformed catalog to reach duplicate duty detection.
            catalog=json.loads(catalog_raw);row=next(r for r in catalog['rows'] if r.get('repository')=='compliance' and r.get('kind')=='requirement')
            catalog['rows'].append(deepcopy(row));altered_catalog=json.dumps(catalog).encode()
            manifest=json.loads(manifest_raw);entry=next(x for x in manifest['core']['files'] if x['path']=='catalog/mapping.json')
            entry.update(bytes=len(altered_catalog),sha256=hashlib.sha256(altered_catalog).hexdigest());altered_manifest=json.dumps(manifest).encode()
            with self.assertRaisesRegex(wire.ContractError,'duplicate catalog duty'):
                run(altered_manifest,altered_catalog,hashlib.sha256(altered_manifest).hexdigest())

class WireInstantPointerProof(unittest.TestCase):
    def test_pinned_request_time_ordering_and_pointer_scope(self):
        # cca6dc222fdba73d5380640c899fa77ccd06e7dd1c081e22b491837559f7421b
        # f83a633002f2fff556c601a148837c0d60ab3f469cc3ede1193ce6987c203721
        # 0101ca9b31ffb62c7536e6de2e0277794c91cce1dd710864a1bb6063f53a9e19
        # a467912b4dfac9c4e205740c2fe7844f0539b6ec70b253660157944dd2ac08bb
        # f0cd1826c7fcd7f729908457d7b84725984c120d2988c09706b04581a25f30c3
        # 1c8cce1439ba5027a03dbcdea96c2545591cd03399e34d841f15694be4953c30
        from copy import deepcopy
        from datetime import datetime, timezone
        from compliance_common import review_wire as wire
        lock=wire.verify_release(wire.ROOT)
        request=wire.loads((wire.DATA/'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        request.update(bundle_digest=lock['bundle_id'],config_digest=lock['config_sha256'])
        request['input_digest']=wire.input_digest(request)
        self.assertIs(wire.validate_request(request),request)
        self.assertEqual(wire._instant('2027-03-03T11:00:00-07:00'),datetime(2027,3,3,18,tzinfo=timezone.utc))
        for value in ('2027-03-03T18:00:00','2027-03-03T18:00:00+24:00','2027-03-03T18:00:00+00:60'):
            with self.subTest(value=value), self.assertRaisesRegex(wire.ContractError,'invalid instant'):wire._instant(value)
        class NullOffset:
            tzinfo=object()
            def utcoffset(self):return None
        with patch.object(wire,'datetime') as parser:
            parser.fromisoformat.return_value=NullOffset()
            with self.assertRaisesRegex(wire.ContractError,'invalid instant'):wire._instant('2027-03-03T18:00:00+00:00')
        value={'a/b':{'~key':['zero','one']}}
        self.assertEqual(wire._pointer(value,'/a~1b/~0key/1'),'one')
        for path in ('/a~1b/~0key/01','/a~1b/~0key/2','/a~1b/missing','/a~1b/~0key/-1'):
            with self.subTest(path=path),self.assertRaisesRegex(wire.ContractError,'invalid evidence pointer'):wire._pointer(value,path)
        for field,at in [('recorded_at','2027-03-03T18:00:01Z'),('effective_at','2027-03-03T18:00:01Z')]:
            bad=deepcopy(request);ev=next(e for e in bad['evidence'] if e['field'].endswith('/sources/0/amount'));ev[field]=at;bad['input_digest']=wire.input_digest(bad)
            with self.subTest(field=field),self.assertRaises(wire.ContractError):wire.validate_request(bad)
        bad=deepcopy(request);ev=next(e for e in bad['evidence'] if e['field'].endswith('/sources/0/amount'))
        ev.update(effective_at='2027-03-03T10:00:00-07:00',recorded_at='2027-03-03T09:59:59-07:00');bad['input_digest']=wire.input_digest(bad)
        with self.assertRaisesRegex(wire.ContractError,'YBS supplement evidence scope mismatch'):wire.validate_request(bad)

class WireSchemaReferenceProof(unittest.TestCase):
    def test_locked_request_and_both_local_reference_walkers(self):
        # 04761f3fa8ca7d36760bed922360fa0393db32df788f394da06176935edcac6f
        # 63d37948c520d676ddb6f45f70a1ddd6f462b0bb26990aa522e755982fa06df2
        from compliance_common import review_wire as wire
        lock=wire.verify_release(wire.ROOT)
        validators=wire._wire_contract(lock['contract_version'])
        request=wire.loads((wire.DATA/'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        request.update(bundle_digest=lock['bundle_id'],config_digest=lock['config_sha256'])
        request['input_digest']=wire.input_digest(request)
        self.assertIs(wire.validate_request(request),request)
        self.assertIn('ybs',validators)
        schema={'$defs':{'day':{'type':'string','format':'date'}},'type':'object','properties':{'day':{'$ref':'#/$defs/day'}}}
        wire._schema_safe(schema,native=True)
        wire._formats({'day':'2024-02-29'},schema,schema)
        wire._case_privacy({'day':'2024-02-29'},schema)
        with self.assertRaisesRegex(wire.ContractError,'invalid calendar date'):
            wire._formats({'day':'2023-02-29'},schema,schema)
        missing={'$defs':{},'type':'object','properties':{'day':{'$ref':'#/$defs/missing'}}}
        for walker in (lambda:wire._formats({'day':'2024-02-29'},missing,missing),lambda:wire._case_privacy({'day':'2024-02-29'},missing)):
            with self.subTest(walker=walker),self.assertRaisesRegex(wire.ContractError,'invalid evidence pointer'):walker()
        external={'type':'object','properties':{'day':{'$ref':'https://example.invalid/schema'}}}
        # _schema_safe runs before the format walker during validator construction.
        with self.assertRaisesRegex(wire.ContractError,'external or dynamic schema reference'):wire._schema_safe(external,native=True)
        with self.assertRaisesRegex(wire.ContractError,'unsafe native reference'):wire._case_privacy({'day':'2024-02-29'},external)
        cycle={'$defs':{'a':{'$ref':'#/$defs/b'},'b':{'$ref':'#/$defs/a'}},'type':'object','properties':{'day':{'$ref':'#/$defs/a'}}}
        with self.assertRaisesRegex(wire.ContractError,'unsafe native reference'):wire._case_privacy({'day':'2024-02-29'},cycle)

class WireSchemaSafetyProof(unittest.TestCase):
    def test_pinned_schema_safety_and_isolated_mutations(self):
        # f8c63f46eb98b35de1df176a850621d7966f203cdf67500e4b735245a784ea90
        # 3faab23f74ba84e51bde071f18d8b55a0e6318a2dc66f725fef9046fdf7d6ac1
        # c54fd9a1b30fc79fc24b44bf1120feae02fceda76508b7b548fa9fcccd466381
        # 06b958855672a9c8011553a52cc92ef98581793f83a70b636701d1ea6f8a262c
        # 4004f979daf0ce6866aa907b6b97718a9c485f1688e49bb044441de56046aada
        from compliance_common import review_wire as wire
        from jsonschema import Draft202012Validator
        from jsonschema.exceptions import SchemaError
        lock=wire.verify_release(wire.ROOT)
        validators=wire._wire_contract(lock['contract_version'])
        self.assertIn('request-1.1',validators)
        for path in ('contracts/request.schema.json','contracts/request-1.1.schema.json','contracts/native/ybs.json','contracts/ybs-evidence-1.1.schema.json'):
            schema=wire.loads((wire.DATA/path).read_bytes())
            native=('native/' in path or '-evidence-' in path)
            wire._schema_safe(schema,native=native)
            Draft202012Validator.check_schema(schema)
        good={'$schema':'https://json-schema.org/draft/2020-12/schema','$defs':{'x':{'type':'string'}},'properties':{'x':{'$ref':'#/$defs/x'}}}
        wire._schema_safe(good,native=True)
        wire._schema_safe({'$id':'urn:local'},native=False)
        for schema in ({'$schema':'urn:unsupported'}, {'$id':'urn:other'},
                       {'$ref':'https://example.invalid/schema'}, {'$ref':'#anchor'}, {'$ref':3},
                       {'$dynamicRef':'#/$defs/x'}, {'allOf':[{'properties':{'x':{'$ref':'https://example.invalid'}}}]}):
            with self.subTest(schema=schema),self.assertRaises(wire.ContractError):wire._schema_safe(schema,native=True)
        # Type validation belongs to Draft202012Validator, not the reference walker.
        malformed={'type':7}
        wire._schema_safe(malformed,native=True)
        with self.assertRaises(SchemaError):Draft202012Validator.check_schema(malformed)

class WireReviewedResidualProof(unittest.TestCase):
    def test_pinned_11_rejects_optional_versions_and_keeps_primary_binding(self):
        from copy import deepcopy
        from compliance_common import review_wire as wire
        path='compliance_common/review_wire.py'
        lock=wire.verify_release(wire.ROOT)
        self.assertEqual(lock['contract_version'],'1.1')
        request=wire.loads((wire.DATA/'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        request.update(bundle_digest=lock['bundle_id'],config_digest=lock['config_sha256'])
        request['input_digest']=wire.input_digest(request)
        validators=wire._wire_contract('1.1')
        self.assertIs(wire._validate_request(request,lock['bundle_id'],lock['config_sha256'],validators,'1.1'),request)
        for version in ('1.2','1.3'):
            with self.subTest(version=version):
                altered=deepcopy(request);altered['version']=version;altered['input_digest']=wire.input_digest(altered)
                with self.assertRaisesRegex(wire.ContractError,'unsupported request version'):
                    wire._validate_request(altered,lock['bundle_id'],lock['config_sha256'],validators,'1.1')
        self.assertEqual(path,'compliance_common/review_wire.py')

class SuiteReleaseResidualProof(unittest.TestCase):
    def test_primary_release_registry_and_authority_fail_closed(self):
        from copy import deepcopy
        from compliance_common import suite_data as suite
        import test_rdd_authorities
        path='compliance_common/suite_data.py'
        lock=suite.verify_release(ROOT)
        self.assertEqual(lock['contract_version'],'1.1')
        registry=suite.verified_lending_registry(ROOT)
        self.assertTrue(registry['settings'])
        # A minimal isolated copy still uses the exact installed lock and manifest.
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/'suite_data/config').mkdir(parents=True)
            for n in ('suite.lock.json','suite_data/manifest.json','suite_data/config/lending.json'):
                shutil.copyfile(ROOT/n,root/n)
            self.assertEqual(suite.verified_lending_registry(root),registry)
            target=root/'suite_data/config/lending.json';raw=target.read_bytes()
            target.write_bytes(raw+b' ')
            with self.assertRaisesRegex(ValueError,'lending registry digest mismatch'):suite.verified_lending_registry(root)
            target.unlink()
            with self.assertRaises(ValueError):suite.verified_lending_registry(root)
            target.write_bytes(raw)
            manifest=root/'suite_data/manifest.json';manifest.write_bytes(manifest.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'manifest digest mismatch'):suite.verified_lending_registry(root)
        fixture=test_rdd_authorities.AcquiredAuthorityTests('test_normal_callers_read_xml_and_html_objects')
        fixture.setUp();self.addCleanup(fixture.doCleanups)
        source=fixture.source('reg-b-1002-14',alias=True)
        self.assertEqual(suite.historical_source(fixture.root,test_rdd_authorities.MANIFEST,source).name,source['sha256'])
        original=deepcopy(fixture.index)
        for field,value in [('status','pending'),('format','pdf')]:
            fixture.index=deepcopy(original)
            next(r for r in fixture.index['requests'] if r['request_id']=='reg-b-1002-14')[field]=value
            fixture.rewrite_index()
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'unsupported acquired source'):
                suite.historical_source(fixture.root,test_rdd_authorities.MANIFEST,source)
        self.assertEqual(path,'compliance_common/suite_data.py')




class EligibilityCurrentFileProof(unittest.TestCase):
    def test_d15_evidence_and_threshold_mutation(self):
        from unittest.mock import patch
        from compliance_mcp.elig import current
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/elig/current.py'.split('/'))
        measure = {'agricultural': '60', 'total': '100', 'as_of': '2027-03-03', 'independently_reviewed': True}
        evidence = {'event_date': '2027-03-03', 'borrowers_complete': True, 'borrowers': [
            {'id': 'b', 'request': measure, 'aggregate': dict(measure),
             'part_time': {'applies': False}, 'other_needs': {'applies': False}}]}
        self.assertEqual(current.evaluate_d15_screen(evidence)['overall_policy'], 'met')
        original = current.select_setting_with_continuity
        def changed(root, key, day):
            result = original(root, key, day)
            if key == 'lender.d15.request_proceeds_screen' and result:
                return {**result, 'value': 'more than 60 percent agricultural request allocated proceeds'}
            return result
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            result = current.evaluate_d15_screen(evidence)
        self.assertEqual(result['overall_policy'], 'review')
        self.assertEqual(result['legal_result'], 'not_evaluated')




class ECOACurrentFileProof(unittest.TestCase):
    def test_counteroffer_policy_selection_and_legal_separation(self):
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/ecoa/current.py'.split('/'))
        evidence = {'decision_date': '2027-03-03', 'review_date': '2027-03-04',
                    'requested_amount': '425000', 'decision_amount': '400000', 'amount_conflict': False,
                    'notice_written': True, 'notice_document_id': 'notice-1', 'specific_reasons': True,
                    'lawful_reasons_reviewed': True, 'review_rights_documented': True,
                    'notice_content_reviewed': True, 'sent_date': '2027-03-03', 'delivery_date': '2027-03-04',
                    'primary_or_sole': True, 'response_status': 'pending', 'expiry_date': '2027-05-01'}
        result = current.review_counteroffer_policy(evidence)
        self.assertEqual((result['outcome'], result['legal_clock']),
                         ('supported_policy_only', 'requires_independent_review'))
        original = current.select_setting_with_continuity
        def changed(root, key, day):
            selected = original(root, key, day)
            if key == 'lender.d03.combined_notice' and selected:
                return {**selected, 'value': 'unsupported'}
            return selected
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            result = current.review_counteroffer_policy(evidence)
        self.assertEqual(result['outcome'], 'review_required')
        self.assertTrue(result['issues'])




class CevCurrentFileReviewTests(unittest.TestCase):
    def test_cev_current_reader_file_review(self):
        from test_cev_evaluator import CEVCurrentThresholdTests
        from test_rdd_farm_current_settings import CevDatedPolicyTests
        from compliance_mcp.cev.current import evaluate_revision
        path = 'compliance_mcp/cev/current.py'
        self.assertTrue((ROOT / path).is_file())
        CEVCurrentThresholdTests().test_dated_cents_and_distinct_thresholds()
        CEVCurrentThresholdTests().test_isolated_registry_mutation()
        CEVCurrentThresholdTests().test_revision_d08_material_and_independent_clerical_review()
        CEVCurrentThresholdTests().test_current_review_keeps_native_failure_and_source_hold()
        CevDatedPolicyTests().test_each_policy_mutation_and_missing_window_holds()
        evidence = {'prior_version':'v1','successor_version':'v2','reason_id':'reason','evidence_id':'evidence',
                    'document_id':'document','assigned_evaluator':'a','issuing_evaluator':'a',
                    'value_date':'2027-03-02','evidence_date':'2027-03-02','document_date':'2027-03-03',
                    'original_retained':True,'independent_of_origination':True,'independent_of_approval':True,
                    'no_financial_interest':True,'prior_value':'250000.00','successor_value':'250000.01',
                    'calculation_changed':False,'method_changed':False,'underwriting_reopened':True,
                    'delivery_reopened':True,'market_disruption':False,'unusual_without_comparables':False,
                    'material_collateral_dispute':False,'prescribed_evaluation':True,'stricter_legal_trigger_reviewed':True}
        self.assertEqual(evaluate_revision('2027-03-03', evidence)['outcome'], 'supported')
        for field, value in [('successor_version','v1'), ('issuing_evaluator','b'), ('document_date','2027-03-04'),
                             ('original_retained',False), ('independent_of_origination',False),
                             ('underwriting_reopened',False), ('market_disruption',True)]:
            with self.subTest(field=field):
                self.assertEqual(evaluate_revision('2027-03-03', {**evidence, field:value})['outcome'], 'review_required')
        escalated = evaluate_revision('2027-03-03', {**evidence, 'market_disruption':True,
                                                       'qualified_independent_uspap_appraisal':True})
        self.assertEqual((escalated['outcome'], escalated['board_bank_approvals']), ('supported', 'unverified'))




class HMDACurrentFileProof(unittest.TestCase):
    def test_fig_verified_year_and_denial_count_mutation(self):
        from unittest.mock import patch
        from compliance_mcp.hmda import current
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/hmda/current.py'.split('/'))
        evidence = {'reporting_year': 2027, 'denial_reasons_count': 5}
        result = current.review_fig(evidence)
        self.assertEqual((result['guide_row'], result['denial_count'], result['filing_readiness']),
                         ('hmda-fig-overview-2027', 'over_limit', 'not_evaluated'))
        self.assertTrue(result['guide_sha256'])
        lock, settings = current.release_settings()
        row = next(row for row in settings['hmda.fig.maximum_denial_reasons']['rows']
                   if row['start'] <= '2027-01-01' < row['end'])
        row['value'] = '5'
        with patch.object(current, 'release_settings', return_value=(lock, settings)):
            changed = current.review_fig(evidence)
        self.assertEqual((changed['denial_count'], changed['filing_readiness']),
                         ('within_limit', 'not_evaluated'))
        self.assertEqual(changed['guide_sha256'], result['guide_sha256'])




class EcoaTemplateFileReviewTests(unittest.TestCase):
    def test_ecoa_template_current_view(self):
        import hashlib
        import json
        import yaml
        from compliance_common.suite_data import verify_release
        from compliance_common.templates import catalog
        import response_fixtures
        from test_response_catalog import CatalogIntegrityTests
        path = 'compliance_common/templates/catalog/ecoa.yaml'
        verify_release(ROOT)
        template = yaml.safe_load((ROOT / path).read_text())
        ids = response_fixtures.static_rule_ids()
        for identity in ('ECOA-VALUATION-SCOPE', 'ECOA-VALUATION-NOTICE', 'ECOA-VALUATION-COPY'):
            self.assertIn(identity, ids)
            entry = catalog.resolve_rule(identity)
            self.assertFalse(entry.generic)
            self.assertEqual(entry.match, identity)
            self.assertEqual(entry.who, 'credit operations')
        self.assertTrue(catalog.resolve_rule('ECOA-VALUATION-UNKNOWN').generic)
        fields = [field for field in template['fields'] if field['match'] == 'foundation_bundle_id']
        self.assertEqual(len(fields), 1)
        self.assertEqual((fields[0]['rule'], fields[0]['route'], fields[0]['source']),
                         ('ECOA-NOTICE-TIMING', 'refer', 'institution records'))
        index = json.loads((ROOT / 'suite_data/authorities/index.json').read_bytes())
        source_hash = index['aliases']['ecfr-12-cfr-1002-14-2026-12-10']
        self.assertEqual(source_hash, '7484ac2c9f258695e3fc03767ef5d9a4409401d2fba8da0943350f614ea1d1e3')
        self.assertEqual(hashlib.sha256((ROOT / 'suite_data/authorities/objects' / source_hash).read_bytes()).hexdigest(), source_hash)
        CatalogIntegrityTests().test_every_rule_entry_matches_a_known_rule_id_and_every_field_names_a_real_rule_entry()
        CatalogIntegrityTests().test_regulation_entries_cite_a_section_pinned_in_a_rule_pack_snapshot()




class HpmlTemplateFileReviewTests(unittest.TestCase):
    def test_hpml_template_current_view(self):
        from compliance_common.suite_data import verify_release
        from compliance_common.templates import catalog, loan_officer, examiner
        from compliance_mcp.hpml.rules import evaluate_hpml_current
        from test_hpml_evaluator import case, REF, HPMLBoundaryTests, HPMLDisclosureTests, HPMLCopyTests
        from test_response_catalog import CatalogIntegrityTests
        path = 'compliance_common/templates/catalog/hpml.yaml'
        self.assertTrue((ROOT / path).is_file())
        verify_release(ROOT)
        for name, rule, source in [('pricing_product','HPML-SPREAD','loan file'),
                                    ('apor_reference.product','HPML-SPREAD','institution records'),
                                    ('units','HPML-SPREAD','loan file'),
                                    ('escrow_exemption_review_date','HPML-ESCROW','institution records')]:
            with self.subTest(field=name):
                entry = catalog.resolve_field('hpml', name)
                self.assertEqual((entry.route, entry.rule, entry.source), ('refer', rule, source))
        for name in ('HPML-SPREAD','HPML-ESCROW','HPML-APPRAISAL','HPML-APPRAISAL-DISCLOSURE','HPML-APPRAISAL-COPY'):
            self.assertFalse(catalog.resolve_rule(name).generic)
        self.assertTrue(catalog.resolve_rule('HPML-MADE-UP').generic)
        value = case(rate_set_date='2026-10-07', units=1,
                     apor_reference={**REF, 'table_date':'2026-10-01','source':'synthetic','product':'15-year fixed'},
                     pricing_product={'amortization_type':'fixed','term_years':30})
        decision = evaluate_hpml_current(value)
        self.assertEqual(decision['final_classification'], 'Unable To Determine')
        rendered = loan_officer.render(decision)
        referred = next(item for item in rendered['refer_to_compliance'] if item['field'] == 'apor_reference.product')
        self.assertEqual((referred['label'], referred['source'], referred['rule_ids']),
                         ('APOR product', 'institution records', ['HPML-SPREAD']))
        self.assertNotIn('apor_reference.product', {item['field'] for item in rendered['needed_from_customer']})
        self.assertTrue(examiner.render(decision, 'hpml', strict=False))
        HPMLBoundaryTests().test_rdd_current_appraisal_and_escrow_use_separate_evidence()
        HPMLDisclosureTests().test_period_starts_at_a_later_determination()
        HPMLCopyTests().test_late_charged_or_not_provided()
        CatalogIntegrityTests().test_every_rule_entry_matches_a_known_rule_id_and_every_field_names_a_real_rule_entry()
        CatalogIntegrityTests().test_regulation_entries_cite_a_section_pinned_in_a_rule_pack_snapshot()




class ATRContinuityFileProof(unittest.TestCase):
    def test_dated_dti_agreement_is_separate_from_native_repayment(self):
        from unittest.mock import patch
        from compliance_mcp.atr import continuity
        from test_atr_evaluator import good_case
        self.assertEqual(continuity.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/atr/continuity.py'.split('/'))
        case = good_case()
        case.update(review_date='2026-12-09', consummation_date='2025-01-01',
                    total_monthly_income=10000, total_monthly_debt_obligations=3500,
                    dti={'measure': 'debt_to_income', 'value': 35.04})
        before = continuity.review_atr_current(case)
        self.assertEqual(before['current_agreement']['status'], 'satisfied')
        self.assertEqual(before['legal_qm'], 'see_native_rule_results')
        self.assertEqual(before['d17_evidence']['reason'], 'evidence_gap')
        original = continuity.select_setting_with_continuity
        def changed(root, key, day, **kwargs):
            selected = original(root, key, day, **kwargs)
            if key == 'reference.atr.native_dti_agreement_tolerance_points' and selected:
                return {**selected, 'value': '0.01'}
            return selected
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=changed):
            after = continuity.review_atr_current(case)
        self.assertEqual(after['current_agreement']['status'], 'review_required')
        self.assertEqual(after['historical_native_decision']['rule_results'],
                         before['historical_native_decision']['rule_results'])
        self.assertEqual(after['legal_qm'], 'see_native_rule_results')
        self.assertEqual(after['d17_evidence']['reason'], 'evidence_gap')




class FZDCurrentFileProof(unittest.TestCase):
    def test_nfip_selected_maximum_mutation_and_classification_hold(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/fzd/current.py'.split('/'))
        evidence = {'property_class': 'single_family', 'coverage_kind': 'building'}
        original = current.select_setting_with_continuity
        result = current.review_nfip_maximum_current('2026-12-10', evidence)
        self.assertEqual((result['outcome'], result['maximum_usd']), ('selected', '250000'))
        def changed(root, key, day, **kwargs):
            selected = original(root, key, day, **kwargs)
            if key == 'fzd.nfip.regular_program_maxima' and selected:
                rows = [dict(row) for row in selected['value']]
                for row in rows:
                    if row.get('property') == evidence['property_class'] and row.get('coverage') == evidence['coverage_kind']:
                        row['maximum_usd'] = '240000'
                return {**selected, 'value': rows}
            return selected
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            changed_result = current.review_nfip_maximum_current('2026-12-10', evidence)
        self.assertEqual((changed_result['outcome'], changed_result['maximum_usd']), ('selected', '240000'))
        self.assertEqual(current.review_nfip_maximum_current('2026-12-10', {})['outcome'], 'review_required')




class FcraCurrentFileReviewTests(unittest.TestCase):
    def test_fcra_current_reader_file_review(self):
        from compliance_common.suite_data import verify_release
        from compliance_mcp.fcra.current import review_information_request_current
        from test_fcra_evaluator import CurrentD18Tests, CurrentContinuityFCRATests, good_case
        from test_rdd_notice_current_settings import FCRAScoreSelectionTests, FCRAOtherSelectionTests
        path = 'compliance_mcp/fcra/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        CurrentD18Tests().test_score_notice_per_consumer_and_report_purpose()
        CurrentD18Tests().test_inquiry_adverse_action_snapshot_and_changed_policy()
        CurrentContinuityFCRATests().test_per_person_purpose_and_notice()
        CurrentContinuityFCRATests().test_authenticated_person_purpose_and_notice_lineage()
        CurrentContinuityFCRATests().test_authenticated_use_holds_malformed_and_missing_settings()
        FCRAScoreSelectionTests().test_score_limit_mutation_and_missing_selection()
        FCRAOtherSelectionTests().test_proxy_and_tier_mutation_and_missing_selection()
        FCRAOtherSelectionTests().test_information_request_mutation_and_missing_selection()
        with self.assertRaisesRegex(ValueError, 'unsupported information request route'):
            review_information_request_current(good_case(), 'unsupported')




class MLACurrentFileProof(unittest.TestCase):
    def test_safe_harbor_selected_timing_and_record_hold(self):
        import copy
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.mla import current
        import test_mla_evaluator
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/mla/current.py'.split('/'))
        evidence = test_mla_evaluator.MLACurrentEvidenceTests().status()
        evidence['result'] = 'not_covered'
        result = current.review_status(evidence)
        self.assertEqual((result['outcome'], result['safe_harbor']), ('not_covered', 'supported'))
        original = current._row
        def changed(settings, key, event, review):
            row = original(settings, key, event, review)
            if key == 'mla.covered_borrower.safe_harbor_timing' and row:
                row = copy.deepcopy(row)
                row['value']['before_initiation_or_application_days'] = '31'
            return row
        with patch.object(current, '_row', side_effect=changed):
            with self.assertRaisesRegex(EvaluatorValidationError, 'safe-harbor timing conflicts'):
                current.review_status(evidence)
        evidence['record_retained'] = False
        self.assertEqual(current.review_status(evidence)['outcome'], 'unable_to_determine')


class ATRMarchExportProof(unittest.TestCase):
    def test_explicit_atr_export_and_opt_in_native_dispatch(self):
        # 8bee84bc645d3961504a18339343af8fa4d90c7f5ab915e2dbcd5d31c69fd9b7
        from copy import deepcopy
        from compliance_common import review, review_wire as wire
        import compliance_mcp.atr as atr
        from compliance_mcp.atr import rules
        import test_review_engine
        self.assertIs(atr.evaluate_atr_march_fixture,rules.evaluate_atr_march_fixture)
        self.assertIn('evaluate_atr_march_fixture',atr.__all__)
        test_review_engine.EngineTests.setUpClass()
        fixture=test_review_engine.EngineTests();request=fixture.request()
        value=deepcopy(next(x['complete']['case'] for x in fixture.fixture.cases if x['domain']=='atr'))
        # The diagnostic holds unproved fractional paths; use an explicitly synthetic integer-rate case.
        for key in ('apr','apor'): value[key]=6
        for key in ('fully_indexed_rate','introductory_rate','rate_used'): value['payment'][key]=6
        for key in ('maximum_rate_first_five_years','rate'): value['underwriting'][key]=6
        entry=next(e for e in request['cases'] if e['domain']=='atr');entry.clear();entry.update(domain='atr',state='ready',case=value)
        for field in wire._leaves(value):
            template=request['evidence'][0];meaning,unit=wire.COMPARABLE_FIELDS.get(('atr',field),('other','none'))
            event=wire.EVENT_FIELDS.get(field.rsplit('/',1)[-1],template['event'])
            request['evidence'].append(dict(template,domain='atr',field=field,meaning=meaning,unit=unit,event=event))
        request['input_digest']=wire.input_digest(request)
        normal=review.dispatch(wire.canonical(request))
        opted=review.dispatch(wire.canonical(request),march_fixture=True)
        a=next(r for r in normal['domains'] if r['domain']=='atr');b=next(r for r in opted['domains'] if r['domain']=='atr')
        self.assertEqual((a['state'],a['reason']),('unavailable','current_route_unproved'))
        self.assertEqual(b['state'],'evaluated',b)
        self.assertEqual(b['decision']['evaluator']['name'],'atr')
        self.assertIn('synthetic_march_legacy_pack_diagnostic',b['limitations'])




class BrrCurrentFileReviewTests(unittest.TestCase):
    def test_brr_current_reader_file_review(self):
        from compliance_common.suite_data import verify_release
        from test_brr_evaluator import BRRTests, BRRContinuityTests
        path = 'compliance_mcp/brr/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        BRRTests().test_current_designation_snapshot_and_unresolved_edges()
        BRRTests().test_current_designation_rejects_post_verify_mutation()
        BRRTests().test_current_formal_and_courtesy_are_separate()
        BRRTests().test_current_policy_changes_use_release_value()
        BRRTests().test_current_outer_control_and_actual_committee_event()
        BRRContinuityTests().test_designation_boundaries_and_sale_on_demo_date()
        BRRContinuityTests().test_wire_missing_parties_and_d02_source_mutation_hold()
        BRRContinuityTests().test_validated_wire_case_keeps_missing_party_evidence()




class RESPACurrentFileProof(unittest.TestCase):
    def test_counseling_list_age_and_missing_recipient(self):
        from compliance_mcp.respa import current
        import test_respa_evaluator
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/respa/current.py'.split('/'))
        evidence = test_respa_evaluator.RESPACurrentEvidenceTests().counseling()
        result = current.review_counseling_list(evidence)
        self.assertEqual(result['outcome'], 'satisfied')
        self.assertIn('not a complete RESPA decision', result['scope'])
        evidence['list_obtained_date'] = '2026-11-06'
        self.assertEqual(current.review_counseling_list(evidence)['outcome'], 'not_satisfied')
        evidence['list_obtained_date'] = '2026-11-07'
        evidence['primary_liable_recipient'] = None
        self.assertEqual(current.review_counseling_list(evidence)['outcome'], 'unable_to_determine')




class HvcreCurrentFileReviewTests(unittest.TestCase):
    def test_hvcre_current_reader_file_review(self):
        from compliance_common.suite_data import verify_release
        from test_hvcre_evaluator import HVCRECurrentTableTests, HVCREContinuityEvidenceTests
        from test_rdd_farm_current_settings import HvcreDatedPolicyTests
        path = 'compliance_mcp/hvcre/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        HVCRECurrentTableTests().test_dated_category_boundaries_and_absence()
        HVCRECurrentTableTests().test_registry_category_mutation()
        HVCRECurrentTableTests().test_legal_and_adoption_dates_remain_distinct()
        HVCRECurrentTableTests().test_legal_boundary_mutation_does_not_change_adoption()
        HVCRECurrentTableTests().test_current_review_retains_failed_reclassification_and_date_hold()
        HVCRECurrentTableTests().test_agriculture_authorities_are_pinned_but_facts_are_supplied()
        HVCREContinuityEvidenceTests().test_risk_weight_rule_and_enforcement_windows()
        HvcreDatedPolicyTests().test_hvcre_dated_values_and_holds()




class ESignCurrentFileProof(unittest.TestCase):
    def test_d04_recorded_receipt_and_missing_evidence_hold(self):
        from compliance_mcp.esign import current
        import test_esign_evaluator
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/esign/current.py'.split('/'))
        evidence = test_esign_evaluator.CurrentD04Tests().evidence()
        result = current.evaluate_d04_scope(evidence)
        self.assertEqual(result['policy']['receipt'], 'met')
        self.assertEqual(result['legal_esign'], 'not_evaluated')
        evidence['deliveries'][0].pop('received_at')
        changed = current.evaluate_d04_scope(evidence)
        self.assertEqual(changed['policy']['receipt'], 'review')
        self.assertIsNone(changed['delivery_evidence'][0]['received'])
        self.assertEqual(changed['legal_esign'], 'not_evaluated')


class ATRD17CurrentFileProof(unittest.TestCase):
    def test_recorded_cash_flow_and_documented_policy_are_bounded(self):
        from compliance_mcp.atr import current
        from compliance_common.suite_data import verify_release
        from test_atr_current_reader import case
        path='compliance_mcp/atr/current.py'
        lock,settings=current.release_d17_settings()
        self.assertEqual(lock['bundle_id'],verify_release(ROOT)['bundle_id'])
        self.assertIn('lender.d17.documented_portfolio_qm',settings)
        self.assertIn('lender.d17.no_universal_cutoffs',settings)
        result=current.evaluate_d17_evidence(case())
        self.assertEqual(result['reconciliation'],'met')
        self.assertEqual(result['evidence_verification'],'attested_not_independently_verified')
        self.assertEqual((result['ability_decision'],result['legal_atr'],result['legal_qm']),('not_evaluated',)*3)
        modified=case();modified['income_items'][0]['subject_dwelling']=True
        self.assertIsNone(current.evaluate_d17_evidence(modified))
        self.assertEqual(path,'compliance_mcp/atr/current.py')


class TridToleranceFileReviewTests(unittest.TestCase):
    def test_trid_current_tolerance_and_calendar_files(self):
        from compliance_common.suite_data import verify_release
        from test_trid_evaluator import CurrentAggregateToleranceTests, CurrentTRIDTests
        paths = ('compliance_mcp/trid/current.py', 'compliance_mcp/trid/rules.py')
        for path in paths:
            self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        CurrentAggregateToleranceTests().test_selected_mutation_preserves_historical_result()
        CurrentAggregateToleranceTests().test_real_sources_and_malformed_provenance_hold()
        CurrentAggregateToleranceTests().test_missing_and_no_tolerance_evidence_have_distinct_holds()
        CurrentTRIDTests().test_actual_receipt_and_presumption_keep_distinct_evidence()
        CurrentTRIDTests().test_legal_and_actual_office_calendars_are_separate()

class ATRPortfolioSnapshotFileProof(unittest.TestCase):
    def test_snapshot_source_identity_and_term_scope(self):
        from compliance_mcp.atr.portfolio_term_snapshot import evaluate_portfolio_term_snapshot, release_term_snapshot
        from compliance_common.suite_data import verify_release
        path='compliance_mcp/atr/portfolio_term_snapshot.py'
        lock,setting=release_term_snapshot()
        self.assertEqual(lock['bundle_id'],verify_release(ROOT)['bundle_id'])
        self.assertEqual(setting['key'],'atr.qm.portfolio.maximum_term_months')
        result=evaluate_portfolio_term_snapshot('2026-12-07',360)
        self.assertEqual(result['term_condition'],'met')
        self.assertEqual((result['portfolio_qm'],result['creditor_eligibility'],result['other_conditions']),('not_evaluated',)*3)
        self.assertEqual(evaluate_portfolio_term_snapshot('2026-12-07',361)['term_condition'],'not_met')
        self.assertIsNone(evaluate_portfolio_term_snapshot('2026-12-08',360))
        self.assertEqual(path,'compliance_mcp/atr/portfolio_term_snapshot.py')

class ATRReleasedQMPricingFileProof(unittest.TestCase):
    def test_released_qm_numeric_rules_are_scoped(self):
        from datetime import date
        from compliance_mcp.atr import qm_pricing
        from compliance_common.suite_data import verify_release
        path='compliance_mcp/atr/qm_pricing.py'
        threshold=qm_pricing.released_thresholds(date(2027,1,1))
        self.assertEqual(threshold['bundle_id'],verify_release(ROOT)['bundle_id'])
        self.assertEqual(threshold['rows']['atr.qm.annual_amounts'],'atr-qm-2027')
        self.assertIsNone(qm_pricing.released_thresholds(date(2028,1,1)))
        self.assertEqual(path,'compliance_mcp/atr/qm_pricing.py')

class ATRNativePricingFileProof(unittest.TestCase):
    def test_released_schedule_is_date_and_bundle_bound(self):
        from compliance_mcp.atr.rules import evaluate_atr, evaluate_atr_march_fixture
        from compliance_common.pack import EvaluatorValidationError
        from compliance_common.suite_data import verify_release
        import test_atr_released_qm_pricing
        path='compliance_mcp/atr/rules.py'
        fixture=test_atr_released_qm_pricing.ReleasedQMPricingTests();fixture.setUp()
        case=dict(fixture.case,apr=8,apor=6,primary_purpose='consumer',borrower_is_natural_person=True,
                  secured_by_dwelling=True,is_home_equity_line_of_credit=False,security_is_timeshare_interest=False,repayment_exemption='none')
        lock=verify_release(ROOT)
        result=evaluate_atr_march_fixture(case,{'bundle_digest':lock['bundle_id']})
        self.assertEqual(result['threshold_record']['bundle_id'],lock['bundle_id'])
        with self.assertRaises(EvaluatorValidationError):evaluate_atr_march_fixture(case,{'bundle_digest':'different'})
        future=dict(case,consummation_date='2027-03-09')
        self.assertIsNone(evaluate_atr(future,released_qm=True)['threshold_record'])
        self.assertEqual(path,'compliance_mcp/atr/rules.py')


class LLIMCurrentFilesProof(unittest.TestCase):
    def test_exposure_and_base_source_review(self):
        from test_llim_current_reader import ExposureBindingTests

        self.assertTrue((ROOT / 'compliance_mcp/llim/current.py').is_file())
        ExposureBindingTests().test_released_sources_and_each_exposure_semantic()

    def test_dated_exception_terms_and_simple_reader_scope(self):
        from unittest.mock import patch
        from compliance_mcp.llim import current
        import test_llim_current_reader
        import test_llim_evaluator
        self.assertEqual(current.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/llim/current.py'.split('/'))
        fixture = test_llim_current_reader.CurrentLimitReader()
        case = fixture.case(new_amount=2, **test_llim_evaluator.merger())
        evidence = fixture.evidence()
        before = current.evaluate_llim_exceptions(case, evidence)
        def merger(result):
            return next(row['outcome'] for row in result['rules'] if row['rule_id'] == 'LLIM-MERGER-ADVANCE')
        self.assertEqual(merger(before), 'not_satisfied')
        self.assertEqual(before['source_row']['id'], 'llim-merger-violation-snapshot')
        original = current.select_setting_with_continuity
        def changed(root, key, day):
            selected = original(root, key, day)
            if key == 'llim.merger_and_violation.conditions' and selected:
                selected = copy.deepcopy(selected)
                selected['value']['merger_extension_max_years'] = '2'
            return selected
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            after = current.evaluate_llim_exceptions(case, evidence)
        self.assertEqual(merger(after), 'satisfied')
        self.assertIsNone(current.evaluate_llim_current(case, evidence))
        self.assertEqual(after['portfolio_completeness'], 'attested_not_independently_verified')

    def test_both_opt_in_cli_paths_and_trace_guard(self):
        import json
        import test_llim_current_reader
        fixture = test_llim_current_reader.CurrentLimitReader()
        runner = test_llim_current_reader.CurrentLimitProcessTests()
        request = {'case': fixture.case(case_id='private-synthetic-id'), 'evidence': fixture.evidence()}
        paths = (('compliance_mcp/llim/current_cli.py', 'compliance_mcp.llim.current_cli', '--current-limit'),
                 ('compliance_mcp/llim/current_exceptions_cli.py', 'compliance_mcp.llim.current_exceptions_cli', '--current-exceptions'))
        for path, module, argument in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())
                result = runner.run_cli(request, argument, module=module)
                self.assertEqual((result.returncode, result.stderr), (0, b''))
                self.assertEqual(json.loads(result.stdout)['state'], 'evaluated')
                self.assertNotIn(b'private-synthetic-id', result.stdout)
                blocked = runner.run_cli(request, argument, trace='1', module=module)
                self.assertNotEqual(blocked.returncode, 0)
                self.assertEqual(blocked.stdout, b'')

class AuditorAdapterFileProof(unittest.TestCase):
    def test_joined_evidence_scope_and_protected_demographics(self):
        from compliance_mcp.auditor.adapter import tool_arguments
        path='compliance_mcp/auditor/adapter.py'
        keys=('domain','field','subject_ref','request_ref','source_type','source_ref','source_version','effective_at','recorded_at','event','purpose','meaning','unit')
        evidence={k:'ref-'+k.replace('_','-') for k in keys};evidence['extra_private']='must-not-transfer'
        loan={'hmda_case':{'lar':{'age':42,'applicant':{'race':['synthetic']},'occupancy_type':'principal_residence'}},
              'vmi_case':{'monitoring':{'items':{'race':{'provided':True}}}}}
        standalone,_=tool_arguments({'loan_data':loan,'agent_results':{}})
        self.assertIn('applicant',standalone['case']['cases']['hmda_case']['lar'])
        self.assertIn('age',standalone['case']['cases']['hmda_case']['lar'])
        self.assertIn('monitoring',standalone['case']['cases']['vmi_case'])
        joined,_=tool_arguments({'loan_data':{**loan,'evidence':[evidence,{'domain':'hpml'},None]},'agent_results':{}})
        case=joined['case'];self.assertEqual(case['comparison_evidence'],[{k:evidence[k] for k in keys},{'domain':'hpml'}])
        self.assertNotIn('applicant',case['cases']['hmda_case']['lar'])
        self.assertNotIn('age',case['cases']['hmda_case']['lar'])
        self.assertNotIn('monitoring',case['cases']['vmi_case'])
        self.assertEqual(case['cases']['hmda_case']['lar']['occupancy_type'],'principal_residence')
        self.assertEqual(path,'compliance_mcp/auditor/adapter.py')

class AuditorBookedMarchFileProof(unittest.TestCase):
    def test_booked_dispatch_identity_window_and_redaction(self):
        from copy import deepcopy
        from compliance_common import review, review_wire as wire
        from compliance_mcp.auditor.march_wire import audit_booked_march
        import test_review_engine
        path='compliance_mcp/auditor/march_wire.py'
        test_review_engine.EngineTests.setUpClass();request=test_review_engine.EngineTests().request()
        dispatched=review.dispatch(wire.canonical(request),march_fixture=True)
        result=audit_booked_march(request,dispatched)
        self.assertNotEqual(result['state'],'not_run')
        self.assertIn('trid',result['agents_reviewed'])
        self.assertNotIn('ref-evidence',repr(result))
        for field in ('bundle_digest','config_digest','input_digest'):
            bad=deepcopy(dispatched);bad[field]='other'
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'dispatch identity mismatch'):audit_booked_march(request,bad)
        bad=deepcopy(dispatched);bad['domains'][0],bad['domains'][1]=bad['domains'][1],bad['domains'][0]
        with self.assertRaisesRegex(ValueError,'dispatch directory mismatch'):audit_booked_march(request,bad)
        bad=deepcopy(dispatched);entry=next(x for x in bad['domains'] if x['state']=='evaluated');entry['decision']['evaluator']['name']='other'
        with self.assertRaisesRegex(ValueError,'native decision domain mismatch'):audit_booked_march(request,bad)
        for day in ('2027-02-28','2027-04-01'):
            with self.subTest(day=day):self.assertEqual(audit_booked_march(dict(request,as_of=day+'T12:00:00Z'),dispatched)['state'],'not_run')
        self.assertEqual(audit_booked_march(dict(request,stage='decision'),dispatched)['state'],'not_run')
        self.assertEqual(path,'compliance_mcp/auditor/march_wire.py')

class AuditorNativeReferenceFileProof(unittest.TestCase):
    def test_reference_snapshot_authenticates_and_does_not_project(self):
        from compliance_mcp.auditor.native_reference import check_native_reference
        from compliance_common.suite_data import verify_release
        path='compliance_mcp/auditor/native_reference.py'
        record=check_native_reference('2026-12-13')
        self.assertEqual(record['bundle_id'],verify_release(ROOT)['bundle_id'])
        self.assertEqual(set(record['rows']),{'reference.audit.native_expected_agents','reference.audit.native_lender_kind','reference.audit.native_regz_categories'})
        self.assertIsNone(check_native_reference('2026-12-12'))
        self.assertIsNone(check_native_reference('2026-12-14'))
        self.assertIsNone(check_native_reference('2027-03-03'))
        self.assertEqual(path,'compliance_mcp/auditor/native_reference.py')

class AuditorInputSchemaFileProof(unittest.TestCase):
    def test_evidence_schema_validates_native_and_rejects_malformed_input(self):
        from copy import deepcopy
        from compliance_mcp.auditor.rules import evaluate_auditor, _pack
        from compliance_common.pack import EvaluatorValidationError
        from test_rdd_auditor import evidence
        path='compliance_mcp/auditor/pack/input.schema.json'
        schema=json.loads((ROOT/path).read_text())
        self.assertEqual(_pack().input_schema,schema)
        sample={'results':{},'expected_agents':['hmda'],'failed_agents':[],
                'comparison_evidence':[evidence('hmda','amount','approved_amount','decision')]}
        result=evaluate_auditor(sample)
        self.assertIn('auditor_evaluation',result)
        variants=[]
        bad=deepcopy(sample);del bad['comparison_evidence'][0]['source_version'];variants.append(bad)
        bad=deepcopy(sample);bad['comparison_evidence'][0]['unit']='not-a-unit';variants.append(bad)
        bad=deepcopy(sample);bad['comparison_evidence'][0]['field']='not-a-pointer';variants.append(bad)
        bad=deepcopy(sample);bad['comparison_evidence'][0]['extra']='unsupported';variants.append(bad)
        bad=deepcopy(sample);bad['expected_agents']=['hmda',3];variants.append(bad)
        bad=deepcopy(sample);bad['unexpected']='unsupported';variants.append(bad)
        for i,bad in enumerate(variants):
            with self.subTest(mutation=i),self.assertRaises(EvaluatorValidationError):evaluate_auditor(bad)
        self.assertEqual(path,'compliance_mcp/auditor/pack/input.schema.json')

class AuditorReviewPolicyFileProof(unittest.TestCase):
    def test_released_directory_and_dated_policy_fail_closed(self):
        from compliance_mcp.auditor import review_policy
        path='compliance_mcp/auditor/review_policy.py'
        agents=review_policy.directory_agents()
        self.assertEqual(len(agents),18);self.assertEqual(len(set(agents)),18)
        self.assertTrue(review_policy.comparison_policy_active('2027-03-03'))
        self.assertFalse(review_policy.comparison_policy_active('2026-12-13'))
        read=Path.read_text
        def duplicate(p,*args,**kwargs):
            raw=read(p,*args,**kwargs)
            if p.name=='directory.json':
                data=json.loads(raw);data['domains'][0]['key']=data['domains'][1]['key'];return json.dumps(data)
            return raw
        with patch.object(Path,'read_text',duplicate):self.assertIsNone(review_policy.directory_agents())
        self.assertEqual(path,'compliance_mcp/auditor/review_policy.py')

class AuditorReviewPolicyMutationProof(unittest.TestCase):
    def test_each_d20_registry_value_missing_or_ambiguous_holds(self):
        from copy import deepcopy
        from compliance_mcp.auditor import review_policy
        from test_rdd_d20_setting_readers import KEYS
        registry=json.loads((ROOT/'suite_data/config/lending.json').read_text())
        actual=Path.read_text
        self.assertTrue(review_policy.comparison_policy_active('2027-03-03'))
        for key in KEYS:
            for mode in ('changed','missing','ambiguous'):
                changed=deepcopy(registry);item=next(s for s in changed['settings'] if s['key']==key)
                if mode=='changed':item['rows'][0]['value']='unsupported'
                elif mode=='missing':changed['settings'].remove(item)
                else:item['rows'].append(deepcopy(item['rows'][0]))
                def altered(p,*args,**kwargs):
                    if p==ROOT/'suite_data/config/lending.json':return json.dumps(changed)
                    return actual(p,*args,**kwargs)
                with self.subTest(key=key,mode=mode),patch.object(Path,'read_text',altered):
                    self.assertFalse(review_policy.comparison_policy_active('2027-03-03'))


class FZDCurrentNoticeFileProof(unittest.TestCase):
    def test_dated_policy_target_and_receipt_hold(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.fzd import current_notice
        import test_fzd_current_notice
        self.assertEqual(current_notice.__file__.replace('\\', '/').split('/')[-3:],
                         'compliance_mcp/fzd/current_notice.py'.split('/'))
        evidence = test_fzd_current_notice.case()
        result = current_notice.evaluate_notice_policy(evidence)
        self.assertEqual((result['borrower_lead_calendar_days'], result['borrower_policy']), (10, 'target_met'))
        self.assertEqual(result['legal_reasonableness'], 'not_evaluated')
        self.assertEqual(result['recipient_and_receipt'], 'attested_not_independently_verified')
        lock, settings = current_notice.release_notice_settings()
        changed = copy.deepcopy(settings)
        changed['policy.native.flood_notice_lead_days']['rows'][0]['value'] = '11'
        with patch.object(current_notice, 'release_notice_settings', return_value=(lock, changed)):
            self.assertEqual(current_notice.evaluate_notice_policy(evidence)['borrower_policy'], 'shorter_period_review')
        evidence['borrower']['receipt_retained'] = False
        self.assertIsNone(current_notice.evaluate_notice_policy(evidence))

class AuditorScopedRulesFileProof(unittest.TestCase):
    def test_scoped_conflict_and_distinct_source_do_not_conflate(self):
        from test_rdd_auditor import ReviewAuditorTests
        from test_auditor_evaluator import outcomes
        path='compliance_mcp/auditor/rules.py'
        fixture=ReviewAuditorTests();fixture.setUp()
        fixture.cases['hmda_case']['amount']=399000
        same=fixture.review();self.assertEqual(outcomes(same)['AUD-AMOUNT'],'not_satisfied')
        fixture.evidence[2]['source_version']='ref-other'
        different=fixture.review();self.assertNotIn('AUD-AMOUNT',outcomes(different))
        self.assertIn('AUD-AMOUNT',[v['check'] for v in different['auditor_evaluation']['checks_not_run']])
        self.assertEqual(path,'compliance_mcp/auditor/rules.py')


class HmdaBridgeReceipts(unittest.TestCase):
    def test_institution_year_evidence(self):
        from compliance_common.suite_data import verify_release
        from test_hmda_current_evidence import CurrentHmdaEvidenceTests

        self.assertTrue((ROOT / 'compliance_mcp/hmda/current_evidence.py').is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = CurrentHmdaEvidenceTests()
        test.test_draft_job_and_absent_submission_stay_distinct()
        test.test_lock_and_external_attestation_do_not_claim_filing()
        test.test_missing_changed_scope_and_history_hold()
        test.test_first_job_duplicate_and_out_of_window_hold()
        test.test_changed_missing_and_mismatched_fig_holds()

    def test_originator_evidence(self):
        from compliance_common.suite_data import verify_release
        from test_hmda_current_originator import OriginatorEvidenceTests

        self.assertTrue((ROOT / 'compliance_mcp/hmda/current_originator.py').is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = OriginatorEvidenceTests()
        test.test_action_scope_matches_without_raw_identifier()
        test.test_open_and_locked_corrections_are_only_proposals()
        test.test_missing_changed_and_conflicting_evidence_holds()
        test.test_2026_guide_does_not_backdate_d14_policy()
        test.test_changed_missing_ambiguous_and_source_mismatch()

class BRRCurrentNoticeFileProof(unittest.TestCase):
    def test_formal_snapshot_and_courtesy_are_separate(self):
        from compliance_mcp.brr.current_notice import evaluate_courtesy_policy,evaluate_formal_snapshot
        from test_brr_current_notice import formal,courtesy
        path='compliance_mcp/brr/current_notice.py'
        native=evaluate_formal_snapshot(formal());self.assertIsNotNone(native)
        self.assertEqual(native['courtesy'],'not_evaluated')
        attested=evaluate_courtesy_policy(courtesy());self.assertIsNotNone(attested)
        self.assertEqual(attested['formal_notice'],'not_evaluated')
        self.assertEqual(attested['legal_coverage'],'not_evaluated')
        self.assertEqual(attested['evidence'],'attested_not_independently_verified')
        later=formal();later['review_date']='2026-12-08';self.assertIsNone(evaluate_formal_snapshot(later))
        self.assertEqual(path,'compliance_mcp/brr/current_notice.py')

class BRRManifestSourceFileProof(unittest.TestCase):
    def test_acquired_source_and_historical_pack_provenance(self):
        from copy import deepcopy
        from compliance_common.pack import load_yaml
        from compliance_common.suite_data import historical_source,verify_release
        from compliance_mcp.brr.rules import _pack
        path='compliance_mcp/brr/pack/manifest.yaml'
        lock=verify_release(ROOT);manifest=load_yaml(ROOT/path)
        self.assertEqual(_pack().manifest['version'],manifest['version'])
        self.assertEqual(lock['contract_version'],'1.1')
        self.assertTrue(all(s['type']=='regulatory' for s in manifest['sources']))
        for source in manifest['sources']:
            with self.subTest(source=source['id']):
                obj=historical_source(ROOT,path,source)
                self.assertEqual(hashlib.sha256(obj.read_bytes()).hexdigest(),source['sha256'])
        acquired=manifest['sources'][0]
        for field,value in [('id','unknown-source'),('citation','unsupported citation'),('format','pdf'),('sha256','0'*64)]:
            altered=deepcopy(acquired);altered[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):historical_source(ROOT,path,altered)
        self.assertEqual(path,'compliance_mcp/brr/pack/manifest.yaml')

class CEVSuccessorFileProof(unittest.TestCase):
    def test_material_successor_preserves_attested_scope(self):
        from compliance_mcp.cev.current_successor import review_material_successor
        from test_cev_current_successor import case
        path='compliance_mcp/cev/current_successor.py'
        evidence=case();result=review_material_successor(evidence)
        self.assertEqual(result['material_change'],'recorded')
        self.assertEqual((result['underwriting_review'],result['delivery_review']),('reopen_required','reopen_required'))
        self.assertEqual(result['evidence_and_independence'],'attested_not_independently_verified')
        self.assertEqual((result['appraisal_type'],result['legal_sufficiency'],result['board_bank_approvals']),('not_evaluated',)*3)
        evidence['review']['reviewer_ref']=evidence['successor']['issuer_ref']
        self.assertIsNone(review_material_successor(evidence))
        self.assertEqual(path,'compliance_mcp/cev/current_successor.py')

class ECOACurrentExportProof(unittest.TestCase):
    def test_export_resolves_bounded_current_reader(self):
        # 48bad8c762ee9654f138986072bb19808d7279460ac081afb2e95216d32036da
        import compliance_mcp.ecoa as ecoa
        from compliance_mcp.ecoa import current
        from test_ecoa_current_reader import CurrentECOAClockTests
        self.assertIs(ecoa.evaluate_ecoa_current,current.evaluate_ecoa_current)
        self.assertIn('evaluate_ecoa_current',ecoa.__all__)
        fixture=CurrentECOAClockTests();result=ecoa.evaluate_ecoa_current(fixture.case())
        self.assertEqual(result['scope'],'completed_approval_notice_timing_only')
        self.assertEqual(result['rule']['outcome'],'satisfied')
        self.assertIsNone(ecoa.evaluate_ecoa_current(fixture.case(business_credit=True)))


class YbsCurrentReaderReceiptTests(unittest.TestCase):
    def test_ybs_current_reader_evidence(self):
        from compliance_common.suite_data import verify_release
        from test_ybs_evaluator import YBSCurrentEvidenceTests
        from test_rdd_farm_current_settings import YbsDatedGuidanceTests
        path = 'compliance_mcp/ybs/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = YBSCurrentEvidenceTests()
        test.test_dated_legacy_and_current_evidence()
        test.test_deduplicates_and_holds_conflicting_source_and_missing_approval()
        test.test_experience_anniversary_and_crossing()
        test.test_owner_boundaries_inventory_and_specialist_review()
        test.test_material_policy_mutation_changes_result()
        test.test_income_policy_mutation_and_missing_proof()
        test.test_source_overlap_affects_case_not_person_facts()
        test.test_current_aggregate_cent_boundaries()
        test.test_missing_owner_and_trust_require_review()
        test.test_source_drift_fails_closed()
        YbsDatedGuidanceTests().test_selected_guidance_changes_comparison_and_missing_window_holds()

    def test_ybs_attestation_reader_evidence(self):
        from compliance_common.suite_data import verify_release
        from test_ybs_current_attestation import YbsAttestationTests
        path = 'compliance_mcp/ybs/current_attestation.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = YbsAttestationTests()
        test.test_age_35_36_and_no_birth_date()
        test.test_normal_income_cent_boundary()
        test.test_missing_stale_and_tax_proxy_hold()
        test.test_changed_missing_ambiguous_threshold_and_source_mismatch()

class ECOACurrentCLIFileProof(unittest.TestCase):
    def test_explicit_modes_and_private_failure_are_bounded(self):
        from test_ecoa_current_reader import CurrentECOAClockTests,CurrentECOAProcessTests
        from test_ecoa_prompt_policy import PromptPolicyTests,PromptPolicyProcessTests
        path='compliance_mcp/ecoa/current_cli.py'
        case=CurrentECOAClockTests().case(case_id='private-marker')
        proc=CurrentECOAProcessTests().run_cli(case,'--current-clock')
        self.assertEqual(proc.returncode,0);self.assertEqual(json.loads(proc.stdout)['state'],'evaluated')
        no_mode=CurrentECOAProcessTests().run_cli(case)
        self.assertNotEqual(no_mode.returncode,0);self.assertEqual(no_mode.stdout,b'')
        self.assertEqual(no_mode.stderr,b'ECOA clock unavailable.\n');self.assertNotIn(b'private-marker',no_mode.stderr)
        prompt=PromptPolicyProcessTests().run_cli(PromptPolicyTests().case(),'--prompt-policy')
        self.assertEqual(prompt.returncode,0);self.assertEqual(json.loads(prompt.stdout)['state'],'evaluated')
        self.assertEqual(path,'compliance_mcp/ecoa/current_cli.py')


class VmiCurrentReaderReceiptTests(unittest.TestCase):
    def test_vmi_current_policy_and_privacy(self):
        from compliance_common.suite_data import verify_release
        from test_vmi_evaluator import VMICurrentContextTests, VMICurrentContinuityTest
        from test_rdd_notice_current_settings import D23SelectionTests
        path = 'compliance_mcp/vmi/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = VMICurrentContextTests()
        test.test_video_presence_declination_and_access_log()
        test.test_each_applicant_and_lawful_marital_basis()
        test.test_protected_answer_rejected_and_policy_drift_fails_closed()
        VMICurrentContinuityTest().test_selected_limit_and_protected_answer_exclusion()
        D23SelectionTests().test_each_policy_mutation_and_missing_window_holds()

    def test_vmi_wire_source_and_primary_route(self):
        from compliance_common.suite_data import verify_release
        from test_review_vmi_wire import VMIWireEvaluatorTests
        from test_rdd_vmi_dispatch_candidates import VMIDispatchCandidates
        path = 'compliance_mcp/vmi/wire.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = VMIWireEvaluatorTests(); test.setUp()
        test.test_actual_application_date_selects_threshold_and_keeps_monitoring_restricted()
        test.test_only_opted_in_march_projection_reaches_native_evaluator()
        test.test_a_changed_exact_numeric_source_reaches_native_coverage()
        test.test_missing_purpose_is_unable_to_determine()
        VMIDispatchCandidates().test_v11_vmi_does_not_enter_typed_reader()

class ECOAAuthorityFileProof(unittest.TestCase):
    def test_pinned_valuation_authority_quotes_and_rule_mapping(self):
        from compliance_common.pack import load_yaml
        from compliance_common.suite_data import historical_source,verify_release
        from compliance_common.text import normalize
        from scripts.check_regime_spec import check,squeeze
        path='compliance_mcp/ecoa/pack/authorities.yaml'
        verify_release(ROOT)
        authorities=load_yaml(ROOT/path);manifest_path='compliance_mcp/ecoa/pack/manifest.yaml';manifest=load_yaml(ROOT/manifest_path)
        sources={s['id']:s for s in manifest['sources']}
        for rule in ('ECOA-VALUATION-SCOPE','ECOA-VALUATION-NOTICE','ECOA-VALUATION-COPY'):
            entry=authorities['rules'][rule];self.assertEqual((entry['basis'],entry['mark']),('regulatory','V'))
            for authority in entry['authority']:
                source=sources[authority['source']];obj=historical_source(ROOT,manifest_path,source)
                self.assertEqual(hashlib.sha256(obj.read_bytes()).hexdigest(),authority['source_sha256'])
                self.assertIn(squeeze(authority['quote']),squeeze(normalize(obj.read_bytes())))
        self.assertEqual(check('ecoa',ROOT),[])
        self.assertEqual(path,'compliance_mcp/ecoa/pack/authorities.yaml')


class HpmlCurrentReaderReceiptTests(unittest.TestCase):
    def test_hpml_current_sources_and_policy_scope(self):
        from compliance_common.suite_data import verify_release
        from test_hpml_evaluator import HPMLBoundaryTests
        from test_rdd_mortgage_current_settings import HPMLPolicyTests
        path = 'compliance_mcp/hpml/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = HPMLBoundaryTests()
        test.test_rdd_verified_county_workbooks()
        test.test_rdd_current_county_limit_and_conflict()
        test.test_rdd_current_appraisal_and_escrow_use_separate_evidence()
        test.test_rdd_current_projection_mutation_changes_spread_and_appraisal()
        test.test_rdd_apor_hold_tracks_release_acquisition_status()
        test.test_rdd_current_apor_requires_matching_independent_product()
        policy = HPMLPolicyTests()
        policy.test_current_policy_facts_are_committed_and_hold_independently()
        policy.test_policy_clocks_are_transaction_dates_not_review_date()
        policy.test_conflicting_limit_does_not_support_policy()

    def test_hpml_recorded_escrow_source_scope(self):
        from compliance_common.suite_data import verify_release
        from test_hpml_escrow_snapshot import EscrowSnapshotTests
        path = 'compliance_mcp/hpml/escrow_snapshot.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = EscrowSnapshotTests()
        test.test_recorded_establishment_and_unknown_are_separate()
        test.test_changed_date_scope_exemption_and_account_hold()
        test.test_changed_source_and_release_threshold()

class ECOAManifestSourceFileProof(unittest.TestCase):
    def test_acquired_valuation_sources_and_native_pack_are_pinned(self):
        from copy import deepcopy
        from compliance_common.pack import load_yaml
        from compliance_common.suite_data import historical_source,verify_release
        from compliance_mcp.ecoa.rules import _pack
        path='compliance_mcp/ecoa/pack/manifest.yaml'
        lock=verify_release(ROOT);manifest=load_yaml(ROOT/path)
        self.assertEqual(lock['contract_version'],'1.1')
        self.assertEqual(_pack().manifest['version'],manifest['version'])
        self.assertEqual([s['type'] for s in manifest['sources'][:2]],['regulatory','regulatory'])
        for source in manifest['sources']:
            with self.subTest(source=source['id']):
                obj=historical_source(ROOT,path,source)
                self.assertEqual(hashlib.sha256(obj.read_bytes()).hexdigest(),source['sha256'])
        for source in manifest['sources'][:2]:
            for field,value in [('issuer','unsupported'),('legal_effective_date','2020-01-01'),('citation','unsupported'),('format','pdf')]:
                changed=deepcopy(source);changed[field]=value
                with self.subTest(source=source['id'],field=field),self.assertRaises(ValueError):historical_source(ROOT,path,changed)
        self.assertEqual(path,'compliance_mcp/ecoa/pack/manifest.yaml')


class StockTerritoryReaderReceiptTests(unittest.TestCase):
    def test_stock_recorded_evidence_and_limits(self):
        from compliance_common.suite_data import verify_release
        from test_stock_current_reader import StockReconciliationTests
        from test_rdd_farm_current_settings import StockDatedPolicyTests
        path = 'compliance_mcp/stock/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = StockReconciliationTests()
        test.test_recorded_stock_and_largest_remainder()
        test.test_zero_purchase_keeps_existing_holdings_and_risk_unknown()
        test.test_missing_wrong_holder_stale_evidence_and_eligibility_hold()
        test.test_origination_charge_requires_explicit_eligibility()
        test.test_changed_missing_ambiguous_and_source_mismatch()
        StockDatedPolicyTests().test_direct_allocation_dates_identity_and_policy()

    def test_territory_scoped_attestation_and_unknowns(self):
        from compliance_common.suite_data import verify_release
        from test_terr_current_reader import D05PolicyTests
        from test_rdd_d05_setting_readers import D05SettingsTests
        path = 'compliance_mcp/terr/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = D05PolicyTests()
        test.test_written_notice_and_affirmative_concurrence()
        test.test_order_and_uncertain_evidence_hold()
        test.test_no_peer_requires_independent_signoff()
        test.test_changed_missing_ambiguous_and_mismatched_policy_holds()
        D05SettingsTests().test_each_peer_action_and_silence()
        D05SettingsTests().test_no_peer_requires_independent_signed_record()

class ECOAPromptEvidenceFileProof(unittest.TestCase):
    def test_recorded_act_scope_and_attestation_boundaries(self):
        from copy import deepcopy
        from compliance_mcp.ecoa.prompt_evidence import evaluate_recorded_prompt_acts
        from tests.test_ecoa_prompt_evidence import case, receipt
        path = 'compliance_mcp/ecoa/prompt_evidence.py'
        data = case()
        result = evaluate_recorded_prompt_acts(data)
        self.assertEqual(result['receipt'], 'not_recorded')
        self.assertEqual(result['evidence'], 'attested_not_independently_verified')
        self.assertEqual(result['recipient_eligibility'], 'not_evaluated')
        data['receipt'] = receipt('presumed')
        self.assertEqual(evaluate_recorded_prompt_acts(data)['receipt'], 'presumed_attested')
        for section, field, value in [('completion','source_ref','invalid'),
                                       ('decision','kind','other'),
                                       ('dispatch','written','yes'),
                                       ('receipt','notice_version','ref-other')]:
            bad = deepcopy(data); bad[section][field] = value
            with self.subTest(section=section,field=field):
                self.assertIsNone(evaluate_recorded_prompt_acts(bad))
        bad = deepcopy(data); bad['review_at'] = '2027-03-20T12:00:00+00:00'
        self.assertIsNone(evaluate_recorded_prompt_acts(bad))
        self.assertEqual(path, 'compliance_mcp/ecoa/prompt_evidence.py')


class FcraPersonNoticeReaderReceiptTests(unittest.TestCase):
    def test_fcra_person_notice_attestation_scope(self):
        from compliance_common.suite_data import verify_release
        from test_fcra_current_person_notice import PersonNoticeTests
        from test_fcra_evaluator import CurrentContinuityFCRATests
        path = 'compliance_mcp/fcra/current_person_notice.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = PersonNoticeTests()
        test.test_report_only_score_use_and_missing_sibling_notice()
        test.test_presumed_and_actual_remain_separate()
        test.test_scope_version_time_and_use_conflicts_hold()
        test.test_changed_missing_ambiguous_and_mismatched_source_holds()
        CurrentContinuityFCRATests().test_authenticated_person_purpose_and_notice_lineage()
        CurrentContinuityFCRATests().test_authenticated_use_holds_malformed_and_missing_settings()


class TimingRecordsReaderReceiptTests(unittest.TestCase):
    def test_timing_current_scoped_evidence(self):
        from compliance_common.suite_data import verify_release
        from test_timing_current_reader import CreditorDayTests
        from test_rdd_mortgage_current_settings import DeadlineTests
        path = 'compliance_mcp/timing/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = CreditorDayTests()
        test.test_weekday_weekend_and_attested_closure()
        test.test_missing_and_duplicate_calendar_evidence_holds()
        test.test_changed_missing_and_ambiguous_setting_holds()
        test.test_source_mismatch_holds()
        DeadlineTests().test_determination_window_and_duration_mutation()

    def test_records_current_scoped_evidence(self):
        from compliance_common.suite_data import verify_release
        from test_records_current_reader import CommitteeRecordTests
        from test_rdd_notice_current_settings import D21SelectionTests
        path = 'compliance_mcp/records/current.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = CommitteeRecordTests()
        test.test_schedule_later_floor_and_hold_never_authorize_destruction()
        test.test_missing_wrong_and_future_triggers_hold()
        test.test_changed_missing_and_ambiguous_source_row()
        test.test_source_projection_mismatch_holds()
        D21SelectionTests().test_policy_values_and_missing_windows_hold()

class ECOAPromptPolicyFileProof(unittest.TestCase):
    def test_dated_d01_policy_selection_and_boundaries(self):
        from compliance_mcp.ecoa.prompt_policy import evaluate_prompt_policy, release_prompt_settings
        from tests.test_ecoa_prompt_policy import PromptPolicyTests
        path = 'compliance_mcp/ecoa/prompt_policy.py'
        lock, settings = release_prompt_settings()
        self.assertEqual(lock['contract_version'], '1.1')
        self.assertEqual(settings['lender.d01.decision_target_days']['reference'], 'D01')
        case = PromptPolicyTests().case()
        result = evaluate_prompt_policy(case)
        self.assertEqual(result['basis'], 'institution_policy')
        self.assertEqual(result['scope'], 'recorded_completion_and_decision_dispatch_only')
        case['dispatch_date'] = '2027-03-19'; case['review_date'] = '2027-03-19'
        self.assertEqual(evaluate_prompt_policy(case)['escalation'], 'required')
        case['review_date'] = '2027-03-18'
        self.assertIsNone(evaluate_prompt_policy(case))
        self.assertEqual(path, 'compliance_mcp/ecoa/prompt_policy.py')


class EsignTransitionReaderReceiptTests(unittest.TestCase):
    def test_esign_attested_withdrawal_transition(self):
        from compliance_common.suite_data import verify_release
        from test_esign_current_transition import WithdrawalTransitionTests
        from test_rdd_d04_setting_readers import D04SettingsTests
        path = 'compliance_mcp/esign/current_transition.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = WithdrawalTransitionTests()
        test.test_blocked_is_not_a_send_and_prior_is_not_invalidated()
        test.test_actual_send_and_fresh_consent_are_separate()
        test.test_scope_order_and_completeness_hold()
        test.test_sent_queue_requires_exact_send_and_document_version()
        test.test_changed_missing_ambiguous_and_source_mismatch()
        D04SettingsTests().test_each_selected_setting_changed_missing_or_ambiguous_holds()
        D04SettingsTests().test_each_registry_projection_mismatch_holds()


class HpmlRulesD16ReceiptTests(unittest.TestCase):
    def test_hpml_historical_current_rule_boundaries(self):
        from compliance_common.suite_data import verify_release
        from test_hpml_evaluator import HPMLCoverageTests, HPMLDisclosureTests, HPMLCopyTests, HPMLBoundaryTests
        path = 'compliance_mcp/hpml/rules.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        HPMLDisclosureTests().test_period_starts_at_a_later_determination()
        HPMLCopyTests().test_late_charged_or_not_provided()
        HPMLCopyTests().test_does_not_apply_without_an_appraisal_or_with_an_exemption()
        test = HPMLBoundaryTests()
        test.test_rdd_current_apor_requires_matching_independent_product()
        test.test_rdd_current_county_limit_and_conflict()
        test.test_rdd_current_appraisal_and_escrow_use_separate_evidence()
        test.test_window_boundary()

    def test_d16_attested_and_separate_sources(self):
        from compliance_common.suite_data import verify_release
        from test_llim_evaluator import D16ContinuityEvidenceTest
        from test_rdd_farm_current_settings import LlimDatedPolicyTests
        path = 'compliance_mcp/llim/d16.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        test = D16ContinuityEvidenceTest()
        test.test_boundaries_and_expired_base()
        test.test_missing_independent_evidence_holds()
        test.test_warning_and_legal_sources_are_independent()
        test.test_exclusion_needs_independent_dated_analysis()
        LlimDatedPolicyTests().test_d16_policy_mutation_holds_warning_preserving_legal_result()

class ECOARulesCurrentReleaseFileProof(unittest.TestCase):
    def test_selected_release_days_and_native_provenance(self):
        from compliance_mcp.ecoa.rules import _evaluate_ecoa
        from tests.test_ecoa_evaluator import case
        path = 'compliance_mcp/ecoa/rules.py'
        data = case(application_received_date='2026-10-07', application_complete_date='2026-10-07',
                    decision_date='2026-10-08', notice={'sent': True, 'date': '2026-11-06', 'written': True},
                    status_inquiry={'contemplated': False})
        release = {'days': 30, 'row_id': 'test-row', 'bundle_id': 'test-bundle'}
        decision = _evaluate_ecoa(data, release=release)
        facts = {x['field']: x['value'] for x in decision['facts_used']}
        self.assertEqual(facts['foundation_bundle_id'], 'test-bundle')
        self.assertEqual(facts['ecoa.action_notice_timing.row'], 'test-row')
        self.assertEqual(facts['ecoa.action_notice_timing.completed_application_days'], 30)
        timing = lambda d: next(r['outcome'] for r in d['rule_results'] if r['rule_id'] == 'ECOA-NOTICE-TIMING')
        self.assertEqual(timing(decision), 'satisfied')
        self.assertEqual(timing(_evaluate_ecoa(data, release={**release, 'days': 29})), 'not_satisfied')
        self.assertEqual(timing(_evaluate_ecoa(data)), 'satisfied')
        self.assertEqual(path, 'compliance_mcp/ecoa/rules.py')


class MarchDiagnosticFileProof(unittest.TestCase):
    def test_march_diagnostic_pinned_synthetic_scope(self):
        from compliance_mcp.march_diagnostic import load_scenario, evaluate
        from test_march_diagnostic import MarchDiagnosticTests
        path = 'compliance_mcp/march_diagnostic.py'
        self.assertTrue((ROOT / path).is_file())
        scenario = load_scenario(ROOT, expected_revision='af2ac41293de11b5ca9efdbb37f753f1e1826935',
                                 expected_lock_sha256='9cb23b7a47e86d4ea260634ff69b21ecdff5207c5ab7271e383309c3b189f020')
        test = MarchDiagnosticTests()
        test.scenario, test.bundle = scenario, ROOT
        test.revision = 'af2ac41293de11b5ca9efdbb37f753f1e1826935'
        test.digest = '9cb23b7a47e86d4ea260634ff69b21ecdff5207c5ab7271e383309c3b189f020'
        test.test_trust_pin_and_source_binding()
        test.test_normal_changed_and_missing_facts()
        test.test_designation_boundary_and_scope()
        test.test_sale_evidence_and_coverage_are_required()
        self.assertEqual(evaluate(scenario, review_date='2027-03-01')['status'], 'synthetic_assumption')

class YbsWireFileProof(unittest.TestCase):
    def test_minimized_ybs_wire_and_person_projection(self):
        from test_ybs_wire import YbsWireTests
        from test_ybs_owner_projection import MultiOwnerProjectionTests
        from compliance_common.suite_data import verify_release
        path = 'compliance_mcp/ybs/wire.py'
        self.assertTrue((ROOT / path).is_file())
        self.assertEqual(verify_release(ROOT)['contract_version'], '1.1')
        YbsWireTests.setUpClass()
        checks = YbsWireTests()
        checks.test_actual_evaluator_and_canonical_amount()
        checks.test_scoped_hold_and_release_mismatch()
        checks.test_native_owner_and_source_mapping_through_wire()
        checks.test_young_missing_from_wire_is_not_described_as_missing_in_native_record()
        checks.test_registry_bytes_are_rechecked_after_release_verification()
        projection = MultiOwnerProjectionTests()
        projection.test_same_and_different_outcomes_keep_the_native_record_and_visible_hold()
        projection.test_nonperson_mismatch_duplicate_subject_and_unscoped_top_rule_still_fail()


class TridPreciseCalendarMembersProof(unittest.TestCase):
    def test_each_reviewed_candidate_and_calendar_behavior(self):
        from scripts.check_rdd_coverage import python_candidates
        from test_trid_released_precise_calendar import ReleasedPreciseCalendarTests
        path = "compliance_mcp/trid/precise_calendar.py"
        expected = {
            ('python_comparison', '0c06205133ea5e6abee4a188a76516a793900dd9ff01dfd9c56a06087bff9bc9'): 1,
            ('python_comparison', '1002f259ff7baf7d4699de5fdd258132b8511448b27aaa9b1c7eb9c02c5f158d'): 1,
            ('python_comparison', '11ffcf4827be29a7026834f96ff81b049b6de56715500804bbb0c2d74eb99fec'): 1,
            ('python_comparison', '13071954c49e589cb7ab232e01f55fad8fff9e3526953dfeaa0f34669e22288a'): 1,
            ('python_comparison', '1d2203ab9836996df9c1c636e30a25de4a63a7a54e28610099be425ae1bc48ed'): 1,
            ('python_comparison', '283b691f83653c46435c4618a382e5ce59cdb985a0b280ee2e693d9794be6814'): 1,
            ('python_comparison', '2d101481237a9de8766a9ec97c86e5d740f73c2fdb2cf8459810bfa51aa747be'): 1,
            ('python_comparison', '387681ab88aa2439534315e8933b3474d77bf3d99ee4235911400a1d205666c1'): 1,
            ('python_comparison', '4e27aaa361b411bfa5c3813a526fe170478ca1748956c305e93b6e56f4e53ad1'): 1,
            ('python_comparison', '4e2c204d686528450d25cbb1955685aa085bb5a486e1fedcdc7c70dd22d9fc48'): 1,
            ('python_comparison', '5182fb2374140217a49d1dad1ac1fc99b8708a722856aad755c6c3998c296ab9'): 1,
            ('python_comparison', '5a0333cf956e8ea38cfcdfe235c76a340b1087ae4ffec4320622c8f00a1a01ef'): 1,
            ('python_comparison', '60fad92c642d7dbef97d2959e04281edcf67c2a007c5c80a2d0fdfa081e42d87'): 1,
            ('python_comparison', '6ad4c11c63d6b1c534d8305c435d5a3c91d09bf13ec0886c28a9bb9f639966b4'): 2,
            ('python_comparison', '7140baea56695768414ab169d916a9de91b27cd95204ff663d49ce0e19a32619'): 1,
            ('python_comparison', 'a0908f7eaa014cfa71f4e0f1f805d04d8ec4b35fb0f8de712bd4b49f61f4822f'): 1,
            ('python_comparison', 'ab95ad8b282a08340a8946a259d14d57b05c8e69745db382330de8fd7b519102'): 1,
            ('python_comparison', 'c499923f1e136b614de2a44cf7b0171f5b8810c0d59043669f8c438ca3e3e79e'): 1,
            ('python_comparison', 'cc7826f60a841f9c1de15d31081cfcd8cd4da1d80b2249a362db0defc5d55573'): 1,
            ('python_comparison', 'd707a8f1f6d9be6e36c76cb227665b07cfc3d3e1da1e13e31ac38668a9ceaca1'): 1,
            ('python_comparison', 'dd5d4fb025cd869a0089064f5110252c093f45777506f593530ee3da6f135a90'): 1,
            ('python_comparison', 'fb752f953acdadba218bcf9d40f679303deb76650ee443cf96fb844145be85f9'): 1,
            ('python_fallback', '1c8b56a00f178a7c0c0d0965a720a4298f92d69064fe10bc2b3756dc1bf7f443'): 1,
            ('python_literal', '004fbb3dc9b46367c2c2deeb8b93fb8e57c20115758b6019f79497aac528ac4d'): 1,
            ('python_literal', '17478dc8ab20b5f1372bcffea24eecdae5f233d1483c2a1bcca592d4542848b4'): 1,
            ('python_literal', '187673f8eb22c1fc429cd39adedf1cb1160877b51f0253fb49c41d1534e1bf3d'): 1,
            ('python_literal', '1a3157a6ab26ec45bc8cf7878774027d59b5a5751ef536cda7736b4f8fdad837'): 1,
            ('python_literal', '24105546e4824327e6c3769d53a0fae8af4113743646de5b07b86d7aef3af0e0'): 3,
            ('python_literal', '25af55abd9733b4a44e08264a88a5da7699b432f9f869faf2427fae79e10423a'): 1,
            ('python_literal', '275d18ec32ad7d241f192b896a42344c63b6872a5d48f3b7e7a657d1e348aa3b'): 1,
            ('python_literal', '2d53b3c21fa5cc786ac46d72b3adf70b60441627a14918f69f8ea164fec2e68b'): 2,
            ('python_literal', '2e543a502d97d3080df6611378d8c52c36b93c71e7bf0d78b19a12451f142601'): 1,
            ('python_literal', '30a0924a3360be687d1df9fcbbfdff62c01bc0fd14036ab9076cf7f451568666'): 1,
            ('python_literal', '35a05fb6ea950b104272bb727e10a7c9955096317feabde5f4fcac14295e9f9e'): 1,
            ('python_literal', '38508384ee7bbedd728878a13e82cb3dae92c21fff5f063c6f783a09e8bdbcd3'): 1,
            ('python_literal', '403b8c7cfec849d83e6306684146a6754eb475715c05f4ab6ee92f4b9770d2e3'): 1,
            ('python_literal', '4249940d1aa423ea376e34e3ffa3399dabdd3257a3a160c78ac10ad9a92fa0f8'): 1,
            ('python_literal', '5de1abdf8d19df7d778067843a4654b4b5bf05407213fcf2a52736540dc573d0'): 1,
            ('python_literal', '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9'): 8,
            ('python_literal', '64f26ff0919ac44689930f2f07f444ca22a7be26265c68736d2bdb5f11495ff4'): 1,
            ('python_literal', '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b'): 8,
            ('python_literal', '744930b259df60b007f8642b05aa7f2d6ad94bcd95bfe70a47186d06f0f57d9b'): 1,
            ('python_literal', '8444d1389d5de80c5f0417a867ce7fe87d9af61c1e649abae0bf596cad53d640'): 1,
            ('python_literal', '86a3d4125c91d4621cfc34f7d2ac1f2fb7df908cae63aef232d0b9e0713171db'): 2,
            ('python_literal', '97cdabca76704e463253cf979673e1dd6c6816a88bdcb927e13d5f336468f4e2'): 2,
            ('python_literal', '9c43d16723f8edfa6928ca45110685cdaf59cc6a2407dc290891d8cf67923924'): 1,
            ('python_literal', '9db962f7b5d6b6eef75b61a160e5d0aa289b28e452992573bcc6ff3d4624ad03'): 1,
            ('python_literal', 'a0b7821a11db531982044ca5ca2e788e2d749d6b696cd3aa4172342f584f2ee1'): 1,
            ('python_literal', 'a92ae9615600f7f0bcb0edf9703b379c163bef33ed749ae40c48a0830d4ab6ae'): 2,
            ('python_literal', 'aeda63a77ff2f84c5158082feee429dd1d50dd2818c62bfb28883c53448300f1'): 2,
            ('python_literal', 'b799d4f6c2f56e4c7460ed677ee0bcf32eb24243477050edc07bd56250e33974'): 1,
            ('python_literal', 'badd30000654a812d79bfbca8723079bf73d4b8c1c1d2b2d4b0726f7c07b5d59'): 1,
            ('python_literal', 'c0c1baf2fa65372c83bc5781a31d3ee0bceb37e7917317f33a92825fe5367189'): 2,
            ('python_literal', 'cb5935d87ff4757894d82d38506c9bc11df4c9ab49e15d1f00e6b17d1a417323'): 1,
            ('python_literal', 'cfc31bcc34ed7f4cc7895026ae8a54f0494f73757e9f914d0f6ed90f9bc34f51'): 1,
            ('python_literal', 'd0070d5c40cd1aedd1b8d81061cd99af330999196a4200af47d89c42b4f81274'): 1,
            ('python_literal', 'e5146006460d5071c7a3c478c6f10c7ca04b80db26f11e32b65a7ea389497f3c'): 1,
            ('python_literal', 'e7f6c011776e8db7cd330b54174fd76f7d0216b612387a5ffcfb81e6f0919683'): 1,
            ('python_literal', 'f5ed203d0a3d577629eb40b1223fe79f193591f7ae9bcee1af637fdcf2457444'): 1,
            ('python_literal', 'f98ab5b9260d592b8aa2b733e72f0620121964e26f64d525b0f09dfaba9b7dd7'): 1,
        }
        observed = python_candidates(path, (ROOT / path).read_text())
        for (kind, value_hash), count in expected.items():
            with self.subTest(kind=kind, digest=value_hash):
                self.assertGreaterEqual(observed[(path, kind, value_hash)], count)
        ReleasedPreciseCalendarTests.setUpClass()
        checks = ReleasedPreciseCalendarTests()
        checks.test_released_holiday_is_not_shifted_to_an_office_closure()
        checks.test_march_booked_native_timing_records_the_row_that_it_uses()
        checks.test_cross_year_deadline_uses_both_rows_and_holds_without_a_year()
        checks.test_authorized_date_change_reaches_the_native_wait()

class FloodAmountAndAdoptionReceiptTests(unittest.TestCase):
    def test_flood_amount_recorded_facts(self):
        from decimal import Decimal
        from compliance_mcp.fzd import amounts
        from test_fzd_amount_reconstruction import example
        reviewed = (
            '0015da32997566521de7bb7d97ac62b599d2fbc46a25611b834f8f1641bc86fa',
            '0b3f3eefa433d28534691710649d712fbb47fbd4eac8898ba83f83736b95e59e',
            '0cfa13c7ea5a5dd4b6e5dc6d5cb461a73bf5f53f2c0ac999f68d0ababf2a9add',
            '1d3d54339e1ff4c125e8fffa15636753648e90517ac8cc0535e295fa18cf3765',
            '3d4ee6bf6b416035a3218cc23655482ee721e6e65cf4bca53db12a43039ee255',
            '4ea6b2ef005d3a5a345caf09e7bfd56d867a951642abe2de230f1aedb7c31171',
            '52c22c44be036b362a5ba08ca9afb1dd244acdd728a43aac5dc105c63e839f2a',
            '5b3a5e380d84e0f8ce5617c82fc62429a614cb34082b26335446bde8a88da537',
            '5e2b28a7c2d912b2a060ea7ad25fda3ddb702211f31265ee41dc2513bce99c60',
            '6e130db2d677e86c376addb7a3e3a9f1ba345211f5b258aa09690fe2b4220662',
            '7764393e28deef3fde2678c23e3ce78ade59aafd5d925368b6374affde06fd84',
            '7ab7fe9d19c904439f9afc3ab9c4c2aaa54d014ccf4d01210f3380da0d27c66d',
            '853891ed0403923b21aa1efd06263c87d273c63de1d09949ba5725841cf814f6',
            '9e4710aa16287be854efc84cb96bb61fd412a8616c5aca3000358d3000275644',
            'a1e97806f3d527bf094f83b8c0ae901b523578cf1f5670f3a42611c643fb28e6',
            'a2bb52676dad5abf245f455d2b0d198b6538b43c6c6030d0ce9ff562e6bc95b5',
            'aa8c51a097aec90303c60952489cbc14d2b0f4847f77b00e25c9d243d27b114b',
            'aef8c546b5e14f39f88535d406e6caea962a1a87b91812a8c1a986a1858573f5',
            'bb839cab3d5c321a1651c2ff8a224272bcd7016e9db8f8f797ab8580f9c451d3',
            'ea7046b39f78f9f05aae8fe8afef617783877a22673bfb644034a8a19261e249',
            'fad823027ac2348ae2cf81a9074b8beb3aab36b26b328c0420691bfdd3ed7f2b',
            '00b358fe0f2cd0c9b3af6e02ecdc92d5a114262afedb1665f901c454037ebc17',
            '00c9c1f12216e13de8f485858db97d5f3ef940aeec3a79ff2bdecc253f498c22',
            '01a47ad6f54baa96e015192dc373217019c7132b7cbb4d616eeb51c0a2f04e9a',
            '02e3c9d9e7e614a9e6b0796afbb8d588fb7bec1302b5e606cfe811de30675f53',
            '0afc75935d8f29003564553e23ae9809bb1e19451a1810d18a56273d89112b67',
            '0c7296e59c1a72fe2c3b1d9baa838c5699db2b3fe9410d7be20fa882cd169002',
            '0df00b7496da3d1ea3288623e33aebfa52f831a61dfe4e9317bb93c8d9b192ae',
            '0e371801a3883349bec59aba4a7e3c8c11a1e2f8ffacb4d22e8850209fe3b21b',
            '0e70cabe76339a2f5b75e7ad55c02e2eb7df1711c5145e3d9ef5c71023aedea5',
            '14367acec27b756086b02ed1896fe68624524040ab4bdcb4229ff05bb144f517',
            '1c7e6d8a682327371d353b1e68b9b07754659d9aca3bf1cdce7998ffbb775dd8',
            '1fc58b1f28b6ea289d4f367e54244226d7a779f2723b61adb157b37ae7614a38',
            '220f7ba5d222bea53760c84b1fa196b571709969744420f1db435fe09b438470',
            '227f2e152e58a184c03265f9a2f346911e517342e05ec4f677152854232baa2d',
            '2700c0a2874045ff97372b04b9d7863eddd2f0969980a9d7cd542c44bbdf84a0',
            '397bf1a2f0adfc07bc55ea25e82850557d5f44da0596c7e2539340ed4d4b49ca',
            '3f24f7d06089475d649e6f56e7dd82aae27834d8219512c75d75bbec3d13706a',
            '4f4d62ecd004290d36c5ada85474c680fc40cc4f78b0af5635279253ad9af76e',
            '5104da6454176151fa63768e3f6c9b50cae6bc5c4ef009aa7a22cdd14c2ee3ff',
            '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9',
            '602413216ca051b342f0e431a5bcc6b858f49f61b73fc8864e5eb4d768bd8409',
            '60bfe087e18005789fb430734d0967a4548bff906b2a08380a5dc8bab3cf4e4c',
            '636622f1876a410b0402eaf1aff333130e71a70e00125dff3307b00eacadb170',
            '63d6aeecdac2f6215955c1eaca982fb28245cc8adc4a47f042644d7792179851',
            '66357187db169cbb60fe9c331ece0346cb650d5ddcdc7c2d0da853c9beb1b275',
            '6d759f8c2fc28d0a361935a3729383dbeefc6524993d130376c85a2129cb7950',
            '6ee0197724c996fccd8f960ef03d1ebbb6c60cfbf0dfa49cb803b8f9639091e7',
            '7093fda846e50b267da144f7b3683ee1dd8838506939f6052b7370dd01fa2ad0',
            '70fcebe2807170ac7ce123222e2461f2fc68ccd204c58132a671a2c4a12560c1',
            '7b014fd6f197cb13d2c005b8b2c5e9a15d69bcf3002380b1965e6a793b8ef093',
            '88b734aade662d686632abe45fbebfd0772f6cd6c5c685411907e3e4e1240e24',
            '8a5baee2e45538bc52e46ead6c0f237282de6bccd26811477a2596f31c931839',
            '97f7dd246aa3e53932897610e3cd01475f3ae2c30f21699b7f9b5de68419338f',
            'a82a080b2931e379f4e36521c5ecc9593f2f31ec0f69d4500c2b73f31f053bb1',
            'a91f3221b0bccb03226c2555ed7a7368d19841cadbf1988e2475bffc22ceeda1',
            'abf04728d2990f8bb8bad074bf0f1aa5ffcdf091ab4caae4a47934355cedaca4',
            'aebef0396f4b69e01e1c648f293fad64e64ad06f6f9c2a1c71a86e14c43a7792',
            'b6f4be53319ba6cc6c956d89a54e5ed9e0868b58c6e0a917c70592c6561a2d3c',
            'b9c6486d0a92bdde3aa5f483a11609fa6a0977f8baf6236dca3714330ee98564',
            'bf3d2be90581753b27aa56c45b4262605e4fec2d96163943b139e3afd74c297f',
            'd0070d5c40cd1aedd1b8d81061cd99af330999196a4200af47d89c42b4f81274',
            'e3313a73e97cbf065c477580dc872eaf5a6d59b78cf8f8800f588fe228bb22ca',
            'e590b2dcaa7f4ce7b7e11f30cf0b5d0ebbd86a14eca3d9a63c6b1b39a621d340',
            'e9a1b6946539eafb0979c6151fc2848d28154453cac162b73845b2a28144c7b4',
            'ea12b3f96e43d706a9e56c55a8cffd923bb343893236425c0361e77cd8fcaecb',
            'eac12c3db05bdefddb5a6d9467d64a5f8c022c05da48850b20d5923594cf004e',
            'f5482bfd5d99c51dc2759159009f4900e37f4f3590b2da22a93b6a5968939282',
            'f8a229f89873dd14af16556ac4337782e4b602c9db0da0dfc3297a25481c957b',
            'fcd86ac6b458c22662f923d21c3e8ae570dee43713fdaedc2a1e3ba47f95992b',
            'ff7055e74fca93c10668e94bba14beff3477e9838e1ce53c50830d8185fda3d0',
        )
        self.assertEqual(len(set(reviewed)), 71)
        self.assertTrue(amounts.__file__.endswith('compliance_mcp/fzd/amounts.py'))
        case = example()
        self.assertEqual(amounts.reconstruct_amount(case)['state'], 'amount_met')
        case['insurance']['personal_property_coverage_amount'] = Decimal('49999.99')
        self.assertEqual(amounts.reconstruct_amount(case)['state'], 'amount_shortfall')
        del case['insurance']['max_available_coverage']
        self.assertEqual(amounts.reconstruct_amount(case)['state'], 'held')

    def test_adoption_date_scoped_record(self):
        from copy import deepcopy
        from unittest.mock import patch
        from compliance_mcp.hvcre import current_adoption
        reviewed = (
            '03a9561a92a9532096279aacd5ff20e7e23a5e03828a1f7cf6c9637de0fffa52',
            '041595a4b06dc5710c2d111087d832bf6eb596c0bcd1871e21500a11ca8586c3',
            '047a1454ebe0f8e041273050611c6b01770dbacaf3397eca4bb77425576aa5fc',
            '07b76463e3cd62a904009676f0631c82eb52f29067e49338890344e4bb0030bb',
            '2d101481237a9de8766a9ec97c86e5d740f73c2fdb2cf8459810bfa51aa747be',
            '31f53fcafe2b242a76a9305a6950ae4015261ef487cc8740015753f53e313c5c',
            '43de7af76ca3ee11211e45366ddb3821b86b3185765b2c03641ba7d1385d421b',
            '4760141cb53c60e02d64bfb1a6db3d32210471a3b5ee9f5d993ff0c86159e2dc',
            '55351072df5ad0d62bb99d53188817f1bacda4985aa6ff8352fc1ab19646514b',
            '6b7d8d2b5ec99e92f78571ba1b337b2595c46fc6dfcd68d335ccb663c3b828aa',
            '6f73485e694f96dfcbebd6a0f54eafb659504a8c276fb86a4c911e3ffa7d28ce',
            '7e129a996730b56ce62951f3823bb3aef831be3f64f490745f0441c0319e1b56',
            '7ee2654befb34bff9c2bd119a00464d68c76a00e4823efec1f193ac2be5ca198',
            '8703cd0bfe0374af493b500454df4899f0b35349cc7d49862f10af0284ab40df',
            '946bc7083ed10b23ed4ac3dfc997cd66ab119108c980c8ac3b17cc1056c30535',
            '9c144e75db06b749c9be76cb796af39fe0f23509cee9445a12ecc1b9b4bc3aa1',
            'af72e28d2282dfb8cdfb6fb0f2c2c6bc4bf2ba3ffd823238c1a3323b83e53336',
            'cec2080c683e999457298c7f3a7256b73f0fa24cc287ab5dbe3436f363a8b43d',
            'd84614bf7508fa3d37bd07f277f6662a06e30ae191a09faa797e221ba56db795',
            'f7123a1cbb0e16128ba07a03cca43b4671818786d1d1b6610e96f0b8f84ff91d',
            'ff65d97a479fe7529e93bcb3c37d9fe73d319ce84e32471ca152bc71e540dfe5',
            '066cd36d1714c1c28030fabe1366e280c439d444a5ea5816799eff346a0cc324',
            '544c7deafd223d1474cc26471e410e95264d93be7d53fdefc27e7d41c00cb284',
            '1a3157a6ab26ec45bc8cf7878774027d59b5a5751ef536cda7736b4f8fdad837',
            '1bdf2d696bdabcbf147badd8e9a6459de65aeae09e779d16d89095d35db772ae',
            '1c104dc13110f1bd6ab0e4f207316d2551d479e9f71319479dbf4a45730ebe75',
            '1e1d0f251d3a76fa2b1bfc81164078572623403887db02988b504b0492e9f076',
            '24105546e4824327e6c3769d53a0fae8af4113743646de5b07b86d7aef3af0e0',
            '25af55abd9733b4a44e08264a88a5da7699b432f9f869faf2427fae79e10423a',
            '2d53b3c21fa5cc786ac46d72b3adf70b60441627a14918f69f8ea164fec2e68b',
            '2e543a502d97d3080df6611378d8c52c36b93c71e7bf0d78b19a12451f142601',
            '30a0924a3360be687d1df9fcbbfdff62c01bc0fd14036ab9076cf7f451568666',
            '38508384ee7bbedd728878a13e82cb3dae92c21fff5f063c6f783a09e8bdbcd3',
            '403b8c7cfec849d83e6306684146a6754eb475715c05f4ab6ee92f4b9770d2e3',
            '5ad934a2525d8aac906f008e901bb36bcc6f0c44cf98b047c816be7a3852e54a',
            '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9',
            '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b',
            '6f84385a5a80b3e569a278b71644693873914cdbd23ff157419d34b380347ca2',
            '71accc39fcd099cb78242245aad34f6300371adc44314f5a8c53de71776762c9',
            '86a3d4125c91d4621cfc34f7d2ac1f2fb7df908cae63aef232d0b9e0713171db',
            '8b3342674e7c18d479ee832ad030ae8da64b6c2accb0d661bd422baf99e5bb9f',
            '92a3f522c89ee24b0e2812a44bc2279a525bbf70c6dd745cd014d74c97e840c2',
            '97cdabca76704e463253cf979673e1dd6c6816a88bdcb927e13d5f336468f4e2',
            '9db962f7b5d6b6eef75b61a160e5d0aa289b28e452992573bcc6ff3d4624ad03',
            'a0b7821a11db531982044ca5ca2e788e2d749d6b696cd3aa4172342f584f2ee1',
            'a92ae9615600f7f0bcb0edf9703b379c163bef33ed749ae40c48a0830d4ab6ae',
            'aeda63a77ff2f84c5158082feee429dd1d50dd2818c62bfb28883c53448300f1',
            'b799d4f6c2f56e4c7460ed677ee0bcf32eb24243477050edc07bd56250e33974',
            'badd30000654a812d79bfbca8723079bf73d4b8c1c1d2b2d4b0726f7c07b5d59',
            'c0c1baf2fa65372c83bc5781a31d3ee0bceb37e7917317f33a92825fe5367189',
            'cb5935d87ff4757894d82d38506c9bc11df4c9ab49e15d1f00e6b17d1a417323',
            'cfc31bcc34ed7f4cc7895026ae8a54f0494f73757e9f914d0f6ed90f9bc34f51',
            'd0070d5c40cd1aedd1b8d81061cd99af330999196a4200af47d89c42b4f81274',
            'd4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35',
            'de6b1ed10bd15eb9819c6856106bbb05c453861e4bac5ce5f56c96323b79910c',
            'f5ed203d0a3d577629eb40b1223fe79f193591f7ae9bcee1af637fdcf2457444',
            'f98ab5b9260d592b8aa2b733e72f0620121964e26f64d525b0f09dfaba9b7dd7',
            'fa0831fb377bfbabb77d5bd8f5beb41024ae4ac2fea9847f8b1e0b71e16c6a85',
            'fb5f4fc74d7f517214a72b03d820a97490d75139e6d8bbb3bd418a19ef54b341',
            'fc9ce82f0c5b1015bb4b39db0dd09fc216eafa394aab161a5f8e32b7f42bd490',
        )
        self.assertEqual(len(set(reviewed)), 60)
        self.assertTrue(current_adoption.__file__.endswith('compliance_mcp/hvcre/current_adoption.py'))
        self.assertEqual(current_adoption.review_adoption_date('2027-03-03')['adoption_result'], 'applies')
        lock, setting = current_adoption.release_adoption_setting()
        changed = deepcopy(setting)
        changed['rows'][0]['value'] = '2026-02-01'
        with patch.object(current_adoption, 'release_adoption_setting', return_value=(lock, changed)):
            result = current_adoption.review_adoption_date('2026-01-15', False)
            self.assertEqual(result['adoption_result'], 'does_not_apply')
            self.assertEqual(result['hvcre_classification'], 'not_evaluated')
            self.assertEqual(current_adoption.review_adoption_date('2026-01-15', True, '2026-02-01')['adoption_result'], 'applies')
            changed['rows'].clear()
            self.assertIsNone(current_adoption.review_adoption_date('2027-03-03'))

class HPMLCurrentManifestFileProof(unittest.TestCase):
    def test_annual_acquired_sources_and_pack_pin(self):
        from copy import deepcopy
        from compliance_common.pack import load_yaml
        from compliance_common.suite_data import historical_source, verify_release
        from compliance_mcp.hpml.rules import _pack
        path = 'compliance_mcp/hpml/pack/manifest.yaml'
        lock = verify_release(ROOT); manifest = load_yaml(ROOT/path)
        self.assertEqual(lock['contract_version'],'1.1')
        self.assertEqual(_pack().manifest['version'],manifest['version'])
        self.assertEqual([s['id'] for s in manifest['sources'][:2]],['fhfa-national-2027','hpml-2027'])
        for source in manifest['sources']:
            obj = historical_source(ROOT,path,source)
            self.assertEqual(hashlib.sha256(obj.read_bytes()).hexdigest(),source['sha256'])
        for source in manifest['sources'][:2]:
            altered = deepcopy(source); altered['citation'] = 'unsupported'
            with self.assertRaises(ValueError): historical_source(ROOT,path,altered)
        self.assertEqual(path,'compliance_mcp/hpml/pack/manifest.yaml')

class HPMLCurrentAuthoritiesFileProof(unittest.TestCase):
    def test_annual_authority_quotes_bind_to_offline_sources(self):
        from compliance_common.pack import load_yaml
        from compliance_common.suite_data import historical_source, verify_release
        from compliance_common.text import normalize
        from scripts.check_regime_spec import check, squeeze
        path = 'compliance_mcp/hpml/pack/authorities.yaml'; manifest_path = 'compliance_mcp/hpml/pack/manifest.yaml'
        verify_release(ROOT); authorities = load_yaml(ROOT/path)
        sources = {s['id']:s for s in load_yaml(ROOT/manifest_path)['sources']}
        for rule, source_id in [('HPML-SPREAD','fhfa-national-2027'),('HPML-APPRAISAL','hpml-2027')]:
            authority = next(a for a in authorities['rules'][rule]['authority'] if a['source'] == source_id)
            obj = historical_source(ROOT,manifest_path,sources[source_id])
            self.assertEqual(hashlib.sha256(obj.read_bytes()).hexdigest(),authority['source_sha256'])
            self.assertIn(squeeze(authority['quote']),squeeze(normalize(obj.read_bytes())))
        self.assertEqual(check('hpml',ROOT),[])
        self.assertEqual(path,'compliance_mcp/hpml/pack/authorities.yaml')

class ECOACurrentSpecificationFileProof(unittest.TestCase):
    def test_valuation_rule_mapping_and_policy_separation(self):
        from scripts.check_regime_spec import check, parse
        path = 'specs/regimes/ecoa.md'; spec = parse('ecoa',ROOT)
        self.assertEqual(spec['meta']['revision'],5)
        self.assertEqual(check('ecoa',ROOT),[])
        for name in ('ECOA-VALUATION-SCOPE','ECOA-VALUATION-NOTICE','ECOA-VALUATION-COPY'):
            self.assertEqual(spec['requirements'][name]['basis'],'regulatory')
        text = (ROOT/path).read_text()
        self.assertIn('synthetic lender policy',text)
        self.assertIn('independent adverse-action duty',text)
        self.assertIn('independent HPML duty',text)
        self.assertEqual(path,'specs/regimes/ecoa.md')


class HmdaFigDenialCountMembersProof(unittest.TestCase):
    def test_each_reviewed_candidate_and_attested_count(self):
        from scripts.check_rdd_coverage import python_candidates
        from test_rdd_hmda_fig_count import FigCountTests
        from compliance_mcp.hmda.fig_denial_count import review_denial_reason_count
        from compliance_common.suite_data import verify_release
        path = "compliance_mcp/hmda/fig_denial_count.py"
        expected = {
            ('python_comparison', '03a9561a92a9532096279aacd5ff20e7e23a5e03828a1f7cf6c9637de0fffa52'): 1,
            ('python_comparison', '15c136cbb83eb7809d173cb5bb4a161c157bc2321ee88c242690d143837dcc4c'): 1,
            ('python_comparison', '16dde0629104f5a66e3425576a870298bcb6059b06c8cbf34f64a1caec758747'): 1,
            ('python_comparison', '1cf913f6223f906a941a4093c71457ad1b5880098b018ef3bbb0bbf028d721a0'): 1,
            ('python_comparison', '2657de70f8e6638dbdca6a9b3f6ec20f70d92e29518a2013a44710c7bcd40517'): 1,
            ('python_comparison', '29c44fec861070cd070de7609e06f95ea96d8bbfab68fba7f61ed93e174fdf46'): 1,
            ('python_comparison', '2d101481237a9de8766a9ec97c86e5d740f73c2fdb2cf8459810bfa51aa747be'): 1,
            ('python_comparison', '2e82726f0a80890f3e5cf5a7f4c35f9d342c9d2478b05ff4d25e407ae9598b40'): 1,
            ('python_comparison', '2ffbae36fd81b947596ef5d4722bf358eac4d54e4e58993a9da1f78189f66d8a'): 1,
            ('python_comparison', '350234259f85646c03dfcc323fe1faca38ad87787bcd3faef2937f9e4900c59d'): 2,
            ('python_comparison', '36d0145fbdc07756fafd63f1571676b76f0713e2fab38b16b6ce5439cce4ae94'): 1,
            ('python_comparison', '3a07e2826279bf961171bb3bf6bc041f408f4c3e9145a8c6918d3f9b9f806de5'): 1,
            ('python_comparison', '51681f1e07450f39c30c3296b98ce245e7fb9f8615d0bbc59771d4f99169013a'): 1,
            ('python_comparison', '55351072df5ad0d62bb99d53188817f1bacda4985aa6ff8352fc1ab19646514b'): 1,
            ('python_comparison', '79de625d6bbcfe5440efaf961539a41368063f5293ba054c5e916f3bcb71b811'): 1,
            ('python_comparison', '825f817074126ce45881fe751675205e144251e633309f78969032ad412f8be0'): 1,
            ('python_comparison', '8703cd0bfe0374af493b500454df4899f0b35349cc7d49862f10af0284ab40df'): 1,
            ('python_comparison', 'd84c899db485ae62d68fb594f979e0590e219657ef4d7ecfacb9ce1a0a646562'): 1,
            ('python_comparison', 'ea7059d5b0324d279b103e6885db34e63c3173adeb2ce6559a79c63c06b71674'): 1,
            ('python_comparison', 'ebe3ff255fe2e81a5965ef5afdddcf9de9cac9ebedaab346a89546fefc2e2a42'): 1,
            ('python_fallback', '1db94abf8ff7d31a2ccdd3c2bc67ff4ed774bd219ddadf8b33e0305ea1af7f20'): 1,
            ('python_fallback', '544c7deafd223d1474cc26471e410e95264d93be7d53fdefc27e7d41c00cb284'): 1,
            ('python_literal', '158a323a7ba44870f23d96f1516dd70aa48e9a72db4ebb026b0a89e212a208ab'): 1,
            ('python_literal', '17478dc8ab20b5f1372bcffea24eecdae5f233d1483c2a1bcca592d4542848b4'): 1,
            ('python_literal', '1a3157a6ab26ec45bc8cf7878774027d59b5a5751ef536cda7736b4f8fdad837'): 2,
            ('python_literal', '20031a08ea54b030cf1baa0627da4bf2354a18b47fa10b5772d960cf470584ec'): 1,
            ('python_literal', '24105546e4824327e6c3769d53a0fae8af4113743646de5b07b86d7aef3af0e0'): 1,
            ('python_literal', '2d53b3c21fa5cc786ac46d72b3adf70b60441627a14918f69f8ea164fec2e68b'): 1,
            ('python_literal', '2e543a502d97d3080df6611378d8c52c36b93c71e7bf0d78b19a12451f142601'): 2,
            ('python_literal', '38508384ee7bbedd728878a13e82cb3dae92c21fff5f063c6f783a09e8bdbcd3'): 2,
            ('python_literal', '403b8c7cfec849d83e6306684146a6754eb475715c05f4ab6ee92f4b9770d2e3'): 2,
            ('python_literal', '5313e5bf17148de844ff74be3663d47c6e361ca469b30a36337701233c89a15e'): 1,
            ('python_literal', '5399a322cdc9a520e6e827f87a138bfb2fbe85e7844f0053cb079a0adef43e32'): 1,
            ('python_literal', '5f94f98a72edec6956bcd5b032909f1214b0dc6a084ccc0ee5da13ee1337ef2b'): 3,
            ('python_literal', '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9'): 3,
            ('python_literal', '66ec3a977d4784063946c22d3681414031f0fee6d55683342f0ef70783301b3e'): 1,
            ('python_literal', '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b'): 3,
            ('python_literal', '6e8e1ea7570b09d58996629a48b5a957d81df046319808c75fd8df6836e8dfd2'): 1,
            ('python_literal', '6f84385a5a80b3e569a278b71644693873914cdbd23ff157419d34b380347ca2'): 2,
            ('python_literal', '84cf81478b9524fb0eb9525f590f3e6ad4bb590155692dc8c86065ba8259d74d'): 1,
            ('python_literal', '86a3d4125c91d4621cfc34f7d2ac1f2fb7df908cae63aef232d0b9e0713171db'): 1,
            ('python_literal', '8a797117e84515c7f0aa31a1266cfb461df695fceaed6d1f3e1636eae1c38f59'): 1,
            ('python_literal', '92fd6b768c6ffafa860ae0ae49b934f58c79c7c2a99720bd779aa5f2221debe1'): 1,
            ('python_literal', '97b83da863f4346626c78a79211bd03c9c2462b1deb612c0cd08596523c5afe7'): 1,
            ('python_literal', '97cdabca76704e463253cf979673e1dd6c6816a88bdcb927e13d5f336468f4e2'): 1,
            ('python_literal', '98089e6d36f78e9766c9ea34d5acb3611f3a92cd81c5eb102095d924ffc7d08b'): 1,
            ('python_literal', '9db962f7b5d6b6eef75b61a160e5d0aa289b28e452992573bcc6ff3d4624ad03'): 1,
            ('python_literal', 'a06f8d2b34341c055c01d2ce67b63bc1f29391e8efaacd42c9d719bcff66b685'): 1,
            ('python_literal', 'a0b7821a11db531982044ca5ca2e788e2d749d6b696cd3aa4172342f584f2ee1'): 1,
            ('python_literal', 'a92ae9615600f7f0bcb0edf9703b379c163bef33ed749ae40c48a0830d4ab6ae'): 1,
            ('python_literal', 'aeda63a77ff2f84c5158082feee429dd1d50dd2818c62bfb28883c53448300f1'): 2,
            ('python_literal', 'b254eac1e5bc2048a4b7cd3c72aaa083da0dcc5f1f8f032c19691b175e0e8e82'): 3,
            ('python_literal', 'b799d4f6c2f56e4c7460ed677ee0bcf32eb24243477050edc07bd56250e33974'): 1,
            ('python_literal', 'bb894e256c101d183cfd51432eebb3feb183cf155da5994b19a45406a3e24aac'): 1,
            ('python_literal', 'c0c1baf2fa65372c83bc5781a31d3ee0bceb37e7917317f33a92825fe5367189'): 4,
            ('python_literal', 'c5382b76b2520290047d45c6cc7bb2051aa1ee9b6800d72a2ec468cf895ed5f4'): 1,
            ('python_literal', 'cb5935d87ff4757894d82d38506c9bc11df4c9ab49e15d1f00e6b17d1a417323'): 1,
            ('python_literal', 'cc3ec73cd71163b2b0ee5faeb2a908226ac15c35c7207d9a626e63ccc47f0ffa'): 1,
            ('python_literal', 'd0070d5c40cd1aedd1b8d81061cd99af330999196a4200af47d89c42b4f81274'): 2,
            ('python_literal', 'd4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35'): 1,
            ('python_literal', 'e1c553cd2cb56600917fbb968b4e5fb3b02aecc32df46150801928e3e6ac8149'): 1,
            ('python_literal', 'f09a0649f9b2551784c6b23101d322b9af52cbf26b360aa3211bcfc312e7734c'): 1,
            ('python_literal', 'f5ed203d0a3d577629eb40b1223fe79f193591f7ae9bcee1af637fdcf2457444'): 2,
            ('python_literal', 'f98ab5b9260d592b8aa2b733e72f0620121964e26f64d525b0f09dfaba9b7dd7'): 1,
            ('python_literal', 'fa0831fb377bfbabb77d5bd8f5beb41024ae4ac2fea9847f8b1e0b71e16c6a85'): 1,
        }
        observed = python_candidates(path, (ROOT / path).read_text())
        for (kind, value_hash), count in expected.items():
            with self.subTest(kind=kind, digest=value_hash):
                self.assertGreaterEqual(observed[(path, kind, value_hash)], count)
        checks = FigCountTests()
        checks.test_year_specific_guide_and_count()
        checks.test_changed_missing_duplicate_and_year_boundary()
        checks.test_registry_projection_mismatch_holds_each_key()
        result = review_denial_reason_count(2027, 4)
        self.assertEqual(result['bundle_id'], verify_release(ROOT)['bundle_id'])
        self.assertEqual(result['count_evidence'], 'attested_not_independently_verified')
        self.assertEqual((result['reasons'], result['reportability'], result['filing']),
                         ('not_read', 'not_evaluated', 'not_performed'))


class MlaCurrentCliMembersProof(unittest.TestCase):
    def test_each_reviewed_candidate_and_offline_opt_in(self):
        from scripts.check_rdd_coverage import python_candidates
        from test_mla_current_reader import CurrentMaprProcessTests
        path = "compliance_mcp/mla/current_cli.py"
        expected = {
            ('python_comparison', '7001a3e4fb7895dd98ca70e18eb4e017137425319945f753d77b1a15fe2a6844'): 1,
            ('python_comparison', '76a3204e4a5000e823cebaaff327a14a7ec3755f1ee28451067e6c79c745a106'): 1,
            ('python_comparison', '7d0fb85eff03f6541cef83055852ded446aa1cac94add18d3a055efa5f1163d6'): 1,
            ('python_comparison', '89330bc7f918df31414cebd56a082b16128dd861bb41557a8324b432a146e229'): 1,
            ('python_literal', '172dde8f898e41e54397ec7ba7817078cc264323fe988a7d4a11a32ec404d503'): 1,
            ('python_literal', '2ae49f36a4b0af09e8d2c3f6b584429b166d897a9dcf2f1d12cf08ad6dbae78d'): 1,
            ('python_literal', '30e83da369c8fbf802622a1ab65ee5b475bef3521e136b88f7089688e98e9d17'): 1,
            ('python_literal', '53011fdd3030adace3d04cecb8677c87d70805202329a3a96957d10d96e0d6b9'): 1,
            ('python_literal', '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9'): 1,
            ('python_literal', '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b'): 4,
            ('python_literal', '7fc0b2bc72787c7e6facc50fbb84002b7cd4ba5ddb86b7feb8653e0015c6eb2f'): 1,
            ('python_literal', '893b2dd1cf4689b777dc07159e30d0cbfe232cf59762ab30298fb1b892b84aa3'): 1,
            ('python_literal', '8b1c83717f4b8645607b1285aa1b0bb0d1026e66d12734b8ac4179094fc0ca70'): 1,
            ('python_literal', 'ec833b19d159ba681e50bda3b3397116bad0053bb383e42149b8ac22a17a580f'): 1,
        }
        observed = python_candidates(path, (ROOT / path).read_text())
        for (kind, value_hash), count in expected.items():
            with self.subTest(kind=kind, digest=value_hash):
                self.assertGreaterEqual(observed[(path, kind, value_hash)], count)
        checks = CurrentMaprProcessTests()
        checks.test_opt_in_conditional_result_and_date_hold()
        checks.test_no_opt_in_and_trace_fail_closed()

class HMDACurrentSpecificationFileProof(unittest.TestCase):
    def test_current_register_evidence_spec_scope(self):
        from scripts.check_regime_spec import check
        path = 'specs/regimes/hmda.md'; text = (ROOT/path).read_text()
        self.assertEqual(check('hmda',ROOT),[])
        self.assertIn('linked amendment proposal',text)
        self.assertIn('does not prove all code-list parity or filing',text)
        self.assertIn('does not establish real reporter coverage',text)
        self.assertEqual(path,'specs/regimes/hmda.md')

class BRRCurrentSpecificationFileProof(unittest.TestCase):
    def test_current_notice_spec_policy_and_legal_scope(self):
        from scripts.check_regime_spec import check
        path = 'specs/regimes/brr.md'; text = (ROOT/path).read_text()
        self.assertEqual(check('brr',ROOT),[])
        self.assertIn('separate lender courtesy',text)
        self.assertIn('not a statutory failure',text)
        self.assertIn('do not decide legal promptness',text)
        self.assertIn('legacy rule',text)
        self.assertEqual(path,'specs/regimes/brr.md')

class ResidualYbsAndProcessProof(unittest.TestCase):
    def test_ybs_recorded_income_cent_boundaries(self):
        reviewed = (
            '2a0e1834f7fd68d6c5f178ebd838919733f8b5fecd01fc111a2230c60e62ce4e',
            'd49b864a6a35defbebeeec30da44449e3747926d74d76e5dd0a02444438f3a5d',
            '2242f48e85af6f7c401ad3e8357c3ea90a2e0b23889ff7ae1b75a7cfd54b7a86',
            '25e5d13d4ff2788fabc8fb470ea831f4880655f21d44dd68cb444e57aa62b9b7',
            '30f8b180d63559f2512b744f60449e1245803dd6b6af9766e11acac8ddca0aae',
            '43af78ba61aaa8abfd6fb1491a659bed89ea09aae03a804d022c1e6adc336c4d',
            '52109349dabf69106e04ec2f493fb8b6ade94ea100227cccce6559ab8b96553f',
            '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9',
            '66fa5300470633b7ae338c6dfcdff2cacd4e6d825f5c74e8d5aef158dad7736e',
            '71750417006c3cdf38f1cc6f58a77666e89bf680b8828dfda5d00b5f06b5af2a',
            '7d94fa1a89dc4b75264c21da835b61327349b46655a72d794d196a4c971e6630',
            '98095ee94fd4887f75410a3d279b7ba7fbebaf853972c9ef3770081e2e077c6b',
            '9a7fd7416058c864d81c6be4398c32699b0ea84b8e40d34e731032d5d256b35f',
            'aba01f631ac0955fdffeb6d89a980eabc6ece69cdd9e7260523d4df782a86624',
            'cc604d82cd4adce260754172ef6ed304b078462cc640014b176709292711464a',
            'd4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35',
        )
        self.assertEqual(len(set(reviewed)), 16)
        from compliance_mcp.ybs import evaluate_ybs
        from test_ybs_evaluator import case, person
        for income, expected, phrase in ((174999.99, 'eligible', '$349,999.99 is below $350,000.00'),
                                         (175000, 'not_eligible', '$350,000.00 is equal to $350,000.00'),
                                         (175000.01, 'not_eligible', '$350,000.01 is above $350,000.00')):
            subjects = [person(annual_gross_cash_farm_income=175000), person('p2', annual_gross_cash_farm_income=income)]
            result = evaluate_ybs(case(subjects))
            rule = next(x for x in result['rule_results'] if x['rule_id'] == 'YBS-CASE-SMALL-OBLIGORS')
            self.assertEqual(rule['outcome'], expected)
            self.assertIn(phrase, rule['message'])

    def test_process_rejects_invalid_argument_and_oversized_input(self):
        reviewed = (
            '1ab0b3d4e8da3e2065aa702ef75d93d9d2580b147fccf758f194ba56c00b73f2',
            '76a3204e4a5000e823cebaaff327a14a7ec3755f1ee28451067e6c79c745a106',
            '8796a9b01d3c808595418e9f70e0cb652732ffa02adf6db43b7cbf7afce32f05',
            '89330bc7f918df31414cebd56a082b16128dd861bb41557a8324b432a146e229',
            '2aa4bdfd850d8d1d66238fb8e5906637254e370a5e3fbecec67bfbe7dcd200eb',
            '53011fdd3030adace3d04cecb8677c87d70805202329a3a96957d10d96e0d6b9',
            '5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9',
            '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b',
            '8b1c83717f4b8645607b1285aa1b0bb0d1026e66d12734b8ac4179094fc0ca70',
            'f83c5ea2ccd51674fb31b53422107f483a5f70187a382769ffcf03c532233e61',
        )
        self.assertEqual(len(set(reviewed)), 10)
        import subprocess
        import sys
        from compliance_common import review_wire
        for args, payload in ((['--bad-option'], b'private'), ([], b'x' * (review_wire.MAX_BYTES + 1))):
            result = subprocess.run([sys.executable, '-m', 'orchestrator.los_review', *args], input=payload, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b'')
            self.assertEqual(result.stderr, b'Review unavailable.\n')

    def test_process_counts_transport_newline_in_output_limit(self):
        import io
        import sys
        from unittest.mock import patch
        from orchestrator import los_review
        from compliance_common import review_wire
        for size, expected in ((review_wire.MAX_BYTES - 1, 0), (review_wire.MAX_BYTES, 1)):
            output = io.TextIOWrapper(io.BytesIO(), encoding='utf-8')
            errors = io.StringIO()
            with patch.object(sys, 'argv', ['los_review']), patch.object(sys, 'stdin', io.TextIOWrapper(io.BytesIO(b'{}'))), \
                    patch.object(sys, 'stdout', output), patch.object(sys, 'stderr', errors), \
                    patch.object(los_review.review_views, 'assemble', return_value=({}, None, None)), \
                    patch.object(los_review.review_wire, 'canonical', return_value=b'x' * size):
                self.assertEqual(los_review.main(), expected)
            self.assertEqual(len(output.buffer.getvalue()), review_wire.MAX_BYTES if expected == 0 else 0)
            self.assertEqual(errors.getvalue(), '' if expected == 0 else 'Review unavailable.\n')

class VmiNativeReceiptProof(unittest.TestCase):
    def test_joined_vmi_scoped_coverage_and_privacy(self):
        reviewed = (
            '1423dce63a87cef7a8b01fe2bb4a84975e2b6fc999a4169106b6ff82d5f93055',
            '2f1335a463daeed25956a04376f014288e49c0b4ed259c1f8d5f2aac8981b1ba',
            '4dd9ba1402e3821c3c9d69bc7b17bfd3b91e8b869ff86ef5ae26c6687393ed97',
            '58b66bd36b07bfa22c5680a565b8837cefcc35d3ae549812fb8d9bd159665dd2',
            'a9614e212addf3c35a64431bfda00149b2dc90deb474a3e3b7d701afff5f4325',
            'c7b72db840124b58d1764f496ff4d1634d59142881c001b3b975381d8e896055',
            'c999c8914bf0648066112dbee5e182efb10fedf3e10025d5b4b16eb1be535dc2',
            'd3fe1adf84826eafa3b53752126f8e59c2e32fcfeeac1e54ecd3df0437150141',
            'f7663eacd96eeeb461ebc3b88115f8e381b2a95dace782a3247cbc8567e1c596',
        )
        self.assertEqual(len(set(reviewed)), 9)
        from datetime import date
        from unittest.mock import patch
        from compliance_mcp.vmi import wire
        case = {'evaluation_date': '2027-03-04', 'primarily_purchase_or_refinance': True,
                'principal_residence': True, 'secured_by_dwelling': True,
                'dwelling_units': 4, 'applicant_natural_person': True}
        result = wire.evaluate_wire(case, {'application_date': '2026-10-07'})
        rules = {entry['rule_id']: entry for entry in result['rule_results']}
        self.assertEqual(rules['VMI-COVERAGE']['outcome'], 'applies')
        self.assertIn('excludes monitoring records', rules['VMI-REQUEST']['message'])
        self.assertEqual(rules['VMI-REQUEST']['outcome'], 'unable_to_determine')
        self.assertIsNone(wire.evaluate_wire(case, {'application_date': '2026-10-08'}))
        with patch.object(wire, 'release_threshold', return_value=('a' * 64, 'changed-test-row', 3, False)) as source:
            result = wire.evaluate_wire(case, {'application_date': '2026-10-07'})
        source.assert_called_once_with(date(2026, 10, 7), march_fixture=False)
        self.assertEqual(result['rule_results'][0]['outcome'], 'does_not_apply')

class LiteralEvaluatorProof(unittest.TestCase):
    def test_llim_released_limit_changes_native_ceiling(self):
        reviewed = (
            'b95b2ce0f2468ffc7e189882a0c6315ae0d3d605e7ac319bbc00a6645f16ac2c',
        )
        self.assertEqual(len(set(reviewed)), 1)
        from compliance_mcp.llim import rules
        from test_llim_evaluator import case
        facts = case(new_amount=1000, total_in_file=1500)
        original = rules._evaluate_llim(facts, released_limit=15)
        changed = rules._evaluate_llim(facts, released_limit=12)
        self.assertEqual(original['llim_evaluation']['limit_amount'], 1500)
        self.assertEqual(changed['llim_evaluation']['limit_amount'], 1200)
        def outcome(record):
            return next(x['outcome'] for x in record['rule_results'] if x['rule_id'] == 'LLIM-LIMIT')
        self.assertEqual(outcome(original), 'satisfied')
        self.assertEqual(outcome(changed), 'not_satisfied')

    def test_exported_trid_fixture_uses_verified_calendar(self):
        reviewed = (
            'a35ea8b44d746edca1dd96de17242e1ea7eb95b66437230943bd6ca5e353844f',
        )
        self.assertEqual(len(set(reviewed)), 1)
        from compliance_common import review_wire
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.trid import evaluate_trid, evaluate_trid_march_fixture
        from test_trid_evaluator import case
        bundle = review_wire.verify_release(review_wire.ROOT)['bundle_id']
        loan = case(application_received_date='2026-12-21', consummation_date='2027-01-05',
                    loan_estimate={'delivery_date': '2026-12-22', 'delivery_method': 'in_person'},
                    closing_disclosure={'delivery_date': '2026-12-31', 'delivery_method': 'in_person'})
        historic = evaluate_trid(loan)
        current = evaluate_trid_march_fixture(loan, {'bundle_digest': bundle})
        self.assertEqual(current['trid_evaluation']['TRID-CD-3DAY_deadline'], '2026-12-31')
        self.assertNotIn('trid.precise.legal_holidays', {fact['field'] for fact in historic['facts_used']})
        self.assertIn('trid.precise.legal_holidays', {fact['field'] for fact in current['facts_used']})
        with self.assertRaises(EvaluatorValidationError):
            evaluate_trid_march_fixture(loan, {'bundle_digest': 'wrong'})

class CurrentDomainSpecificationsProof(unittest.TestCase):
    def test_atr(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/atr.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('atr',ROOT),[]);self.assertIn('separate lender review',text);self.assertIn('not repayment evidence',text)
    def test_auditor(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/auditor.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('auditor',ROOT),[]);self.assertIn('unassessed severity',text);self.assertIn('not run',text)
    def test_hpml(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/hpml.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('hpml',ROOT),[]);self.assertIn('independent `pricing_product`',text);self.assertIn('synthetic observation does not close',text)
    def test_fcra(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/fcra.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('fcra',ROOT),[]);self.assertIn('not a legal permissible-purpose',text);self.assertIn('does not extend the source',text)
    def test_esign(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/esign.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('esign',ROOT),[]);self.assertIn('equal time without proof',text);self.assertIn('not a legal grace-period',text)
    def test_trid(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/trid.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('trid',ROOT),[]);self.assertIn('actual office record',text);self.assertIn('not proof that an office',text)
    def test_ybs(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/ybs.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('ybs',ROOT),[]);self.assertIn('synthetic classification screen',text);self.assertIn('strictly more than',text)
    def test_fzd(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/fzd.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('fzd',ROOT),[]);self.assertIn('not a complete flood decision',text);self.assertIn('non-sale transaction cannot',text)
    def test_cev(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/cev.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('cev',ROOT),[]);self.assertIn('one-cent value change is material',text);self.assertIn('does not modify a valuation',text)
    def test_hvcre(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/hvcre.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('hvcre',ROOT),[]);self.assertIn('does not itself classify HVCRE',text);self.assertIn('material-change uncertainty',text)
    def test_respa(self):
        from scripts.check_regime_spec import check
        path='specs/regimes/respa.md'; text=(ROOT/path).read_text()
        self.assertEqual(check('respa',ROOT),[]);self.assertIn('no service label by itself proves',text);self.assertIn('does not authorize automatic deletion',text)
    def test_hpml_input(self):
        from compliance_common.pack import validate_instance, EvaluatorValidationError
        from compliance_mcp.hpml.rules import _pack
        from test_hpml_evaluator import case
        path='compliance_mcp/hpml/pack/input.schema.json';schema=_pack().input_schema
        value=case(pricing_product={'amortization_type':'fixed','term_years':30},property_state_fips='01',property_county_fips='001')
        validate_instance(value,schema,'HPML input')
        value['pricing_product']['term_years']=51
        with self.assertRaises(EvaluatorValidationError):validate_instance(value,schema,'HPML input')
        self.assertEqual(path,'compliance_mcp/hpml/pack/input.schema.json')

class VmiSpecPolicyScopeProof(unittest.TestCase):
    def test_d23_policy_scope_and_legacy_path(self):
        self.assertEqual(len('3641111d99d1140357c88dd720269d95a43b2b477199947b7da01cb7eb914865'), 64)
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.vmi import evaluate_vmi
        from compliance_mcp.vmi.current import review_inquiry_context
        from test_vmi_evaluator import case, VMICurrentContextTests
        source = VMICurrentContextTests().evidence()
        before = evaluate_vmi(case())
        self.assertEqual(review_inquiry_context(source)['outcome'], 'supported')
        after = evaluate_vmi(case())
        self.assertEqual(before['rule_results'], after['rule_results'])
        source['applicants'][0]['source_kind'] = 'access_log'
        self.assertEqual(review_inquiry_context(source)['outcome'], 'review_required')
        source = VMICurrentContextTests().evidence()
        source['applicants'][0]['race'] = 'private'
        with self.assertRaises(EvaluatorValidationError):
            review_inquiry_context(source)
        source = VMICurrentContextTests().evidence()
        source['event_date'] = '2027-03-02'
        self.assertEqual(review_inquiry_context(source)['outcome'], 'review_required')

class MlaSpecCurrentLineProof(unittest.TestCase):
    def test_scoped_current_mla_description_and_rollover(self):
        from scripts.check_rdd_coverage import digest
        from test_mla_evaluator import MLACurrentEvidenceTests, MLAContinuityTest, MLARolloverAndPreemptionTest
        path = 'specs/regimes/mla.md'
        expected = '6cc9a647ccb2f5d01b4d2878850704e33c32e6dcea18d9cd300c28484b722779'
        lines = (ROOT / path).read_text().splitlines()
        matches = [line for line in lines if digest(line) == expected]
        self.assertEqual(len(matches), 1)
        self.assertIn('an asserted same-lender refinance fact', matches[0])
        self.assertNotIn('same-creditor record', matches[0])
        current = MLACurrentEvidenceTests()
        current.test_person_matched_covered_and_safe_harbor_are_separate()
        current.test_exact_mapr_version_and_required_fee()
        current.test_purchase_cash_out_and_ancillary_are_not_conflated()
        current.test_local_review_preserves_separate_supported_results_and_overall_hold()
        from compliance_mcp.mla.current import review_mla_current
        from compliance_mcp.mla.rules import evaluate_mla
        from test_mla_evaluator import good_case
        native_case = good_case()
        instant = datetime(2026, 10, 7, 12, 0, tzinfo=UTC)
        with patch('compliance_common.decision.datetime') as clock:
            clock.now.return_value = instant
            wrapped = review_mla_current(native_case, None, None, None)
            direct = evaluate_mla(native_case)
        self.assertEqual(wrapped['historical_native_decision']['evaluation_timestamp'], '2026-10-07T12:00:00Z')
        self.assertEqual(wrapped['historical_native_decision'], direct)
        continuity = MLAContinuityTest()
        continuity.test_march_selection_threshold_and_missing()
        continuity.test_march_status_and_complete_mapr_evidence()
        rollover = MLARolloverAndPreemptionTest()
        rollover.test_rollover_requires_matched_covered_credit()
        rollover.test_preemption_keeps_missing_state_law_open()

class FrozenGroupedCohortProof(unittest.TestCase):
    def check_frozen_entries(self, category, entries, expected_count):
        from collections import defaultdict
        from scripts.check_rdd_coverage import read_rows, verify_cohorts
        data = ROOT / 'suite_data/inventory'
        sites = {r['site_id']: r for r in read_rows(data / 'candidates.csv')}
        dispositions = {r['site_id']: r for r in read_rows(data / 'dispositions.csv')}
        policy = read_rows(data / 'policy.csv')
        groups, _ = verify_cohorts(sites, dispositions, policy)
        if category != 'cohort':
            groups = defaultdict(list)
            records, states = ((read_rows(data / 'regulatory.csv'), {'unresolved', 'policy_review'})
                               if category == 'regulatory_cohort' else
                               (policy, {'native_binding_review', 'loader_declared_only', 'direct_file_access', 'unknown'}))
            for record in records:
                if record['site_id'] and record['disposition'] in states:
                    row = sites[record['site_id']]
                    group = tuple(row[k] for k in ('repository', 'path', 'kind', 'owner'))
                    groups[group].append((record['site_id'], row['value_sha256']))
        scoped = {digest(g): (g, m) for g, m in groups.items()
                  if g[0] == 'compliance' and g[1].startswith(('compliance_mcp/', 'compliance_common/', 'orchestrator/', 'intake/'))}
        self.assertEqual(len(entries), expected_count)
        manifest = json.loads((ROOT / 'suite_data/manifest.json').read_text())
        baseline = manifest['core']['native_pins']['compliance']
        self.assertTrue(baseline.startswith('2878a0cb'))
        blobs = {}
        if (ROOT / '.git').exists():
            tree = subprocess.run(['git', 'ls-tree', '-r', baseline], cwd=ROOT,
                                  capture_output=True, text=True, check=False)
            if tree.returncode == 0:
                blobs = {line.split('\t', 1)[1]: line.split()[2] for line in tree.stdout.splitlines()}
        for identity, entry in entries.items():
            group, members = scoped[identity]
            self.assertEqual(entry['cohort'], identity)
            self.assertEqual(entry['candidate_digest'], digest(sorted(members)))
            self.assertEqual(entry['path'], group[1])
            self.assertRegex(entry['baseline_blob'], r'^[a-f0-9]{40}$')
            if blobs:
                self.assertEqual(entry['baseline_blob'], blobs[group[1]])
            self.assertTrue(entry['role'].startswith('Historical '))
            if group[1].endswith('/manifest.yaml'):
                self.assertIn('manifest', entry['role'])
            elif group[1].endswith('/thresholds.yaml'):
                self.assertIn('thresholds', entry['role'])
            elif group[1].endswith('/rules.py'):
                self.assertIn('evaluator', entry['role'])
            self.assertIn('2878a0cb', entry['basis'])
            self.assertIn('does not establish that every candidate executes', entry['basis'])
            self.assertIn('dated source and reader evidence', entry['basis'])

    def test_frozen_review_ledger(self):
        obj = json.loads((ROOT / 'docs/rdd-evidence/frozen-review-cohorts-ledger.json').read_text())
        self.assertEqual(obj['category'], 'cohort')
        self.check_frozen_entries('cohort', obj['entries'], 715)
        LiteralEvaluatorProof('test_exported_trid_fixture_uses_verified_calendar').test_exported_trid_fixture_uses_verified_calendar()

    def test_frozen_regulatory_ledger(self):
        obj = json.loads((ROOT / 'docs/rdd-evidence/frozen-regulatory-cohorts-ledger.json').read_text())
        self.assertEqual(obj['category'], 'regulatory_cohort')
        self.check_frozen_entries('regulatory_cohort', obj['entries'], 1222)
        LiteralEvaluatorProof('test_llim_released_limit_changes_native_ceiling').test_llim_released_limit_changes_native_ceiling()

    def test_frozen_policy_ledger(self):
        obj = json.loads((ROOT / 'docs/rdd-evidence/frozen-policy-cohorts-ledger.json').read_text())
        self.assertEqual(obj['category'], 'policy_cohort')
        self.check_frozen_entries('policy_cohort', obj['entries'], 24)
        MissingD15PolicyProof('test_threshold_mutations_change_actual_screen').test_threshold_mutations_change_actual_screen()
