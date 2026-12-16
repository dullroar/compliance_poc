"""Prove reader guards independently of the optional installed exchange."""

import ast
import copy
from decimal import Decimal
from pathlib import Path
import unittest
from zoneinfo import ZoneInfo

from compliance_common import hpml_limit_receipt, review_wire
from scripts.check_rdd_coverage import digest


GUARDS = {
    "hpml_domain": "579bae7cdf01477c9ea4a978937770b4ac4d22fef590882d64f45795d2cf5439",
    "known_field": "5895ede3827fa2b64434c136b3d4c9622ae1fd8d78bf3ddefb4a792780e43827",
    "complete_scope": "6cbefc11df5eb5aee3c8622b2a2905d54b61f922fdb4d33f92ebadbd1fac63a9",
    "first_lien": "0fc4aaddee274ab6f9b7a22da9516f24284f6c3e77c347d0e5528068670b3a3c",
    "allowed_units": "a57c895598b784f4a8b7b5efc5b9c57cf39e88f428b36d3dfbe8efbf006e2c06",
    "recorded_amount": "d0f44cd3758bf3945940c00a3150159babf928a3a206f9a9c842fc7dabc648dd",
    "whole_amount": "4748b2b4c6c891c15ece5675cd06015f6b1ea2097d049e1be62eb5187b6219e4",
    "typed_receipt": "78fd77b90c76764e8879adba01ea269f07ce33917eb73ee48d66e0cfd52567f3",
    "rate_set_day": "a3b3f9efebfa9e519154ca5aba3397a92ec621723ddefb7961da99a532c2d373",
    "evidence_order": "be3d457d1da6aff401ad6a33825221061fe85d1e741c51c0a57aa4edc4ce213b",
    "consistent_version": "564250001dc81d543e50f6b4cde4e5bfac8c273d515ba1ffc6a510f42574e479",
    "optional_location": "0cdc3e487cefdb7855fe14400f239a0e7a7bc6107597d311808de9b423990e27",
}


class HPMLCountyCandidates(unittest.TestCase):
    def setUp(self):
        self.case = {
            "lien_position": "first",
            "units": 1,
            "applicable_conforming_limit": 885500,
            "rate_set_date": "2027-03-01",
        }
        units = dict.fromkeys(hpml_limit_receipt.COUNTY_FIELDS, "none")
        units.update({"/units": "count", "/applicable_conforming_limit": "USD"})
        self.receipts = [
            {
                "domain": "hpml", "field": path, "source_type": "record",
                "event": "rate_set", "meaning": "other", "unit": unit, "purpose": "consumer",
                "subject_ref": "ref-property", "source_ref": "ref-source", "source_version": "ref-version",
                "effective_at": "2027-03-01T14:00:00Z", "recorded_at": "2027-03-02T18:00:00Z",
            }
            for path, unit in units.items()
        ]

    def _matches(self, case, evidence):
        parse = review_wire._instant
        return hpml_limit_receipt.matches_limit_receipts(
            case, evidence, ZoneInfo("America/Chicago"), parse("2027-03-03T18:00:00Z"), parse
        )

    def test_exact_guards(self):
        source = Path(hpml_limit_receipt.__file__).read_text()
        found = [digest(ast.dump(node, include_attributes=False)) for node in ast.walk(ast.parse(source))
                 if isinstance(node, ast.Compare)]
        for name, identity in GUARDS.items():
            with self.subTest(guard=name):
                self.assertEqual(found.count(identity), 1)

    def test_complete_first_lien_measure(self):
        self.assertTrue(self._matches(self.case, self.receipts))
        self.assertFalse(self._matches(self.case, self.receipts[:-1]))
        for field, bad in (
            ("lien_position", "subordinate"),
            ("units", 5),
            ("applicable_conforming_limit", None),
            ("applicable_conforming_limit", Decimal("885500.01")),
            ("rate_set_date", "2027-03-02"),
        ):
            with self.subTest(field=field, bad=bad):
                self.assertFalse(self._matches(dict(self.case, **{field: bad}), self.receipts))

    def test_only_same_dated_source_and_recognized_fields_match(self):
        for field, bad in (
            ("domain", "trid"), ("field", "/apr"), ("event", "other"),
            ("source_type", "attestation"), ("purpose", "business"),
            ("meaning", "principal"), ("unit", "count"),
            ("recorded_at", "2027-03-04T12:00:00Z"), ("recorded_at", "2027-02-28T12:00:00Z"),
            ("source_ref", "ref-other"), ("source_version", "ref-other"), ("subject_ref", "ref-other"),
        ):
            receipts = copy.deepcopy(self.receipts)
            receipts[0][field] = bad
            with self.subTest(field=field, bad=bad):
                self.assertFalse(self._matches(self.case, receipts))

    def test_location_extends_only_the_opted_in_native_case(self):
        self.assertIs(hpml_limit_receipt.extend_native_case(self.case, {}), self.case)
        location = {"property_county_fips": "013", "property_state_fips": "08"}
        self.assertEqual(hpml_limit_receipt.extend_native_case(self.case, {"supplement": location}),
                         {**self.case, **location})
        self.assertTrue(location.keys().isdisjoint(self.case))

    def test_all_supported_units_and_outside_values(self):
        for units in (1, 2, 3, 4):
            with self.subTest(units=units):
                self.assertTrue(self._matches(dict(self.case, units=units), self.receipts))
        for units in (0, 5, None):
            with self.subTest(units=units):
                self.assertFalse(self._matches(dict(self.case, units=units), self.receipts))
