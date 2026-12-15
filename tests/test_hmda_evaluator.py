import copy
import hashlib
import json
import unittest
from unittest.mock import patch

from compliance_mcp.hmda import evaluate_hmda, validate_hmda_decision_record, validate_hmda_rule_pack
from compliance_mcp.hmda.lar import uli_check_digits, valid_uli
from compliance_mcp.hmda.server import server
from compliance_mcp.hmda.current import (review_fig, review_originator, review_institution_year,
                                         review_escrow_claim, review_deadline_arithmetic, release_settings)
from evaluator_contract import contract_tests, outcomes

EXCL = {k: False for k in ("fiduciary_capacity", "unimproved_land", "temporary_financing", "pool_interest_purchase", "servicing_rights_purchase",
                           "merger_acquisition_purchase", "partial_interest_purchase", "ny_supplemental_consolidation")}
ULI = "10Bx939c5543TqA1144M999143X38"                        # Appendix C's own worked example
PERSON = {"ethnicity": ["Not Hispanic or Latino"], "race": ["White"], "sex": ["male"], "collected_by_visual_observation_or_surname": False}
LAR = {
    "uli": ULI, "loan_type_government_program": "not_insured_or_guaranteed", "loan_purpose": "home_purchase", "preapproval": "not_requested",
    "construction_method": "site_built", "occupancy_type": "principal_residence", "loan_amount": 425000,
    # HMDA-F19: Sangamon County, Illinois has more than 30,000 people and lies in an MSA. The tract is an illustration.
    "property_address": "1234 Rural Route 2", "property_state": "IL", "property_county": "Sangamon", "property_census_tract": "17167000100",
    "applicant": dict(PERSON), "co_applicant": {**PERSON, "sex": ["female"]}, "age": 34, "co_applicant_age": 36, "income": 120,
    "lien_status": "first_lien", "credit_scores": [{"score": 720, "model": "FICO", "version": "Score 8"}],
    "total_loan_costs": 9500, "total_borrower_paid_charges": 7000, "discount_points": 0, "lender_credits": 0, "interest_rate": 7.85,
    "prepayment_penalty_term_months": "not_applicable", "debt_to_income_ratio": 38.5, "combined_loan_to_value_ratio": 72, "loan_term_months": 360,
    "non_amortizing_features": {"balloon_payment": False, "interest_only_payments": False, "negative_amortization": False, "other_non_fully_amortizing": False},
    "property_value": 590000, "total_units": 1, "application_channel": {"submitted_directly": True, "initially_payable_to_institution": True},
    "nmls_identifier": "987654", "reverse_mortgage": False, "open_end_line_of_credit": False, "business_or_commercial_purpose": False,
}
CTX = {"partial_exemption": False, "institution_type": "other", "sold_same_year": False, "subject_to_hoepa": False, "subject_to_1026_19f": True, "subject_to_1026_43c": True,
       "income_considered": True, "credit_score_relied_on": True, "dti_relied_on": True, "cltv_relied_on": True, "value_relied_on": True, "rate_may_change": False,
       "aus_used": False, "is_manufactured_home": False, "is_multifamily": False, "property_in_msa_with_office": True, "county_population_over_30000": True,
       "co_applicant_present": True, "application_mode": "in_person", "applicant_is_natural_person": True, "co_applicant_is_natural_person": True,
       "subject_to_cra_data_reporting": False, "has_prepayment_penalty": False}
PURCHASE_EXCLUSIONS = ("pool_interest_purchase", "servicing_rights_purchase", "merger_acquisition_purchase", "partial_interest_purchase")


def case(**changes):
    value = dict(financial_institution=True, credit_structure="closed_end", secured_by_dwelling=True, amount=425000, loan_purpose="home_purchase",
                 agricultural_purpose="not_primarily", dwelling_on_agricultural_property="no", business_commercial_purpose="not_primarily", exclusions=dict(EXCL),
                 prior_year_originations={"closed_end": [300, 320]}, action_taken="originated", action_taken_date="2024-05-01",
                 application_date="2024-03-15", subject_to_reg_z=True, assumption=False, reverse_mortgage=False, apr=8.12, apor=6.86, reported_rate_spread=1.26, lar=copy.deepcopy(LAR), lar_context=dict(CTX))
    value.update(changes)
    return value


def with_lar(removes=(), ctx=None, **sets):
    c = case()
    for key in removes:
        c["lar"].pop(key, None)
    c["lar"].update(sets)
    c["lar_context"].update(ctx or {})
    return c


def items(result):
    return result["hmda_evaluation"]["lar_items"]


