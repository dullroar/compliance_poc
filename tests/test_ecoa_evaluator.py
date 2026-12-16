import unittest
import unittest.mock

from compliance_mcp.ecoa import evaluate_ecoa, validate_ecoa_decision_record, validate_ecoa_rule_pack
from compliance_mcp.ecoa.server import server
from evaluator_contract import contract_tests, outcomes

FULL = {"action_statement": True, "creditor_name_address": True, "ecoa_notice": True, "agency_name_address": True, "reasons_or_right_disclosure": True}


def case(**changes):
    value = dict(application_received_date="2024-03-01", application_complete_date="2024-03-01", decision_date="2024-03-20",
                 decision_type="approved_as_requested", notice={"sent": True, "date": "2024-03-31", "written": True},
                 age_public_assistance={"age_use": "none", "public_assistance_use": "none"},
                 marital_status_inquiry={"asked": False}, spouse_signature={"required": False},
                 prohibited_basis_use={"considered": False}, joint_application=False)
    value.update(changes)
    return value


def denial(**notice):
    n = {"sent": True, "date": "2024-03-31", "written": True, "contents": dict(FULL), "reasons_basis": "statement_of_reasons", "specific_reasons": True}
    n.update(notice)
    return case(decision_type="denied", notice=n)


class ECOANotificationTests(unittest.TestCase):
    def check(self, value, rule_id, expected):
        self.assertEqual(outcomes(evaluate_ecoa(value))[rule_id], expected)

    def test_approval_notice_30_day_boundary(self):
        ok = evaluate_ecoa(case())                                          # Mar 1 + 30 days = Mar 31; one applicant is recorded
        # The facts of 1002.9(e) are not recorded for a late approval notice: that outcome is `unable_to_determine` (see the test for 1002.9(e)).
        # A case with a notice sent and no `joint_application` is not Compliant (probe P19, see the test of that name).
        late = evaluate_ecoa(case(notice={"sent": True, "date": "2024-04-01", "written": True}, status_inquiry={"contemplated": False}))
        self.assertEqual((outcomes(ok)["ECOA-NOTICE-TIMING"], ok["final_classification"], ok["compliance_result"]), ("satisfied", "No Adverse Action", "Compliant"))
        self.assertEqual((outcomes(late)["ECOA-NOTICE-TIMING"], late["compliance_result"]), ("not_satisfied", "Non-Compliant"))

    def test_denial_that_is_fully_compliant(self):
        r = evaluate_ecoa(denial())
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Adverse Action Notice Required", "Compliant"))
        self.assertEqual(outcomes(r)["ECOA-NOTICE-CONTENT"], "satisfied")

    def test_each_missing_notice_element_is_not_satisfied(self):
        for key in FULL:
            with self.subTest(key=key):
                r = evaluate_ecoa(denial(contents={**FULL, key: False}))
                self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))

    def test_unknown_element_or_unwritten_notice(self):
        unknown = evaluate_ecoa(denial(contents={k: v for k, v in FULL.items() if k != "ecoa_notice"}))
        self.assertEqual((outcomes(unknown)["ECOA-NOTICE-CONTENT"], unknown["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertEqual(outcomes(evaluate_ecoa(denial(written=False)))["ECOA-NOTICE-CONTENT"], "not_satisfied")

    def test_no_notice_at_all_on_a_denial(self):
        # P1b: no review date, so the period cannot be compared. Not a failure.
        r = evaluate_ecoa(case(decision_type="denied", notice={"sent": False}))
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("review_date", [m["field"] for m in r["missing_facts"]])

    def test_notice_not_due_yet_is_not_a_failure(self):
        # P1: a denial on day 9 of 30. The last day is 2024-03-31.
        denied = dict(decision_type="denied", notice={"sent": False})
        r = evaluate_ecoa(case(**denied, review_date="2024-03-10"))
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], outcomes(r)["ECOA-NOTICE-TIMING"], r["compliance_result"]),
                         ("unable_to_determine", "unable_to_determine", "Potential Issue"))
        self.assertNotIn("missing", " ".join(x["message"] for x in r["rule_results"] if x["rule_id"] == "ECOA-NOTICE-TIMING"))
        self.check(case(**denied, review_date="2024-03-31"), "ECOA-NOTICE-CONTENT", "unable_to_determine")
        r = evaluate_ecoa(case(**denied, review_date="2024-04-01"))
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))

    def test_closed_incomplete_with_no_notice(self):
        # P1c: neither notice sent. The last day is 30 days after receipt.
        value = dict(decision_type="closed_incomplete", notice={"sent": False}, incompleteness_notice={"sent": False})
        self.check(case(**value, review_date="2024-03-06"), "ECOA-NOTICE-CONTENT", "unable_to_determine")
        self.check(case(**value, review_date="2024-03-31"), "ECOA-NOTICE-CONTENT", "unable_to_determine")
        self.check(case(**value, review_date="2024-04-01"), "ECOA-NOTICE-CONTENT", "not_satisfied")

    def test_counteroffer_denial_with_no_notice(self):
        # P1d: the 90 days run from the counteroffer notice of 2024-03-05. The last day is 2024-06-03.
        value = dict(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": False}, notice={"sent": False})
        r = evaluate_ecoa(case(**value, review_date="2024-03-15"))
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.check(case(**value, review_date="2024-06-03"), "ECOA-NOTICE-CONTENT", "unable_to_determine")
        self.check(case(**value, review_date="2024-06-04"), "ECOA-NOTICE-CONTENT", "not_satisfied")

    def test_counteroffer_notice_not_sent(self):
        # P21: complete on day 0. Day 20 is open. Day 40 is late.
        value = dict(decision_type="counteroffer", counteroffer={"notice_sent": False, "accepted": None})
        self.check(case(**value, review_date="2024-03-21"), "ECOA-NOTICE-TIMING", "unable_to_determine")
        self.check(case(**value, review_date="2024-03-31"), "ECOA-NOTICE-TIMING", "unable_to_determine")
        self.check(case(**value, review_date="2024-04-10"), "ECOA-NOTICE-TIMING", "not_satisfied")
        self.check(case(**value), "ECOA-NOTICE-TIMING", "unable_to_determine")
        self.check(case(decision_type="counteroffer", counteroffer={"accepted": None}, review_date="2024-04-10"),
                   "ECOA-NOTICE-TIMING", "unable_to_determine")

    def test_specific_reasons_standard(self):
        self.assertEqual(outcomes(evaluate_ecoa(denial(specific_reasons=False)))["ECOA-REASONS-SPECIFIC"], "not_satisfied")
        disclosure = denial(reasons_basis="right_disclosure")
        self.assertNotIn("ECOA-REASONS-SPECIFIC", outcomes(evaluate_ecoa(disclosure)))

    def test_small_volume_creditor_may_notify_orally(self):
        r = evaluate_ecoa({**denial(written=False), "creditor_applications_prior_year": 150})
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], outcomes(r)["ECOA-REASONS-SPECIFIC"]), ("satisfied", "satisfied"))
        r = evaluate_ecoa({**denial(written=False, contents={**FULL, "ecoa_notice": False}), "creditor_applications_prior_year": 150})
        self.assertEqual(outcomes(r)["ECOA-NOTICE-CONTENT"], "not_satisfied")
        r =evaluate_ecoa({**denial(written=False, contents={}), "creditor_applications_prior_year": 151})
        self.assertEqual(outcomes(r)["ECOA-NOTICE-CONTENT"], "not_satisfied")

    def test_existing_account_adverse_action_runs_from_the_decision_date(self):
        base = dict(decision_type="existing_account_adverse", decision_date="2024-03-01", notice={"sent": True, "date": "2024-03-31", "written": True, "contents": dict(FULL), "reasons_basis": "right_disclosure"})
        self.assertEqual(outcomes(evaluate_ecoa(case(**base)))["ECOA-NOTICE-TIMING"], "satisfied")
        base["notice"]["date"] = "2024-04-01"
        self.assertEqual(outcomes(evaluate_ecoa(case(**base)))["ECOA-NOTICE-TIMING"], "not_satisfied")

    def test_withdrawal_and_excluded_refusals_need_no_notice(self):
        for kind, label in (("withdrawn_by_applicant", "Withdrawal"), ("not_adverse_law_prohibits", "No Adverse Action"), ("not_adverse_product_not_offered", "No Adverse Action")):
            r = evaluate_ecoa(case(decision_type=kind, notice={"sent": False}))
            self.assertEqual((r["final_classification"], outcomes(r)["ECOA-NOTICE-TIMING"], r["compliance_result"]), (label, "does_not_apply", "Compliant"), kind)

    def test_approval_with_no_notice_and_the_exception_of_1002_9_e(self):
        # Probe P8: received on day 0 (2024-03-01), the last day for the notice is day 30, the status inquiry period ends on day 30.
        def run(contemplated="unset", inquired="unset", review="2024-04-15", notice=None):
            inquiry = {}
            if contemplated != "unset":
                inquiry["contemplated"] = contemplated
            if inquired != "unset":
                inquiry["applicant_inquired"] = inquired
            value = case(notice=notice or {"sent": False}, review_date=review, status_inquiry=inquiry)
            if review is None:
                del value["review_date"]
            r = evaluate_ecoa(value)
            return outcomes(r)["ECOA-NOTICE-TIMING"], sorted(m["field"] for m in r["missing_facts"]), r
        self.assertEqual(run(True, False)[:2], ("does_not_apply", []))
        self.assertEqual(run(True, False, notice={"sent": True, "date": "2024-04-10", "written": True})[0], "does_not_apply")
        result = run(True, False)[2]
        self.assertEqual((result["final_classification"], result["compliance_result"]), ("No Adverse Action", "Compliant"))
        self.assertEqual(run(False, False)[0], "not_satisfied")
        self.assertEqual(run(False, "unset")[0], "not_satisfied")
        self.assertEqual(run(True, True)[0], "not_satisfied")
        self.assertEqual(run("unset", True)[0], "not_satisfied")
        self.assertEqual(run(True, "unset")[:2], ("unable_to_determine", ["status_inquiry.applicant_inquired"]))
        self.assertEqual(run("unset", False)[:2], ("unable_to_determine", ["status_inquiry.contemplated"]))
        self.assertEqual(run()[:2], ("unable_to_determine", ["status_inquiry.applicant_inquired", "status_inquiry.contemplated"]))
        self.assertEqual(run(True, None)[0], "unable_to_determine")
        self.assertEqual(run(None, None)[0], "unable_to_determine")
        # A review date on day 30 is not after the last day for the inquiry, so the exception is not proven.
        # The late notice date is after the review date in this case. The case tests the branch for day 30 only.
        late = {"sent": True, "date": "2024-04-01", "written": True}
        self.assertEqual(run(True, False, review="2024-03-31", notice=late)[:2], ("unable_to_determine", ["review_date"]))
        # No notice is sent and the review date is on day 30: the notice period is open too.
        self.assertEqual(run(True, False, review="2024-03-31")[0], "unable_to_determine")
        self.assertEqual(run(True, False, review="2024-04-01")[0], "does_not_apply")
        # A review date that is not recorded is never a pass.
        self.assertEqual(run(True, False, review=None, notice=late)[:2], ("unable_to_determine", ["review_date"]))
        # A notice in time keeps its usual outcome and does not read the facts.
        self.assertEqual(run(True, False, notice={"sent": True, "date": "2024-03-31", "written": True})[0], "satisfied")
        # The exception does not apply to a denial.
        denied = evaluate_ecoa({**denial(date="2024-04-10"), "status_inquiry": {"contemplated": True, "applicant_inquired": False}, "review_date": "2024-04-15"})
        self.assertEqual(outcomes(denied)["ECOA-NOTICE-TIMING"], "not_satisfied")
        self.assertEqual(outcomes(evaluate_ecoa(case(notice={"sent": False})))["ECOA-NOTICE-CONTENT"], "does_not_apply")

    def test_large_business_credit_is_a_reasonable_time_standard(self):
        r = evaluate_ecoa(case(business_credit=True, business_revenue_over_1m=True))
        self.assertEqual((outcomes(r)["ECOA-NOTICE-TIMING"], r["compliance_result"]), ("review_required", "Potential Issue"))

    def test_multiple_applicants_notice_goes_to_the_primary_applicant(self):
        self.assertEqual(outcomes(evaluate_ecoa({**denial(delivered_to="primary"), "joint_application": True}))["ECOA-NOTICE-RECIPIENT"], "satisfied")
        self.assertEqual(outcomes(evaluate_ecoa({**denial(delivered_to="other"), "joint_application": True}))["ECOA-NOTICE-RECIPIENT"], "not_satisfied")
        self.assertEqual(outcomes(evaluate_ecoa({**denial(), "joint_application": True}))["ECOA-NOTICE-RECIPIENT"], "unable_to_determine")


