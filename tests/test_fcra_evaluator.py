"""Tests of the FCRA evaluator: each requirement of specs/regimes/fcra.md, each outcome."""
import copy
import hashlib
import json
import unittest
from unittest.mock import patch
from pathlib import Path

from builders.sourcing import normalize
from compliance_common.templates import examiner
from compliance_common.suite_data import verify_release
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.fcra import evaluate_fcra, validate_fcra_decision_record, validate_fcra_rule_pack
from compliance_mcp.fcra.server import server
from compliance_mcp.fcra.current import evaluate_d18_case, release_settings
from evaluator_contract import contract_tests, outcomes

DROP = object()
COVERAGE = {"FCRA-COVERAGE-ADVERSE-ACTION", "FCRA-COVERAGE-RISK-PRICING", "FCRA-THIRD-PARTY-NOTICE", "FCRA-AFFILIATE-NOTICE"}


def good_case():
    """An approved consumer loan with a risk-based pricing notice that meets each duty. No adverse action."""
    return {
        "case_id": "FCRA-TEST-1", "review_date": "2026-11-30", "decision_date": "2026-11-02",
        "applicant_is_consumer": True, "primary_purpose": "consumer",
        "action": "approved", "action_is_adverse": False, "action_based_on_consumer_report": False,
        "charge_increased": False, "consumer_report_used": True, "credit_granted": True,
        "lender_is_initial_creditor": True,
        "credit_type": "closed_end", "approval_communicated_date": "2026-11-02", "consummation_date": "2026-11-16",
        "secured_by_one_to_four_residential_units": True,
        "notice_approach": "risk_based_pricing_notice",
        "pricing": {"method": "credit_score_proxy", "credit_score": 640, "cutoff_score": 720},
        "cutoff": {"source": "own_consumers", "last_calculation_date": "2025-12-01"},
        "credit_score_used_in_terms": True,
        "risk_based_pricing_notice": {
            "provided": True, "date": "2026-11-05", "form": "written", "clear_and_conspicuous": True,
            "content": {name: True for name in (
                "report_includes_credit_history", "terms_set_from_report", "terms_may_be_less_favorable",
                "verify_and_dispute", "agency_identity", "free_report_within_60_days", "how_to_obtain_report",
                "bureau_website")},
            "score": {"statement": True, "score": True, "range": True, "key_factors": True, "date": True,
                      "provider_name": True, "score_is_one_used": True, "key_factor_count": 4},
        },
        "consumers": [{"id": "c1"}],
        "third_party": {"information_caused_action": False},
        "affiliate_information": {"basis_for_action": False},
    }


def disclosure_case(**changes):
    """The lender uses the credit score disclosure for a loan that residential property secures."""
    content = {name: True for name in (
        "score_is_one_used", "credit_report_record_statement", "score_statement", "score_affects_credit_statement",
        "section_609g_information", "score_distribution", "verify_and_dispute_statement", "free_report_right_statement",
        "centralized_source_contact", "bureau_website_statement", "current_or_recent_score", "score_range", "score_date",
        "score_provider_name", "credit_history_statement", "higher_scores_statement", "no_score_effect_statement",
        "score_unavailable_statement")}
    value = make(
        notice_approach="credit_score_disclosure", risk_based_pricing_notice=DROP,
        credit_score_disclosure={
            "notice_type": "credit_score", "provided": True, "date": "2026-11-05", "section_609g_date": "2026-11-05",
            "clear_and_conspicuous": True, "in_writing": True, "consumer_can_keep": True, "segregated": True,
            "on_or_with_section_609g_notice": True, "content": content})
    return make(value, **changes)


def other_case(**changes):
    """A credit score disclosure for credit that no residence secures."""
    return make(disclosure_case(secured_by_one_to_four_residential_units=False,
                                credit_score_disclosure__score_obtained_date="2026-11-05"), **changes)


def no_score_case(**changes):
    """The notice for a consumer with no available credit score."""
    return make(disclosure_case(
        secured_by_one_to_four_residential_units=False, pricing__score_available=False, pricing__credit_score=DROP,
        credit_score_disclosure__notice_type="no_score", credit_score_disclosure__score_requested_date="2026-11-05",
        credit_score_disclosure__no_score={"regularly_obtains_scores_and_gives_disclosures": True,
                                           "score_available_from_regular_agency": False,
                                           "score_obtained_from_another_agency": False}), **changes)


def denial_case(**changes):
    """A denied consumer loan with an adverse action notice that meets each duty."""
    value = make(
        action="denied", action_is_adverse=DROP, action_based_on_consumer_report=True, credit_granted=False,
        action_communicated_date="2026-11-02", credit_score_used_in_adverse_action=True,
        adverse_action_notice={
            "sent": True, "form": "written", "score_disclosed": True,
            "score": {"range": True, "key_factors": True, "date": True, "provider_name": True,
                      "key_factor_count": 4, "enquiries_is_key_factor": False},
            "score_disclosure_form": "written", "agency_did_not_decide_statement": True,
            "free_report_right_given": True, "free_report_sixty_day_period_shown": True, "dispute_right_given": True,
            "agencies": [{"name_given": True, "address_given": True, "telephone_given": True, "nationwide": True,
                          "telephone_is_toll_free": True}]})
    return make(value, **changes)


def third_party_case(**changes):
    value = denial_case(third_party={
        "information_caused_action": True, "information_bears_on_consumer": True,
        "right_disclosed": True, "right_disclosure_date": "2026-11-02",
        "written_request_received": True, "consumer_learned_date": "2026-11-02", "request_received_date": "2026-11-10",
        "reasons_disclosed": True, "reasons_disclosure_date": "2026-11-20", "period_was_reasonable": True})
    return make(value, **changes)


def affiliate_case(**changes):
    value = denial_case(affiliate_information={
        "basis_for_action": True, "from_person_under_common_control": True, "only_own_transactions": False,
        "in_consumer_report": False, "transaction_initiated_by_consumer": True,
        "information_bears_on_consumer": True, "notice_sent": True, "notice_states_right_to_information": True,
        "notice_date": "2026-09-01", "written_request_received": True, "request_received_date": "2026-09-15",
        "disclosure_date": "2026-10-15"})
    return make(value, **changes)


def joint(**changes):
    value = {"notice_received": True, "joint_notice": False, "notice_includes_score": True,
             "includes_score_of_another_consumer": False, **changes}
    return [{"id": i, **{k: v for k, v in value.items() if v is not None}} for i in ("c1", "c2")]


def make(base=None, **changes):
    """A copy of the case. A key with `__` names a nested field. DROP removes a field."""
    case = copy.deepcopy(base or good_case())
    for key, value in changes.items():
        *path, last = key.split("__")
        target = case
        for part in path:
            target = target.setdefault(part, {})
        if value is DROP:
            target.pop(last, None)
        else:
            target[last] = value
    return case


