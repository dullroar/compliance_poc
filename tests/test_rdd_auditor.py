"""Evidence-aware auditor checks against the pinned D20 decision."""
import unittest
from unittest.mock import patch

from test_auditor_evaluator import audit, cross_ids, small_case, outcomes
from compliance_mcp.auditor.adapter import tool_arguments
from compliance_mcp.auditor.review_policy import comparison_policy_active


def evidence(domain, field, meaning, event="receipt", version="ref-v1"):
    return dict(domain=domain, field="/" + field, subject_ref="ref-subject", request_ref="ref-request",
                source_type="record", source_ref="ref-source", source_version=version,
                effective_at="2027-03-03T12:00:00Z", recorded_at="2027-03-03T12:00:00Z",
                event=event, purpose="business", meaning=meaning, unit="USD" if "amount" in field else "date")


class ReviewAuditorTests(unittest.TestCase):
    def setUp(self):
        self.cases = {"brr_case": {"requested_amount": 425000, "approved_amount": 400000, "decision": "approved"},
                      "hmda_case": {"amount": 400000, "action_taken": "originated"},
                      "ecoa_case": {"application_received_date": "2026-02-02"},
                      "trid_case": {"application_received_date": "2026-02-05"}}
        self.evidence = [evidence("brr", "requested_amount", "requested_amount"),
                         evidence("brr", "approved_amount", "approved_amount", "decision"),
                         evidence("hmda", "amount", "approved_amount", "decision"),
                         evidence("ecoa", "application_received_date", "application_receipt"),
                         evidence("trid", "application_received_date", "decision_date", "decision")]

    def review(self, **kw):
        return small_case(self.cases, review_date="2027-03-03", comparison_evidence=self.evidence, **kw)

    def test_old_standalone_and_different_meaning(self):
        old = outcomes(small_case(self.cases))
        self.assertEqual(old["AUD-AMOUNT"], "not_satisfied")
        self.assertEqual(old["AUD-DATES-APPLICATION"], "not_satisfied")
        current = self.review()
        self.assertEqual(outcomes(current)["AUD-AMOUNT"], "satisfied")
        self.assertNotIn("AUD-DATES-APPLICATION", outcomes(current))
        self.assertIn("AUD-DATES-APPLICATION", [x["check"] for x in current["auditor_evaluation"]["checks_not_run"]])

    def test_identical_identity_conflicts_and_missing_agent(self):
        self.evidence[-1].update(event="receipt", meaning="application_receipt")
        self.cases["hmda_case"]["amount"] = 399000
        r = self.review(expected_agents=["missing-agent"])
        self.assertEqual(outcomes(r)["AUD-AMOUNT"], "not_satisfied")
        self.assertEqual(outcomes(r)["AUD-DATES-APPLICATION"], "not_satisfied")
        self.assertIn("missing-agent", r["auditor_evaluation"]["agents_missing"])
        self.assertNotEqual(r["compliance_result"], "Non-Compliant")

    def test_unknown_policy_version_and_duplicate_evidence_are_visible(self):
        self.assertFalse(comparison_policy_active("2026-12-13"))
        self.assertTrue(comparison_policy_active("2027-03-03"))
        self.evidence.append(dict(self.evidence[1]))
        r = self.review()
        self.assertNotIn("AUD-AMOUNT", outcomes(r))
        self.assertIn("AUD-AMOUNT", [x["check"] for x in r["auditor_evaluation"]["checks_not_run"]])

    def test_changed_source_version_and_review_date_do_not_compare(self):
        self.evidence[2]["source_version"] = "ref-v2"
        self.cases["hmda_case"]["amount"] = 399000
        r = self.review()
        self.assertNotIn("AUD-AMOUNT", outcomes(r))
        self.assertIn("AUD-AMOUNT", [x["check"] for x in r["auditor_evaluation"]["checks_not_run"]])
        old_date = small_case(self.cases, review_date="2026-12-13", comparison_evidence=self.evidence)
        self.assertNotIn("AUD-AMOUNT", outcomes(old_date))
        self.assertNotEqual(old_date["final_classification"], "Pass")

    def test_each_identity_dimension_limits_amount_comparison(self):
        for key, value in (("subject_ref", "ref-other"), ("request_ref", "ref-other"),
                           ("source_ref", "ref-other"), ("source_version", "ref-v2"),
                           ("source_type", "attestation"), ("effective_at", "2027-03-04T12:00:00Z"),
                           ("recorded_at", "2027-03-04T12:00:00Z"), ("event", "booking"),
                           ("purpose", "consumer"), ("meaning", "principal"), ("unit", "none")):
            with self.subTest(key=key):
                old = self.evidence[2][key]
                self.evidence[2][key] = value
                self.cases["hmda_case"]["amount"] = 399000
                r = self.review()
                self.assertNotIn("AUD-AMOUNT", outcomes(r))
                self.assertIn("AUD-AMOUNT", [x["check"] for x in r["auditor_evaluation"]["checks_not_run"]])
                self.evidence[2][key] = old

    def test_adapter_retains_identity(self):
        loan = {"evidence": self.evidence, "hmda_case": {"lar": {"applicant": {"race": ["synthetic"]}, "age": 30}},
                "vmi_case": {"monitoring": {"items": {"race": {"provided": True}}}}}
        args, error = tool_arguments({"loan_data": loan, "agent_results": {}})
        self.assertFalse(error)
        self.assertEqual(args["case"]["comparison_evidence"], self.evidence)
        self.assertNotIn("applicant", args["case"]["cases"]["hmda_case"]["lar"])
        self.assertNotIn("age", args["case"]["cases"]["hmda_case"]["lar"])
        self.assertNotIn("monitoring", args["case"]["cases"]["vmi_case"])

    def test_rate_spread_conflict_and_missing_agent(self):
        self.cases["hmda_case"]["reported_rate_spread"] = 1.26
        for domain, field in (("hmda", "reported_rate_spread"), ("hpml", "spread")):
            item = evidence(domain, field, "rate_spread", "rate_set")
            item["unit"] = "percentage_points"
            self.evidence.append(item)
        results = {"hpml": {"classification": "HPML", "compliance_result": "Compliant", "rules": [], "evaluation": {"spread": 1.86}}}
        r = self.review(results=results, expected_agents=["missing-agent"])
        self.assertEqual(outcomes(r)["AUD-RATE-SPREAD"], "not_satisfied")
        self.assertIn("missing-agent", r["auditor_evaluation"]["agents_missing"])
        self.assertTrue(all(x["severity"] == "Unassessed" for x in r["auditor_evaluation"]["cross_regime_findings"]))
        self.assertEqual(r["auditor_evaluation"]["remediation_priorities"], [])
        self.assertIn("AUD-PURPOSE", [x["check"] for x in r["auditor_evaluation"]["checks_not_run"]])
        results["hpml"]["evaluation"]["spread"] = 1.26
        self.assertEqual(outcomes(self.review(results=results))["AUD-RATE-SPREAD"], "satisfied")
        results["hpml"]["evaluation"]["spread"] = 1.2604
        close = self.review(results=results)
        self.assertNotIn("AUD-RATE-SPREAD", outcomes(close))
        self.assertIn("AUD-RATE-SPREAD", [x["check"] for x in close["auditor_evaluation"]["checks_not_run"]])

    def test_missing_evidence_never_gives_current_pass(self):
        with patch("compliance_mcp.auditor.rules._cross_checks", side_effect=AssertionError("legacy comparisons ran")):
            r = self.review()
        self.assertNotEqual(r["final_classification"], "Pass")
        self.assertEqual(r["compliance_result"], "Potential Issue")

    def test_independent_domain_failure_survives(self):
        failure = {"ecoa": {"classification": "Covered", "compliance_result": "Non-Compliant",
                            "rules": [{"rule_id": "ECOA-EXAMPLE", "outcome": "not_satisfied", "basis": "law"}]}}
        r = self.review(results=failure)
        self.assertEqual(r["compliance_result"], "Non-Compliant")
        self.assertIn("ecoa", [x["agent"] for x in r["auditor_evaluation"]["isolated_findings"]])

    def test_sample_legacy_and_joined_demographic_limit(self):
        self.assertEqual(set(cross_ids(audit())), {"AUD-RATE-SPREAD", "AUD-DEMOGRAPHICS"})
        def joined(loan):
            loan.setdefault("case_information", {})["review_date"] = "2027-03-03"
            loan["evidence"] = [evidence("hmda", "reported_rate_spread", "rate_spread", "rate_set"),
                                evidence("hpml", "spread", "rate_spread", "rate_set")]
            for item in loan["evidence"]:
                item["unit"] = "percentage_points"
        r = audit(drop=("fzd",), view=joined)
        self.assertIn("AUD-RATE-SPREAD", cross_ids(r))
        self.assertNotIn("AUD-DEMOGRAPHICS", cross_ids(r))
        self.assertIn("AUD-DEMOGRAPHICS", [x["check"] for x in r["auditor_evaluation"]["checks_not_run"]])
        self.assertIn("fzd", r["auditor_evaluation"]["agents_missing"])


if __name__ == "__main__":
    unittest.main()