class ECOACounterofferAndIncompleteTests(unittest.TestCase):
    def counter(self, accepted, notice_date="2024-03-05", review="2024-06-01", notice=None):
        return case(decision_type="counteroffer", counteroffer={"notice_date": notice_date, "accepted": accepted}, review_date=review,
                    notice=notice or {"sent": False})

    def test_accepted_counteroffer_is_not_adverse_action(self):
        r = evaluate_ecoa(self.counter(True))
        self.assertEqual((r["final_classification"], outcomes(r)["ECOA-ADVERSE-ACTION"]), ("Counteroffer", "does_not_apply"))
        self.assertEqual(outcomes(r)["ECOA-NOTICE-TIMING"], "satisfied")

    def test_declined_counteroffer_is_adverse_action_needing_a_notice_within_90_days(self):
        notice = {"sent": True, "date": "2024-06-03", "written": True, "contents": dict(FULL), "reasons_basis": "right_disclosure"}   # Mar 5 + 90 = Jun 3
        ok = evaluate_ecoa(self.counter(False, notice=notice))
        self.assertEqual((outcomes(ok)["ECOA-ADVERSE-ACTION"], outcomes(ok)["ECOA-NOTICE-TIMING-COUNTEROFFER"]), ("applies", "satisfied"))
        notice["date"] = "2024-06-04"
        self.assertEqual(outcomes(evaluate_ecoa(self.counter(False, notice=notice)))["ECOA-NOTICE-TIMING-COUNTEROFFER"], "not_satisfied")

    def test_unanswered_counteroffer_becomes_adverse_after_90_days(self):
        pending = evaluate_ecoa(self.counter(None, review="2024-06-03"))
        self.assertEqual(outcomes(pending)["ECOA-ADVERSE-ACTION"], "unable_to_determine")
        lapsed = evaluate_ecoa(self.counter(None, review="2024-06-04"))
        self.assertEqual(outcomes(lapsed)["ECOA-ADVERSE-ACTION"], "applies")

    def test_incomplete_application_may_get_an_incompleteness_notice(self):
        inc = {"sent": True, "date": "2024-03-31", "written": True, "specifies_info_needed": True, "reasonable_period_designated": True,
               "warns_no_further_consideration": True, "applicant_responded": False}
        r = evaluate_ecoa(case(decision_type="closed_incomplete", application_complete_date=None, notice={"sent": False}, incompleteness_notice=inc))
        self.assertEqual((r["final_classification"], outcomes(r)["ECOA-NOTICE-TIMING"], outcomes(r)["ECOA-NOTICE-CONTENT"], r["compliance_result"]),
                         ("Incomplete Application Procedure", "satisfied", "satisfied", "Compliant"))
        late = dict(inc, date="2024-04-01")
        r = evaluate_ecoa(case(decision_type="closed_incomplete", application_complete_date=None, notice={"sent": False}, incompleteness_notice=late))
        self.assertEqual(outcomes(r)["ECOA-NOTICE-TIMING"], "not_satisfied")
        r = evaluate_ecoa(case(decision_type="closed_incomplete", application_complete_date=None, notice={"sent": False}, incompleteness_notice=dict(inc, warns_no_further_consideration=False)))
        self.assertEqual(outcomes(r)["ECOA-NOTICE-CONTENT"], "not_satisfied")