class CurrentD18Tests(unittest.TestCase):
    def person(self, person, day="2027-03-03"):
        return {"id": person, "report": {"used": True, "use_verified": True, "purpose": "credit request",
                    "purpose_record_id": "purpose-" + person, "purpose_verified": True,
                    "purpose_verified_at": day + "T09:00:00Z", "access_at": day + "T10:00:00Z"},
                "score": {"used": False, "use_verified": True, "available_score_record_id": "score-" + person},
                "score_route_qualified": True, "score_route_qualification_verified": True,
                "notice": {"kind": "score_exception", "document_id": "notice-" + person, "version": "v1",
                    "recipient_id": person, "written": True, "sent_at": day + "T11:01:00Z", "sent_verified": True,
                    "received_at": day + "T11:02:00Z", "receipt_verified": True, "score_included": True,
                    "score_person_id": person, "score_record_id": "score-" + person}}

    def evidence(self, day="2027-03-03"):
        return {"decision_at": day + "T11:00:00Z", "review_at": day + "T12:00:00Z", "action": "approved",
                "action_verified": True, "residential": True, "adverse_action_report_used": False,
                "risk_pricing_trigger": True, "risk_trigger_verified": True, "notice_route": "score_exception",
                "consumers_complete": True, "consumers": [self.person("a", day), self.person("b", day)]}

    def test_score_notice_per_consumer_and_report_purpose(self):
        value = self.evidence()
        found = evaluate_d18_case(value)
        self.assertEqual([x["risk_pricing_route"] for x in found["consumers"]], ["recorded", "recorded"])
        self.assertEqual([x["purpose_evidence"] for x in found["consumers"]], ["recorded", "recorded"])
        self.assertEqual((found["legal_purpose"], found["legal_notice"]), ("not_evaluated", "not_evaluated"))
        value["consumers"][1]["notice"].pop("received_at")
        self.assertEqual([x["risk_pricing_route"] for x in evaluate_d18_case(value)["consumers"]], ["recorded", "review"])
        value["consumers"][1]["notice"]["received_at"] = "2027-03-03T11:02:00Z"
        value["consumers"][1]["notice"]["score_person_id"] = "a"
        self.assertEqual(evaluate_d18_case(value)["consumers"][1]["risk_pricing_route"], "review")
        value["consumers"][0]["report"]["purpose_verified_at"] = "2027-03-03T10:00:00Z"
        self.assertEqual(evaluate_d18_case(value)["consumers"][0]["purpose_evidence"], "review")

    def test_inquiry_adverse_action_snapshot_and_changed_policy(self):
        value = self.evidence()
        value.update(action="inquiry", adverse_action_report_used=False, risk_pricing_trigger=False, notice_route="ordinary")
        self.assertEqual(evaluate_d18_case(value)["consumers"][0]["risk_pricing_route"], "not_applicable")
        value.update(action="denied", adverse_action_report_used=True)
        person = value["consumers"][0]
        person["score"].update(used=True, score_record_id="score-a")
        person["notice"]["kind"] = "adverse"
        self.assertEqual(evaluate_d18_case(value)["consumers"][0]["adverse_notice"], "recorded")
        person["notice"]["score_included"] = False
        self.assertEqual(evaluate_d18_case(value)["consumers"][0]["adverse_notice"], "review")
        snapshot = self.evidence("2026-12-07")
        self.assertEqual(evaluate_d18_case(snapshot)["consumers"][0]["snapshot_score_notice_evidence"], "recorded")
        snapshot["consumers"][1]["notice"].pop("received_at")
        self.assertEqual([x["snapshot_score_notice_evidence"] for x in evaluate_d18_case(snapshot)["consumers"]],
                         ["recorded", "review"])
        lock, settings = release_settings()
        with patch("compliance_mcp.fcra.current.release_settings", return_value=(lock, settings)):
            settings["lender.d18.residential_score_route"]["rows"][0]["value"] = "unsupported alternate"
            self.assertEqual(evaluate_d18_case(self.evidence())["consumers"][0]["risk_pricing_route"], "review")
        self.assertIsNone(evaluate_d18_case(self.evidence())["legal_notice_snapshot"])


class _Base(unittest.TestCase):
    def check(self, rule_id, expected, case):
        record = evaluate_fcra(case)
        validate_fcra_decision_record(record)
        self.assertEqual(outcomes(record).get(rule_id), expected)
        return record


FCRAContractTests = contract_tests(
    "fcra", evaluate_fcra, validate_fcra_rule_pack, validate_fcra_decision_record, server, good_case,
    ["no less than every two years", "four or fewer pricing tiers",
     "no less than the top 30 percent but no more than the top 40 percent", "shall not exceed four key factors",
     "the number of key factors shall not exceed five"])


