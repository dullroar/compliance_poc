"""Verify the dated native pack comparison and fail-closed source selection."""

import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from compliance_mcp.auditor import native_reference


KEYS = (
    "reference.audit.native_expected_agents",
    "reference.audit.native_lender_kind",
    "reference.audit.native_regz_categories",
)


class AuditorReferenceTests(unittest.TestCase):
    def test_authenticates_exact_recorded_snapshot(self):
        result = native_reference.check_native_reference("2026-12-13")
        self.assertEqual(set(result["rows"]), set(KEYS))
        self.assertEqual(result["recorded_date"], "2026-12-13")
        self.assertTrue(all(row.endswith("-snapshot") for row in result["rows"].values()))
        for day in ("2026-12-12", "2026-12-14", "2027-03-03", "20261213", None):
            with self.subTest(day=day):
                self.assertIsNone(native_reference.check_native_reference(day))

    def test_each_missing_changed_or_ambiguous_registry_row_holds(self):
        root = native_reference.REPO_ROOT
        registry_path = root / "suite_data/config/lending.json"
        registry = json.loads(registry_path.read_bytes())
        read_bytes = Path.read_bytes
        with patch.object(native_reference, "verify_release", return_value={"bundle_id": "fixture"}):
            for key in KEYS:
                for variant in ("changed", "missing", "ambiguous"):
                    payload = copy.deepcopy(registry)
                    setting = next(row for row in payload["settings"] if row["key"] == key)
                    if variant == "changed":
                        setting["rows"][0]["value"][0]["value"] = "unreleased value"
                    elif variant == "missing":
                        setting["rows"].clear()
                    else:
                        setting["rows"].append(copy.deepcopy(setting["rows"][0]))
                    with self.subTest(key=key, variant=variant), patch.object(
                        Path, "read_bytes", lambda path: (
                            json.dumps(payload).encode() if path == registry_path else read_bytes(path)
                        )
                    ):
                        self.assertIsNone(native_reference.check_native_reference("2026-12-13"))

    def test_current_file_drift_and_unavailable_historical_object_hold(self):
        native_file = native_reference.REPO_ROOT / "compliance_mcp/auditor/pack/audit-policy.yaml"
        read_bytes = Path.read_bytes
        with patch.object(Path, "read_bytes", lambda path: (
            b"modified local document" if path == native_file else read_bytes(path)
        )):
            self.assertIsNone(native_reference.check_native_reference("2026-12-13"))
        with patch.object(native_reference, "historical_source", side_effect=ValueError("fixture")):
            self.assertIsNone(native_reference.check_native_reference("2026-12-13"))

    def test_missing_lock_holds(self):
        with TemporaryDirectory() as directory, patch.object(native_reference, "REPO_ROOT", Path(directory)):
            self.assertIsNone(native_reference.check_native_reference("2026-12-13"))