class ECOAProcessRuleTests(unittest.TestCase):
    def test_marital_status_inquiry_limits(self):
        asked = lambda **k: evaluate_ecoa(case(marital_status_inquiry={"asked": True, **k}))["rule_results"]  # noqa: E731
        by = lambda rules: {r["rule_id"]: r["outcome"] for r in rules}["ECOA-MARITAL-INQUIRY"]  # noqa: E731
        self.assertEqual(by(asked(credit_type="individual_unsecured")), "unable_to_determine")
        unrecorded = evaluate_ecoa(case(marital_status_inquiry={"asked": True, "credit_type": "individual_unsecured", "terms_valid": True}))
        self.assertIn("marital_status_inquiry.community_property", [m["field"] for m in unrecorded["missing_facts"]])
        self.assertEqual(by(asked(credit_type="individual_unsecured", community_property=False, terms_valid=True)), "not_satisfied")
        self.assertEqual(by(asked(credit_type="individual_unsecured", community_property=True, terms_valid=False)), "not_satisfied")
        self.assertEqual(by(asked(credit_type="individual_unsecured", community_property=True, terms_valid=True)), "satisfied")
        self.assertEqual(by(asked(credit_type="individual_unsecured", community_property=True)), "unable_to_determine")
        self.assertEqual(by(asked(credit_type="other")), "unable_to_determine")
        self.assertEqual(by(asked(credit_type="other", terms_valid=True)), "satisfied")
        self.assertEqual(by(asked(credit_type="other", terms_valid=False)), "not_satisfied")
        self.assertEqual(by(asked()), "unable_to_determine")

    def test_spousal_signature(self):
        sig = lambda **k: outcomes(evaluate_ecoa(case(spouse_signature={"required": True, **k})))["ECOA-SPOUSE-SIGNATURE"]  # noqa: E731
        self.assertEqual(sig(applicant_qualified_alone=True, joint_applicant=False), "not_satisfied")
        self.assertEqual(sig(applicant_qualified_alone=True, joint_applicant=True, joint_intent_evidenced=True), "satisfied")
        self.assertEqual(sig(applicant_qualified_alone=False, joint_applicant=False, spouse_required_as_additional_party=False), "satisfied")
        state = dict(applicant_qualified_alone=True, joint_applicant=False, signature_required_by_state_law_to_reach_collateral=True)
        self.assertEqual(sig(**state, credit_secured=True, signed_only_instrument_to_reach_collateral=True), "does_not_apply")
        self.assertEqual(sig(), "unable_to_determine")

    def test_spousal_signature_joint_intent_probe_p6(self):
        sig = lambda **k: evaluate_ecoa(case(spouse_signature={"required": True, "applicant_qualified_alone": True, "joint_applicant": True, **k}))  # noqa: E731
        by = lambda r: outcomes(r)["ECOA-SPOUSE-SIGNATURE"]  # noqa: E731
        self.assertEqual(by(sig(joint_intent_evidenced=False)), "not_satisfied")
        unknown = sig()
        self.assertEqual(by(unknown), "unable_to_determine")
        self.assertIn("spouse_signature.joint_intent_evidenced", [m["field"] for m in unknown["missing_facts"]])
        self.assertNotEqual(unknown["compliance_result"], "Compliant")

    def test_spousal_signature_state_law_exception_and_additional_party_probe_p6b(self):
        base = dict(required=True, applicant_qualified_alone=True, joint_applicant=False, signature_required_by_state_law_to_reach_collateral=True)
        sig = lambda **k: evaluate_ecoa(case(spouse_signature={**base, **k}))  # noqa: E731
        by = lambda r: outcomes(r)["ECOA-SPOUSE-SIGNATURE"]  # noqa: E731
        flag_only = sig()
        self.assertEqual(by(flag_only), "unable_to_determine")
        self.assertEqual([m["field"] for m in flag_only["missing_facts"]],
                         ["spouse_signature.credit_secured", "spouse_signature.signed_only_instrument_to_reach_collateral"])
        self.assertEqual(by(sig(credit_secured=True)), "unable_to_determine")
        self.assertEqual(by(sig(signed_only_instrument_to_reach_collateral=True)), "unable_to_determine")
        self.assertEqual(by(sig(credit_secured=False, signed_only_instrument_to_reach_collateral=True)), "not_satisfied")
        self.assertEqual(by(sig(credit_secured=True, signed_only_instrument_to_reach_collateral=False)), "not_satisfied")
        unqualified = dict(applicant_qualified_alone=False, signature_required_by_state_law_to_reach_collateral=False)
        self.assertEqual(by(sig(**unqualified)), "unable_to_determine")
        self.assertEqual(by(sig(**unqualified, spouse_required_as_additional_party=True)), "not_satisfied")
        self.assertEqual(by(sig(**unqualified, spouse_required_as_additional_party=False)), "satisfied")
        joint = sig(**unqualified, joint_applicant=True)
        self.assertEqual(by(joint), "unable_to_determine")
        self.assertEqual(by(sig(**unqualified, joint_applicant=True, joint_intent_evidenced=True)), "satisfied")

    def test_age_and_public_assistance_use(self):
        use = lambda **k: outcomes(evaluate_ecoa(case(age_public_assistance=k)))["ECOA-AGE-PUBLIC-ASSISTANCE"]  # noqa: E731
        self.assertEqual(use(age_use="other", public_assistance_use="none"), "not_satisfied")
        self.assertEqual(use(age_use="favors_elderly", public_assistance_use="judgmental_pertinent_element"), "satisfied")
        self.assertEqual(use(age_use="none", public_assistance_use="other"), "not_satisfied")
        self.assertEqual(use(age_use="capacity_to_contract", public_assistance_use="none"), "satisfied")
        self.assertEqual(use(age_use="credit_scoring_non_negative", public_assistance_use="none"), "satisfied")
        self.assertEqual(use(age_use="judgmental_pertinent_element", public_assistance_use="none"), "satisfied")
        value = case()
        del value["age_public_assistance"]
        self.assertEqual(outcomes(evaluate_ecoa(value))["ECOA-AGE-PUBLIC-ASSISTANCE"], "unable_to_determine")

    def test_silence_is_not_compliance(self):
        value = case()
        del value["marital_status_inquiry"], value["spouse_signature"]
        r = evaluate_ecoa(value)
        self.assertEqual((outcomes(r)["ECOA-MARITAL-INQUIRY"], outcomes(r)["ECOA-SPOUSE-SIGNATURE"], r["compliance_result"]), ("unable_to_determine", "unable_to_determine", "Potential Issue"))