class ClassificationTests(_Base):
    def test_released_permissible_purpose_source_is_an_edition_not_a_2027_decision(self):
        root = Path(__file__).resolve().parents[1]
        lock = verify_release(root)
        raw_index = (root / "suite_data/authorities/index.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw_index).hexdigest(), lock["authority_sha256"])
        index = json.loads(raw_index)
        ident = "fcra-15-1681b-2024"
        digest = "8cc32d288b9f6eb937d0677be0005bf48f2275638982b36c7594ae8430d265de"
        records = [entry for entry in index["requests"] if entry["request_id"] == ident]
        self.assertEqual(len(records), 1)
        entry = records[0]
        self.assertEqual((entry["status"], entry["sha256"], entry["legal_effective_date"]),
                         ("acquired", digest, "unknown"))
        self.assertEqual(index["aliases"][ident], digest)
        raw = (root / "suite_data/authorities/objects" / digest).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
        self.assertIn(b"United States Code, 2024 Edition", raw)
        self.assertIn(b"credit transaction involving the consumer", raw)
        self.assertIn(b"Certain use or obtaining of information prohibited", raw)

    def test_day_counts_match_the_pinned_statute(self):
        path = Path(__file__).resolve().parents[1] / "compliance_mcp/fcra/pack/sources/15-usc-1681m.htm"
        pinned = normalize(path.read_bytes())
        for phrase in ("within sixty days after learning", "received within 60 days", "not later than 30 days"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, pinned)

    def test_good_case_is_compliant(self):
        record = evaluate_fcra(good_case())
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Compliant"))
        self.assertEqual(record["missing_facts"], [])

    def test_the_other_good_cases_are_compliant(self):
        for case in (disclosure_case(), other_case(), no_score_case(), denial_case(), third_party_case(), affiliate_case()):
            record = evaluate_fcra(case)
            self.assertEqual((record["compliance_result"], record["missing_facts"]), ("Compliant", []))

    def test_a_loan_that_is_not_covered_runs_only_the_applicability_rules(self):
        record = evaluate_fcra(make(primary_purpose="agricultural"))
        self.assertEqual((record["final_classification"], record["compliance_result"], record["determination_status"]),
                         ("Not Covered", "Not Applicable", "Determined"))
        self.assertEqual(set(outcomes(record)), COVERAGE)
        self.assertEqual(record["missing_facts"], [])

    def test_a_business_denial_stays_covered_for_adverse_action(self):
        record = evaluate_fcra(denial_case(primary_purpose="business"))
        self.assertEqual((record["final_classification"], outcomes(record)["FCRA-ADVERSE-NOTICE"]), ("Covered", "satisfied"))

    def test_empty_case_is_never_compliance(self):
        record = evaluate_fcra({"case_id": "E", "review_date": "2026-11-30"})
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertEqual(set(outcomes(record).values()), {"unable_to_determine"})
        self.assertTrue(record["missing_facts"])

    def test_a_review_date_outside_the_pack_values_is_not_a_pass(self):
        record = evaluate_fcra(make(review_date="2011-12-29", decision_date="2011-12-29"))
        self.assertEqual(outcomes(record)["FCRA-RBP-CUTOFF-RECALCULATION"], "unable_to_determine")
        self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_a_review_date_in_2025_has_pack_values(self):
        # Probe P13: the pack values start on 2011-12-30, so this review date has values.
        record = evaluate_fcra(make(review_date="2025-12-31"))
        self.assertNotIn("pack_values_for_review_date", [m["field"] for m in record["missing_facts"]])
        self.assertEqual(outcomes(record)["FCRA-RBP-CUTOFF-RECALCULATION"], "satisfied")

    def test_the_pack_values_start_on_2011_12_30(self):
        on_start = evaluate_fcra(make(review_date="2011-12-30", decision_date="2011-12-30",
                                      cutoff__last_calculation_date="2011-12-30"))
        self.assertEqual(outcomes(on_start)["FCRA-RBP-CUTOFF-RECALCULATION"], "satisfied")
        before = evaluate_fcra(make(review_date="2011-12-29", decision_date="2011-12-29"))
        self.assertIn("pack_values_for_review_date", [m["field"] for m in before["missing_facts"]])

    def test_a_decision_date_before_the_pack_values_is_not_a_pass(self):
        # The review date has values. The decision date of 2011-12-29 has none.
        record = evaluate_fcra(make(decision_date="2011-12-29", cutoff__last_calculation_date="2011-12-01"))
        self.assertEqual(outcomes(record)["FCRA-RBP-CUTOFF-RECALCULATION"], "unable_to_determine")
        self.assertIn("pack_values_for_decision_date", [m["field"] for m in record["missing_facts"]])
        self.assertEqual(record["compliance_result"], "Potential Issue")
        on_start = evaluate_fcra(make(decision_date="2011-12-30", cutoff__last_calculation_date="2011-12-30"))
        self.assertEqual(outcomes(on_start)["FCRA-RBP-CUTOFF-RECALCULATION"], "satisfied")

    def test_record_carries_the_authorities(self):
        record = evaluate_fcra(good_case())
        self.assertTrue(record["authorities"])
        self.assertTrue(all(r["authority"] for r in record["rule_results"]))


class CoverageTests(_Base):
    def test_adverse_action(self):
        rid = "FCRA-COVERAGE-ADVERSE-ACTION"
        self.check(rid, "applies", denial_case())
        self.check(rid, "applies", denial_case(action="counteroffer", action_is_adverse=True))
        self.check(rid, "applies", denial_case(primary_purpose="agricultural"))
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "does_not_apply", denial_case(applicant_is_consumer=False))
        self.check(rid, "does_not_apply", denial_case(action_based_on_consumer_report=False))
        self.check(rid, "unable_to_determine", denial_case(action_based_on_consumer_report=DROP))
        self.check(rid, "unable_to_determine", make(action_is_adverse=DROP, action_based_on_consumer_report=True))

    def test_risk_pricing(self):
        rid = "FCRA-COVERAGE-RISK-PRICING"
        self.check(rid, "applies", good_case())
        for name, value in (("applicant_is_consumer", False), ("primary_purpose", "agricultural"),
                            ("consumer_report_used", False), ("credit_granted", False), ("lender_is_initial_creditor", False)):
            with self.subTest(name):
                self.check(rid, "does_not_apply", make(**{name: value}))
        self.check(rid, "unable_to_determine", make(lender_is_initial_creditor=DROP))


