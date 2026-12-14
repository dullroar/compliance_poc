"""Exact and behavioral evidence for projected APOR scope checks."""
import ast
import copy
from pathlib import Path
import unittest

from compliance_common.review import DispatchError, _uses_projected_apor
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch as dispatch_tests

GUARDS = {
    "derived_only": "0c849319cf1db86959e6e2cd14cba0f3d2282d96e15d3a99188e26b9a37babba",
    "march_window": "300c9f3724cd52a03178c2776ae3828de193e35ed988a8bdb7de26e6610a5953",
    "one_version": "4071e7c91a9e240f0a18ae2d8431b3c6eef3de47c14c7e72e83efbc014c48ec7",
    "hpml_scope": "579bae7cdf01477c9ea4a978937770b4ac4d22fef590882d64f45795d2cf5439",
    "field_scope": "5895ede3827fa2b64434c136b3d4c9622ae1fd8d78bf3ddefb4a792780e43827",
    "same_source": "5c767da98fe50d053ccc42eb14d83068f4fe0f32e6a07b522076bd8440f8912c",
    "all_fields": "6e0ed98f4ec267070471c4fe4004c8e1ea81895eada2815ab9ddcfacf059bd9d",
    "any_derived": "de912df49625533bdaf03a796a32c4f3f0e50771466b508437a534854d760163",
    "booked_stage": "894ea5024ec860f528e48b8d65ccaeb203dd7ab0c0be43c2feff873d883162ba",
}


class MarchCandidateTests(unittest.TestCase):
    def setUp(self):
        self.case = {"rate_set_date": "2027-03-01", "apor_reference": {"source": "ref-table"}}
        self.rows = [{"domain": "hpml", "field": field, "source_type": "derived",
                      "source_ref": "ref-table", "source_version": "ref-v1"}
                     for field in ("/apor", "/apor_reference/table_date", "/apor_reference/product", "/apor_reference/source")]

    def test_exact_guards(self):
        source = Path(__file__).resolve().parents[1] / "compliance_common/review.py"
        hashes = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(ast.parse(source.read_text()))
                  if isinstance(n, ast.Compare)]
        for value in GUARDS.values():
            self.assertEqual(hashes.count(value), 1)

    def test_complete_consistent_evidence_and_scope(self):
        self.assertTrue(_uses_projected_apor(self.case, self.rows))
        irrelevant = dict(self.rows[0], domain="ybs", source_type="authority")
        other_field = dict(self.rows[0], field="/apr", source_type="authority")
        self.assertTrue(_uses_projected_apor(self.case, self.rows + [irrelevant, other_field]))
        ordinary = [dict(row, source_type="authority") for row in self.rows]
        self.assertFalse(_uses_projected_apor(self.case, ordinary))
        for mutation in (lambda rows: rows.pop(),
                         lambda rows: rows[0].update(source_type="authority"),
                         lambda rows: rows[0].update(source_ref="ref-other"),
                         lambda rows: rows[0].update(source_version="ref-other"),
                         lambda rows: rows[0].update(domain="ybs"),
                         lambda rows: rows[0].update(field="/apr")):
            rows = copy.deepcopy(self.rows)
            mutation(rows)
            with self.subTest(rows=rows), self.assertRaises(DispatchError):
                _uses_projected_apor(self.case, rows)

    def test_march_window_is_half_open(self):
        for day, accepted in (("2027-02-28", False), ("2027-03-01", True),
                              ("2027-03-31", True), ("2027-04-01", False)):
            case = dict(self.case, rate_set_date=day)
            with self.subTest(day=day):
                if accepted:
                    self.assertTrue(_uses_projected_apor(case, self.rows))
                else:
                    with self.assertRaises(DispatchError):
                        _uses_projected_apor(case, self.rows)

    def test_booked_stage_and_fixture_opt_in(self):
        dispatch_tests.DispatchTests.setUpClass()
        dispatch_tests.DispatchTests().test_march_forecast_requires_opt_in_booked_stage_and_matching_provenance()