class ECOASpecificationTests(unittest.TestCase):
    """The cases that the regime specification `specs/regimes/ecoa.md` and its issue file add."""

    def check(self, value, rule_id, outcome):
        self.assertEqual(outcomes(evaluate_ecoa(value)).get(rule_id), outcome)

    def incomplete(self, **changes):
        value = dict(decision_type="closed_incomplete", application_complete_date=None, notice={"sent": False})
        value.update(changes)
        return case(**value)

    def test_closed_incomplete_application_is_adverse_action_without_a_notice(self):
        none_sent = self.incomplete(incompleteness_notice={"sent": False}, review_date="2024-06-01")
        r = evaluate_ecoa(none_sent)
        self.assertEqual((outcomes(r)["ECOA-ADVERSE-ACTION"], outcomes(r)["ECOA-NOTICE-TIMING"], outcomes(r)["ECOA-NOTICE-CONTENT"]),
                         ("applies", "not_satisfied", "not_satisfied"))
        self.check(self.incomplete(), "ECOA-NOTICE-CONTENT", "unable_to_determine")

    def test_notice_of_incompleteness_must_be_written_except_for_a_small_volume_creditor(self):
        inc = {"sent": True, "date": "2024-03-31", "specifies_info_needed": True, "reasonable_period_designated": True, "warns_no_further_consideration": True}
        self.check(self.incomplete(incompleteness_notice=inc), "ECOA-NOTICE-CONTENT", "unable_to_determine")
        self.check(self.incomplete(incompleteness_notice={**inc, "written": False}), "ECOA-NOTICE-CONTENT", "not_satisfied")
        small = self.incomplete(incompleteness_notice={**inc, "written": False, "applicant_responded": False}, creditor_applications_prior_year=150)
        self.check(small, "ECOA-NOTICE-CONTENT", "satisfied")

    def test_notice_recorded_as_not_sent_after_the_period(self):
        denied = dict(decision_type="denied", notice={"sent": False})
        self.check(case(**denied, review_date="2024-04-01"), "ECOA-NOTICE-TIMING", "not_satisfied")
        self.check(case(**denied, review_date="2024-03-31"), "ECOA-NOTICE-TIMING", "unable_to_determine")
        self.check(case(**denied), "ECOA-NOTICE-TIMING", "unable_to_determine")
        counter = dict(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": False}, notice={"sent": False})
        self.check(case(**counter, review_date="2024-06-04"), "ECOA-NOTICE-TIMING-COUNTEROFFER", "not_satisfied")
        self.check(case(**counter, review_date="2024-06-03"), "ECOA-NOTICE-TIMING-COUNTEROFFER", "unable_to_determine")

    def test_large_business_credit(self):
        business = dict(business_credit=True, business_revenue_over_1m=True)
        r = evaluate_ecoa(case(decision_type="denied", notice={"sent": False}, **business))
        self.assertEqual(outcomes(r)["ECOA-NOTICE-CONTENT"], "review_required")
        self.assertNotIn("ECOA-REASONS-SPECIFIC", outcomes(r))
        for kind in ("withdrawn_by_applicant", "not_adverse_law_prohibits", "not_adverse_product_not_offered"):
            self.check(case(decision_type=kind, **business), "ECOA-NOTICE-TIMING", "does_not_apply")

    def test_p22_right_disclosure_has_terms_and_contact(self):
        def disclosure(**contents):
            return denial(reasons_basis="right_disclosure", contents={**FULL, **contents})
        both = dict(right_disclosure_terms=True, right_disclosure_contact=True)
        self.check(disclosure(**both), "ECOA-NOTICE-CONTENT", "satisfied")
        self.check(disclosure(right_disclosure_terms=True, right_disclosure_contact=False), "ECOA-NOTICE-CONTENT", "not_satisfied")
        self.check(disclosure(right_disclosure_terms=False, right_disclosure_contact=True), "ECOA-NOTICE-CONTENT", "not_satisfied")
        absent = evaluate_ecoa(disclosure(right_disclosure_contact=True))
        self.assertEqual(outcomes(absent)["ECOA-NOTICE-CONTENT"], "unable_to_determine")
        self.assertIn("notice.contents.right_disclosure_terms", [m["field"] for m in absent["missing_facts"]])
        neither = evaluate_ecoa(disclosure())
        self.assertEqual(outcomes(neither)["ECOA-NOTICE-CONTENT"], "unable_to_determine")
        # A statement of reasons needs neither item.
        self.check(denial(), "ECOA-NOTICE-CONTENT", "satisfied")

    def test_p5_small_business_oral_statement_of_action(self):
        small = dict(business_credit=True, business_revenue_over_1m=False)
        oral = denial(written=False)
        self.check({**oral, **small}, "ECOA-NOTICE-CONTENT", "satisfied")
        # Not business credit, or revenue over $1 million: the old rules stay.
        self.check(oral, "ECOA-NOTICE-CONTENT", "not_satisfied")
        self.check({**oral, "business_credit": True, "business_revenue_over_1m": True}, "ECOA-NOTICE-CONTENT", "review_required")
        # The other items stay.
        missing = denial(written=False, contents={**FULL, "ecoa_notice": False})
        self.check({**missing, **small}, "ECOA-NOTICE-CONTENT", "not_satisfied")

    def test_p5b_business_revenue_not_recorded(self):
        r = evaluate_ecoa({**denial(written=False), "business_credit": True})
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("business_revenue_over_1m", [m["field"] for m in r["missing_facts"]])
        # A notice that is fully compliant is still not read as small business or as large business credit.
        self.check({**denial(), "business_credit": True}, "ECOA-NOTICE-CONTENT", "unable_to_determine")

    def test_small_business_right_disclosed_at_application(self):
        small = dict(business_credit=True, business_revenue_over_1m=False)
        at_app = dict(right_disclosed_at_application=True, written=True)
        no_reasons = {**FULL, "reasons_or_right_disclosure": False, "right_disclosure_terms": True, "right_disclosure_contact": True}
        self.check({**denial(contents=no_reasons, **at_app), **small}, "ECOA-NOTICE-CONTENT", "satisfied")
        self.check(denial(contents=no_reasons, **at_app), "ECOA-NOTICE-CONTENT", "not_satisfied")
        self.check({**denial(contents={**no_reasons, "right_disclosure_contact": False}, **at_app), **small}, "ECOA-NOTICE-CONTENT", "not_satisfied")
        unknown = {**no_reasons}
        del unknown["right_disclosure_terms"]
        r = evaluate_ecoa({**denial(contents=unknown, **at_app), **small})
        self.assertEqual(outcomes(r)["ECOA-NOTICE-CONTENT"], "unable_to_determine")
        self.check({**denial(contents=no_reasons, right_disclosed_at_application=False), **small}, "ECOA-NOTICE-CONTENT", "not_satisfied")

    def test_small_business_application_by_telephone_only(self):
        small = dict(business_credit=True, business_revenue_over_1m=False, application_by_telephone_only=True)
        two = {"action_statement": True, "reasons_or_right_disclosure": True}
        self.check({**denial(written=False, contents=two), **small}, "ECOA-NOTICE-CONTENT", "satisfied")
        self.check({**denial(written=False, contents={**two, "reasons_or_right_disclosure": False}), **small}, "ECOA-NOTICE-CONTENT", "not_satisfied")
        self.check({**denial(written=False, contents={"action_statement": False, "reasons_or_right_disclosure": True}), **small}, "ECOA-NOTICE-CONTENT", "not_satisfied")
        # Without the telephone fact, all items stay.
        self.check({**denial(written=False, contents=two), **small, "application_by_telephone_only": False}, "ECOA-NOTICE-CONTENT", "unable_to_determine")

    def test_reasons_basis_or_notice_not_recorded(self):
        value = denial()
        del value["notice"]["reasons_basis"]
        self.check(value, "ECOA-REASONS-SPECIFIC", "unable_to_determine")
        value["notice"]["specific_reasons"] = False
        self.check(value, "ECOA-REASONS-SPECIFIC", "not_satisfied")
        self.check(denial(specific_reasons=None), "ECOA-REASONS-SPECIFIC", "unable_to_determine")
        unrecorded = denial()
        del unrecorded["notice"]["sent"]
        self.check(unrecorded, "ECOA-NOTICE-CONTENT", "unable_to_determine")

    def test_recipient_rule_runs_for_each_notification_of_action_taken(self):
        approval = case(joint_application=True, notice={"sent": True, "date": "2024-03-31", "delivered_to": "other"})
        self.check(approval, "ECOA-NOTICE-RECIPIENT", "not_satisfied")
        counter = case(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": True}, notice={"sent": False}, joint_application=True)
        self.check(counter, "ECOA-NOTICE-RECIPIENT", "unable_to_determine")
        counter["counteroffer"]["delivered_to"] = "primary"
        self.check(counter, "ECOA-NOTICE-RECIPIENT", "satisfied")

    INC = {"sent": True, "date": "2024-03-10", "written": True, "specifies_info_needed": True, "reasonable_period_designated": True,
           "warns_no_further_consideration": True}
    BAD_ACTION = {"sent": True, "date": "2024-05-01", "written": True,
                  "contents": {**FULL, "ecoa_notice": False, "agency_name_address": False, "reasons_or_right_disclosure": False}}

    def both(self, value, expected, missing=None):
        r = evaluate_ecoa(value)
        got = outcomes(r)
        self.assertEqual((got["ECOA-NOTICE-TIMING"], got["ECOA-NOTICE-CONTENT"]), (expected, expected))
        if missing:
            self.assertIn(missing, [m["field"] for m in r["missing_facts"]])
        return r

    def test_p20_sufficient_notice_of_incompleteness_ends_the_duty(self):
        # P20, P20b, P20c: a later action notice that lacks content.
        def run(responded):
            inc = dict(self.INC) if responded == "unset" else {**self.INC, "applicant_responded": responded}
            return self.incomplete(incompleteness_notice=inc, notice=dict(self.BAD_ACTION), decision_date="2024-04-10")
        r = self.both(run(False), "satisfied")
        self.assertNotIn("ECOA-REASONS-SPECIFIC", outcomes(r))
        self.both(run(True), "not_satisfied")
        r = self.both(run("unset"), "unable_to_determine", "incompleteness_notice.applicant_responded")
        self.assertEqual(r["compliance_result"], "Potential Issue")

    def test_p23_no_notice_is_in_time_and_has_its_content(self):
        # P23: an unwritten notice of incompleteness, and a complete action notice after the period.
        inc = {**self.INC, "written": False, "warns_no_further_consideration": False}
        action = {"sent": True, "date": "2024-05-01", "written": True, "contents": dict(FULL), "reasons_basis": "statement_of_reasons", "specific_reasons": True}
        for responded in (False, None, True):
            value = self.incomplete(incompleteness_notice={**inc, "applicant_responded": responded}, notice=action)
            r = self.both(value, "not_satisfied")
            self.assertEqual(r["compliance_result"], "Non-Compliant")

    def test_p24_action_notice_only_after_the_receipt_last_day(self):
        # P24: received day 0, decision day 40, action notice day 50 with all content.
        action = {"sent": True, "date": "2024-04-20", "written": True, "contents": dict(FULL), "reasons_basis": "statement_of_reasons", "specific_reasons": True}
        value = lambda **k: self.incomplete(notice=action, decision_date="2024-04-10", **k)  # noqa: E731
        self.both(value(incomplete_matters_applicant_can_complete=True), "not_satisfied")
        self.both(value(incomplete_matters_applicant_can_complete=False), "satisfied")
        self.both(value(), "unable_to_determine", "incomplete_matters_applicant_can_complete")
        late = lambda **k: self.incomplete(notice={**action, "date": "2024-05-15"}, decision_date="2024-04-10", **k)  # noqa: E731
        for fact in (True, False, None):
            self.both(late(incomplete_matters_applicant_can_complete=fact), "not_satisfied")
        early = lambda **k: self.incomplete(notice={**action, "date": "2024-03-21"}, decision_date="2024-04-10", **k)  # noqa: E731
        for fact in (True, False, None):
            self.both(early(incomplete_matters_applicant_can_complete=fact), "satisfied")
        no_decision = self.incomplete(notice=action)
        del no_decision["decision_date"]
        self.both(no_decision, "unable_to_determine", "decision_date")

    def test_action_notice_only_and_both_notices(self):
        action = {"sent": True, "date": "2024-03-25", "written": True, "contents": dict(FULL), "reasons_basis": "statement_of_reasons", "specific_reasons": True}
        # An action notice alone, in time and complete.
        self.both(self.incomplete(notice=action), "satisfied")
        # An action notice alone that lacks content.
        self.both(self.incomplete(notice={**action, "contents": {**FULL, "ecoa_notice": False}}), "not_satisfied")
        # Both notices: a deficient notice of incompleteness and a conforming action notice.
        weak = {**self.INC, "specifies_info_needed": False, "applicant_responded": False}
        self.both(self.incomplete(incompleteness_notice=weak, notice=action), "satisfied")
        # A notice of incompleteness whose items are not recorded gives no pass.
        self.both(self.incomplete(incompleteness_notice={"sent": True, "date": "2024-03-10", "applicant_responded": False}), "unable_to_determine")

    def never_complete(self, notice_date, **changes):
        # Received day 0 (2024-03-01), decision day 40 (2024-04-10). The receipt last day is 2024-03-31 and the decision last day is 2024-05-10.
        action = {"sent": True, "date": notice_date, "written": True, "contents": dict(FULL), "reasons_basis": "statement_of_reasons", "specific_reasons": True}
        return case(decision_type="denied", application_complete_date=None, decision_date="2024-04-10", notice=action, **changes)

    def timing(self, value):
        r = evaluate_ecoa(value)
        return outcomes(r)["ECOA-NOTICE-TIMING"], [m["field"] for m in r["missing_facts"]]

    def test_p4_denial_with_no_completed_application_date_has_two_last_days(self):
        # Between the two last days (2024-04-20): the fact decides.
        self.assertEqual(self.timing(self.never_complete("2024-04-20", incomplete_matters_applicant_can_complete=True)), ("not_satisfied", []))
        self.assertEqual(self.timing(self.never_complete("2024-04-20", incomplete_matters_applicant_can_complete=False)), ("satisfied", []))
        self.assertEqual(self.timing(self.never_complete("2024-04-20")), ("unable_to_determine", ["incomplete_matters_applicant_can_complete"]))
        # P4b: before the receipt last day and P4c: after the decision last day. The fact is not necessary.
        for fact in (True, False, None):
            extra = {} if fact is None else {"incomplete_matters_applicant_can_complete": fact}
            self.assertEqual(self.timing(self.never_complete("2024-03-21", **extra)), ("satisfied", []))
            self.assertEqual(self.timing(self.never_complete("2024-05-15", **extra)), ("not_satisfied", []))
        # Boundaries.
        self.assertEqual(self.timing(self.never_complete("2024-03-31"))[0], "satisfied")
        self.assertEqual(self.timing(self.never_complete("2024-05-10", incomplete_matters_applicant_can_complete=False))[0], "satisfied")
        self.assertEqual(self.timing(self.never_complete("2024-05-11"))[0], "not_satisfied")
        # A decision date that is not recorded.
        no_decision = self.never_complete("2024-04-20")
        del no_decision["decision_date"]
        self.assertEqual(self.timing(no_decision), ("unable_to_determine", ["decision_date"]))

    def test_denial_with_no_completed_application_date_and_no_notice(self):
        value = case(decision_type="denied", application_complete_date=None, decision_date="2024-04-10", notice={"sent": False})
        # The start date is the decision date: the case has no completed-application date.
        self.assertEqual(self.timing({**value, "review_date": "2024-05-10"})[0], "unable_to_determine")
        self.assertEqual(self.timing({**value, "review_date": "2024-05-11"})[0], "not_satisfied")
        outcome, fields = self.timing(value)
        self.assertEqual(outcome, "unable_to_determine")
        self.assertIn("review_date", fields)
        del value["decision_date"]
        outcome, fields = self.timing(value)
        self.assertEqual(outcome, "unable_to_determine")
        self.assertTrue({"decision_date", "review_date"} <= set(fields))

    def test_each_missing_fact_has_one_name(self):
        # No combined name: the record names the one fact that is absent.
        no_notice_date = case(decision_type="denied", notice={"sent": True})
        self.assertEqual([f for f in self.timing(no_notice_date)[1] if "date" in f], ["notice.date"])
        no_start = case(decision_type="denied", application_complete_date=None, notice={"sent": True, "date": "2024-04-20"})
        del no_start["decision_date"]
        self.assertEqual([f for f in self.timing(no_start)[1] if "date" in f], ["decision_date"])
        approval = case(application_complete_date=None, notice={"sent": True})
        self.assertEqual(self.timing(approval)[1], ["notice.date", "application_complete_date"])
        counter = case(decision_type="counteroffer", counteroffer={"accepted": False}, notice={"sent": True})
        self.assertIn("counteroffer.notice_date", self.timing(counter)[1])
        pending = case(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05"}, notice={"sent": False})
        self.assertEqual([m["field"] for m in evaluate_ecoa(pending)["missing_facts"] if m["field"].startswith(("counteroffer.accepted", "review"))],
                         ["counteroffer.accepted", "review_date"])
        sig = evaluate_ecoa(case(spouse_signature={"required": True}))
        self.assertEqual([m["field"] for m in sig["missing_facts"]],
                         ["spouse_signature.applicant_qualified_alone", "spouse_signature.joint_applicant"])
        for record in (evaluate_ecoa(v) for v in (no_notice_date, no_start, approval, counter, pending)):
            for m in record["missing_facts"]:
                self.assertNotRegex(m["field"], r"[ /]|\bor\b")

    def test_each_reportable_field_name_has_a_catalog_entry(self):
        import re
        from pathlib import Path
        from compliance_common.templates.catalog import resolve_field
        from compliance_mcp.ecoa import rules
        source = Path(rules.__file__).read_text(encoding="utf-8")
        # Each literal name in the code, and each name that the code builds from a table.
        names = set(re.findall(r'"field": "([a-z_.]+)"', source)) - {"decision_type"}   # decision_type is a fact used, not a missing fact
        names |= set(re.findall(r'_add_missing\(missing, "([a-z_.]+)"', source))
        names |= set(re.findall(r'missing, "([a-z_.]+)",', source))
        for group in re.findall(r'notice_fields=\(([^)]*)\)', source):
            names |= set(re.findall(r'"([a-z_.]+)"', group))
        names |= set(re.findall(r'\("([a-z_.]+)", (?:notice|inc)\.get\("sent"\)\)', source))
        names |= {f"notice.contents.{k}" for k in rules.ITEM_TEXT} | {"notice.written", "notice.sent", "business_revenue_over_1m"}
        names |= {f"incompleteness_notice.{k}" for k in (*rules.INCOMPLETENESS_ITEMS, "written")}
        names |= {f"age_public_assistance.{k}" for k in ("age_use", "public_assistance_use")}
        names |= {f"spouse_signature.{k}" for k in ("required", "applicant_qualified_alone", "joint_applicant", "joint_intent_evidenced", "credit_secured",
                                                              "signed_only_instrument_to_reach_collateral", "spouse_required_as_additional_party")}
        names |= {f"status_inquiry.{k}" for k in ("contemplated", "applicant_inquired")}
        names |= {f"prohibited_basis_use.{k}" for k in ("considered", "permitted_by_law")} | {"joint_application"}
        names |= {"marital_status_inquiry","marital_status_inquiry.asked", "marital_status_inquiry.credit_type", "marital_status_inquiry.terms_valid"}
        self.assertIn("notice.date", names)
        self.assertIn("incompleteness_notice.sent", names)
        self.assertIn("decision_date", names)
        for name in sorted(names):
            with self.subTest(field=name):
                entry = resolve_field("ecoa", name)
                self.assertFalse(entry.generic, name)
        self.assertEqual(resolve_field("ecoa", "notice.date").rule, "ECOA-NOTICE-TIMING-COUNTEROFFER")
        self.assertEqual(resolve_field("ecoa", "spouse_signature.required").label, "whether a signature was required")
        self.assertEqual(resolve_field("ecoa", "incompleteness_notice.sent").rule, "ECOA-NOTICE-CONTENT")

    def test_facts_that_are_not_recorded_are_never_compliance(self):
        self.check(case(marital_status_inquiry={}), "ECOA-MARITAL-INQUIRY", "unable_to_determine")
        self.check(case(spouse_signature={}), "ECOA-SPOUSE-SIGNATURE", "unable_to_determine")
        self.check(case(spouse_signature={"required": True, "joint_applicant": True}), "ECOA-SPOUSE-SIGNATURE", "unable_to_determine")
        self.check(case(age_public_assistance={"age_use": "none"}), "ECOA-AGE-PUBLIC-ASSISTANCE", "unable_to_determine")
        self.check(case(age_public_assistance={"age_use": "other"}), "ECOA-AGE-PUBLIC-ASSISTANCE", "not_satisfied")

    def test_prohibited_basis_use_outcomes(self):
        rule_id = "ECOA-PROHIBITED-BASIS-USE"
        for use, expected in (({"considered": False}, "satisfied"), ({"considered": False, "permitted_by_law": True}, "satisfied"),
                              ({"considered": True, "permitted_by_law": True}, "review_required"),
                              ({"considered": True, "permitted_by_law": False}, "not_satisfied"),
                              ({"considered": True}, "not_satisfied"), ({"permitted_by_law": True}, "unable_to_determine"), ({}, "unable_to_determine")):
            with self.subTest(use=use):
                self.check(case(prohibited_basis_use=use), rule_id, expected)

    def test_prohibited_basis_use_alone_makes_a_case_non_compliant(self):
        ok = evaluate_ecoa(case())
        self.assertEqual(ok["compliance_result"], "Compliant")
        bad = evaluate_ecoa(case(prohibited_basis_use={"considered": True, "permitted_by_law": False}))
        self.assertEqual([k for k, v in outcomes(bad).items() if v == "not_satisfied"], ["ECOA-PROHIBITED-BASIS-USE"])
        self.assertEqual(bad["compliance_result"], "Non-Compliant")

    def test_unrecorded_prohibited_basis_use_is_never_a_pass(self):
        value = case()
        del value["prohibited_basis_use"]
        r = evaluate_ecoa(value)
        self.assertEqual((outcomes(r)["ECOA-PROHIBITED-BASIS-USE"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("prohibited_basis_use.considered", [m["field"] for m in r["missing_facts"]])
        review = evaluate_ecoa(case(prohibited_basis_use={"considered": True, "permitted_by_law": True}))
        self.assertEqual(review["compliance_result"], "Potential Issue")

    def declined_counteroffer(self, **changes):
        notice = {"sent": True, "date": "2024-06-03", "written": True, "contents": dict(FULL), "reasons_basis": "statement_of_reasons", "specific_reasons": True}
        value = dict(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": False}, notice=notice, review_date="2024-06-10")
        value.update(changes)
        return case(**value)

    def test_p3_declined_counteroffer_is_classified_adverse_action(self):
        r = evaluate_ecoa(self.declined_counteroffer())
        self.assertEqual(outcomes(r)["ECOA-ADVERSE-ACTION"], "applies")
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]),
                         ("Adverse Action Notice Required", "Determined", "Compliant"))
        accepted = evaluate_ecoa(case(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": True}))
        self.assertEqual((accepted["final_classification"], accepted["determination_status"]), ("Counteroffer", "Determined"))

    def test_p17_open_counteroffer_has_status_unable_to_determine(self):
        r = evaluate_ecoa(case(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": None}, review_date="2024-05-29"))
        self.assertEqual(outcomes(r)["ECOA-ADVERSE-ACTION"], "unable_to_determine")
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]),
                         ("Counteroffer", "Unable To Determine", "Potential Issue"))

    def test_open_counteroffer_messages_name_the_last_day_of_the_notice(self):
        r = evaluate_ecoa(case(decision_type="counteroffer", counteroffer={"notice_date": "2024-03-05", "accepted": None}, review_date="2024-05-29"))
        messages = {x["rule_id"]: x["message"] for x in r["rule_results"]}
        # 2024-03-05 plus 90 days is 2024-06-03.
        self.assertIn("2024-06-03", messages["ECOA-ADVERSE-ACTION"])
        self.assertIn("2024-06-03", messages["ECOA-NOTICE-CONTENT"])
        self.assertNotIn("No adverse action", messages["ECOA-NOTICE-CONTENT"])
        self.assertNotIn("1002", " ".join(messages.values()))

    def test_withdrawn_approval_message_says_that_the_applicant_did_not_inquire(self):
        r = evaluate_ecoa(case(notice={"sent": True, "date": "2024-04-15", "written": True}, review_date="2024-05-01",
                               status_inquiry={"contemplated": True, "applicant_inquired": False}))
        timing = next(x for x in r["rule_results"] if x["rule_id"] == "ECOA-NOTICE-TIMING")
        self.assertEqual(timing["outcome"], "does_not_apply")
        self.assertIn("did not inquire", timing["message"])
        self.assertIn("treated as withdrawn", timing["message"])

    def test_closed_incomplete_message_does_not_cite_a_definition(self):
        r = evaluate_ecoa(case(decision_type="closed_incomplete", notice={"sent": False}, incompleteness_notice={"sent": False}, review_date="2024-05-01"))
        message = next(x["message"] for x in r["rule_results"] if x["rule_id"] == "ECOA-ADVERSE-ACTION")
        self.assertIn("treated as a refusal", message)
        self.assertNotIn("1002", message)

    def test_s1_recorded_notice_failure_with_coverage_not_determined_is_a_potential_issue(self):
        value = case(decision_type="counteroffer", counteroffer={"notice_sent": False, "accepted": None}, review_date="2024-04-10")
        r = evaluate_ecoa(value)
        self.assertEqual((outcomes(r)["ECOA-NOTICE-TIMING"], outcomes(r)["ECOA-ADVERSE-ACTION"]), ("not_satisfied", "unable_to_determine"))
        self.assertEqual((r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Potential Issue"))
        # A failure of a rule that is not a notice rule stays Non-Compliant.
        other = evaluate_ecoa({**value, "age_public_assistance": {"age_use": "other", "public_assistance_use": "none"}})
        self.assertEqual((other["determination_status"], other["compliance_result"]), ("Unable To Determine", "Non-Compliant"))
        # A recorded failure with a known duty is determined.
        late = evaluate_ecoa(case(decision_type="denied", notice={"sent": False}, review_date="2024-04-01"))
        self.assertEqual((late["determination_status"], late["compliance_result"]), ("Determined", "Non-Compliant"))

    def test_review_required_status(self):
        r = evaluate_ecoa(case(prohibited_basis_use={"considered": True, "permitted_by_law": True}))
        self.assertEqual((r["determination_status"], r["compliance_result"]), ("Review Required", "Potential Issue"))

    def test_p19_joint_application_not_recorded(self):
        value = denial()
        del value["joint_application"]
        r = evaluate_ecoa(value)
        self.assertEqual((outcomes(r)["ECOA-NOTICE-RECIPIENT"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("joint_application", [m["field"] for m in r["missing_facts"]])
        # No notification sent: the rule has nothing to test. One applicant: no result.
        none_sent = case(decision_type="denied", notice={"sent": False})
        del none_sent["joint_application"]
        self.assertNotIn("ECOA-NOTICE-RECIPIENT", outcomes(evaluate_ecoa(none_sent)))
        self.assertNotIn("ECOA-NOTICE-RECIPIENT", outcomes(evaluate_ecoa(denial())))

    def test_counteroffer_notification_30_day_boundary(self):
        # Complete on 2024-03-01: the last day is 2024-03-31 (day 30).
        def run(day):
            return outcomes(evaluate_ecoa(case(decision_type="counteroffer", counteroffer={"notice_date": day, "accepted": True})))["ECOA-NOTICE-TIMING"]
        self.assertEqual((run("2024-03-31"), run("2024-04-01")), ("satisfied", "not_satisfied"))

    def test_large_business_approval_needs_no_content(self):
        r = evaluate_ecoa(case(business_credit=True, business_revenue_over_1m=True))
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], outcomes(r)["ECOA-NOTICE-TIMING"]), ("does_not_apply", "review_required"))

    def test_recipient_rule_with_an_action_notice_and_a_counteroffer_notice(self):
        def run(action, counter):
            value = self.declined_counteroffer(joint_application=True)
            value["notice"]["delivered_to"] = action
            value["counteroffer"]["delivered_to"] = counter
            for key in [k for k, v in (("notice", action), ("counteroffer", counter)) if v is None]:
                del value[key]["delivered_to"]
            return outcomes(evaluate_ecoa(value))["ECOA-NOTICE-RECIPIENT"]
        self.assertEqual(run("primary", "primary"), "satisfied")
        self.assertEqual(run("other", "primary"), "not_satisfied")
        self.assertEqual(run("primary", "other"), "not_satisfied")
        self.assertEqual(run("primary", None), "unable_to_determine")
        self.assertEqual(run(None, "other"), "not_satisfied")

    def test_no_applications_in_the_prior_year_is_a_small_volume_creditor(self):
        r = evaluate_ecoa({**denial(written=False), "creditor_applications_prior_year": 0})
        self.assertEqual((outcomes(r)["ECOA-NOTICE-CONTENT"], outcomes(r)["ECOA-REASONS-SPECIFIC"]), ("satisfied", "satisfied"))

    def test_the_record_states_the_review_date_and_the_facts_used(self):
        r = evaluate_ecoa({**denial(delivered_to="primary"), "review_date": "2024-04-05"})
        self.assertEqual(r["evaluation_date"], "2024-04-05")
        facts = {f["field"]: f["value"] for f in r["facts_used"]}
        for name, value in (("decision_type", "denied"), ("application_received_date", "2024-03-01"), ("notice.date", "2024-03-31"),
                            ("notice.contents.ecoa_notice", True), ("notice.specific_reasons", True), ("review_date", "2024-04-05"),
                            ("marital_status_inquiry.asked", False), ("prohibited_basis_use.considered", False)):
            self.assertEqual(facts.get(name), value, name)
        self.assertNotIn("case_id", facts)
        self.assertEqual(evaluate_ecoa(denial())["evaluation_date"], "2024-03-01")

    def test_pack_numbers_of_the_regulation_are_reference_data(self):
        from compliance_mcp.ecoa import rules
        sources = {s["id"]: s for s in rules._pack().manifest["sources"]}
        self.assertEqual(sources["pack-ecoa-thresholds"]["type"], "reference_data")
        self.assertEqual(rules._pack().files["thresholds"]["source_type"], "reference_data")


Contract = contract_tests("ecoa", evaluate_ecoa, validate_ecoa_rule_pack, validate_ecoa_decision_record, server, case,
                          ["within: (i) 30 days after receiving a completed application", "(iv) 90 days after notifying the applicant of a counteroffer",
                           "did not receive more than 150 applications", "shall not inquire about the applicant's marital status",
                           "shall not require the signature of an applicant's spouse or other person"])

if __name__ == "__main__":
    unittest.main()


class ECOAValuationCurrentTests(unittest.TestCase):
    def evidence(self):
        from datetime import date, timedelta
        day = date(2026, 10, 1)
        calendar = {}
        for i in range(150):
            d = day + timedelta(days=i)
            calendar[d.isoformat()] = d.weekday() < 5
        from compliance_mcp.trid.precise_calendar import released_calendar
        from compliance_common.suite_data import verify_release
        from compliance_mcp.ecoa.current import ROOT
        specific, _ = released_calendar(verify_release(ROOT)["bundle_id"])
        precise = {key: specific(date.fromisoformat(key)) for key in calendar}
        return {"event_date": "2026-12-01", "review_date": "2026-12-10", "first_lien": True, "dwelling_units": 1,
                "application_date": "2026-12-01", "initial_first_lien": True,
                "notice_calendar": calendar, "notice_calendar_evidence_id": "notice-calendar", "notice_calendar_basis_reviewed": True,
                "copy_calendar": precise, "copy_calendar_evidence_id": "copy-calendar", "copy_calendar_basis_reviewed": True,
                "notice": {"sent": True, "date": "2026-12-03", "written": True, "primary_or_sole": True},
                "inventory_complete": True, "closing_status": "occurred", "closing_date": "2026-12-10", "waiver": {"given": False},
                "versions": [{"valuation_id": "v", "version_id": "v1", "sequence": 1, "developed_date": "2026-12-02",
                              "completion_date": "2026-12-03", "delivered": True, "delivery_date": "2026-12-04",
                              "method": "paper", "primary_or_sole": True, "prompt_review": "timely", "prompt_review_evidence_id": "review-1"}]}

    def synthetic_release(self, **changes):
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        original = current._release
        def altered():
            lock, pack, settings = original()
            row = settings["ecoa.valuation_copy_requirements"]["rows"][0]
            row.update(start="2026-01-01", end="2027-01-01")
            row["value"].update(changes)
            return lock, pack, settings
        return patch.object(current, "_release", side_effect=altered)

    def result(self, data):
        from compliance_mcp.ecoa.current import evaluate_valuation_copies
        return evaluate_valuation_copies(data)

    def test_actual_snapshot_and_future_source_hold(self):
        data = self.evidence()
        data.update(event_date="2026-12-10", application_date="2026-12-10", review_date="2026-12-10", versions=[])
        data["notice"]["date"] = "2026-12-10"
        result = self.result(data)
        self.assertEqual(outcomes(result), {"ECOA-VALUATION-SCOPE": "applies", "ECOA-VALUATION-NOTICE": "satisfied", "ECOA-VALUATION-COPY": "does_not_apply"})
        data["review_date"] = "2027-03-03"
        self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-SCOPE"], "applies")
        data = self.evidence()
        data.update(event_date="2010-12-10", review_date="2010-12-10")
        self.assertEqual(next(r for r in self.result(data)["rule_results"] if r["rule_id"] == "ECOA-VALUATION-COPY")["stage"], "source_unavailable")

    def test_scope_notice_and_copy_timeliness_with_synthetic_window(self):
        with self.synthetic_release():
            data = self.evidence()
            result = self.result(data)
            self.assertEqual(outcomes(result), {"ECOA-VALUATION-SCOPE": "applies", "ECOA-VALUATION-NOTICE": "satisfied", "ECOA-VALUATION-COPY": "satisfied"})
            data["notice"]["date"] = "2026-12-07"
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-NOTICE"], "not_satisfied")
            data["first_lien"] = False
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "does_not_apply")
            data["first_lien"] = None
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-SCOPE"], "unable_to_determine")

    def test_later_discovery_and_notice_not_due(self):
        with self.synthetic_release():
            data = self.evidence()
            data.update(initial_first_lien=False, event_date="2026-12-09", first_lien_determination_date="2026-12-09")
            data["notice"] = {"sent": False}
            result = self.result(data)
            notice = next(r for r in result["rule_results"] if r["rule_id"] == "ECOA-VALUATION-NOTICE")
            self.assertEqual((notice["outcome"], notice["stage"]), ("unable_to_determine", "not_due"))
            data["notice_calendar_basis_reviewed"] = False
            notice = next(r for r in self.result(data)["rule_results"] if r["rule_id"] == "ECOA-VALUATION-NOTICE")
            self.assertEqual(notice["outcome"], "unable_to_determine")
            self.assertNotIn("stage", notice)

    def test_copy_versions_late_prompt_and_electronic_consent(self):
        with self.synthetic_release():
            data = self.evidence()
            data["versions"].append({**data["versions"][0], "version_id": "v2", "sequence": 2,
                                      "developed_date": "2026-12-08", "completion_date": "2026-12-08",
                                      "delivery_date": "2026-12-09"})
            result = self.result(data)
            copy = next(r for r in result["rule_results"] if r["rule_id"] == "ECOA-VALUATION-COPY")
            self.assertEqual((copy["version_id"], copy["outcome"]), ("v2", "not_satisfied"))
            data["versions"][1].update(delivery_date="2026-12-04", developed_date="2026-12-04", completion_date="2026-12-04", prompt_review="unknown")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")
            data["versions"][1].update(method="electronic", electronic_consent=False, consent_applicability="required", consent_evidence_id="consent-record")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "not_satisfied")
            data["versions"][1].update(electronic_consent=True, prompt_review="timely", withdrawal_recorded=False, withdrawal_review_evidence_id="review-withdrawal")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "satisfied")
            data["versions"][1].pop("consent_evidence_id")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "unable_to_determine")

    def test_copy_not_due_and_nonclosing_prompt_uncertainty(self):
        with self.synthetic_release():
            data = self.evidence()
            data.update(closing_status="scheduled", closing_date="2026-12-18")
            data["versions"][0].update(completion_date=None, delivered=False, delivery_date=None)
            copy = next(r for r in self.result(data)["rule_results"] if r["rule_id"] == "ECOA-VALUATION-COPY")
            self.assertEqual((copy["outcome"], copy["stage"]), ("unable_to_determine", "not_due"))
            data.update(closing_status="not_closing", closing_date=None, not_closing_determination_date="2026-12-09")
            data["versions"][0]["completion_date"] = "2026-12-03"
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")

    def test_waiver_and_independent_hpml_boundary(self):
        from test_hpml_evaluator import case as hpml_case
        from compliance_mcp.hpml import evaluate_hpml
        before = evaluate_hpml(hpml_case())["decision_id"]
        with self.synthetic_release():
            data = self.evidence()
            data.pop("waiver")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "satisfied")
            data["waiver"] = {"given": False}
            data["versions"][0]["delivery_date"] = "2026-12-10"
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "not_satisfied")
            data["waiver"] = {"given": True, "date": "2026-12-07", "primary_or_sole": True}
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "satisfied")
            data["waiver"]["date"] = "2026-12-09"
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")
            self.assertTrue(all(not r["rule_id"].startswith("HPML-") for r in self.result(data)["rule_results"]))
        self.assertEqual(evaluate_hpml(hpml_case())["decision_id"], before)

    def test_clerical_waiver_is_scoped_to_matching_revision(self):
        with self.synthetic_release():
            data = self.evidence()
            data["versions"].append({**data["versions"][0], "version_id": "v2", "sequence": 2,
                                      "developed_date": "2026-12-08", "completion_date": "2026-12-08",
                                      "delivery_date": "2026-12-10"})
            data["waiver"] = {"given": True, "date": "2026-12-09", "primary_or_sole": True,
                              "clerical_only": True, "independent_review_id": "independent",
                              "value_unchanged": True, "calculation_unchanged": True, "method_unchanged": True,
                              "valuation_id": "v", "version_id": "v2", "prior_version_id": "v1", "prior_delivery_date": "2026-12-04"}
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "satisfied")
            data["waiver"]["value_unchanged"] = False
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")
            data["waiver"]["value_unchanged"] = True
            data["waiver"]["prior_version_id"] = "missing"
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")
            data["waiver"]["prior_version_id"] = "v1"
            data["versions"][0]["primary_or_sole"] = False
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")

    def test_delivery_before_completion_needs_final_version_proof(self):
        with self.synthetic_release():
            data = self.evidence()
            data["versions"][0].update(delivery_date="2026-12-03", completion_date="2026-12-04")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")
            data["versions"][0]["same_final_version_review_id"] = "version-review"
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "satisfied")

    def test_mailed_copy_requires_evidence_and_separate_calendar(self):
        with self.synthetic_release():
            data = self.evidence()
            version = data["versions"][0]
            version.update(method="mailed", delivered=None, delivery_date=None, mailed_date="2026-12-04", mail_evidence_id="mail-1")
            entry = next(r for r in self.result(data)["rule_results"] if r["rule_id"] == "ECOA-VALUATION-COPY")
            self.assertEqual((entry["outcome"], entry["delivery_basis"], entry["delivery_date"]), ("not_satisfied", "presumed", "2026-12-08"))
            version.update(delivered=True, delivery_date="2026-12-10")
            entry = next(r for r in self.result(data)["rule_results"] if r["rule_id"] == "ECOA-VALUATION-COPY")
            self.assertEqual((entry["outcome"], entry["delivery_basis"], entry["delivery_date"]), ("not_satisfied", "actual", "2026-12-10"))
            version.update(delivered=None, delivery_date=None)
            version.pop("mail_evidence_id")
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "unable_to_determine")
            version["mail_evidence_id"] = "mail-1"
            data["copy_calendar_basis_reviewed"] = False
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "unable_to_determine")

    def test_waived_nonclosing_deadline_does_not_replace_unwaived_promptness(self):
        with self.synthetic_release():
            data = self.evidence()
            data.update(closing_status="not_closing", closing_date="2026-12-10", not_closing_determination_date="2026-12-09")
            data["versions"][0].update(delivered=False, delivery_date=None)
            data["waiver"] = {"given": True, "date": "2026-12-07", "primary_or_sole": True}
            copy = next(r for r in self.result(data)["rule_results"] if r["rule_id"] == "ECOA-VALUATION-COPY")
            self.assertEqual((copy["outcome"], copy["stage"]), ("unable_to_determine", "not_due"))
            data["waiver"] = {"given": False}
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "review_required")
            data.update(event_date="2026-10-15", application_date="2026-10-15", closing_date="2026-11-02", not_closing_determination_date="2026-11-01")
            data["notice"]["date"] = "2026-10-16"
            data["versions"][0].update(developed_date="2026-10-31", completion_date="2026-11-01")
            data["waiver"] = {"given": True, "date": "2026-10-28", "primary_or_sole": True}
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-COPY"], "not_satisfied")

    def test_notice_law_mutation_fails_closed(self):
        from compliance_common.pack import EvaluatorValidationError
        data = self.evidence()
        data["notice"]["date"] = "2026-12-07"
        with self.synthetic_release():
            self.assertEqual(outcomes(self.result(data))["ECOA-VALUATION-NOTICE"], "not_satisfied")
        with self.synthetic_release(notice_business_days="4"), self.assertRaisesRegex(EvaluatorValidationError, "conflict with the pinned rule"):
            self.result(data)

    def test_acquired_source_drift_fails_closed(self):
        import shutil
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(current.ROOT / "suite_data", root / "suite_data")
            shutil.copy2(current.ROOT / "suite.lock.json", root / "suite.lock.json")
            source = root / "suite_data/authorities/objects/7484ac2c9f258695e3fc03767ef5d9a4409401d2fba8da0943350f614ea1d1e3"
            source.write_bytes(source.read_bytes() + b" ")
            with patch.object(current, "ROOT", root), self.assertRaisesRegex(ValueError, "payload mismatch"):
                self.result(self.evidence())

    def test_protected_answers_are_not_accepted(self):
        from compliance_common.pack import EvaluatorValidationError
        data = self.evidence()
        data["race"] = "synthetic-answer"
        with self.assertRaises(EvaluatorValidationError):
            self.result(data)

    def test_counteroffer_written_policy_and_independent_legal_clock(self):
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.ecoa import current
        from compliance_mcp.ecoa.current import review_counteroffer_policy
        data = {"decision_date": "2027-03-03", "review_date": "2027-03-04", "requested_amount": "425000",
                "decision_amount": "400000", "amount_conflict": False, "notice_written": True,
                "notice_document_id": "notice-1", "specific_reasons": True, "lawful_reasons_reviewed": True,
                "review_rights_documented": True, "notice_content_reviewed": True, "sent_date": "2027-03-03",
                "delivery_date": "2027-03-04", "primary_or_sole": True, "response_status": "pending", "expiry_date": "2027-05-01"}
        result = review_counteroffer_policy(data)
        self.assertEqual((result["outcome"], result["legal_clock"]), ("supported_policy_only", "requires_independent_review"))
        data["amount_conflict"] = True
        self.assertEqual(review_counteroffer_policy(data)["outcome"], "review_required")
        data["amount_conflict"] = False
        data["delivery_date"] = None
        self.assertEqual(review_counteroffer_policy(data)["outcome"], "review_required")
        original = current._release
        def changed():
            lock, pack, settings = original()
            settings["lender.d03.written_all_business_sizes"]["rows"][0]["value"] = "oral"
            return lock, pack, settings
        with patch.object(current, "_release", side_effect=changed), self.assertRaisesRegex(EvaluatorValidationError, "unsupported policy"):
            review_counteroffer_policy(data)

    def test_local_wrapper_keeps_historical_action_and_holds_current_source(self):
        from compliance_mcp.ecoa.current import review_ecoa_current
        data = self.evidence()
        data.update(event_date="2027-03-03", review_date="2027-03-03")
        result = review_ecoa_current(case(), data)
        self.assertEqual(outcomes(result["historical_native_decision"]), outcomes(evaluate_ecoa(case())))
        self.assertEqual(outcomes(result["valuation_review"])["ECOA-VALUATION-SCOPE"], "applies")




