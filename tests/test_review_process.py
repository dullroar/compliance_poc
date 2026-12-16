"""Real local process and role projection against the installed release."""
import copy
from decimal import Decimal
import os
from pathlib import Path
import subprocess
import sys
import unittest

from compliance_common import review, review_views, review_wire as wire

ROOT = Path(__file__).resolve().parents[1]


class ReviewProcessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vector = wire.loads((wire.DATA / "vectors/exchange-1.1.json").read_bytes())["examiner"]["request"]
        cls.lock = wire.verify_release(wire.ROOT)

    def request(self, role):
        request = copy.deepcopy(self.vector)
        request.update(role=role, bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        request["input_digest"] = wire.input_digest(request)
        return request

    def run_process(self, data):
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(ROOT), "PYTHONNOUSERSITE": "1"}
        return subprocess.run([sys.executable, "-m", "orchestrator.los_review"], cwd=ROOT, env=env,
                              input=data, capture_output=True, timeout=10)

    def test_both_roles_use_real_native_ybs_and_equal_commitments(self):
        responses = []
        for role in ("examiner", "loan_officer"):
            request = self.request(role)
            result = self.run_process(wire.canonical(request))
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertEqual(result.stderr, b"")
            response = wire.loads(result.stdout)
            wire.validate_response(response, request, [])
            ybs = next(x for x in response["domains"] if x["domain"] == "ybs")
            self.assertEqual(ybs["state"], "unable_to_determine")
            self.assertEqual(ybs["comparison"], "not_run")
            self.assertEqual(response["auditor"]["state"], "not_run")
            self.assertNotIn("decision", response["view"])
            self.assertNotIn(b"349999.99", result.stdout)
            self.assertEqual(response["view"]["kind"], role)
            responses.append(response)
        for field in ("input_digest", "decision_digest", "decisions_digest", "comparison_digest"):
            self.assertEqual(responses[0][field], responses[1][field])
        self.assertNotIn("findings", responses[1]["view"])

    def test_invalid_and_oversized_input_is_sanitized(self):
        for data in (b'{"secret":"private"}', b"x" * (wire.MAX_BYTES + 1)):
            result = self.run_process(data)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertEqual(result.stderr, b"Review unavailable.\n")

    def test_hpml_actual_native_result_is_committed(self):
        from test_review_dispatch import DispatchTests
        DispatchTests.setUpClass()
        request = DispatchTests().request(consumer_purpose=False)
        response, decisions, proofs = review_views.assemble(wire.canonical(request))
        hpml = next(row for row in response["domains"] if row["domain"] == "hpml")
        self.assertEqual(hpml["state"], "not_applicable")
        self.assertEqual(decisions["hpml"]["rules"], [{"rule_id": "HPML-SCOPE", "outcome": "does_not_apply"}])
        wire.validate_response(response, request, proofs)

    def hpml_request(self):
        from test_review_dispatch import DispatchTests
        DispatchTests.setUpClass()
        request = DispatchTests().request(
            rate_set_date="2026-10-07", principal_obligation=35000, units=1,
            amortization_type="fixed", apor_term_years=30,
            apor_reference={"table_date": "2026-10-01", "product": "ref-apor-fixed-30-year", "source": "ref-apor"},
            escrow_established_before_consummation=False, apr=Decimal("7.75"))
        request["as_of"] = "2027-03-03T18:00:00Z"
        next(e for e in request["evidence"] if e["domain"] == "hpml" and e["field"] == "/apor_reference/product")["source_ref"] = "ref-apor"
        request["input_digest"] = wire.input_digest(request)
        return request

    def test_hpml_finding_uses_actual_decision_and_scoped_evidence(self):
        request = self.hpml_request()
        response, decisions, proofs = review_views.assemble(wire.canonical(request))
        hpml = next(row for row in response["domains"] if row["domain"] == "hpml")
        self.assertEqual(hpml["state"], "not_satisfied")
        finding = response["view"]["findings"][0]
        self.assertEqual(finding["rule_id"], "HPML-ESCROW")
        self.assertEqual(finding["fact"], {"field": "/escrow_established_before_consummation", "value": False})
        self.assertIn({"rule_id": "HPML-ESCROW", "outcome": "not_satisfied"}, decisions["hpml"]["rules"])
        wire.validate_response(response, request, proofs)
        officer = copy.deepcopy(request)
        officer["role"] = "loan_officer"
        other, _, _ = review_views.assemble(wire.canonical(officer))
        self.assertEqual(other["decision_digest"], response["decision_digest"])
        self.assertEqual(other["view"]["actions"][0]["actor"], "specialist")
        self.assertNotIn("findings", other["view"])

    def test_version11_process_combines_proved_hpml_and_ybs(self):
        request = self.request("examiner")
        hpml_request = self.hpml_request()
        hpml = next(c for c in hpml_request["cases"] if c["domain"] == "hpml")
        slot = next(c for c in request["cases"] if c["domain"] == "hpml")
        slot.clear()
        slot.update(copy.deepcopy(hpml))
        request["evidence"].extend(copy.deepcopy([e for e in hpml_request["evidence"] if e["domain"] == "hpml"]))
        request["input_digest"] = wire.input_digest(request)
        replies = []
        for role in ("examiner", "loan_officer"):
            request["role"] = role
            result = self.run_process(wire.canonical(request))
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            response = wire.loads(result.stdout)
            wire.validate_response(response, request, [])
            self.assertEqual(next(d for d in response["domains"] if d["domain"] == "hpml")["state"], "not_satisfied")
            self.assertEqual(next(d for d in response["domains"] if d["domain"] == "ybs")["state"], "unable_to_determine")
            replies.append(response)
        self.assertEqual(replies[0]["decision_digest"], replies[1]["decision_digest"])
        self.assertEqual(replies[0]["view"]["findings"][0]["rule_id"], "HPML-ESCROW")
        self.assertEqual(replies[1]["view"]["actions"][0]["link_id"], "hpml")

    def test_hpml_bridge_rejects_shared_or_conflicting_product(self):
        for mode in ("shared", "conflict", "adjustable", "unmatched_source"):
            request = self.hpml_request()
            case = next(c["case"] for c in request["cases"] if c["domain"] == "hpml")
            if mode == "shared":
                product = next(e for e in request["evidence"] if e["domain"] == "hpml" and e["field"] == "/apor_reference/product")
                product["source_ref"] = next(e["source_ref"] for e in request["evidence"] if e["domain"] == "hpml" and e["field"] == "/apor_term_years")
            elif mode == "conflict":
                case["apor_reference"]["product"] = "ref-apor-fixed-15-year"
            elif mode == "adjustable":
                case["amortization_type"] = "adjustable"
            else:
                case["apor_reference"]["source"] = "ref-other"
            request["input_digest"] = wire.input_digest(request)
            result = review.dispatch(wire.canonical(request))
            item = next(r for r in result["domains"] if r["domain"] == "hpml")
            self.assertEqual(item["decision"]["final_classification"], "Unable To Determine", mode)
            response, _, _ = review_views.project(request, result)
            self.assertEqual(response["view"]["findings"], [], mode)

    def test_fractional_loan_years_are_not_rounded(self):
        request = self.hpml_request()
        case = next(c["case"] for c in request["cases"] if c["domain"] == "hpml")
        case["apor_term_years"] = Decimal("30.5")
        request["input_digest"] = wire.input_digest(request)
        with self.assertRaises(wire.ContractError):
            review_views.assemble(wire.canonical(request))

    def test_unproved_route_and_native_error_are_not_passes(self):
        request = self.request("examiner")
        results = review.dispatch(wire.canonical(request))
        item = next(x for x in results["domains"] if x["domain"] == "ybs")
        item.update(state="unavailable", reason="native_evaluation_failed")
        item.pop("decision")
        response, decisions, _ = review_views.project(request, results)
        self.assertEqual(next(x for x in response["domains"] if x["domain"] == "ybs")["state"], "unavailable")
        self.assertNotIn("ybs", decisions)

    def test_ybs_rule_family_is_bounded_and_ambiguous_fails(self):
        catalog = wire._catalog(self.lock)
        self.assertEqual(wire.catalog_rule(catalog, "ybs", "YBS-CASE-SMALL-OBLIGORS")["id"], "YBS-CASE-*-OBLIGORS")
        for name in ("YBS-CASE-OTHER-OBLIGORS", "YBS-CASE-SMALL-OBLIGORS-EXTRA"):
            with self.assertRaises(wire.ContractError):
                wire.catalog_rule(catalog, "ybs", name)
        with self.assertRaises(wire.ContractError):
            wire.catalog_rule(catalog, "hpml", "YBS-CASE-SMALL-OBLIGORS")


    def test_child_role_summary_and_scoped_referral(self):
        # compliance_common/review_views.py projects only the verified HPML fact.
        responses = []
        for role in ('examiner', 'loan_officer'):
            request = self.hpml_request()
            request['role'] = role
            process = self.run_process(wire.canonical(request))
            self.assertEqual((process.returncode, process.stderr), (0, b''))
            response = wire.loads(process.stdout)
            self.assertEqual([row['domain'] for row in response['domains']], list(wire.DOMAIN_KEYS))
            for case, row in zip(request['cases'], response['domains']):
                if case['state'] != 'ready':
                    self.assertIn(row['state'], ('unavailable', 'not_run', 'unable_to_determine', 'missing_proof'))
                    self.assertEqual(row['coverage'], 'unknown')
            self.assertEqual(response['view']['summary'], 'Review needs attention.')
            if role == 'examiner':
                self.assertEqual(response['view']['findings'][0]['fact'],
                                 {'field':'/escrow_established_before_consummation', 'value':False})
            else:
                self.assertEqual(response['view']['actions'], [{'category':'with_others', 'actor':'specialist',
                    'text':'Ask a specialist to review.', 'link_id':'hpml'}])
                self.assertNotIn('findings', response['view'])
            responses.append(response)
        self.assertEqual(responses[0]['decisions_digest'], responses[1]['decisions_digest'])
        self.assertEqual(responses[0]['comparison_digest'], responses[1]['comparison_digest'])
        self.assertEqual(responses[0]['input_digest'], responses[1]['input_digest'])

    def test_child_rejects_unapproved_role_and_injected_case_field(self):
        # orchestrator/los_review.py keeps transport errors sanitized.
        request = self.request('loan_officer')
        request['role'] = 'staff'
        process = self.run_process(wire.canonical(request))
        self.assertNotEqual(process.returncode, 0)
        self.assertEqual((process.stdout, process.stderr), (b'', b'Review unavailable.\n'))
        request = self.request('examiner')
        next(c for c in request['cases'] if c['state'] == 'ready')['case']['staff_notes'] = 'private-detail'
        request['input_digest'] = wire.input_digest(request)
        process = self.run_process(wire.canonical(request))
        self.assertNotEqual(process.returncode, 0)
        self.assertEqual((process.stdout, process.stderr), (b'', b'Review unavailable.\n'))


if __name__ == "__main__":
    unittest.main()