class RequiredTests(_Base):
    rid = "FCRA-RBP-REQUIRED"

    def pricing(self, expected, **pricing):
        self.check(self.rid, expected, make(pricing=pricing))

    def test_direct_comparison(self):
        self.pricing("applies", method="direct_comparison", terms_materially_less_favorable=True)
        self.pricing("does_not_apply", method="direct_comparison", terms_materially_less_favorable=False)
        self.pricing("unable_to_determine", method="direct_comparison")

    def test_credit_score_proxy(self):
        self.pricing("applies", method="credit_score_proxy", credit_score=719, cutoff_score=720)
        self.pricing("does_not_apply", method="credit_score_proxy", credit_score=720, cutoff_score=720)
        self.pricing("applies", method="credit_score_proxy", score_available=False)
        self.pricing("unable_to_determine", method="credit_score_proxy", credit_score=700)
        self.pricing("unable_to_determine", method="credit_score_proxy", cutoff_score=720)

    def test_no_method(self):
        # Probe P4: a lender with no pricing method that gives the disclosure.
        record = evaluate_fcra(disclosure_case(pricing={"method": "none"}, cutoff=DROP))
        self.assertEqual("applies", outcomes(record)[self.rid])
        self.assertEqual("does_not_apply", outcomes(record)["FCRA-RBP-CUTOFF-RECALCULATION"])
        self.assertEqual("Compliant", record["compliance_result"])
        # The value none with the notice approach does not show who is due.
        self.check(self.rid, "unable_to_determine", make(pricing={"method": "none"}))

    def test_tiered_pricing(self):
        def tiered(expected, tiers, tier, group=None):
            facts = {"method": "tiered_pricing", "number_of_tiers": tiers, "consumer_tier": tier}
            if group is not None:
                facts["top_group_tiers"] = group
            self.pricing(expected, **facts)

        # (number of tiers, last tier that is always in the top group, first tier that always gets a notice)
        for tiers, none_to, notice_from in ((1, 1, 2), (2, 1, 2), (4, 1, 2), (5, 2, 3), (6, 2, 3), (7, 2, 3),
                                            (9, 3, 4), (10, 3, 5), (13, 4, 6), (15, 5, 7), (20, 6, 9)):
            with self.subTest(tiers=tiers):
                tiered("does_not_apply", tiers, none_to)
                if notice_from <= tiers:
                    tiered("applies", tiers, notice_from)
                    tiered("applies", tiers, tiers)
        # Seven tiers: only the two top tiers are permitted, so tier 3 is due a notice with any recorded group.
        tiered("applies", 7, 3)
        tiered("applies", 7, 3, group=3)
        tiered("does_not_apply", 7, 2, group=1)
        # A tier between the smallest and the largest permitted group: the recorded top group decides.
        for tiers, tier, group in ((10, 4, 4), (13, 5, 5), (15, 6, 6), (20, 7, 7), (20, 8, 8)):
            with self.subTest(tiers=tiers, tier=tier):
                tiered("unable_to_determine", tiers, tier)
                tiered("does_not_apply", tiers, tier, group=group)
                tiered("applies", tiers, tier, group=tier - 1)
        tiered("applies", 20, 8, group=7)
        tiered("does_not_apply", 20, 7, group=8)
        # A recorded group above the largest permitted group does not remove a notice.
        tiered("applies", 10, 5, group=9)
        tiered("applies", 20, 9, group=12)
        # A recorded group below the smallest permitted group does not add a tier.
        tiered("does_not_apply", 10, 3, group=1)
        self.pricing("unable_to_determine", method="tiered_pricing", number_of_tiers=4)
        self.pricing("unable_to_determine", method="tiered_pricing", number_of_tiers=4, consumer_tier=5)

    def test_exceptions(self):
        self.check(self.rid, "does_not_apply",
                   make(specific_terms={"applied_for_and_granted": True, "set_from_report_after_application": False}))
        self.check(self.rid, "applies",
                   make(specific_terms={"applied_for_and_granted": True, "set_from_report_after_application": True}))
        self.check(self.rid, "applies", make(specific_terms={"applied_for_and_granted": True}))
        # Probe P5: the exception needs the fact that no consumer report set the terms after the response.
        prescreened = make(prescreened_firm_offer=True)
        self.check(self.rid, "does_not_apply",
                   make(prescreened, prescreened_terms_set_from_report_after_response=False))
        self.check(self.rid, "applies", make(prescreened, prescreened_terms_set_from_report_after_response=True))
        self.check(self.rid, "applies", prescreened)
        counter = make(action="counteroffer", action_is_adverse=True, action_based_on_consumer_report=True,
                       adverse_action_notice={"sent": True})
        self.check(self.rid, "does_not_apply", counter)
        self.check(self.rid, "unable_to_determine", make(counter, action_based_on_consumer_report=DROP))
        self.check(self.rid, "applies", make(adverse_action_notice={"sent": True}))
        self.check(self.rid, "applies", make(counter, adverse_action_notice__only_notice_was_risk_based_pricing=True))

    def test_a_disclosure_lender_needs_no_pricing_method(self):
        approach = "credit_score_disclosure"
        self.check(self.rid, "applies", make(pricing=DROP, notice_approach=approach))
        self.check(self.rid, "applies", make(pricing={"method": "direct_comparison"}, notice_approach=approach))
        self.check(self.rid, "does_not_apply", make(
            pricing={"method": "direct_comparison", "terms_materially_less_favorable": False}, notice_approach=approach))

    def test_coverage_and_method(self):
        self.check(self.rid, "does_not_apply", denial_case())
        self.check(self.rid, "unable_to_determine", make(pricing=DROP))
        self.check(self.rid, "unable_to_determine", make(credit_granted=DROP))
        self.check(self.rid, "does_not_apply", make(
            pricing=DROP, prescreened_firm_offer=True, prescreened_terms_set_from_report_after_response=False))
        self.check(self.rid, "unable_to_determine", make(pricing=DROP, prescreened_firm_offer=True))


class CutoffTests(_Base):
    rid = "FCRA-RBP-CUTOFF-RECALCULATION"

    def cutoff(self, expected, **cutoff):
        self.check(self.rid, expected, make(cutoff=cutoff))

    def test_own_consumers(self):
        self.cutoff("satisfied", source="own_consumers", last_calculation_date="2024-11-02")
        self.cutoff("not_satisfied", source="own_consumers", last_calculation_date="2024-11-01")
        self.cutoff("unable_to_determine", source="own_consumers")
        self.cutoff("unable_to_determine", source="own_consumers", last_calculation_date="2026-11-03")
        self.cutoff("unable_to_determine")

    def test_external_source(self):
        self.cutoff("satisfied", source="market_research", first_use_date="2025-11-02")
        self.cutoff("unable_to_determine", source="market_research", first_use_date="2026-11-03")
        old = {"source": "third_party", "first_use_date": "2025-11-01"}
        self.cutoff("not_satisfied", **old, sufficient_data_in_first_year=True)
        self.cutoff("satisfied", **old, sufficient_data_in_first_year=False)
        self.cutoff("unable_to_determine", **old)
        older = {"source": "acquired_portfolio", "first_use_date": "2024-01-02", "sufficient_data_in_first_year": False}
        self.cutoff("not_satisfied", **older, credit_to_new_consumers_since_first_use=True)
        self.cutoff("satisfied", **older, credit_to_new_consumers_since_first_use=False)
        self.cutoff("unable_to_determine", **older)

    def test_the_two_year_limit_of_an_external_cutoff_score(self):
        # Decision on 2026-11-02: a first use on 2024-11-02 is two years old, and 2024-11-01 is older.
        external = {"source": "third_party", "sufficient_data_in_first_year": False,
                    "credit_to_new_consumers_since_first_use": True}
        self.cutoff("satisfied", first_use_date="2024-11-02", **external)
        self.cutoff("not_satisfied", first_use_date="2024-11-01", **external)

    def test_a_covered_loan_with_no_notice_due_and_a_current_cutoff_score(self):
        # Probe P6: no notice is due, and the cutoff score is current. The specification gives Compliant.
        record = evaluate_fcra(make(pricing={"method": "credit_score_proxy", "credit_score": 720, "cutoff_score": 720},
                                    risk_based_pricing_notice=DROP))
        found = outcomes(record)
        self.assertEqual(found["FCRA-RBP-REQUIRED"], "does_not_apply")
        self.assertEqual(found["FCRA-RBP-CUTOFF-RECALCULATION"], "satisfied")
        self.assertEqual(record["final_classification"], "Covered")
        self.assertEqual(record["compliance_result"], "Compliant")
        # With no rule that is satisfied, the result is Not Applicable.
        record = evaluate_fcra(make(pricing={"method": "direct_comparison", "terms_materially_less_favorable": False},
                                    risk_based_pricing_notice=DROP))
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_disclosure_has_no_cutoff_duty(self):
        # Probe P4b: a lender that gives the disclosure has no cutoff duty for this credit.
        old = {"source": "own_consumers", "last_calculation_date": "2020-01-01"}
        self.check(self.rid, "does_not_apply", disclosure_case(cutoff=old))
        self.check(self.rid, "does_not_apply", disclosure_case(cutoff=old, pricing={"method": "credit_score_proxy"}))
        # A disclosure that is not recorded as provided leaves the present outcome.
        self.check(self.rid, "not_satisfied", disclosure_case(cutoff=old, credit_score_disclosure__provided=DROP))
        self.check(self.rid, "not_satisfied", disclosure_case(cutoff=old, credit_score_disclosure__provided=False))

    def test_other_method(self):
        self.check(self.rid, "does_not_apply", make(pricing={"method": "tiered_pricing"}))
        self.check(self.rid, "does_not_apply", make(pricing={"method": "none"}))
        self.check(self.rid, "does_not_apply", denial_case(primary_purpose="business"))
        self.check(self.rid, "unable_to_determine", make(decision_date=DROP))