class ECOAContinuityCalendarTest(unittest.TestCase):
    evidence = ECOAValuationCurrentTests.evidence
    result = ECOAValuationCurrentTests.result

    def march(self):
        from datetime import date, timedelta
        from compliance_mcp.trid.precise_calendar import released_calendar
        from compliance_common.suite_data import verify_release
        from compliance_mcp.ecoa.current import ROOT
        precise, _ = released_calendar(verify_release(ROOT)['bundle_id'])
        days = [date(2027, 3, 1) + timedelta(days=i) for i in range(20)]
        data = self.evidence()
        data.update(event_date='2027-03-03', application_date='2027-03-03', review_date='2027-03-08',
                    closing_date='2027-03-08',
                    notice_calendar={d.isoformat(): d.weekday() < 5 for d in days},
                    copy_calendar={d.isoformat(): precise(d) for d in days})
        data['notice']['date'] = '2027-03-08'
        data['versions'][0].update(developed_date='2027-03-03', completion_date='2027-03-04', delivery_date='2027-03-04')
        return data

    def test_creditor_open_and_specific_clocks_diverge_on_saturday(self):
        data = self.march()
        found = outcomes(self.result(data))
        self.assertEqual(found['ECOA-VALUATION-NOTICE'], 'satisfied')
        self.assertEqual(found['ECOA-VALUATION-COPY'], 'satisfied')
        data['copy_calendar']['2027-03-06'] = False
        self.assertEqual(outcomes(self.result(data))['ECOA-VALUATION-COPY'], 'unable_to_determine')
        data = self.march()
        data['notice']['date'] = '2027-03-09'
        data['review_date'] = '2027-03-09'
        self.assertEqual(outcomes(self.result(data))['ECOA-VALUATION-NOTICE'], 'not_satisfied')


    def test_observed_holiday_is_not_creditor_open(self):
        from datetime import date, timedelta
        from compliance_mcp.trid.precise_calendar import released_calendar
        from compliance_common.suite_data import verify_release
        from compliance_mcp.ecoa.current import ROOT
        precise, _ = released_calendar(verify_release(ROOT)['bundle_id'])
        days = [date(2027, 5, 24) + timedelta(days=i) for i in range(15)]
        data = self.march()
        data.update(event_date='2027-05-26', application_date='2027-05-26', review_date='2027-06-02',
                    closing_date='2027-06-02', notice_calendar={d.isoformat(): d.weekday() < 5 for d in days},
                    copy_calendar={d.isoformat(): precise(d) for d in days})
        data['notice']['date'] = '2027-06-01'
        data['versions'][0].update(developed_date='2027-05-26', completion_date='2027-05-27', delivery_date='2027-05-27')
        self.assertEqual(outcomes(self.result(data))['ECOA-VALUATION-NOTICE'], 'unable_to_determine')
        data['notice_calendar']['2027-05-31'] = False
        self.assertEqual(outcomes(self.result(data))['ECOA-VALUATION-NOTICE'], 'satisfied')


