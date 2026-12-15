"""Exercise the inventory against isolated synthetic mutations."""

import ast
import csv
import copy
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
                if has_duty_proof or row["type"] == "candidate_resolution":
                    # Keep the existing dispositions verifiable while these tests
                    # mutate unrelated candidates in the synthetic source tree.
                    for path in (row["evidence"], row["test"]):
                        target = self.root / path
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(ROOT / path, target)
            writer.writerows(row for row in rows if row["type"] not in {"current_delta", "current_delta_cohort"})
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
            step.write_text('---\nid: 10b\nstatus: pending\ndepends_on: []\ntouches: [compliance_common/example.py]\nlane: none\ngate: test\n---\n')
            with self.assertRaisesRegex(ValueError, 'not complete'):
                verify_current_delta_cohort(root, row, available, Counter(), structural)
            step.write_text(step.read_text().replace('status: pending', 'status: done'))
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