class NoticeTests(_Base):
    def gate(self, rule_id):
        self.check(rule_id, "does_not_apply", make(pricing__credit_score=800))
        self.check(rule_id, "does_not_apply", disclosure_case())
        self.check(rule_id, "unable_to_determine", make(pricing=DROP))
        self.check(rule_id, "unable_to_determine", make(notice_approach=DROP))

    def test_timing(self):
        rid = "FCRA-RBP-NOTICE-TIMING"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "satisfied", make(risk_based_pricing_notice__date="2026-11-02"))
        self.check(rid, "not_satisfied", make(risk_based_pricing_notice__date="2026-11-01"))
        self.check(rid, "not_satisfied", make(risk_based_pricing_notice__date="2026-11-17"))
        no_notice = make(risk_based_pricing_notice={"provided": False})
        # A recorded "no notice" alone does not fail the rule (FCRA-F03).
        self.check(rid, "unable_to_determine", no_notice)
        self.check(rid, "not_satisfied", make(no_notice, credit_score_disclosure={"provided": False}))
        # P7b: no approach recorded and a complete disclosure in the file.
        held = disclosure_case()["credit_score_disclosure"]
        self.check(rid, "does_not_apply", make(no_notice, notice_approach=DROP, credit_score_disclosure=held))
        # P7: the recorded approach is the notice and the file holds the disclosure.
        self.check(rid, "unable_to_determine", make(no_notice, credit_score_disclosure=held))
        same_day = make(risk_based_pricing_notice__date="2026-11-16")
        self.check(rid, "not_satisfied", same_day)
        self.check(rid, "satisfied",
                   make(same_day, risk_based_pricing_notice__provided_before_consummation_or_first_transaction=True))
        open_end = make(credit_type="open_end", consummation_date=DROP, first_transaction_date="2026-11-04")
        self.check(rid, "not_satisfied", open_end)
        self.check(rid, "satisfied", make(open_end, first_transaction_date="2026-11-20"))
        self.check(rid, "unable_to_determine", make(credit_type=DROP))
        self.check(rid, "unable_to_determine", make(approval_communicated_date=DROP))

    def test_content(self):
        rid = "FCRA-RBP-NOTICE-CONTENT"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(risk_based_pricing_notice__content__bureau_website=False))
        self.check(rid, "unable_to_determine", make(risk_based_pricing_notice__content__bureau_website=DROP))

    def test_score(self):
        rid = "FCRA-RBP-NOTICE-SCORE"
        score = "risk_based_pricing_notice__score__"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        # Probe P14: the proxy method and a recorded score conflict with "no score in the terms".
        record = self.check(rid, "unable_to_determine", make(credit_score_used_in_terms=False))
        self.assertIn("credit_score_used_in_terms", {m["field"] for m in record["missing_facts"]})
        self.check(rid, "does_not_apply",
                   make(credit_score_used_in_terms=False, pricing={"method": "direct_comparison",
                                                                     "terms_materially_less_favorable": True}))
        five = make(**{score + "key_factor_count": 5})
        self.check(rid, "satisfied", make(five, **{score + "enquiries_is_key_factor": True}))
        self.check(rid, "not_satisfied", make(five, **{score + "enquiries_is_key_factor": False}))
        self.check(rid, "unable_to_determine", five)
        self.check(rid, "not_satisfied", make(**{score + "key_factor_count": 6}))
        self.check(rid, "not_satisfied", make(**{score + "score_is_one_used": False}))
        self.check(rid, "not_satisfied", make(**{score + "range": False}))
        self.check(rid, "unable_to_determine", make(**{score + "provider_name": DROP}))

    def test_form(self):
        rid = "FCRA-RBP-NOTICE-FORM"
        self.gate(rid)
        self.check(rid, "satisfied", good_case())
        self.check(rid, "not_satisfied", make(risk_based_pricing_notice__clear_and_conspicuous=False))
        self.check(rid, "unable_to_determine", make(risk_based_pricing_notice__form=DROP))