class ECOACurrentLegalClockTest(unittest.TestCase):
    @unittest.mock.patch('compliance_common.decision.datetime')
    def test_selected_action_clock_and_historical_entry_point(self, clock):
        from datetime import datetime, UTC
        clock.now.return_value = datetime(2026, 1, 1, tzinfo=UTC)
        from compliance_mcp.ecoa import current
        from unittest.mock import patch
        data = case(application_received_date='2027-03-01', application_complete_date='2027-03-01',
                    decision_date='2027-03-10', review_date='2027-03-31',
                    notice={'sent': True, 'date': '2027-03-31', 'written': True},
                    status_inquiry={'contemplated': False})
        historical = evaluate_ecoa(data)
        self.assertEqual(outcomes(current.evaluate_ecoa_continuity(data))['ECOA-NOTICE-TIMING'], 'satisfied')
        original = current.select_setting_with_continuity
        def changed(root, key, day):
            result = original(root, key, day)
            if key == 'ecoa.action_notice_timing':
                return {**result, 'value': {**result['value'], 'completed_application_days': '20'}}
            return result
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(outcomes(current.evaluate_ecoa_continuity(data))['ECOA-NOTICE-TIMING'], 'not_satisfied')
        self.assertEqual(evaluate_ecoa(data), historical)