class CurrentHMDAEvidenceTests(unittest.TestCase):
    def test_weekend_candidate_math_does_not_assert_a_legal_deadline(self):
        for year, expected in ((2024, "2025-03-03"), (2025, "2026-03-02")):
            found = review_deadline_arithmetic({"reporting_year": year, "source_observation_date": "2026-12-10"})
            self.assertEqual((found["candidate_date"], found["legal_deadline"]), (expected, "not_evaluated"))
        found = review_deadline_arithmetic({"reporting_year": 2027, "source_observation_date": "2027-12-10"})
        self.assertIsNone(found["candidate_date"])

    def originator(self):
        lar = copy.deepcopy(LAR)
        digest = hashlib.sha256(json.dumps(lar, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
        scope = {"institution_id": "institution-1", "reporting_year": 2027, "application_id": "application-1", "request_id": "request-1"}
        return {**scope, "pricing_version": "p1", "action_kind": "originated", "action_at": "2027-06-30T10:00:00Z", "action_verified": True,
                "action_recorded_at": "2027-06-30T11:00:00Z", "review_at": "2027-07-01T12:00:00Z",
                "register": {**scope, "id": "register-1", "state": "locked", "state_verified": True, "pricing_version": "p1",
                    "original_assignment_id": "assignment-old", "original_person_id": "person-old",
                    "original_assignment_source_id": "source-old", "original_assignment_verified": True,
                    "locked_digest": digest, "locked_digest_verified": True, "original_lar": lar, "retained_lar": copy.deepcopy(lar)},
                "assignments_complete": True, "assignments": [{**scope, "id": "assignment-new", "person_id": "person-new",
                    "source_record_id": "source-new", "independently_verified": True, "primary_from": "2027-06-01T09:00:00Z",
                    "ongoing": True, "recorded_at": "2027-06-30T11:30:00Z", "nmlsr_id": "112233",
                    "registry_verified": True, "registry_evidence_id": "registry-1", "registry_person_id": "person-new"}],
                "correction": {"supersedes_assignment_id": "assignment-old", "person_id": "person-new",
                    "source_record_id": "source-new", "reason": "documented assignment", "submitted_by": "employee-1",
                    "requested_at": "2027-06-30T12:00:00Z", "approved_by": "specialist-1", "approver_is_independent_specialist": True,
                    "approval_verified": True, "approved_at": "2027-06-30T13:00:00Z", "recorded_at": "2027-06-30T13:01:00Z"}}

    def test_locked_and_draft_proposals_preserve_original(self):
        value = self.originator()
        before = copy.deepcopy(value["register"]["original_lar"])
        found = review_originator(value)
        self.assertEqual((found["record_integrity"], found["originator_review"], found["proposal"]["kind"]),
                         ("retained", "proposal", "linked_amendment"))
        self.assertEqual(value["register"]["original_lar"], before)
        self.assertEqual(value["register"]["retained_lar"], before)
        value["register"]["retained_lar"]["interest_rate"] = 7.86
        self.assertEqual(review_originator(value)["record_integrity"], "mismatch")
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value["register"].update(state="draft", retained_lar=copy.deepcopy(before))
        self.assertEqual(review_originator(value)["proposal"]["kind"], "draft_successor")

    def test_originator_evidence_identity_time_and_mutation(self):
        value = self.originator()
        value["action_recorded_at"] = "2027-06-30T09:59:00Z"
        self.assertFalse(review_originator(value)["action_event_verified"])
        value["action_recorded_at"] = "2027-06-30T11:00:00Z"
        value["register"]["request_id"] = "another-request"
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value = self.originator()
        value["pricing_version"] = "p2"
        self.assertFalse(review_originator(value)["pricing_version_match"])
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value = self.originator()
        value["assignments"].append({**value["assignments"][0], "id": "another", "person_id": "other"})
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value["assignments"][1]["independently_verified"] = False
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value = self.originator()
        value["action_kind"] = "purchased"
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value.update(purchase_source_id="seller-file-1", purchase_source_verified=True)
        self.assertEqual(review_originator(value)["originator_review"], "proposal")
        value["assignments"][0]["registry_verified"] = False
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value["assignments"][0]["registry_verified"] = True
        value["assignments"][0]["registry_person_id"] = "someone-else"
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value["assignments"][0]["registry_person_id"] = "person-new"
        value["correction"]["approved_by"] = value["correction"]["submitted_by"]
        self.assertEqual(review_originator(value)["originator_review"], "review")
        value = self.originator()
        lock, settings = release_settings()
        with patch("compliance_mcp.hmda.current.release_settings", return_value=(lock, settings)):
            settings["lender.d14.locked_amendment"]["rows"][0]["value"] = "unsupported alternate"
            self.assertEqual(review_originator(value)["originator_review"], "review")

    def test_fig_year_digest_and_changed_limit(self):
        for year in (2026, 2027):
            value = {"reporting_year": year, "denial_reasons_count": 4}
            found = review_fig(value)
            self.assertEqual((found["guide_row"], found["denial_count"], found["filing_readiness"]),
                             (f"hmda-fig-overview-{year}", "within_limit", "not_evaluated"))
            value["denial_reasons_count"] = 5
            self.assertEqual(review_fig(value)["denial_count"], "over_limit")
        value = {"reporting_year": 2027, "denial_reasons_count": 5}
        lock, settings = release_settings()
        with patch("compliance_mcp.hmda.current.release_settings", return_value=(lock, settings)):
            settings["hmda.fig.maximum_denial_reasons"]["rows"][1]["value"] = "5"
            self.assertEqual(review_fig(value)["denial_count"], "within_limit")
        with patch("compliance_mcp.hmda.current.verify_release", side_effect=ValueError("release drift")):
            with self.assertRaisesRegex(ValueError, "release drift"):
                review_fig(value)
        self.assertIsNone(review_fig({"reporting_year": 2028})["guide_sha256"])

    def test_institution_year_actual_job_and_specialist_reviews(self):
        scope = {"institution_id": "institution-1", "reporting_year": 2026}
        first = "2027-03-03T09:00:00Z"
        value = {**scope, "review_at": "2027-03-10T12:00:00Z", "register_id": "register-1", "institution_verified": True,
                 "scope_record_id": "scope-1", "scope_verified_at": "2027-03-03T08:00:00Z",
                 "supported_synthetic_scope_verified": True, "credit_structure": "closed_end",
                 "partial_exemption_claimed": False, "voluntary_low_volume": False, "register_state": "draft", "register_state_verified": True,
                 "synthetic_identifier_marked": True, "synthetic_identifier_verified": True, "run_history_complete": True, "job_history_complete": True,
                 "runs": [{**scope, "id": "run-1", "at": first, "recorded_at": "2027-03-03T09:01:00Z", "verified": True}],
                 "jobs": [{**scope, "id": "job-1", "run_id": "run-1", "created_at": first,
                           "recorded_at": "2027-03-03T09:01:00Z", "effective_date": "2026-12-31", "verified": True}],
                 "reviews": [{**scope, "period": period, "register_id": "register-1", "performed_at": "2027-03-04T09:00:00Z",
                              "recorded_at": "2027-03-04T09:01:00Z", "specialist_id": "specialist-1", "independent": True,
                              "verified": True} for period in ("q1", "q2", "q3", "q4", "annual")]}
        found = review_institution_year(value)
        self.assertEqual((found["job_policy"], found["specialist_reviews"], found["draft_evidence"]), ("met", "recorded", "recorded"))
        self.assertEqual(found["synthetic_scope_evidence"], "recorded")
        self.assertEqual(found["real_reporter_eligibility"], "not_evaluated")
        value["jobs"].append({**value["jobs"][0], "id": "other-job", "institution_id": "other-institution"})
        self.assertEqual(review_institution_year(value)["job_policy"], "met")
        value["jobs"].pop()
        value["jobs"].append({**value["jobs"][0], "id": "job-2"})
        self.assertEqual(review_institution_year(value)["job_policy"], "exception")
        value["jobs"].pop()
        value["runs"][0]["recorded_at"] = "2027-03-03T08:59:00Z"
        self.assertEqual(review_institution_year(value)["job_policy"], "review")
        value["runs"][0]["recorded_at"] = "2027-03-03T09:01:00Z"
        value["reviews"][0]["institution_id"] = "other-institution"
        self.assertEqual(review_institution_year(value)["specialist_reviews"], "review")
        lock, settings = release_settings()
        with patch("compliance_mcp.hmda.current.release_settings", return_value=(lock, settings)):
            settings["lender.d13.institution_year_job"]["rows"][0]["value"] = "unsupported alternate"
            self.assertEqual(review_institution_year(value)["job_policy"], "review")

    def test_escrow_claim_and_qm_are_independent(self):
        value = {"event_at": "2027-03-03T10:00:00Z", "review_at": "2027-03-04T10:00:00Z", "claim": True,
                 "claim_verified": True, "exception_id": "exception-1", "support_id": "support-1",
                 "support_at": "2027-03-03T09:00:00Z", "reviewer_id": "reviewer-1",
                 "reviewer_independent": True, "support_verified": True, "reviewed_by_at": "2027-03-03T09:30:00Z"}
        found = review_escrow_claim(value)
        self.assertEqual((found["escrow_policy_evidence"], found["legal_escrow"], found["legal_qm"]),
                         ("documented_claim", "not_evaluated", "not_evaluated"))
        value["reviewer_independent"] = False
        self.assertEqual(review_escrow_claim(value)["escrow_policy_evidence"], "review")
        value.update(claim=False, claim_verified=True)
        self.assertEqual(review_escrow_claim(value)["escrow_policy_evidence"], "review")
        value.pop("exception_id")
        value.pop("support_id")
        self.assertEqual(review_escrow_claim(value)["escrow_policy_evidence"], "recorded_no_claim")
        lock, settings = release_settings()
        with patch("compliance_mcp.hmda.current.release_settings", return_value=(lock, settings)):
            settings["lender.d09.default_exemption"]["rows"][0]["value"] = "unsupported alternate"
            self.assertEqual(review_escrow_claim(value)["escrow_policy_evidence"], "review")
        value["event_at"] = "2027-03-02T10:00:00Z"
        self.assertEqual(review_escrow_claim(value)["escrow_policy_evidence"], "review")


class HMDACoverageTests(unittest.TestCase):
    def test_a_complete_covered_origination_is_compliant(self):
        r = evaluate_hmda(case())
        self.assertEqual((r["final_classification"], r["compliance_result"], r["determination_status"]), ("Covered", "Compliant", "Determined"))

    def test_not_an_institution_or_not_dwelling_secured(self):
        self.assertEqual(evaluate_hmda(case(financial_institution=False))["final_classification"], "Not Covered")
        self.assertEqual(evaluate_hmda(case(secured_by_dwelling=False))["final_classification"], "Not Covered")

    def test_each_excluded_transaction(self):
        for key in EXCL:
            with self.subTest(key=key):
                changes = {"exclusions": {**EXCL, key: True}}
                if key in PURCHASE_EXCLUSIONS:
                    changes["action_taken"] = "purchased"
                if key == "ny_supplemental_consolidation":
                    changes["exclusions"]["ny_consolidation_same_year"] = True
                r = evaluate_hmda(case(**changes))
                self.assertEqual((r["final_classification"], r["compliance_result"]), ("Not Covered", "Not Applicable"))
                self.assertEqual(outcomes(r)["HMDA-EXCL-" + key.upper().replace("_", "-")], "applies")

    def test_an_exclusion_of_a_purchase_or_an_origination_does_not_reach_other_actions(self):
        for key in PURCHASE_EXCLUSIONS:
            with self.subTest(key=key):
                r = evaluate_hmda(case(exclusions={**EXCL, key: True}))
                self.assertEqual((r["final_classification"], outcomes(r)["HMDA-EXCL-" + key.upper().replace("_", "-")]), ("Covered", "does_not_apply"))

    def test_a_fiduciary_application_needs_review(self):
        for action in ("denied", "withdrawn", "closed_incomplete", "approved_not_accepted"):
            with self.subTest(action=action):
                r = evaluate_hmda(case(exclusions={**EXCL, "fiduciary_capacity": True}, action_taken=action))
                self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Potentially Covered", "Review Required", "Potential Issue"))
                self.assertEqual(outcomes(r)["HMDA-EXCL-FIDUCIARY-CAPACITY"], "review_required")
        for action in ("originated", "purchased"):
            r = evaluate_hmda(case(exclusions={**EXCL, "fiduciary_capacity": True}, action_taken=action))
            self.assertEqual((r["final_classification"], outcomes(r)["HMDA-EXCL-FIDUCIARY-CAPACITY"]), ("Not Covered", "applies"))

    def test_the_coverage_messages_state_the_fact_of_the_case(self):
        r = evaluate_hmda(case(exclusions={**EXCL, "fiduciary_capacity": True}, action_taken="denied"))
        message = next(x["message"] for x in r["rule_results"] if x["rule_id"] == "HMDA-EXCL-FIDUCIARY-CAPACITY")
        self.assertIn("denied", message)
        self.assertIn("originated or purchased", message)
        self.assertLessEqual(len(message.split()), 25)
        for rule_id in ("HMDA-INSTITUTION", "HMDA-DWELLING"):
            message = next(x["message"] for x in evaluate_hmda(case())["rule_results"] if x["rule_id"] == rule_id)
            self.assertTrue(message.startswith("The case records that"), message)
        r = evaluate_hmda(case(exclusions={**EXCL, "pool_interest_purchase": True}, action_taken="purchased"))
        message = next(x["message"] for x in r["rule_results"] if x["rule_id"] == "HMDA-EXCL-POOL-INTEREST-PURCHASE")
        self.assertTrue(message.startswith("The case records that"), message)

    def test_the_new_york_consolidation_needs_the_same_calendar_year(self):
        flags = {**EXCL, "ny_supplemental_consolidation": True}
        rule_id = "HMDA-EXCL-NY-SUPPLEMENTAL-CONSOLIDATION"
        r = evaluate_hmda(case(exclusions={**flags, "ny_consolidation_same_year": False}))
        self.assertEqual((r["final_classification"], outcomes(r)[rule_id]), ("Covered", "does_not_apply"))
        r = evaluate_hmda(case(exclusions=flags))
        self.assertEqual((r["final_classification"], outcomes(r)[rule_id]), ("Unable To Determine", "unable_to_determine"))
        self.assertIn("exclusions.ny_consolidation_same_year", [m["field"] for m in r["missing_facts"]])
        r = evaluate_hmda(case(exclusions={**flags, "unimproved_land": True}))
        self.assertEqual(r["final_classification"], "Not Covered")

    def test_the_business_purpose_does_not_change_coverage_of_a_home_loan(self):
        for value in (None, "undetermined"):
            c = case()
            c.pop("business_commercial_purpose")
            if value:
                c["business_commercial_purpose"] = value
            r = evaluate_hmda(c)
            self.assertEqual((r["final_classification"], outcomes(r)["HMDA-COVERAGE"]), ("Covered", "applies"), value)
            self.assertEqual(outcomes(r)["HMDA-LAR-38"], "unable_to_determine", value)
            self.assertIn("business_commercial_purpose.register", [m["field"] for m in r["missing_facts"]])

    def test_amount_boundary_at_500_dollars(self):
        self.assertEqual(evaluate_hmda(case(amount=499.99))["final_classification"], "Not Covered")
        self.assertEqual(evaluate_hmda(case(amount=500))["final_classification"], "Covered")

    def test_origination_volume_thresholds(self):
        self.assertEqual(evaluate_hmda(case(prior_year_originations={"closed_end": [25, 25]}))["final_classification"], "Covered")
        self.assertEqual(evaluate_hmda(case(prior_year_originations={"closed_end": [25, 24]}))["final_classification"], "Not Covered")
        self.assertEqual(evaluate_hmda(case(credit_structure="open_end", prior_year_originations={"open_end": [200, 199]}))["final_classification"], "Not Covered")
        self.assertEqual(evaluate_hmda(case(credit_structure="open_end", prior_year_originations={"open_end": [200, 200]}))["final_classification"], "Covered")

    def test_agricultural_and_business_purpose_exclusions(self):
        self.assertEqual(evaluate_hmda(case(agricultural_purpose="primarily"))["final_classification"], "Not Covered")
        self.assertEqual(evaluate_hmda(case(business_commercial_purpose="primarily", loan_purpose="other"))["final_classification"], "Not Covered")
        for purpose in ("home_purchase", "home_improvement", "refinance", "cash_out_refinance"):
            self.assertEqual(evaluate_hmda(case(business_commercial_purpose="primarily", loan_purpose=purpose))["final_classification"], "Covered", purpose)

    def test_a_dwelling_on_agricultural_property_is_excluded(self):
        r = evaluate_hmda(case(dwelling_on_agricultural_property="yes"))
        self.assertEqual((r["final_classification"], r["compliance_result"], outcomes(r)["HMDA-EXCL-AGRICULTURAL"]), ("Not Covered", "Not Applicable", "applies"))

    def test_the_use_prong_excludes_when_the_property_prong_is_not_recorded(self):
        c = case(agricultural_purpose="primarily")
        del c["dwelling_on_agricultural_property"]
        self.assertEqual(evaluate_hmda(c)["final_classification"], "Not Covered")

    def test_the_property_prong_not_recorded_is_unable_to_determine(self):
        c = case()
        del c["dwelling_on_agricultural_property"]
        r = evaluate_hmda(c)
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))
        self.assertIn("dwelling_on_agricultural_property", [m["field"] for m in r["missing_facts"]])

    def test_the_use_prong_not_recorded_is_unable_to_determine(self):
        c = case()
        del c["agricultural_purpose"]
        r = evaluate_hmda(c)
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))
        self.assertIn("agricultural_purpose", [m["field"] for m in r["missing_facts"]])

    def test_an_undetermined_property_prong_is_potentially_covered_for_review(self):
        r = evaluate_hmda(case(dwelling_on_agricultural_property="undetermined"))
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Potentially Covered", "Review Required", "Potential Issue"))

    def test_undetermined_purpose_is_potentially_covered_for_review(self):
        for field in ("agricultural_purpose", "business_commercial_purpose"):
            r = evaluate_hmda(case(**{field: "undetermined", "loan_purpose": "other"}))
            self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Potentially Covered", "Review Required", "Potential Issue"))

    def test_reporting_findings_are_still_produced_while_coverage_is_undecided(self):
        r = evaluate_hmda(case(agricultural_purpose="undetermined", reported_rate_spread=2.37))
        self.assertEqual((r["final_classification"], r["compliance_result"], outcomes(r)["HMDA-RATE-SPREAD"]), ("Potentially Covered", "Potential Issue", "not_satisfied"))

    def test_s1_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue(self):
        c = case(reported_rate_spread=2.37)
        del c["agricultural_purpose"]
        r = evaluate_hmda(c)
        self.assertEqual(outcomes(r)["HMDA-RATE-SPREAD"], "not_satisfied")
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_missing_exclusion_facts_are_unable_to_determine_not_assumed(self):
        for label, value in {"no agricultural flag": case(), "no volume": case(prior_year_originations={}), "partial exclusions": case(exclusions={"unimproved_land": False})}.items():
            with self.subTest(label):
                if label == "no agricultural flag":
                    del value["agricultural_purpose"]
                r = evaluate_hmda(value)
                self.assertEqual((r["final_classification"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))
                self.assertTrue(r["missing_facts"])


class HMDAActionAndRateSpreadTests(unittest.TestCase):
    def test_action_before_application_is_not_satisfied(self):
        r = evaluate_hmda(case(action_taken_date="2024-03-14"))
        self.assertEqual((outcomes(r)["HMDA-ACTION"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))
        self.assertEqual(outcomes(evaluate_hmda(case(action_taken_date="2024-03-15")))["HMDA-ACTION"], "satisfied")

    def test_purchased_loans_need_no_application_date(self):
        value = case(action_taken="purchased", reported_rate_spread=None)
        del value["application_date"]
        self.assertEqual(outcomes(evaluate_hmda(value))["HMDA-ACTION"], "satisfied")

    def test_rate_spread_is_recomputed_from_apr_minus_apor(self):
        r = evaluate_hmda(case(reported_rate_spread=2.37))
        self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], items(r)["12"]), ("not_satisfied", "not_satisfied"))
        self.assertEqual(r["hmda_evaluation"]["rate_spread_computed"], "1.260")
        self.assertEqual(outcomes(evaluate_hmda(case(reported_rate_spread=1.26)))["HMDA-RATE-SPREAD"], "satisfied")
        self.assertEqual(outcomes(evaluate_hmda(case(reported_rate_spread=1.261)))["HMDA-RATE-SPREAD"], "not_satisfied")

    def test_rate_spread_applicability_and_missing_inputs(self):
        self.assertEqual(outcomes(evaluate_hmda(case(action_taken="withdrawn", reported_rate_spread=None)))["HMDA-RATE-SPREAD"], "does_not_apply")
        self.assertEqual(outcomes(evaluate_hmda(case(action_taken="withdrawn", reported_rate_spread=1.26)))["HMDA-RATE-SPREAD"], "not_satisfied")
        self.assertEqual(outcomes(evaluate_hmda(case(reverse_mortgage=True, reported_rate_spread=None)))["HMDA-RATE-SPREAD"], "does_not_apply")
        no_apor = case()
        del no_apor["apor"]
        r = evaluate_hmda(no_apor)
        self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], items(r)["12"]), ("unable_to_determine", "unable"))
        self.assertEqual(outcomes(evaluate_hmda(case(reported_rate_spread=None)))["HMDA-RATE-SPREAD"], "unable_to_determine")