class DisclosureTests(_Base):
    def gate(self, rule_id, case):
        self.check(rule_id, "does_not_apply", make(case, pricing__score_available=DROP, pricing__credit_score=800))
        self.check(rule_id, "does_not_apply", good_case())
        # A disclosure lender needs no pricing method, so the duty stays decided. An open coverage leaves it open.
        self.assertNotEqual(outcomes(evaluate_fcra(make(case, pricing=DROP))).get(rule_id), "unable_to_determine")
        self.check(rule_id, "unable_to_determine", make(case, credit_granted=DROP))

    def test_content_residential(self):
        rid = "FCRA-CSD-CONTENT-RESIDENTIAL"
        self.gate(rid, disclosure_case())
        self.check(rid, "satisfied", disclosure_case())
        self.check(rid, "does_not_apply", other_case())
        self.check(rid, "does_not_apply", no_score_case())
        self.check(rid, "not_satisfied", disclosure_case(credit_score_disclosure__content__section_609g_information=False))
        self.check(rid, "not_satisfied", disclosure_case(credit_score_disclosure__content__score_is_one_used=False))
        self.check(rid, "unable_to_determine", disclosure_case(credit_score_disclosure__content__score_statement=DROP))
        self.check(rid, "unable_to_determine", disclosure_case(secured_by_one_to_four_residential_units=DROP))

    def test_content_other(self):
        rid = "FCRA-CSD-CONTENT-OTHER"
        self.gate(rid, other_case())
        self.check(rid, "satisfied", other_case())
        self.check(rid, "does_not_apply", disclosure_case())
        self.check(rid, "not_satisfied", other_case(credit_score_disclosure__content__score_range=False))
        self.check(rid, "unable_to_determine", other_case(credit_score_disclosure__content__score_date=DROP))

    def test_no_score(self):
        rid = "FCRA-CSD-NO-SCORE"
        self.gate(rid, no_score_case())
        self.check(rid, "satisfied", no_score_case())
        self.check(rid, "does_not_apply", disclosure_case())
        no_score = "credit_score_disclosure__no_score__"
        self.check(rid, "not_satisfied", no_score_case(**{no_score + "score_obtained_from_another_agency": True}))
        self.check(rid, "not_satisfied", no_score_case(**{no_score + "score_available_from_regular_agency": True}))
        self.check(rid, "not_satisfied",
                   no_score_case(credit_score_disclosure__content__score_unavailable_statement=False))
        self.check(rid, "unable_to_determine",
                   no_score_case(**{no_score + "regularly_obtains_scores_and_gives_disclosures": DROP}))

    def test_timing(self):
        rid = "FCRA-CSD-TIMING"
        csd = "credit_score_disclosure__"
        self.gate(rid, disclosure_case())
        self.check(rid, "satisfied", disclosure_case())
        self.check(rid, "satisfied", other_case())
        self.check(rid, "satisfied", no_score_case())
        self.check(rid, "not_satisfied", disclosure_case(**{csd + "provided": False}))
        self.check(rid, "not_satisfied", disclosure_case(**{csd + "section_609g_date": "2026-11-04"}))
        self.check(rid, "not_satisfied", disclosure_case(consummation_date="2026-11-04"))
        later = other_case(**{csd + "date": "2026-11-09"})
        self.check(rid, "unable_to_determine", later)
        self.check(rid, "satisfied", make(later, **{csd + "as_soon_as_practicable": True}))
        self.check(rid, "not_satisfied", make(later, **{csd + "as_soon_as_practicable": False}))
        self.check(rid, "unable_to_determine", disclosure_case(**{csd + "section_609g_date": DROP}))
        self.check(rid, "unable_to_determine", disclosure_case(consummation_date=DROP))

    def test_timing_open_end(self):
        rid = "FCRA-CSD-TIMING"
        csd = "credit_score_disclosure__"
        before = csd + "provided_before_first_transaction"
        open_end = {"credit_type": "open_end", "consummation_date": DROP, "first_transaction_date": "2026-11-05"}
        same_day = {**open_end, csd + "date": "2026-11-05"}
        for build in (disclosure_case, other_case):
            case = build(**same_day)
            self.check(rid, "unable_to_determine", case)
            self.check(rid, "satisfied", make(case, **{before: True}))
            self.check(rid, "not_satisfied", make(case, **{before: False}))
            self.check(rid, "not_satisfied", build(**{**same_day, csd + "date": "2026-11-06", before: True}))
        self.check(rid, "satisfied", no_score_case(**same_day))
        self.check(rid, "satisfied", disclosure_case(**{csd + "date": "2026-11-05", "consummation_date": "2026-11-05"}))

    def test_form(self):
        rid = "FCRA-CSD-FORM"
        csd = "credit_score_disclosure__"
        self.gate(rid, disclosure_case())
        self.check(rid, "satisfied", disclosure_case())
        self.check(rid, "satisfied", other_case(**{csd + "on_or_with_section_609g_notice": DROP}))
        self.check(rid, "not_satisfied", disclosure_case(**{csd + "on_or_with_section_609g_notice": False}))
        self.check(rid, "not_satisfied", other_case(**{csd + "segregated": False}))
        self.check(rid, "unable_to_determine", disclosure_case(**{csd + "consumer_can_keep": DROP}))


class EachConsumerTests(_Base):
    rid = "FCRA-NOTICE-EACH-CONSUMER"

    def test_outcomes(self):
        self.check(self.rid, "does_not_apply", good_case())
        self.check(self.rid, "does_not_apply", make(consumers=joint(), pricing__credit_score=800))
        self.check(self.rid, "satisfied", make(consumers=joint()))
        self.check(self.rid, "not_satisfied", make(consumers=joint(notice_received=False)))
        self.check(self.rid, "not_satisfied", make(consumers=joint(includes_score_of_another_consumer=True)))
        self.check(self.rid, "unable_to_determine", make(consumers=joint(notice_received=None)))
        self.check(self.rid, "unable_to_determine", make(consumers=DROP))

    def test_joint_notice(self):
        one = joint(joint_notice=True, notice_includes_score=False)
        same = make(consumers=one, consumers_same_address=True)
        self.check(self.rid, "satisfied", same)
        self.check(self.rid, "not_satisfied", make(same, consumers_same_address=False))
        self.check(self.rid, "not_satisfied", make(same, consumers=joint(joint_notice=True)))
        self.check(self.rid, "not_satisfied", disclosure_case(consumers=one, consumers_same_address=True))
        self.check(self.rid, "unable_to_determine", make(consumers=one))


class AdverseTests(_Base):
    def gate(self, rule_id):
        self.check(rule_id, "does_not_apply", good_case())
        self.check(rule_id, "unable_to_determine", denial_case(action_based_on_consumer_report=DROP))

    def test_notice(self):
        rid = "FCRA-ADVERSE-NOTICE"
        self.gate(rid)
        self.check(rid, "satisfied", denial_case())
        self.check(rid, "not_satisfied", denial_case(adverse_action_notice__sent=False))
        self.check(rid, "not_satisfied", denial_case(adverse_action_notice__only_notice_was_risk_based_pricing=True))
        self.check(rid, "unable_to_determine", denial_case(adverse_action_notice=DROP))

    def test_score(self):
        rid = "FCRA-ADVERSE-SCORE"
        self.gate(rid)
        self.check(rid, "satisfied", denial_case())
        self.check(rid, "does_not_apply", denial_case(credit_score_used_in_adverse_action=False))
        self.check(rid, "not_satisfied", denial_case(adverse_action_notice__score_disclosed=False))
        self.check(rid, "not_satisfied", denial_case(adverse_action_notice__score_disclosure_form="oral"))
        item = "adverse_action_notice__score__"
        for name in ("range", "key_factors", "date", "provider_name"):
            self.check(rid, "not_satisfied", denial_case(**{item + name: False}))
            record = self.check(rid, "unable_to_determine", denial_case(**{item + name: DROP}))
            self.assertIn(f"adverse_action_notice.score.{name}", {m["field"] for m in record["missing_facts"]})
        five = {item + "key_factor_count": 5}
        self.check(rid, "satisfied", denial_case(**five, **{item + "enquiries_is_key_factor": True}))
        self.check(rid, "not_satisfied", denial_case(**five, **{item + "enquiries_is_key_factor": False}))
        self.check(rid, "not_satisfied", denial_case(**{item + "key_factor_count": 6}))
        self.check(rid, "unable_to_determine", denial_case(adverse_action_notice__score=DROP))

    def test_agency(self):
        rid = "FCRA-ADVERSE-AGENCY"
        self.gate(rid)
        agency = denial_case()["adverse_action_notice"]["agencies"][0]
        self.check(rid, "satisfied", denial_case())
        self.check(rid, "not_satisfied", denial_case(adverse_action_notice__agency_did_not_decide_statement=False))
        for changes in ({"address_given": False}, {"telephone_is_toll_free": False}):
            self.check(rid, "not_satisfied", denial_case(adverse_action_notice__agencies=[{**agency, **changes}]))
        self.check(rid, "unable_to_determine", denial_case(adverse_action_notice__agencies=[]))
        self.check(rid, "unable_to_determine", denial_case(adverse_action_notice__agencies=[{"name_given": True}]))

    def test_rights(self):
        rid = "FCRA-ADVERSE-RIGHTS"
        self.gate(rid)
        self.check(rid, "satisfied", denial_case())
        self.check(rid, "not_satisfied", denial_case(adverse_action_notice__free_report_sixty_day_period_shown=False))
        self.check(rid, "unable_to_determine", denial_case(adverse_action_notice__dispute_right_given=DROP))


