"""Prove date selection and restricted VMI review through the joined wire."""

import copy
from datetime import date
import unittest
from unittest.mock import patch

from compliance_common import review, review_views, review_wire as wire
from compliance_mcp.vmi import wire as vmi


class VMIWireEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.case = {
            "evaluation_date": "2027-03-04",
            "primarily_purchase_or_refinance": True,
            "principal_residence": True,
            "secured_by_dwelling": True,
            "dwelling_units": 4,
            "applicant_natural_person": True,
        }

    def test_actual_application_date_selects_threshold_and_keeps_monitoring_restricted(self):
        decision = vmi.evaluate_wire(self.case, {"application_date": "2026-10-07"})
        rules = {entry["rule_id"]: entry for entry in decision["rule_results"]}
        self.assertEqual(rules["VMI-COVERAGE"]["outcome"], "applies")
        self.assertEqual(rules["VMI-REQUEST"]["outcome"], "unable_to_determine")
        self.assertIn("excludes monitoring records", rules["VMI-REQUEST"]["message"])
        facts = {fact["field"]: fact["value"] for fact in decision["facts_used"]}
        self.assertEqual(facts["application_date"], "2026-10-07")
        self.assertEqual(facts["vmi.dwelling.maximum_units"], {"row": "vmi-dwelling-snapshot", "value": 4, "synthetic": False})
        self.assertIsNone(vmi.evaluate_wire(self.case, {"application_date": "2026-10-08"}))

        larger = dict(self.case, dwelling_units=5)
        decision = vmi.evaluate_wire(larger, {"application_date": "2026-10-07"})
        self.assertEqual(decision["rule_results"][0]["outcome"], "does_not_apply")

    def test_only_opted_in_march_projection_reaches_native_evaluator(self):
        supplement = {"application_date": "2027-03-04"}
        self.assertIsNone(vmi.evaluate_wire(self.case, supplement))
        result = vmi.evaluate_wire(self.case, supplement, march_fixture=True)
        self.assertTrue(next(fact["value"]["synthetic"] for fact in result["facts_used"] if fact["field"] == vmi.KEY))
        self.assertIsNone(vmi.release_threshold(date(2027, 4, 1), march_fixture=True))
        self.assertIsNone(vmi.release_threshold(date(2027, 2, 28), march_fixture=True))
        with self.assertRaisesRegex(ValueError, "predates application"):
            vmi.evaluate_wire(self.case, {"application_date": "2027-03-05"}, march_fixture=True)

    def test_a_changed_exact_numeric_source_reaches_native_coverage(self):
        selection = ("a" * 64, "changed-test-row", 3, False)
        with patch.object(vmi, "release_threshold", return_value=selection) as reader:
            decision = vmi.evaluate_wire(self.case, {"application_date": "2026-10-07"})
        reader.assert_called_once_with(date(2026, 10, 7), march_fixture=False)
        self.assertEqual(decision["rule_results"][0]["outcome"], "does_not_apply")

    def test_missing_purpose_is_unable_to_determine(self):
        self.case.pop("primarily_purchase_or_refinance")
        decision = vmi.evaluate_wire(self.case, {"application_date": "2026-10-07"})
        self.assertEqual(decision["rule_results"][0]["outcome"], "unable_to_determine")


class VMIWireExchangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock = wire.verify_release(wire.ROOT)
        if cls.lock["contract_version"] != "1.2":
            raise unittest.SkipTest("requires the independently verified Foundation 1.2 release")
        cls.vectors = wire.loads((wire.DATA / "vectors/exchange-1.2.json").read_bytes())

    def request(self):
        request = copy.deepcopy(self.vectors["examiner"]["request"])
        request.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        self.sign(request)
        return request

    @staticmethod
    def sign(request):
        request["input_digest"] = wire.input_digest(request)

    @staticmethod
    def entry(request):
        return next(case for case in request["cases"] if case["domain"] == "vmi")

    @staticmethod
    def receipt(request):
        return next(ev for ev in request["evidence"] if ev["domain"] == "vmi" and ev["field"].startswith("/supplement/"))

    def test_old_versions_and_coexisting_ybs_supplement(self):
        request = self.request()
        self.assertIs(wire.validate_request(request), request)
        answers = []
        for role in ("examiner", "loan_officer"):
            scoped = dict(request, role=role)
            response, decisions, _ = review_views.assemble(wire.canonical(scoped))
            answers.append(response["decision_digest"])
            self.assertEqual(response["version"], "1.2")
            self.assertIn("vmi", decisions)
            self.assertIn("ybs", decisions)
        self.assertEqual(*answers)

        with self.assertRaises(wire.ContractError):
            wire._validate_request(request, self.lock["bundle_id"], self.lock["config_sha256"],
                                   wire._wire_contract("1.1"), "1.1")
        for filename in ("exchange.json", "exchange-1.1.json"):
            older = wire.loads((wire.DATA / "vectors" / filename).read_bytes())["examiner"]["request"]
            digest = older["input_digest"]
            self.assertEqual(wire.input_digest(older), digest)
            signed = dict(older, bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
            self.sign(signed)
            self.assertIs(wire.validate_request(signed), signed)

    def test_receipt_mutations_and_monitoring_records_are_rejected(self):
        for field, value in (
            ("subject_ref", "ref-other"),
            ("request_ref", "ref-other"),
            ("source_type", "derived"),
            ("event", "review"),
            ("unit", "none"),
            ("purpose", "business"),
            ("effective_at", "2026-10-08T18:00:00Z"),
            ("recorded_at", "2026-10-06T18:00:00Z"),
        ):
            with self.subTest(field=field):
                request = self.request()
                self.receipt(request)[field] = value
                self.sign(request)
                with self.assertRaises(wire.ContractError):
                    wire.validate_request(request)

        for add_monitoring in (False, True):
            request = self.request()
            if add_monitoring:
                self.entry(request)["case"]["monitoring"] = {}
            else:
                request["evidence"].remove(self.receipt(request))
            self.sign(request)
            with self.assertRaises(wire.ContractError):
                wire.validate_request(request)

    def test_march_scenario_does_not_enable_default_or_undated_route(self):
        request = self.request()
        request["stage"] = "booked"
        self.entry(request)["supplement"]["application_date"] = "2027-03-02"
        receipt = self.receipt(request)
        receipt["effective_at"] = receipt["recorded_at"] = "2027-03-02T18:00:00Z"
        self.sign(request)

        def result(*, march_fixture=False):
            response = review.dispatch(wire.canonical(request), march_fixture=march_fixture)
            return next(row for row in response["domains"] if row["domain"] == "vmi")

        self.assertEqual(result()["reason"], "stale")
        self.assertEqual(result(march_fixture=True)["state"], "evaluated")
        request["evidence"].remove(receipt)
        self.entry(request).pop("supplement")
        self.sign(request)
        self.assertEqual(result(march_fixture=True)["reason"], "not_recorded")