class HMDAAllThirtyEightItemsTests(unittest.TestCase):
    def test_every_one_of_the_38_items_is_evaluated_and_a_complete_register_entry_passes(self):
        r = evaluate_hmda(case())
        self.assertEqual(sorted(map(int, items(r))), list(range(1, 39)))
        self.assertEqual(r["hmda_evaluation"]["lar_summary"]["not_satisfied"] + r["hmda_evaluation"]["lar_summary"]["unable"], 0)
        self.assertEqual(outcomes(r)["HMDA-LAR-ITEMS"], "satisfied")
        self.assertEqual({k: v for k, v in items(r).items() if v == "not_applicable"}.keys(), {"11", "13", "16", "26", "29", "30", "32", "35"})

    def test_each_applicable_item_that_is_missing_cannot_be_determined_and_is_listed_as_missing(self):
        missing_one = {1: "uli", 2: "loan_type_government_program", 3: "loan_purpose", 4: "preapproval", 5: "construction_method", 6: "occupancy_type", 7: "loan_amount",
                       9: "property_address", 10: "applicant", 14: "lien_status", 15: "credit_scores", 17: "total_loan_costs", 18: "total_borrower_paid_charges",
                       19: "discount_points", 20: "lender_credits", 21: "interest_rate", 22: "prepayment_penalty_term_months", 23: "debt_to_income_ratio",
                       24: "combined_loan_to_value_ratio", 25: "loan_term_months", 27: "non_amortizing_features", 28: "property_value", 31: "total_units",
                       33: "application_channel", 34: "nmls_identifier", 36: "reverse_mortgage", 37: "open_end_line_of_credit", 38: "business_or_commercial_purpose"}
        for number, field in missing_one.items():
            with self.subTest(item=number, field=field):
                r = evaluate_hmda(with_lar(removes=[field]))
                self.assertEqual(items(r)[str(number)], "unable", number)
                self.assertTrue(any(m["field"].startswith("lar") for m in r["missing_facts"]))
                self.assertEqual(outcomes(r)[f"HMDA-LAR-{number:02d}"], "unable_to_determine")
                self.assertEqual(r["compliance_result"], "Potential Issue")

    def test_invalid_values_are_not_satisfied(self):
        bad = {2: ("loan_type_government_program", "usda"), 3: ("loan_purpose", "vacation"), 5: ("construction_method", "tent"), 6: ("occupancy_type", "timeshare"),
               7: ("loan_amount", 1), 14: ("lien_status", "third"), 21: ("interest_rate", 0), 25: ("loan_term_months", 0), 31: ("total_units", 0),
               27: ("non_amortizing_features", {"balloon_payment": True}), 28: ("property_value", -5), 34: ("nmls_identifier", " "), 36: ("reverse_mortgage", True),
               37: ("open_end_line_of_credit", True), 38: ("business_or_commercial_purpose", True), 33: ("application_channel", {"submitted_directly": "yes"}),
               22: ("prepayment_penalty_term_months", -1), 23: ("debt_to_income_ratio", "high"), 17: ("total_loan_costs", "lots")}
        for number, (field, value) in bad.items():
            with self.subTest(item=number):
                r = evaluate_hmda(with_lar(**{field: value}))
                self.assertEqual(items(r)[str(number)], "not_satisfied", number)
                self.assertEqual(r["compliance_result"], "Non-Compliant")

    def test_reporting_not_applicable_where_the_item_applies_is_wrong(self):
        r = evaluate_hmda(with_lar(interest_rate="not_applicable"))
        self.assertEqual(items(r)["21"], "not_satisfied")

    def test_denied_application_items(self):
        c = case(action_taken="denied", reported_rate_spread=None)
        for key in ("interest_rate", "total_loan_costs", "total_borrower_paid_charges", "discount_points", "lender_credits"):
            c["lar"].pop(key, None)
        r = evaluate_hmda(c)
        self.assertEqual({items(r)[str(n)] for n in (17, 18, 19, 20, 21)}, {"not_applicable"})
        self.assertEqual(items(r)["16"], "unable")                                     # denied needs 1-4 reasons
        for reasons, expected in ((["credit history"], "satisfied"), (list("abcde"), "not_satisfied"), ([""], "not_satisfied")):
            c["lar"]["denial_reasons"] = reasons
            self.assertEqual(items(evaluate_hmda(c))["16"], expected, reasons)
        c = case(action_taken="denied", denial_reasons=["credit history"], reported_rate_spread=None)
        self.assertEqual(items(evaluate_hmda(c))["16"], "satisfied")                    # top-level reasons are accepted too

    def test_purchased_loan_items(self):
        c = case(action_taken="purchased", reported_rate_spread=None)
        for key in ("applicant", "co_applicant", "age", "income", "credit_scores", "debt_to_income_ratio", "combined_loan_to_value_ratio", "application_channel"):
            c["lar"].pop(key, None)
        c["lar_context"]["sold_same_year"] = True
        c["lar"]["purchaser_type"] = "Fannie Mae"
        self.assertEqual(items(evaluate_hmda(c))["10"], "unable")                      # appendix B paragraph 6: report "not applicable"
        c["lar"]["applicant"] = c["lar"]["co_applicant"] = "not_applicable"
        r = evaluate_hmda(c)
        self.assertEqual(items(r)["10"], "satisfied")                                  # 1003.4(b)(2): need not be collected
        self.assertEqual({items(r)[str(n)] for n in (15, 23, 24, 33, 35, 22)}, {"not_applicable"})
        self.assertEqual(items(r)["11"], "satisfied")
        del c["lar"]["purchaser_type"]
        self.assertEqual(items(evaluate_hmda(c))["11"], "unable")

    def test_context_flags_decide_which_items_apply(self):
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"sold_same_year": True})))["11"], "unable")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"sold_same_year": True}, purchaser_type="Freddie Mac")))["11"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"subject_to_hoepa": True})))["13"], "unable")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"subject_to_hoepa": True}, hoepa_status="not_high_cost_mortgage")))["13"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"rate_may_change": True}, introductory_rate_period_months=60)))["26"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"rate_may_change": True})))["26"], "unable")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"aus_used": True}, automated_underwriting={"system": "DU", "result": "Approve/Eligible"})))["35"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"aus_used": True})))["35"], "unable")
        no_19f = evaluate_hmda(with_lar(removes=["total_borrower_paid_charges", "discount_points", "lender_credits", "total_loan_costs"], ctx={"subject_to_1026_19f": False}, total_points_and_fees=5000))
        self.assertEqual({items(no_19f)[str(n)] for n in (18, 19, 20)}, {"not_applicable"})
        self.assertEqual(items(no_19f)["17"], "satisfied")                             # points and fees when no Closing Disclosure applies
        unknown = case()
        del unknown["lar_context"]["subject_to_hoepa"]
        r = evaluate_hmda(unknown)
        self.assertEqual(items(r)["13"], "unable")
        self.assertIn("lar_context.subject_to_hoepa", [m["field"] for m in r["missing_facts"]])

    def test_manufactured_home_and_multifamily_items(self):
        mh = with_lar(ctx={"is_manufactured_home": True}, construction_method="manufactured_home")
        self.assertEqual({items(evaluate_hmda(mh))[str(n)] for n in (29, 30)}, {"unable"})
        mh["lar"].update(manufactured_home_secured_property_type="manufactured_home_and_land", manufactured_home_land_property_interest="direct_ownership")
        self.assertEqual({items(evaluate_hmda(mh))[str(n)] for n in (29, 30)}, {"satisfied"})
        both = with_lar(ctx={"is_manufactured_home": True, "is_multifamily": True}, multifamily_affordable_units=2, total_units=8,
                        construction_method="manufactured_home")
        r = evaluate_hmda(both)
        self.assertEqual(({items(r)[str(n)] for n in (29, 30)}, items(r)["32"]), ({"not_applicable"}, "satisfied"))
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"is_multifamily": True})))["32"], "unable")

    def test_income_credit_score_dti_cltv_value_follow_what_the_decision_relied_on(self):
        c = with_lar(removes=["income", "credit_scores", "debt_to_income_ratio", "combined_loan_to_value_ratio", "property_value"],
                     ctx={"income_considered": False, "credit_score_relied_on": False, "dti_relied_on": False, "cltv_relied_on": False, "value_relied_on": False})
        r = evaluate_hmda(c)
        self.assertEqual({items(r)[str(n)] for n in (15, 23, 24, 28)}, {"not_applicable"})
        self.assertEqual(items(r)["10"], "satisfied")
        c["lar"]["income"] = 90
        self.assertEqual(items(evaluate_hmda(c))["10"], "not_satisfied")                  # income reported though not considered

    def test_location_rules(self):
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"property_in_msa_with_office": False}, removes=["property_state", "property_county", "property_census_tract"])))["9"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"county_population_over_30000": False}, removes=["property_census_tract"])))["9"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(removes=["property_census_tract"])))["9"], "unable")
        self.assertEqual(items(evaluate_hmda(with_lar(property_census_tract="123")))["9"], "not_satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(property_state="Illinois")))["9"], "not_satisfied")
        c = case()
        del c["lar_context"]["property_in_msa_with_office"]
        self.assertEqual(items(evaluate_hmda(c))["9"], "unable")


class HMDAULITests(unittest.TestCase):
    def test_check_digit_matches_appendix_c_worked_example(self):
        self.assertEqual(uli_check_digits("10Bx939c5543TqA1144M999143X"), "38")
        self.assertEqual(valid_uli(ULI), [])
        self.assertEqual(valid_uli(ULI.upper()), [])

    def test_invalid_ulis(self):
        self.assertIn("check digit", valid_uli("10Bx939c5543TqA1144M999143X39")[0])
        self.assertIn("23-45", valid_uli("10Bx939c5543TqA1144M99")[0])
        self.assertIn("letters and numerals", valid_uli("10Bx939c5543TqA1144M999143X-8")[0])
        self.assertEqual(items(evaluate_hmda(with_lar(uli="10Bx939c5543TqA1144M999143X39")))["1"], "not_satisfied")
        # HMDA-F03: the validation procedure gives remainder 1, but the last two characters are letters.
        self.assertIn("two numerals", valid_uli("10Bx939c5543TqA1144M999143XQY")[0])
        self.assertEqual(items(evaluate_hmda(with_lar(uli="10Bx939c5543TqA1144M999143XQY")))["1"], "not_satisfied")

    def test_a_nuli_with_no_uli_and_no_valid_partial_exemption_is_not_satisfied(self):
        c = case()
        del c["lar"]["uli"]
        c["lar"]["nuli"] = "LOAN2024001"
        self.assertEqual(items(evaluate_hmda(c))["1"], "not_satisfied")

    def test_any_generated_uli_validates(self):
        for base in ("549300ABCDEF12345678LOAN0001", "5493001KJTIIGC8Y1R12" + "A" * 23):
            self.assertEqual(valid_uli(base + uli_check_digits(base)), [], base)


class HMDADemographicsTests(unittest.TestCase):
    def applicant(self, **changes):
        return items(evaluate_hmda(with_lar(applicant={**PERSON, **changes})))["10"]

    def test_valid_and_invalid_categories(self):
        self.assertEqual(self.applicant(), "satisfied")
        self.assertEqual(self.applicant(ethnicity=["Mexican"], race=["Asian", "Korean"]), "satisfied")
        self.assertEqual(self.applicant(race=["Martian"]), "not_satisfied")
        self.assertEqual(self.applicant(sex=["unknown"]), "not_satisfied")
        self.assertEqual(self.applicant(sex=["male", "female"]), "satisfied")

    def test_particular_entries_and_the_five_entry_maximum(self):
        self.assertEqual(self.applicant(ethnicity=[{"particular": "Dominican"}]), "satisfied")
        self.assertEqual(self.applicant(ethnicity=[{"particular": " "}]), "not_satisfied")
        five = ["Hispanic or Latino", "Not Hispanic or Latino", "Mexican", "Puerto Rican", "Cuban"]
        self.assertEqual(self.applicant(ethnicity=five), "satisfied")
        self.assertEqual(self.applicant(ethnicity=five + ["Other Hispanic or Latino"]), "not_satisfied")
        races = ["White", "Asian", "Black or African American", "Korean", "Chinese"]
        self.assertEqual(self.applicant(race=races), "satisfied")
        self.assertEqual(self.applicant(race=races + ["Samoan"]), "not_satisfied")

    def test_visual_observation_or_surname_uses_aggregate_categories_and_must_be_reported(self):
        self.assertEqual(self.applicant(collected_by_visual_observation_or_surname=True), "satisfied")
        self.assertEqual(self.applicant(collected_by_visual_observation_or_surname=True, race=["Korean"]), "not_satisfied")
        value = {k: v for k, v in PERSON.items() if k != "collected_by_visual_observation_or_surname"}
        self.assertEqual(items(evaluate_hmda(with_lar(applicant=value)))["10"], "unable")

    def test_information_not_provided_depends_on_how_the_application_was_taken(self):
        declined = {"ethnicity": ["information_not_provided"], "race": ["information_not_provided"], "sex": ["information_not_provided"]}
        self.assertEqual(items(evaluate_hmda(with_lar(applicant={**PERSON, **declined}, ctx={"application_mode": "in_person"})))["10"], "not_satisfied")
        for mode in ("mail", "internet", "telephone"):
            self.assertEqual(items(evaluate_hmda(with_lar(applicant={**PERSON, **declined}, ctx={"application_mode": mode})))["10"], "satisfied", mode)

    def test_co_applicant_rules(self):
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"co_applicant_present": False}, co_applicant="none")))["10"], "satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(ctx={"co_applicant_present": False})))["10"], "not_satisfied")       # block reported with no co-applicant
        self.assertEqual(items(evaluate_hmda(with_lar(removes=["co_applicant"])))["10"], "unable")                          # co-applicant present, no block reported yet
        self.assertEqual(items(evaluate_hmda(with_lar(co_applicant={**PERSON, "race": ["Martian"]})))["10"], "not_satisfied")

    def test_missing_pieces_cannot_be_determined_but_invalid_ones_fail(self):
        for removed, expect in (("age", "unable"), ("income", "unable")):
            self.assertEqual(items(evaluate_hmda(with_lar(removes=[removed])))["10"], expect, removed)
        for part in ("ethnicity", "race", "sex"):
            self.assertEqual(self.applicant(**{part: []}), "unable", part)
        self.assertEqual(items(evaluate_hmda(with_lar(income="lots")))["10"], "not_satisfied")
        missing = evaluate_hmda(with_lar(removes=["age", "income"]))
        self.assertTrue({"lar.age", "lar.income"} <= {m["field"] for m in missing["missing_facts"]})

    def test_age_and_not_applicable_reporting(self):
        self.assertEqual(items(evaluate_hmda(with_lar(age=151)))["10"], "not_satisfied")
        self.assertEqual(items(evaluate_hmda(with_lar(applicant="not_applicable")))["10"], "not_satisfied")               # only for purchased / non-natural persons
        c = case(action_taken="purchased", reported_rate_spread=None)
        c["lar"]["applicant"], c["lar"]["age"] = "not_applicable", "not_applicable"
        self.assertEqual(items(evaluate_hmda(c))["10"], "satisfied")