class ThirdPartyTests(_Base):
    def test_notice(self):
        rid = "FCRA-THIRD-PARTY-NOTICE"
        self.check(rid, "satisfied", third_party_case())
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "does_not_apply", third_party_case(primary_purpose="business"))
        self.check(rid, "does_not_apply", third_party_case(action="approved"))
        self.check(rid, "satisfied", third_party_case(action="approved", charge_increased=True))
        self.check(rid, "not_satisfied", third_party_case(third_party__right_disclosed=False))
        self.check(rid, "not_satisfied", third_party_case(third_party__right_disclosure_date="2026-11-03"))
        self.check(rid, "unable_to_determine", third_party_case(action_communicated_date=DROP))
        self.check(rid, "unable_to_determine", third_party_case(third_party__information_caused_action=DROP))
        self.check(rid, "does_not_apply", third_party_case(third_party__information_bears_on_consumer=False))
        self.check(rid, "unable_to_determine", third_party_case(third_party__information_bears_on_consumer=DROP))

    def test_disclosure(self):
        rid = "FCRA-THIRD-PARTY-DISCLOSURE"
        self.check(rid, "satisfied", third_party_case())
        self.check(rid, "does_not_apply", denial_case())
        self.check(rid, "does_not_apply", third_party_case(third_party__written_request_received=False))
        # The consumer learned of the action on 2026-11-02: day 60 is 2027-01-01 and day 61 is 2027-01-02.
        self.check(rid, "satisfied", third_party_case(third_party__request_received_date="2027-01-01",
                                                      third_party__reasons_disclosure_date="2027-01-15"))
        self.check(rid, "does_not_apply", third_party_case(third_party__request_received_date="2027-01-02"))
        self.check(rid, "not_satisfied", third_party_case(third_party__lender_will_not_disclose=True))
        self.check(rid, "not_satisfied", third_party_case(third_party__period_was_reasonable=False))
        record = self.check(rid, "review_required", third_party_case(third_party__period_was_reasonable=DROP))
        self.assertEqual((record["determination_status"], record["compliance_result"]), ("Review Required", "Potential Issue"))
        self.check(rid, "unable_to_determine", third_party_case(third_party__written_request_received=DROP))
        self.check(rid, "unable_to_determine", third_party_case(third_party__consumer_learned_date=DROP))
        self.check(rid, "unable_to_determine", third_party_case(third_party__reasons_disclosed=DROP))


class AffiliateTests(_Base):
    def test_notice(self):
        rid = "FCRA-AFFILIATE-NOTICE"
        prefix = "affiliate_information__"
        self.check(rid, "satisfied", affiliate_case())
        self.check(rid, "does_not_apply", good_case())
        self.check(rid, "does_not_apply", affiliate_case(**{prefix + "only_own_transactions": True}))
        self.check(rid, "does_not_apply", affiliate_case(**{prefix + "in_consumer_report": True}))
        self.check(rid, "does_not_apply", affiliate_case(**{prefix + "transaction_initiated_by_consumer": False}))
        self.check(rid, "does_not_apply", affiliate_case(**{prefix + "information_bears_on_consumer": False}))
        self.check(rid, "unable_to_determine", affiliate_case(**{prefix + "transaction_initiated_by_consumer": DROP}))
        self.check(rid, "unable_to_determine", affiliate_case(**{prefix + "information_bears_on_consumer": DROP}))
        self.check(rid, "not_satisfied", affiliate_case(**{prefix + "notice_sent": False}))
        self.check(rid, "not_satisfied", affiliate_case(**{prefix + "notice_states_right_to_information": False}))
        self.check(rid, "unable_to_determine", affiliate_case(**{prefix + "from_person_under_common_control": DROP}))

    def test_disclosure(self):
        rid = "FCRA-AFFILIATE-DISCLOSURE"
        prefix = "affiliate_information__"
        self.check(rid, "satisfied", affiliate_case())
        self.check(rid, "does_not_apply", denial_case())
        self.check(rid, "does_not_apply", affiliate_case(**{prefix + "written_request_received": False}))
        # The notice is dated 2026-09-01: day 60 is 2026-10-31 and day 61 is 2026-11-01.
        self.check(rid, "satisfied", affiliate_case(**{prefix + "request_received_date": "2026-10-31",
                                                       prefix + "disclosure_date": "2026-11-30"}))
        self.check(rid, "does_not_apply", affiliate_case(**{prefix + "request_received_date": "2026-11-01"}))
        self.check(rid, "not_satisfied", affiliate_case(**{prefix + "disclosure_date": "2026-10-16"}))
        self.check(rid, "not_satisfied", affiliate_case(**{prefix + "disclosure_date": DROP}))
        self.check(rid, "unable_to_determine",
                   affiliate_case(**{prefix + "disclosure_date": DROP}, review_date="2026-10-15"))
        self.check(rid, "unable_to_determine", affiliate_case(**{prefix + "notice_date": DROP}))
        self.check(rid, "unable_to_determine", affiliate_case(**{prefix + "request_received_date": DROP}))


class OpenDutyTests(_Base):
    """A recorded failure gives `not_satisfied` only when the coverage rule of the duty is `applies` (S-1)."""

    def open_adverse(self, **changes):
        case = make(action_is_adverse=DROP, action_based_on_consumer_report=DROP,
                    adverse_action_notice={"sent": False}, **changes)
        return case

    def test_q1_no_notice_with_open_adverse_coverage(self):
        record = self.check("FCRA-ADVERSE-NOTICE", "unable_to_determine", self.open_adverse())
        self.assertEqual(outcomes(record)["FCRA-COVERAGE-ADVERSE-ACTION"], "unable_to_determine")
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertEqual(record["determination_status"], "Unable To Determine")
        self.assertIn("result:FCRA-COVERAGE-ADVERSE-ACTION", [m["field"] for m in record["missing_facts"]])

    def test_q2_agricultural_purpose(self):
        record = self.check("FCRA-ADVERSE-NOTICE", "unable_to_determine", self.open_adverse(primary_purpose="agricultural"))
        self.assertNotEqual(record["compliance_result"], "Non-Compliant")
        self.assertEqual(record["determination_status"], "Unable To Determine")

    def test_p3_direct_comparison_without_the_comparison_fact(self):
        case = make(pricing={"method": "direct_comparison"}, risk_based_pricing_notice={"provided": False})
        record = self.check("FCRA-RBP-NOTICE-TIMING", "unable_to_determine", case)
        self.assertEqual(outcomes(record)["FCRA-RBP-REQUIRED"], "unable_to_determine")
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertEqual(record["determination_status"], "Unable To Determine")

    def test_failure_with_a_shown_duty_stays_not_satisfied(self):
        record = self.check("FCRA-ADVERSE-NOTICE", "not_satisfied", denial_case(adverse_action_notice__sent=False))
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_disclosure_timing_with_open_duty(self):
        # A sent adverse action notice may remove the duty, and the adverse action coverage is open.
        case = make(notice_approach="credit_score_disclosure", credit_score_disclosure={"provided": False},
                    action_is_adverse=DROP, action_based_on_consumer_report=DROP,
                    adverse_action_notice={"sent": True, "only_notice_was_risk_based_pricing": False})
        self.check("FCRA-CSD-TIMING", "unable_to_determine", case)

    def test_no_unable_status_with_non_compliant_result(self):
        for case in (self.open_adverse(), self.open_adverse(primary_purpose="agricultural"), good_case()):
            record = evaluate_fcra(case)
            self.assertFalse(record["determination_status"] == "Unable To Determine" and record["compliance_result"] == "Non-Compliant")