class ECOAWithdrawalEvidenceTest(unittest.TestCase):
    def test_recorded_withdrawal_and_same_version_send(self):
        from copy import deepcopy
        from test_esign_current_transition import case as transition_case
        from compliance_mcp.ecoa.current import evaluate_valuation_copies
        data = ECOAContinuityCalendarTest().march()
        version = data['versions'][0]
        version.update(valuation_id='ref-old-doc', version_id='ref-v1', developed_date='2027-03-03',
                       completion_date='2027-03-03', delivery_date='2027-03-03', method='electronic',
                       electronic_consent=True, consent_applicability='required', consent_evidence_id='ref-consent',
                       withdrawal_recorded=True, withdrawal_review_evidence_id='ref-withdrawal-review',
                       withdrawal_transition=transition_case())
        self.assertEqual(outcomes(evaluate_valuation_copies(data))['ECOA-VALUATION-COPY'], 'satisfied')
        transition = version['withdrawal_transition']
        sent = deepcopy(transition['sends'][0])
        sent.update(id='ref-after-send', at='2027-03-03T10:02:00Z')
        transition['sends'].append(sent)
        self.assertEqual(outcomes(evaluate_valuation_copies(data))['ECOA-VALUATION-COPY'], 'review_required')
        version.pop('withdrawal_transition')
        self.assertEqual(outcomes(evaluate_valuation_copies(data))['ECOA-VALUATION-COPY'], 'review_required')