class HMDAPartialExemptionTests(unittest.TestCase):
    OPTIONAL = [12, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38]

    def exempt_case(self, **ctx):
        c = case(lar_context={**CTX, "partial_exemption": True, "institution_type": "insured_depository", "cra_poor_rating": False, **ctx},
                 prior_year_originations={"closed_end": [499, 480]})
        for key in ("credit_scores", "total_loan_costs", "total_borrower_paid_charges", "discount_points", "lender_credits", "interest_rate", "prepayment_penalty_term_months",
                    "debt_to_income_ratio", "combined_loan_to_value_ratio", "loan_term_months", "non_amortizing_features", "property_value", "application_channel",
                    "nmls_identifier", "reverse_mortgage", "open_end_line_of_credit", "business_or_commercial_purpose", "property_address"):
            c["lar"].pop(key)
        c["reported_rate_spread"] = None
        return c

    def test_a_valid_partial_exemption_removes_only_the_optional_data_items(self):
        r = evaluate_hmda(self.exempt_case())
        self.assertEqual(outcomes(r)["HMDA-PARTIAL-EXEMPTION"], "satisfied")
        self.assertEqual({items(r)[str(n)] for n in (15, 17, 21, 25, 33, 34, 38)}, {"exempt"})
        self.assertEqual(r["compliance_result"], "Compliant")
        for number in (2, 3, 6, 7, 10, 14, 31):                                             # not optional data
            c = self.exempt_case()
            field = {2: "loan_type_government_program", 3: "loan_purpose", 6: "occupancy_type", 7: "loan_amount", 10: "applicant", 14: "lien_status", 31: "total_units"}[number]
            del c["lar"][field]
            self.assertEqual(items(evaluate_hmda(c))[str(number)], "unable", number)

    def test_the_identifier_and_street_address_are_optional_but_the_rest_of_items_1_and_9_are_not(self):
        c = self.exempt_case()
        del c["lar"]["uli"]
        c["lar"]["nuli"] = "LOAN2024001"
        self.assertEqual(items(evaluate_hmda(c))["1"], "satisfied")
        c["lar"]["nuli"] = "X" * 23
        self.assertEqual(items(evaluate_hmda(c))["1"], "not_satisfied")
        self.assertEqual(items(evaluate_hmda(self.exempt_case()))["9"], "satisfied")           # no street address
        c = self.exempt_case()
        del c["lar"]["property_county"]
        self.assertEqual(items(evaluate_hmda(c))["9"], "unable")

    def test_the_exemption_is_not_available_to_everyone(self):
        for label, changes, expect in (("other institution type", {"institution_type": "other"}, "not_satisfied"),
                                       ("poor CRA rating", {"cra_poor_rating": True}, "not_satisfied")):
            r = evaluate_hmda(self.exempt_case(**changes))
            self.assertEqual(outcomes(r)["HMDA-PARTIAL-EXEMPTION"], expect, label)
            self.assertEqual(items(r)["25"], "unable", label)                                # optional items are required again
        big = self.exempt_case()
        big["prior_year_originations"] = {"closed_end": [500, 100]}
        r = evaluate_hmda(big)
        self.assertEqual((outcomes(r)["HMDA-PARTIAL-EXEMPTION"], items(r)["25"]), ("not_satisfied", "unable"))
        unknown = self.exempt_case()
        unknown["prior_year_originations"] = {}
        unknown["lar_context"]["partial_exemption"] = True
        self.assertEqual(evaluate_hmda(unknown)["final_classification"], "Unable To Determine")