class SampleCaseTests(unittest.TestCase):
    """The sample cases of the fixture. The shared loan files get them in a later step."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((Path(__file__).parent / "fixtures" / "regimes" / "fcra.json").read_text(encoding="utf-8"))

    def test_the_failing_case(self):
        record = evaluate_fcra(self.cases["fails"])
        validate_fcra_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        # The first three rules say what applies. They cannot fail.
        self.assertEqual([found.pop(rule_id) for rule_id in
                          ("FCRA-COVERAGE-ADVERSE-ACTION", "FCRA-COVERAGE-RISK-PRICING", "FCRA-RBP-REQUIRED")],
                         ["applies"] * 3)
        self.assertEqual({r: o for r, o in found.items() if o not in ("not_satisfied", "unable_to_determine")}, {})
        self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("fcra", m["field"]).generic], [])
        self.assertEqual([r for r in outcomes(record) if resolve_rule(r).generic], [])
        examiner.render(record, "fcra")  # Raises LimitError when a paragraph does not fit the word limit of the regime.

    def test_the_case_that_is_not_covered(self):
        record = evaluate_fcra(self.cases["not_applicable"])
        validate_fcra_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_the_catalog_names_each_fact_and_fits_each_finding(self):
        # One case with no facts and one with each approach, so that most missing facts occur.
        bare = {"case_id": "FCRA-TEST-2", "review_date": "2026-11-30"}
        open_rules = make(credit_score_disclosure={}, adverse_action_notice={}, third_party={}, affiliate_information={},
                          notice_approach=DROP, risk_based_pricing_notice=DROP, pricing=DROP, cutoff=DROP,
                          consumers=DROP, credit_score_used_in_terms=DROP, action="denied",
                          action_based_on_consumer_report=True)
        for case in (bare, open_rules, disclosure_case(credit_score_disclosure={"notice_type": "credit_score"}),
                     other_case(credit_score_disclosure={"notice_type": "credit_score"}),
                     no_score_case(credit_score_disclosure={"notice_type": "no_score"})):
            record = evaluate_fcra(case)
            self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("fcra", m["field"]).generic], [])
            examiner.render(record, "fcra")


if __name__ == "__main__":
    unittest.main()

class CurrentContinuityFCRATests(unittest.TestCase):
    def test_per_person_purpose_and_notice(self):
        from compliance_mcp.fcra.current import evaluate_current_consumers
        evidence = {'review_at': '2027-03-03T12:00:00Z', 'consummation_at': '2027-03-03T10:00:00Z',
                    'residential_units': 1, 'consumers_complete': True, 'consumers': [
            {'id': 'a', 'subject_type': 'individual_guarantor', 'report_type': 'consumer',
             'purpose': 'credit_transaction', 'purpose_verified': True, 'notice_recipient_id': 'a',
             'score_person_id': 'a', 'notice_verified': True, 'notice_at': '2027-03-03T09:00:00Z'},
            {'id': 'entity', 'subject_type': 'entity', 'report_type': 'commercial'}]}
        result = evaluate_current_consumers(evidence)
        self.assertEqual(result['disposition'], 'evidence_recorded')
        self.assertEqual(result['consumers'][0]['score_notice'], 'recorded_before_consummation')
        self.assertEqual(result['consumers'][1]['scope'], 'outside_consumer_report_scope')
        evidence['consumers'][0]['score_person_id'] = 'other'
        self.assertEqual(evaluate_current_consumers(evidence)['disposition'], 'review')
        evidence['consumers'][0]['purpose_verified'] = False
        self.assertEqual(evaluate_current_consumers(evidence)['consumers'][0]['purpose'], 'review')
        with patch('compliance_common.rdd_continuity.select_setting_with_continuity', return_value=None):
            self.assertEqual(evaluate_current_consumers(evidence)['disposition'], 'review')

    def test_authenticated_person_purpose_and_notice_lineage(self):
        from compliance_mcp.fcra.current import review_authenticated_use
        from test_fcra_current_person_notice import case, notice
        data = case()
        data['consumers'][1]['notice'] = notice('b', 'residential_score')
        purpose = [{'request_ref': 'ref-request', 'person_ref': p['id'], 'purpose': 'credit_transaction', 'verified': True,
                    'source_ref': 'ref-purpose', 'source_version': 'ref-v1', 'report_ref': p['report_ref'],
                    'report_version': p['report_version'], 'verified_at': '2027-03-03T07:00:00Z',
                    'access_at': '2027-03-03T08:00:00Z'} for p in data['consumers']]
        value = {'notice_evidence': data, 'purpose_records': purpose}
        self.assertEqual(review_authenticated_use(value)['disposition'], 'evidence_recorded')
        purpose[0]['request_ref'] = 'ref-other'
        self.assertEqual(review_authenticated_use(value)['people'][0]['purpose'], 'review')
        purpose[0]['request_ref'] = 'ref-request'
        purpose[0]['access_at'] = '2027-03-03T06:00:00Z'
        self.assertEqual(review_authenticated_use(value)['people'][0]['purpose'], 'review')
        self.assertEqual(review_authenticated_use({})['disposition'], 'review')

    def test_authenticated_use_holds_malformed_and_missing_settings(self):
        from compliance_mcp.fcra.current import review_authenticated_use
        from test_fcra_current_person_notice import case
        for bad in ({}, {'notice_evidence': {'consumers': [None]}}, {'notice_evidence': {'consumers': [{'id': 'x'}]}}):
            self.assertEqual(review_authenticated_use(bad)['disposition'], 'review')
        value = {'notice_evidence': case(), 'purpose_records': []}
        with patch('compliance_common.rdd_continuity.select_setting_with_continuity', return_value=None):
            result = review_authenticated_use(value)
            self.assertIn('legal_settings', [item['field'] for item in result['evidence_gap']])
