"""Prove the optional county receipt through role-neutral native HPML review."""

import copy
from decimal import Decimal
import unittest

from compliance_common import review, review_views, review_wire as wire


class HPMLCountyWireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock = wire.verify_release(wire.ROOT)
        if cls.lock["contract_version"] != "1.3":
            raise unittest.SkipTest("requires independently verified Foundation 1.3")
        cls.vector = wire.loads((wire.DATA / "vectors/exchange-1.3.json").read_bytes())["examiner"]["request"]

    @staticmethod
    def _seal(request):
        request["input_digest"] = wire.input_digest(request)
        return wire.canonical(request)

    @staticmethod
    def _entry(request):
        return next(entry for entry in request["cases"] if entry["domain"] == "hpml")

    @staticmethod
    def _receipt(request, path):
        return next(row for row in request["evidence"] if row["domain"] == "hpml" and row["field"] == path)

    def test_authenticates_exchange_vector(self):
        request = copy.deepcopy(self.vector)
        request.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        self._seal(request)
        self.assertIs(wire.validate_request(request), request)

    def _march_request(self, county="013", county_limit=885500):
        date = "2027-03-01"
        rate_at = date + "T14:00:00Z"
        request = copy.deepcopy(self.vector)
        request.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"],
                       as_of="2027-03-08T18:00:00Z", stage="booked", time_zone="America/Chicago")
        request["evidence"] = [row for row in request["evidence"] if row["domain"] != "hpml"]
        entry = self._entry(request)
        table_source = "ref-projected-public-apor"
        entry["case"] = case = {
            "consumer_purpose": True, "closed_end": True, "secured_by_principal_dwelling": True,
            "lien_position": "first", "principal_obligation": 875000, "units": 1,
            "applicable_conforming_limit": county_limit, "rate_set_date": date,
            "apr": Decimal("9.280"), "apor": Decimal("7.280"),
            "amortization_type": "fixed", "apor_term_years": 30,
            "apor_reference": {"table_date": date, "product": "ref-apor-fixed-30-year", "source": table_source},
        }
        entry["supplement"] = {"property_state_fips": "08", "property_county_fips": county}
        proof_units = dict.fromkeys(wire.HPML_COUNTY_FIELDS, "none")
        proof_units.update({"/units": "count", "/applicable_conforming_limit": "USD"})
        for field in [*wire._leaves(case), *wire.HPML_COUNTY_FIELDS]:
            meaning, unit = wire.COMPARABLE_FIELDS.get(("hpml", field), ("other", "none"))
            ev = {
                "domain": "hpml", "field": field, "request_ref": request["request_ref"],
                "subject_ref": request["request_ref"], "source_type": "record",
                "source_ref": "ref-loan", "source_version": "ref-loan-version", "purpose": "consumer",
                "meaning": meaning, "unit": unit, "event": "other", "effective_at": rate_at, "recorded_at": rate_at,
            }
            if field in proof_units:
                ev.update(event="rate_set", unit=proof_units[field], source_ref="ref-property-limit",
                          source_version="ref-property-limit-version")
            elif field == "/rate_set_date":
                ev.update(event="rate_set", unit="date")
            elif field == "/apor" or field.startswith("/apor_reference/"):
                ev.update(source_type="derived", source_ref=table_source, source_version="ref-march-assumption")
            request["evidence"].append(ev)
        return request

    def _native(self, request, *, march_fixture=True):
        result = review.dispatch(self._seal(request), march_fixture=march_fixture)
        return next(row for row in result["domains"] if row["domain"] == "hpml")

    @staticmethod
    def _spread(item):
        return next(row["outcome"] for row in item["decision"]["rule_results"] if row["rule_id"] == "HPML-SPREAD")

    def test_same_loan_uses_the_verified_county_row_and_role_commitment(self):
        for county, limit, expected in (("013", 885500, "applies"), ("031", 862500, "does_not_apply")):
            with self.subTest(county=county, limit=limit):
                request = self._march_request(county, limit)
                native = self._native(request)
                self.assertEqual(self._spread(native), expected)
                facts = {fact["field"]: fact["value"] for fact in native["decision"]["facts_used"]}
                self.assertEqual(facts["fhfa_county_limit"]["value"], limit)
                self.assertEqual(facts["fhfa_county_limit"]["row"], "fhfa-county-2027")
                decisions = []
                for role in ("examiner", "loan_officer"):
                    response, _, _ = review_views.assemble(self._seal(dict(request, role=role)), march_fixture=True)
                    self.assertEqual(response["version"], "1.3")
                    encoded = wire.canonical(response)
                    self.assertNotIn(b"property_county_fips", encoded)
                    self.assertNotIn(b"property_state_fips", encoded)
                    decisions.append(response["decision_digest"])
                self.assertEqual(*decisions)

    def test_wrong_amount_missing_county_and_no_march_opt_in_hold(self):
        self.assertEqual(self._spread(self._native(self._march_request("031", 885500))), "unable_to_determine")
        self.assertEqual(self._spread(self._native(self._march_request("999", 885500))), "unable_to_determine")
        held = self._native(self._march_request(), march_fixture=False)
        self.assertEqual(held["state"], "unavailable")

    def test_receipt_mutations_and_unsupported_address_rejected(self):
        for field, value in (
            ("subject_ref", "ref-other-property"), ("source_ref", "ref-other-source"),
            ("source_version", "ref-other-version"), ("unit", "USD"), ("purpose", "business"),
            ("effective_at", "2027-03-02T14:00:00Z"), ("recorded_at", "2027-02-28T14:00:00Z"),
        ):
            request = self._march_request()
            self._receipt(request, wire.HPML_COUNTY_FIELDS[0])[field] = value
            with self.subTest(field=field), self.assertRaises(wire.ContractError):
                self._native(request)
        request = self._march_request()
        self._entry(request)["supplement"]["property_address"] = "fictional-field"
        with self.assertRaises(wire.ContractError):
            self._native(request)

    def test_earlier_versions_cannot_attach_the_county_but_remain_accepted(self):
        request = self._march_request()
        request["version"] = "1.2"
        with self.assertRaises(wire.ContractError):
            self._native(request)
        self._entry(request).pop("supplement")
        request["evidence"] = [row for row in request["evidence"]
                               if not (row["domain"] == "hpml" and row["field"] in wire.HPML_COUNTY_FIELDS)]
        self.assertEqual(self._spread(self._native(request)), "unable_to_determine")