class HMDASpecificationTests(unittest.TestCase):
    """The outcomes and readings that `specs/regimes/hmda.md` adds."""

    def check(self, value, number, expected):
        r = evaluate_hmda(value)
        self.assertEqual(items(r)[str(number)], {"unable_to_determine": "unable"}.get(expected, expected))
        if expected != "satisfied":
            self.assertEqual(outcomes(r)[f"HMDA-LAR-{number:02d}"], expected)
        return r

    def test_item_8_has_the_result_of_the_action_rule(self):
        self.check(case(action_taken_date="2024-03-14"), 8, "not_satisfied")
        c = case()
        del c["application_date"]
        r = self.check(c, 8, "unable_to_determine")
        self.assertEqual(outcomes(r)["HMDA-ACTION"], "unable_to_determine")

    def test_preapproval_values(self):
        self.check(with_lar(preapproval="not_applicable"), 4, "not_satisfied")
        c = with_lar(preapproval="requested", loan_purpose="refinance")
        c["loan_purpose"] = "refinance"
        self.check(c, 4, "not_satisfied")
        for action in ("preapproval_denied", "preapproval_approved_not_accepted"):
            self.check(case(action_taken=action), 4, "not_satisfied")
        # "requested" is not valid in the six cases of HMDA-LAR-04
        open_end = dict(credit_structure="open_end", prior_year_originations={"open_end": [300, 320]})
        for label, c in (("open_end", case(**open_end)),("reverse", case(reverse_mortgage=True)),
                         ("multifamily", with_lar(ctx={"is_multifamily": True})), ("purchased", case(action_taken="purchased")),
                         ("denied", case(action_taken="denied", reported_rate_spread=None)), ("withdrawn", case(action_taken="withdrawn", reported_rate_spread=None))):
            with self.subTest(case=label):
                c["lar"]["preapproval"] = "requested"
                self.check(c, 4, "not_satisfied")
        c = case(action_taken="preapproval_denied", reported_rate_spread=None, **open_end)
        c["lar"]["preapproval"] = "requested"
        self.check(c, 4, "not_satisfied")
        # "requested" stays valid for a preapproval request that is denied
        c = case(action_taken="preapproval_denied", reported_rate_spread=None)
        c["lar"]["preapproval"] = "requested"
        self.assertEqual(items(evaluate_hmda(c))["4"], "satisfied")
        # a deciding fact that is not recorded leaves the item open
        c = case()
        del c["reverse_mortgage"]
        c["lar"]["preapproval"] = "requested"
        self.check(c, 4, "unable_to_determine")

    def test_values_that_are_not_valid(self):
        cases = [(5, {"is_manufactured_home": True}, {}), (11, {"sold_same_year": True}, {"purchaser_type": 5}),
                 (13, {"subject_to_hoepa": True}, {"hoepa_status": "yes"}), (15, {}, {"credit_scores": [{"score": 720}]}),
                 (18, {}, {"total_borrower_paid_charges": -1}), (19, {}, {"discount_points": "none"}), (20, {}, {"lender_credits": -1}),
                 (24, {}, {"combined_loan_to_value_ratio": -1}), (26, {"rate_may_change": True}, {"introductory_rate_period_months": 0}),
                 (29, {"is_manufactured_home": True}, {"manufactured_home_secured_property_type": "boat"}),
                 (30, {"is_manufactured_home": True}, {"manufactured_home_land_property_interest": "squatting"}),
                 (32, {"is_multifamily": True}, {"multifamily_affordable_units": 5, "total_units": 4}),
                 (35, {"aus_used": True}, {"automated_underwriting": {"system": "DU"}})]
        for number, ctx, sets in cases:
            with self.subTest(item=number):
                self.check(with_lar(ctx=ctx, **sets), number, "not_satisfied")

    def test_more_than_four_denial_reasons_are_a_regulatory_finding(self):
        r = evaluate_hmda(case(action_taken="denied", denial_reasons=list("abcde"), reported_rate_spread=None))
        found = [x for x in r["rule_results"] if x["rule_id"] == "HMDA-LAR-DENIAL-REASON-LIMIT"]
        self.assertEqual([(x["outcome"], x["basis"]) for x in found], [("not_satisfied", "regulatory")])
        self.assertNotIn("HMDA-LAR-16", outcomes(r))
        self.assertEqual(items(r)["16"], "not_satisfied")
        r = evaluate_hmda(case(action_taken="denied", denial_reasons=["a", "b", "c", "d", " "], reported_rate_spread=None))
        self.assertEqual((outcomes(r)["HMDA-LAR-16"], outcomes(r)["HMDA-LAR-DENIAL-REASON-LIMIT"]), ("not_satisfied", "not_satisfied"))

    def test_a_multifamily_dwelling_with_fewer_than_five_units_is_not_valid(self):
        r = evaluate_hmda(with_lar(ctx={"is_multifamily": True}, total_units=1, multifamily_affordable_units=0))
        self.assertEqual(items(r)["31"], "not_satisfied")
        r = evaluate_hmda(with_lar(ctx={"is_multifamily": True}, total_units=5, multifamily_affordable_units=0))
        self.assertEqual(items(r)["31"], "satisfied")

    def test_preapproval_approved_but_not_accepted_has_a_rate_spread_and_an_interest_rate(self):
        c = case(action_taken="preapproval_approved_not_accepted")
        c["lar"]["preapproval"] = "requested"
        r = evaluate_hmda(c)
        self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], items(r)["21"]), ("satisfied", "satisfied"))

    def test_the_rate_spread_is_not_rounded(self):
        self.assertEqual(outcomes(evaluate_hmda(case(reported_rate_spread=1.2601)))["HMDA-RATE-SPREAD"], "not_satisfied")
        r = evaluate_hmda(case(apr=8.1204, reported_rate_spread=1.26))
        self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], r["hmda_evaluation"]["rate_spread_computed"]), ("not_satisfied", "1.2604"))

    def test_partial_exemption_facts(self):
        def run(**ctx):
            flags = {**CTX, "partial_exemption": True, "institution_type": "insured_depository", "cra_poor_rating": False, **ctx}
            r = evaluate_hmda(case(lar_context={k: v for k, v in flags.items() if v is not None}))
            return outcomes(r)["HMDA-PARTIAL-EXEMPTION"], [m["field"] for m in r["missing_facts"]]

        self.assertEqual(run(institution_type="insured_credit_union", cra_poor_rating=True)[0], "satisfied")
        for name in ("institution_type", "cra_poor_rating"):
            outcome, fields = run(**{name: None})
            self.assertEqual(outcome, "unable_to_determine", name)
            self.assertIn(f"lar_context.{name}", fields)

    def test_location_and_cra_data_reporting(self):
        outside = {"property_in_msa_with_office": False}
        removed = ["property_state", "property_county", "property_census_tract"]
        self.check(with_lar(ctx={**outside, "subject_to_cra_data_reporting": True}, removes=removed), 9, "unable_to_determine")
        c = with_lar(ctx=outside, removes=removed)
        del c["lar_context"]["subject_to_cra_data_reporting"]
        r = self.check(c, 9, "unable_to_determine")
        self.assertIn("lar_context.subject_to_cra_data_reporting", [m["field"] for m in r["missing_facts"]])
        self.check(with_lar(property_address="not_applicable", ctx={"property_address_known": True}), 9, "not_satisfied")
        self.check(with_lar(removes=["property_county"], property_state="Illinois"), 9, "not_satisfied")

    def test_not_applicable_reports_that_the_interpretations_permit(self):
        """The six probe cases of HMDA-F01: a valid "not applicable" report is satisfied, an unrecorded deciding fact leaves the item open."""
        # Item 9, address: a preapproval with no known property address.
        self.check(with_lar(ctx={"property_address_known": False}, property_address="not_applicable"), 9, "satisfied")
        r = self.check(with_lar(property_address="not_applicable"), 9, "unable_to_determine")
        self.assertIn("lar_context.property_address_known", [m["field"] for m in r["missing_facts"]])
        # Item 9, location: a denied application whose State, county and tract were not known.
        gone = {"property_address": "not_applicable", "property_state": "not_applicable", "property_county": "not_applicable", "property_census_tract": "not_applicable"}
        denied = case(action_taken="denied", reported_rate_spread=None, denial_reasons=["credit history"])
        denied["lar"].update(gone)
        denied["lar_context"].update({"property_address_known": False, "property_location_known": False})
        self.check(denied, 9, "satisfied")
        denied["lar_context"]["property_location_known"] = True
        self.check(denied, 9, "not_satisfied")
        del denied["lar_context"]["property_location_known"]
        r = self.check(denied, 9, "unable_to_determine")
        self.assertIn("lar_context.property_location_known", [m["field"] for m in r["missing_facts"]])
        loan = with_lar(property_county="not_applicable", ctx={"property_location_known": False})
        self.check(loan, 9, "not_satisfied")                                          # a loan that closed has its county
        # Item 22: no prepayment penalty.
        self.check(with_lar(), 22, "satisfied")
        self.check(with_lar(ctx={"has_prepayment_penalty": True}), 22, "not_satisfied")
        c = with_lar()
        del c["lar_context"]["has_prepayment_penalty"]
        r = self.check(c, 22, "unable_to_determine")
        self.assertIn("lar_context.has_prepayment_penalty", [m["field"] for m in r["missing_facts"]])
        self.check(with_lar(prepayment_penalty_term_months=36, ctx={"has_prepayment_penalty": True}), 22, "satisfied")
        # Item 25: a reverse mortgage has no definite term.
        reverse = case(reverse_mortgage=True)
        reverse["lar"].update(loan_term_months="not_applicable", reverse_mortgage=True)
        reverse["lar_context"]["has_definite_term"] = False
        self.check(reverse, 25, "satisfied")
        reverse["lar_context"]["has_definite_term"] = True
        self.check(reverse, 25, "not_satisfied")
        del reverse["lar_context"]["has_definite_term"]
        self.check(reverse, 25, "unable_to_determine")
        # Item 10, income of a multifamily dwelling.
        self.check(with_lar(income="not_applicable", ctx={"is_multifamily": True, "loan_to_employee": False}, multifamily_affordable_units=1, total_units=5), 10, "satisfied")
        self.check(with_lar(income="not_applicable", ctx={"is_multifamily": False, "loan_to_employee": False}), 10, "not_satisfied")
        r = self.check(with_lar(income="not_applicable"), 10, "unable_to_determine")
        self.assertIn("lar_context.loan_to_employee", [m["field"] for m in r["missing_facts"]])
        self.check(with_lar(income="not_applicable", ctx={"loan_to_employee": True}), 10, "satisfied")
        # Item 33: a withdrawn application whose initial payee was not determined.
        withdrawn = case(action_taken="withdrawn", reported_rate_spread=None)
        withdrawn["lar"]["application_channel"] = {"submitted_directly": True, "initially_payable_to_institution": "not_applicable"}
        withdrawn["lar_context"]["initially_payable_determined"] = False
        self.check(withdrawn, 33, "satisfied")
        withdrawn["lar_context"]["initially_payable_determined"] = True
        self.check(withdrawn, 33, "not_satisfied")
        del withdrawn["lar_context"]["initially_payable_determined"]
        self.check(withdrawn, 33, "unable_to_determine")
        originated = with_lar(application_channel={"submitted_directly": True, "initially_payable_to_institution": "not_applicable"}, ctx={"initially_payable_determined": False})
        self.check(originated, 33, "not_satisfied")

    def test_originator_with_no_nmlsr_identifier(self):
        self.check(with_lar(nmls_identifier="not_applicable", ctx={"mlo_has_nmlsr_id": False}), 34, "satisfied")
        self.check(with_lar(nmls_identifier="not_applicable", ctx={"mlo_has_nmlsr_id": True}), 34, "not_satisfied")
        r = self.check(with_lar(nmls_identifier="not_applicable"), 34, "unable_to_determine")
        self.assertIn("lar_context.mlo_has_nmlsr_id", [m["field"] for m in r["missing_facts"]])
        purchased = case(action_taken="purchased", reported_rate_spread=None)
        purchased["lar"]["nmls_identifier"] = "not_applicable"
        purchased["lar_context"].update({"mlo_has_nmlsr_id": True, "purchased_before_nmlsr_dates": True, "sold_same_year": False})
        self.check(purchased, 34, "satisfied")
        purchased["lar_context"]["purchased_before_nmlsr_dates"] = False
        self.check(purchased, 34, "not_satisfied")
        del purchased["lar_context"]["purchased_before_nmlsr_dates"]
        self.check(purchased, 34, "unable_to_determine")

    def test_an_applicant_who_is_not_a_natural_person(self):
        entity = {"applicant_is_natural_person": False}
        self.check(with_lar(ctx=entity), 10, "not_satisfied")
        # Age and income are "not applicable" too (comments 4(a)(10)(ii)-4 and (iii)-7); a number is not valid.
        self.check(with_lar(ctx=entity, applicant="not_applicable"), 10, "not_satisfied")
        self.check(with_lar(ctx=entity, applicant="not_applicable", age="not_applicable"), 10, "not_satisfied")
        self.check(with_lar(ctx=entity, applicant="not_applicable", income="not_applicable"), 10, "not_satisfied")
        self.check(with_lar(ctx=entity, applicant="not_applicable", age="not_applicable", income="not_applicable"), 10, "satisfied")
        co_entity = {"co_applicant_is_natural_person": False}
        self.check(with_lar(ctx=co_entity, co_applicant="not_applicable"), 10, "not_satisfied")       # co-applicant age is a number
        self.check(with_lar(ctx=co_entity, co_applicant="not_applicable", co_applicant_age="not_applicable"), 10, "satisfied")
        self.check(with_lar(co_applicant_age="not_applicable"), 10, "not_satisfied")                  # a natural person
        self.check(with_lar(removes=["co_applicant_age"]), 10, "unable_to_determine")
        c = with_lar(applicant="not_applicable")
        del c["lar_context"]["applicant_is_natural_person"]
        r = self.check(c, 10, "unable_to_determine")
        self.assertIn("lar_context.applicant_is_natural_person", [m["field"] for m in r["missing_facts"]])

    def test_a_negative_income_is_a_valid_report(self):
        self.check(with_lar(income=-15), 10, "satisfied")
        self.check(with_lar(income="lots"), 10, "not_satisfied")

    def test_an_absent_co_applicant(self):
        declined = {"ethnicity": ["information_not_provided"], "race": ["information_not_provided"], "sex": ["information_not_provided"]}
        for mode in ("in_person", "mail", "internet", "telephone"):
            self.check(with_lar(co_applicant={**PERSON, **declined}, ctx={"application_mode": mode}), 10, "satisfied")

    def test_demographic_reports_that_are_not_recorded(self):
        alone = {"co_applicant_present": False}
        r = self.check(with_lar(ctx=alone, removes=["co_applicant"]), 10, "unable_to_determine")
        self.assertIn("lar.co_applicant.none", [m["field"] for m in r["missing_facts"]])
        self.check(with_lar(co_applicant="none"), 10, "not_satisfied")
        declined = {"ethnicity": ["information_not_provided"], "race": ["information_not_provided"], "sex": ["information_not_provided"]}
        c = with_lar(applicant={**PERSON, **declined})
        del c["lar_context"]["application_mode"]
        r = self.check(c, 10, "unable_to_determine")
        self.assertIn("lar_context.application_mode", [m["field"] for m in r["missing_facts"]])
        c = case(action_taken="purchased", reported_rate_spread=None)
        for name in ("applicant", "co_applicant", "age", "income"):
            del c["lar"][name]
        self.check(c, 10, "unable_to_determine")

    def test_the_text_of_the_applicant_and_its_category_are_one_selection(self):
        races = ["White", "Asian", "Black or African American", "Korean", "American Indian or Alaska Native"]
        tribe = {"particular": "Navajo", "category": "American Indian or Alaska Native"}
        self.check(with_lar(applicant={**PERSON, "race": races + [tribe]}), 10, "satisfied")
        self.check(with_lar(applicant={**PERSON, "race": races + [{"particular": "Navajo"}]}), 10, "not_satisfied")
        self.check(with_lar(applicant={**PERSON, "race": [{"particular": "Navajo", "category": "White"}]}), 10, "not_satisfied")

    def test_points_and_fees_by_disclosure_and_purchase(self):
        c = case(action_taken="purchased", reported_rate_spread=None)
        c["lar_context"]["subject_to_1026_19f"] = False
        self.assertEqual(items(evaluate_hmda(c))["17"], "not_applicable")
        c = case()
        del c["lar_context"]["subject_to_1026_19f"]
        r = self.check(c, 17, "unable_to_determine")
        self.assertIn("lar_context.subject_to_1026_19f", [m["field"] for m in r["missing_facts"]])

    def test_applicability_facts_not_recorded_leave_the_items_open(self):
        for fact in ("subject_to_reg_z", "assumption", "reverse_mortgage"):
            with self.subTest(fact=fact):
                c = case()
                del c[fact]
                r = evaluate_hmda(c)
                self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], items(r)["12"]), ("unable_to_determine", "unable"))
                self.assertIn(fact, [m["field"] for m in r["missing_facts"]])
                if fact != "assumption":                       # items 22 and 36 do not read the assumption fact
                    self.assertEqual(items(r)["22" if fact == "subject_to_reg_z" else "36"], "unable")
        r = evaluate_hmda(case(subject_to_reg_z=True, business_commercial_purpose="primarily"))
        self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], items(r)["12"], items(r)["22"]), ("unable_to_determine", "unable", "unable"))
        self.assertIn("business_commercial_purpose", [m["field"] for m in r["missing_facts"]])
        # the probe of the deferred issue: a business-purpose loan with no `subject_to_reg_z` is never `satisfied`
        c = case(business_commercial_purpose="primarily")
        del c["subject_to_reg_z"]
        r = evaluate_hmda(c)
        self.assertNotEqual(outcomes(r)["HMDA-RATE-SPREAD"], "satisfied")
        self.assertEqual(items(r)["22"], "unable")

    def test_a_valid_partial_exemption_with_a_wrong_rate_spread_is_not_satisfied(self):
        exempt = HMDAPartialExemptionTests().exempt_case()
        exempt["reported_rate_spread"] = 2.37
        r = evaluate_hmda(exempt)
        self.assertEqual((outcomes(r)["HMDA-PARTIAL-EXEMPTION"], outcomes(r)["HMDA-RATE-SPREAD"], items(r)["12"]), ("satisfied", "not_satisfied", "not_satisfied"))
        exempt["reported_rate_spread"] = None
        r = evaluate_hmda(exempt)
        self.assertEqual((outcomes(r)["HMDA-RATE-SPREAD"], items(r)["12"]), ("does_not_apply", "exempt"))


class HMDAAuditGapTests(unittest.TestCase):
    """The test gaps of finding HMDA-F18, and the suite conventions."""

    def check(self, value, number, expected):
        r = evaluate_hmda(value)
        self.assertEqual(items(r)[str(number)], {"unable_to_determine": "unable"}.get(expected, expected))
        return r

    def open_end(self, **changes):
        c = case(credit_structure="open_end", prior_year_originations={"open_end": [300, 320]}, **changes)
        c["lar"]["open_end_line_of_credit"] = True
        return c

    def test_business_purpose_with_the_loan_purpose_not_recorded_is_unable_to_determine(self):
        c = case(business_commercial_purpose="primarily")
        del c["loan_purpose"]
        r = evaluate_hmda(c)
        # The register still shows loan purpose, so item 3 reads a recorded value against a case that has none (S-1: Potential Issue, not Non-Compliant).
        self.assertEqual((r["final_classification"], r["determination_status"]), ("Unable To Determine", "Unable To Determine"))
        self.assertNotEqual(r["compliance_result"], "Non-Compliant")
        self.assertEqual(outcomes(r)["HMDA-COVERAGE"], "unable_to_determine")
        self.assertIn("loan_purpose", [m["field"] for m in r["missing_facts"]])
        self.assertNotIn("HMDA-EXCL-BUSINESS", outcomes(r))

    def test_the_missing_temporary_financing_fact_cites_no_paragraph_without_an_authority(self):
        c = case(exclusions={k: v for k, v in EXCL.items() if k != "temporary_financing"})
        r = evaluate_hmda(c)
        reasons = {m["field"]: m["reason"] for m in r["missing_facts"]}
        self.assertEqual(r["final_classification"], "Unable To Determine")
        self.assertNotIn("1003.3(c)(3)", reasons["exclusions.temporary_financing"])

    def test_an_open_end_line_of_credit_through_the_register_items(self):
        r = evaluate_hmda(self.open_end())
        self.assertEqual((r["final_classification"], outcomes(r)["HMDA-COVERAGE"]), ("Covered", "applies"))
        self.assertEqual(sorted(map(int, items(r))), list(range(1, 39)))
        self.assertEqual(items(r)["37"], "satisfied")
        self.assertEqual(r["hmda_evaluation"]["lar_summary"]["not_satisfied"], 0)
        self.check(self.open_end(), 37, "satisfied")
        wrong = self.open_end()
        wrong["lar"]["open_end_line_of_credit"] = False
        self.check(wrong, 37, "not_satisfied")

    def test_the_boundaries_of_the_applicant_age(self):
        for age in (0, 150):
            with self.subTest(age=age):
                self.check(with_lar(age=age), 10, "satisfied")
        for age in (-1, 151):
            with self.subTest(age=age):
                self.check(with_lar(age=age), 10, "not_satisfied")

    def test_the_length_of_the_uli(self):
        base = "549300ABCDEF12345678LOAN0001"
        for length in (23, 45):
            body = (base + "A" * 30)[:length - 2]
            self.assertEqual(valid_uli(body + uli_check_digits(body)), [], length)
        long_body = (base + "A" * 30)[:44]
        too_long = long_body + uli_check_digits(long_body)
        self.assertEqual(len(too_long), 46)
        self.assertIn("23-45", valid_uli(too_long)[0])
        self.check(with_lar(uli=too_long), 1, "not_satisfied")

    def test_the_county_population_fact_not_recorded_leaves_item_9_open(self):
        c = case()
        del c["lar_context"]["county_population_over_30000"]
        r = self.check(c, 9, "unable_to_determine")
        self.assertIn("lar_context.county_population_over_30000", [m["field"] for m in r["missing_facts"]])

    def test_an_absent_co_applicant_reported_as_information_not_provided(self):
        declined = {"ethnicity": ["information_not_provided"], "race": ["information_not_provided"], "sex": ["information_not_provided"]}
        for mode in ("in_person", "mail", "internet", "telephone"):
            with self.subTest(mode=mode):
                r = evaluate_hmda(with_lar(co_applicant={**PERSON, **declined}, ctx={"co_applicant_present": False, "application_mode": mode}))
                self.assertEqual(items(r)["10"], "not_satisfied")          # appendix B paragraph 5: an absent co-applicant is reported "no co-applicant"

    def test_the_deemed_branch_office_decides_the_location_items(self):
        removed = ["property_state", "property_county", "property_census_tract"]
        # With no home or branch office, deemed or real, in the MSA, the location is not reported and item 9 is satisfied.
        self.check(with_lar(ctx={"property_in_msa_with_office": False, "subject_to_cra_data_reporting": False}, removes=removed), 9, "satisfied")
        # With a deemed branch office, the State and county are reported.
        self.check(with_lar(ctx={"property_in_msa_with_office": True}, removes=["property_state", "property_county"]), 9, "unable_to_determine")

    def test_a_recorded_failure_while_coverage_is_open_is_a_potential_issue(self):
        """Suite convention S-1."""
        c = case(prior_year_originations={}, action_taken_date="2024-03-14")
        r = evaluate_hmda(c)
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine", "Potential Issue"))
        self.assertEqual((outcomes(r)["HMDA-COVERAGE"], outcomes(r)["HMDA-ACTION"]), ("unable_to_determine", "not_satisfied"))
        # With no failure in the record, the result stays Unable To Determine and the register rules do not show.
        r = evaluate_hmda(case(prior_year_originations={}))
        self.assertEqual((r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))
        self.assertNotIn("HMDA-ACTION", outcomes(r))


class HMDAContractAndSampleTests(unittest.TestCase):
    def test_the_pack_pins_every_one_of_the_38_items(self):
        import yaml
        from pathlib import Path
        meta = yaml.safe_load((Path(__file__).resolve().parents[1] / "compliance_mcp/hmda/pack/lar_items.yaml").read_text(encoding="utf-8"))
        self.assertEqual([i["number"] for i in meta["items"]], list(range(1, 39)))
        self.assertEqual({i["number"] for i in meta["items"] if i["optional"] is True}, {12, *range(15, 31), *range(32, 39)})
        self.assertEqual({i["number"] for i in meta["items"] if i["optional"] == "partial"}, {1, 9})
        self.assertTrue(all(i["cite"].startswith("12 CFR 1003.4(a)(") for i in meta["items"]))


class HMDACatalogTests(unittest.TestCase):
    """Finding HMDA-F12 and the wording of the catalog: each missing fact names its own item, and no entry has a retired term."""

    def test_the_catalog_has_none_of_the_retired_terms(self):
        from pathlib import Path
        text = (Path(__file__).resolve().parents[1] / "compliance_common/templates/catalog/hmda.yaml").read_text(encoding="utf-8")
        for term in ("hOEPA", "nMLS", "register context flag"):
            with self.subTest(term=term):
                self.assertNotIn(term, text)

    def test_each_context_fact_has_an_entry_with_its_own_rule_id(self):
        from compliance_common.templates.catalog import resolve_field
        for fact in sorted(case()["lar_context"].keys() | {"loan_to_employee", "mlo_has_nmlsr_id", "purchased_before_nmlsr_dates", "has_definite_term",
                                                           "initially_payable_determined", "property_address_known", "property_location_known", "cra_poor_rating"}):
            with self.subTest(fact=fact):
                entry = resolve_field("hmda", f"lar_context.{fact}")
                self.assertFalse(entry.generic)
                self.assertRegex(entry.rule, r"^HMDA-[A-Z0-9-]+$")
                self.assertNotIn("*", entry.rule)
                self.assertEqual(entry.route, "refer")

    def test_demographic_fields_and_income_and_preapproval_have_their_own_entries(self):
        from compliance_common.templates.catalog import resolve_field
        self.assertEqual(resolve_field("hmda", "lar.applicant.race").label, "applicant race")
        self.assertEqual(resolve_field("hmda", "lar.co-applicant.sex").label, "co-applicant sex")
        self.assertIn("collected", resolve_field("hmda", "lar.applicant.collected_by_visual_observation_or_surname").label)
        self.assertEqual(resolve_field("hmda", "lar.income").route, "refer")
        self.assertEqual(resolve_field("hmda", "lar.preapproval").route, "refer")
        self.assertIn("paragraph 10", resolve_field("hmda", "lar.applicant").why)
        self.assertIn("paragraph 10", resolve_field("hmda", "lar.co_applicant").why)

    def test_a_missing_context_fact_adds_no_label_to_a_finding_of_another_item(self):
        from compliance_common.templates import examiner
        c = case()
        del c["lar_context"]["dti_relied_on"]
        del c["lar"]["loan_amount"]
        r = evaluate_hmda(c)
        by_rule = {f["rule_id"]: examiner.not_recorded(f, r, "hmda") for f in examiner.findings(r)}
        self.assertEqual(by_rule["HMDA-LAR-23"], ["debt-to-income ratio used"])
        self.assertEqual(by_rule["HMDA-LAR-07"], ["loan amount"])
        self.assertNotIn("debt-to-income ratio used", by_rule["HMDA-LAR-07"])
        for rule_id, labels in by_rule.items():
            if rule_id not in ("HMDA-LAR-23", "HMDA-LAR-ITEMS"):
                self.assertNotIn("debt-to-income ratio used", labels, rule_id)


Contract = contract_tests("hmda", evaluate_hmda, validate_hmda_rule_pack, validate_hmda_decision_record, server, case,
                          ["Excluded transactions", "less than $500", "used primarily for agricultural purposes", "fewer than 25 closed-end mortgage loans",
                           "fewer than 200 open-end lines of credit", "difference between the covered loan's annual percentage rate and the average prime offer rate",
                           "(38) Whether the covered loan is, or the application is for a covered loan that will be, made primarily for a business or commercial purpose",
                           "ISO/IEC 7064, MOD 97-10", "Append the check digit", "must not report more than a total of five aggregate ethnicity categories"])

if __name__ == "__main__":
    unittest.main()

class HmdaContinuityDemoTests(unittest.TestCase):
    def test_demo_profile_does_not_fill_filing_evidence(self):
        from compliance_mcp.hmda.current import demo_identity_view, review_institution_year, continuity_reference
        profile = demo_identity_view('2027-03-03')
        self.assertEqual(profile['source'], 'continuity_demo_only')
        self.assertTrue(profile['value']['demo_only'])
        result = review_institution_year({'institution_id': 'demo', 'reporting_year': 2026,
                                          'review_at': '2027-03-03T00:00:00Z', 'register_id': 'r'})
        self.assertEqual(result['identity_evidence'], 'evidence_gap')
        self.assertEqual(len(result['identity_fields']), 9)
        self.assertEqual(result['filing'], 'not_evaluated')
        self.assertEqual(continuity_reference('2027-03-03')['settings']['hmda.institution.origination_thresholds']['value']['closed_end_count'], '25')

    def test_continuity_evaluation_and_missing_wire_evidence(self):
        from compliance_mcp.hmda.current import evaluate_continuity_case
        c = case(action_taken_date='2027-03-03', prior_year_originations={'closed_end': [25, 25]})
        result = evaluate_continuity_case(c)
        self.assertEqual(result['coverage'], 'Covered')
        self.assertEqual(result['register_disposition'], 'review')
        self.assertEqual({x['field'] for x in result['evidence_gap']}, {'register', 'action_event', 'amendment'})
        c['prior_year_originations']['closed_end'][0] = 24
        self.assertEqual(evaluate_continuity_case(c)['coverage'], 'Not Covered')
        c['prior_year_originations'] = {}
        self.assertEqual(evaluate_continuity_case(c)['coverage'], 'Unable To Determine')
        with patch('compliance_mcp.hmda.current.select_setting_with_continuity', return_value=None):
            self.assertEqual(evaluate_continuity_case(c)['coverage'], 'review')

    def test_changed_continuity_threshold_changes_coverage(self):
        from compliance_mcp.hmda.current import evaluate_continuity_case, select_setting_with_continuity
        c = case(action_taken_date='2027-03-03', prior_year_originations={'closed_end': [25, 25]})
        def changed(root, key, day):
            result = select_setting_with_continuity(root, key, day)
            if key == 'hmda.transaction.origination_exclusions':
                result = copy.deepcopy(result)
                result['value']['closed_end_count'] = '26'
            return result
        with patch('compliance_mcp.hmda.current.select_setting_with_continuity', side_effect=changed):
            self.assertEqual(evaluate_continuity_case(c)['coverage'], 'Not Covered')
        self.assertEqual(evaluate_continuity_case(c)['coverage'], 'Covered')

    def test_fig_parity_pinned_artifacts_and_drift(self):
        from pathlib import Path
        import tempfile
        from compliance_mcp.hmda.current import review_fig_parity
        directory = Path(__file__).parent / 'fixtures/regimes/hmda/fig'
        layout, edits = directory / 'hmda_fig_layout_2026_2027.json', directory / 'hmda_fig_published_edits.json'
        for year in (2026, 2027):
            found = review_fig_parity(year, layout, edits)
            self.assertEqual(found['parity'], 'matched_supported_rows')
            self.assertGreater(found['compared_codes'], 0)
            self.assertEqual(found['discrepancies'], [])
        with self.assertRaisesRegex(ValueError, 'year'):
            review_fig_parity(2028, layout, edits)
        with tempfile.TemporaryDirectory() as tmp:
            altered = Path(tmp) / 'altered.json'
            altered.write_bytes(layout.read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'digest'):
                review_fig_parity(2026, altered, edits)

    def test_depository_reference_years(self):
        from compliance_mcp.hmda.current import continuity_reference
        for day, amount in [('2026-12-10', '59000000'), ('2027-03-03', '61000000')]:
            result = continuity_reference(day)
            self.assertEqual(str(result['settings']['hmda.depository.asset_threshold']['value']), amount)
            self.assertIn('Reference only.', result['depository_threshold_scope'])

    def test_fig_comparison_detects_real_name_and_code_drift(self):
        from compliance_mcp.hmda.current import _compare_fig_rows
        records = {'2': [{'number': 5, 'name': 'Loan Type', 'values': ['1', '2']}]}
        rows = [{'record': '2', 'field_number': '5', 'field_name': 'Loan Type', 'fig_code': '1'}]
        self.assertEqual(_compare_fig_rows(2026, records, rows, {}, {})['discrepancies'], [])
        altered = copy.deepcopy(rows)
        altered[0]['field_name'] = 'Wrong name'
        self.assertEqual(_compare_fig_rows(2026, records, altered, {}, {})['discrepancies'][0]['kind'], 'field_name')
        altered = copy.deepcopy(rows)
        altered[0]['fig_code'] = '99'
        self.assertEqual(_compare_fig_rows(2026, records, altered, {}, {})['discrepancies'][0]['kind'], 'code')

    def test_continuity_deadline_weekend_and_holds(self):
        from compliance_mcp.hmda.current import review_continuity_deadline
        self.assertEqual(review_continuity_deadline(2025, '2027-03-03')['deadline'], '2026-03-02')
        self.assertEqual(review_continuity_deadline(2026, '2027-03-03')['deadline'], '2027-03-01')
        self.assertEqual(review_continuity_deadline(None, '2027-03-03')['disposition'], 'review')
        with patch('compliance_mcp.hmda.current.select_setting_with_continuity', return_value=None):
            self.assertEqual(review_continuity_deadline(2026, '2027-03-03')['disposition'], 'review')
