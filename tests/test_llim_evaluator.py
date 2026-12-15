"""The lending and leasing limit evaluator against specs/regimes/llim.md. A test states the facts and the expected outcome."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from builders.contract import regime_spec
from compliance_common.pack import EvaluatorValidationError
from compliance_common.templates import examiner
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.llim import evaluate_llim, validate_llim_decision_record, validate_llim_rule_pack
from compliance_mcp.llim import rules as llim_rules
from compliance_mcp.llim.adapter import tool_arguments, unavailable
from compliance_mcp.llim.server import server as llim_server
from evaluator_contract import contract_tests, outcomes

SAT, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES, REVIEW = "applies", "review_required"
DROP = object()  # A change with this value removes the fact.


def change(base, **changes):
    value = {**base, **changes}
    return {k: v for k, v in value.items() if v is not DROP}


def loan(**changes):
    base = dict(id="L1", unpaid_balance=400, undisbursed_commitment=100, charged_off_uncollected=0, in_total=True)
    return change(base, **changes)


def interest(**changes):
    return change(dict(id="P1", amount=100, undisbursed_commitment=20, in_total=True), **changes)


def related_loan(**changes):
    """A loan of a related borrower. The borrower is not liable on it."""
    base = dict(id="R1", unpaid_balance=300, undisbursed_commitment=0, charged_off_uncollected=0, borrower_liable=False,
                designated_related=True, in_total=True)
    return change(base, **changes)


def related(*loans, **changes):
    """A related borrower with no attribution condition."""
    base = dict(id="B2", gross_receipts_percent_supplied_by_borrower=0, debt_service_depends_on_borrower_income=False,
                assets_or_operations_commingled=False, borrower_stock_percent=0, borrower_voting_stock_percent=0,
                common_directorate=False, common_management=False, borrower_controls_director_election=False,
                borrower_has_controlling_influence=False, loans=list(loans) or [related_loan()])
    return change(base, **changes)


def case(**changes):
    """A base of 10000 gives a limit of 1500. The total is 600."""
    base = dict(case_id="llim-1", review_date="2026-06-20", loan_date="2026-06-15",
                lender_kind="direct_lender_association", transaction_kind="commitment", borrower_kind="other",
                limit_base_amount=10000, limit_base_as_of_date="2026-05-31", new_amount=100, total_in_file=600,
                borrower_loans=[loan()], purchased_interests=[], related_borrowers=[],
                excess_from_merger_or_acquisition=False)
    return change(base, **changes)


def claim(kind, **changes):
    """A claim on 200 of loan L1 that meets each condition."""
    facts = {
        "us_guaranty": dict(full_faith_and_credit_us_agency_guaranty=True, evidence_guaranty_unenforceable=False,
                            can_demonstrate_guaranty_compliance=True),
        "system_guaranty": dict(guarantor_is_system_institution=True, agreement_under_614_4345=True,
                                reviewing_institution_is_guarantor=False),
        "us_obligations": dict(collateral_kind="us_treasury_bills", current_market_value=200),
        "loan_sale": dict(sold_without_recourse=True, agreement_shares_pro_rata=True),
        "lease_sale": dict(lease_interest_kind="all_lease_payments", sold_without_recourse=True,
                           lease_payments_shared_pro_rata=True),
        "pooler_sale": dict(sold_in_entirety=True, pooler_certified_by_farmer_mac=True,
                            subordinated_interest_purchased_for_title_viii=True),
    }[kind]
    return change(dict(type=kind, loan_id="L1", amount=200, documented_in_loan_file=True, **facts), **changes)


def merger(**changes):
    base = dict(excess_from_merger_or_acquisition=True, merger_or_acquisition_date="2025-06-15",
                extension_or_renewal=True, extension_or_renewal_end_date="2026-06-15",
                advances_in_merger_period=110, advances_prior_year=100,
                advances_second_prior_year=100, advances_third_prior_year=100)
    return change(base, **changes)


def violation(**changes):
    """Identified 90 days before the review date plus one day."""
    base = dict(violation_identified=True, violation_identified_date="2026-03-21", violation_plan_in_loan_file=True,
                violation_plan_date="2026-04-01", violation_plan_has_specific_actions=True)
    return change(base, **changes)


def missing(record):
    return {m["field"] for m in record["missing_facts"]}


def message(record, rule_id):
    return next(result["message"] for result in record["rule_results"] if result["rule_id"] == rule_id)


Contract = contract_tests("llim", evaluate_llim, validate_llim_rule_pack, validate_llim_decision_record, llim_server,
                          case, ["15 percent of the association", "50 percent or more", "25 percent or more",
                                 "110 percent", "within 90 days"])


class RuleTest(unittest.TestCase):
    def check(self, rule_id, expected, facts):
        self.assertEqual(outcomes(evaluate_llim(facts))[rule_id], expected)


class RecordTests(RuleTest):
    def test_a_clean_case_is_compliant_with_each_rule_one_time(self):
        record = evaluate_llim(case(total_in_file=600))
        ids = [r["rule_id"] for r in record["rule_results"]]
        self.assertEqual(len(ids), 19)
        self.assertEqual(len(set(ids)), 19)
        self.assertEqual(record["compliance_result"], "Compliant")
        self.assertEqual(record["final_classification"], "Covered")
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 600)
        self.assertEqual(record["llim_evaluation"]["limit_amount"], 1500)
        self.assertTrue(record["authorities"])

    def test_a_failed_rule_is_non_compliant(self):
        self.assertEqual(evaluate_llim(case(new_amount=2000))["compliance_result"], "Non-Compliant")

    def test_messages_use_the_selected_pack_percent_and_plan_period(self):
        def select_thresholds(*args):
            return {**threshold_record(*args), "limit_percent": 12, "violation_plan_days": 20}

        threshold_record = llim_rules.threshold_record
        facts = case(new_amount=1000, total_in_file=1500,
                     **violation(violation_identified_date="2026-05-01", violation_plan_in_loan_file=False,
                                 violation_plan_date=DROP))
        with patch.object(llim_rules, "threshold_record", side_effect=select_thresholds):
            record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], FAIL)
        self.assertIn("1500 exceeds the 1200 limit (12 percent of the 10000 base)", message(record, "LLIM-LIMIT"))
        self.assertEqual(outcomes(record)["LLIM-VIOLATION-PLAN"], FAIL)
        self.assertIn("20-day deadline of 2026-05-21", message(record, "LLIM-VIOLATION-PLAN"))

    def test_a_loan_outside_the_regime_is_not_applicable(self):
        record = evaluate_llim(case(lender_kind="bank_for_cooperatives"))
        self.assertEqual(list(outcomes(record)), ["LLIM-COVERAGE"])
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_unknown_coverage_gives_the_other_rules_and_no_result(self):
        record = evaluate_llim(case(lender_kind=DROP))
        self.assertEqual(len(record["rule_results"]), 19)
        self.assertEqual(record["compliance_result"], "Unable To Determine")

    def test_unknown_coverage_with_a_failed_rule_is_a_potential_issue(self):
        record = evaluate_llim(case(lender_kind=DROP, new_amount=2000, total_in_file=2500))
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], FAIL)
        self.assertEqual(record["final_classification"], "Unable To Determine")
        self.assertEqual(record["determination_status"], "Unable To Determine")
        self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_unknown_coverage_with_only_a_failed_permission_is_a_potential_issue(self):
        sale = claim("loan_sale", sold_without_recourse=False)
        record = evaluate_llim(case(lender_kind=DROP, exclusion_claims=[sale]))
        found = outcomes(record)
        self.assertEqual(found["LLIM-COVERAGE"], UNKNOWN)
        self.assertEqual(found["LLIM-LIMIT"], SAT)
        self.assertEqual({rule_id for rule_id, outcome in found.items() if outcome == FAIL},
                         {"LLIM-EXCLUSION-LOAN-SALE"})
        self.assertEqual(record["final_classification"], "Unable To Determine")
        self.assertEqual(record["determination_status"], "Unable To Determine")
        self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_a_loan_id_is_used_one_time(self):
        with self.assertRaisesRegex(EvaluatorValidationError, "unique"):
            evaluate_llim(case(borrower_loans=[loan(), loan()]))

    def test_the_adapter_needs_the_case(self):
        self.assertEqual(tool_arguments({"llim_case": case()})[0], {"case": case()})
        arguments, reason = tool_arguments({})
        self.assertIsNone(arguments)
        self.assertEqual(unavailable(reason, {})["compliance_result"], "Unable To Determine")

    def test_a_loan_date_before_the_pack_values_gives_no_limit(self):
        record = evaluate_llim(case(loan_date="2012-06-30", limit_base_as_of_date="2012-05-31"))
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], UNKNOWN)
        self.assertIsNone(record["threshold_record"])
        self.assertIn({"field": "loan_date", "reason": "the pack has no values for the recorded loan date 2012-06-30"},
                      record["missing_facts"])

    def test_the_pack_values_apply_from_the_effective_start(self):
        for loan_date, base_date in (("2012-07-01", "2012-06-30"), ("2020-06-15", "2020-05-31")):
            with self.subTest(loan_date=loan_date):
                record = evaluate_llim(case(loan_date=loan_date, limit_base_as_of_date=base_date))
                self.assertEqual(outcomes(record)["LLIM-LIMIT"], SAT)
                self.assertEqual(record["threshold_record"]["effective_start"], "2012-07-01")
                self.assertEqual(record["llim_evaluation"]["limit_amount"], 1500)
                self.assertNotIn("loan_date", missing(record))


class CoverageTests(RuleTest):
    ID = "LLIM-COVERAGE"

    def test_applies(self):
        for kind in ("commitment", "new_advance", "borrower_substitution", "added_liability", "purchase"):
            self.check(self.ID, APPLIES, case(transaction_kind=kind))
        self.check(self.ID, APPLIES, case(borrower_kind="system_association_or_other_financing_institution",
                                          borrower_complies_with_system_borrower_criteria=False))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case(lender_kind="other"))
        self.check(self.ID, NA, case(transaction_kind="none_of_these", lender_kind=DROP))
        self.check(self.ID, NA, case(borrower_kind="system_association_or_other_financing_institution",
                                     borrower_complies_with_system_borrower_criteria=True))

    def test_unable_to_determine(self):
        for name in ("lender_kind", "transaction_kind", "borrower_kind"):
            self.check(self.ID, UNKNOWN, case(**{name: DROP}))
        self.check(self.ID, UNKNOWN, case(borrower_kind="system_association_or_other_financing_institution"))


class LimitBaseTests(RuleTest):
    ID = "LLIM-LIMIT-BASE"

    def test_satisfied(self):
        self.check(self.ID, SAT, case())
        self.check(self.ID, SAT, case(loan_date="2026-03-01", limit_base_as_of_date="2026-02-28"))

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, case(limit_base_as_of_date="2026-04-30"))
        self.check(self.ID, FAIL, case(limit_base_as_of_date="2026-06-14"))

    def test_unable_to_determine(self):
        for name in ("limit_base_amount", "limit_base_as_of_date", "loan_date"):
            self.check(self.ID, UNKNOWN, case(**{name: DROP}))


class TotalInclusionTests(RuleTest):
    ID = "LLIM-TOTAL-INCLUSIONS"

    def test_satisfied(self):
        self.check(self.ID, SAT, case(total_in_file=600))
        charged = loan(charged_off_uncollected=50, charged_off_not_legally_collectible=50)
        self.check(self.ID, SAT, case(total_in_file=600, borrower_loans=[charged]))

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, case(total_in_file=599))
        self.check(self.ID, FAIL, case(borrower_loans=[loan(in_total=False)]))
        self.check(self.ID, FAIL, case(total_in_file=600, borrower_loans=[loan(charged_off_uncollected=50)]))

    def test_only_the_collectible_part_of_a_charge_off_counts(self):
        charged = loan(charged_off_uncollected=50, charged_off_not_legally_collectible=20)
        facts = case(total_in_file=630, borrower_loans=[charged])
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)[self.ID], SAT)
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 630)
        self.check(self.ID, FAIL, change(facts, total_in_file=629))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(borrower_loans=DROP))
        self.check(self.ID, UNKNOWN, case(borrower_loans=[loan(undisbursed_commitment=DROP)]))
        self.check(self.ID, UNKNOWN, case(borrower_loans=[loan(in_total=DROP)]))
        self.check(self.ID, UNKNOWN, case(total_in_file=DROP))
        self.check(self.ID, UNKNOWN, case(new_amount=DROP))

    def test_a_shortfall_that_depends_on_an_unresolved_guaranty(self):
        unproven = claim("us_guaranty", documented_in_loan_file=DROP)
        record = evaluate_llim(case(total_in_file=400, exclusion_claims=[unproven]))
        self.assertEqual(outcomes(record)["LLIM-EXCLUSION-US-GUARANTY"], UNKNOWN)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], SAT)
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.check(self.ID, FAIL, case(total_in_file=399, exclusion_claims=[unproven]))

    def test_an_omitted_loan_that_may_be_fully_excluded(self):
        sale = claim("loan_sale", amount=500, sold_without_recourse=DROP)
        facts = case(total_in_file=100, borrower_loans=[loan(in_total=False)], exclusion_claims=[sale])
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)["LLIM-EXCLUSION-LOAN-SALE"], UNKNOWN)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertEqual(record["compliance_result"], "Potential Issue")
        partial = change(sale, amount=499)
        self.check(self.ID, FAIL, change(facts, total_in_file=600, exclusion_claims=[partial]))


class PurchasedInterestTests(RuleTest):
    ID = "LLIM-PURCHASED-INTERESTS"

    def test_satisfied(self):
        self.check(self.ID, SAT, case(total_in_file=720, purchased_interests=[interest()]))

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, case(total_in_file=719, purchased_interests=[interest()]))
        self.check(self.ID, FAIL, case(total_in_file=720, purchased_interests=[interest(in_total=False)]))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())

    def test_the_new_amount_holds_the_interest_bought_in_this_transaction(self):
        record = evaluate_llim(case(transaction_kind="purchase"))
        self.assertEqual(outcomes(record)[self.ID], NA)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], SAT)
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 600)
        self.assertNotIn("purchased_interests", missing(record))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(purchased_interests=DROP))
        self.check(self.ID, UNKNOWN, case(total_in_file=620, purchased_interests=[interest(amount=DROP)]))
        self.check(self.ID, UNKNOWN, case(transaction_kind="purchase", purchased_interests=DROP))

    def test_a_shortfall_that_depends_on_an_exclusion_on_a_purchased_interest(self):
        sale = claim("loan_sale", loan_id="P1", amount=120, sold_without_recourse=DROP)
        self.check(self.ID, UNKNOWN, case(purchased_interests=[interest()], exclusion_claims=[sale]))

    def test_a_purchased_interest_exclusion_is_capped_at_the_interest_amount(self):
        for claimed, excluded, total in ((50, 50, 670), (200, 120, 600)):
            with self.subTest(claimed=claimed):
                sale = claim("loan_sale", loan_id="P1", amount=claimed)
                record = evaluate_llim(case(total_in_file=total, purchased_interests=[interest()],
                                            exclusion_claims=[sale]))
                self.assertEqual(outcomes(record)["LLIM-EXCLUSION-LOAN-SALE"], SAT)
                self.assertEqual(outcomes(record)[self.ID], SAT)
                self.assertEqual(record["llim_evaluation"]["recorded_total"], total)
                self.assertEqual(record["llim_evaluation"]["excluded_amount"], excluded)


class LiabilityTests(RuleTest):
    ID = "LLIM-ATTRIBUTION-LIABILITY"

    def liable(self, **changes):
        return case(related_borrowers=[related(related_loan(borrower_liable=True, liability_amount=100, **changes))])

    def test_applies_and_attributes_the_liability_only(self):
        self.check(self.ID, APPLIES, self.liable())
        self.assertEqual(evaluate_llim(self.liable())["llim_evaluation"]["recorded_total"], 700)

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(related_borrowers=[related()]))
        self.check(self.ID, NA, self.liable(liability_kind="guarantee", abundance_of_caution_claimed=True,
                                            guarantee_analysis_in_file=True,
                                            loan_supports_decision_without_guarantee=True))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(related_borrowers=DROP))
        self.check(self.ID, UNKNOWN, case(related_borrowers=[related(related_loan(borrower_liable=DROP))]))
        self.check(self.ID, UNKNOWN, case(related_borrowers=[related(loans=DROP)]))


class AbundanceOfCautionTests(RuleTest):
    ID = "LLIM-ABUNDANCE-OF-CAUTION"

    def claimed(self, **facts):
        entry = change(related_loan(borrower_liable=True, liability_kind="guarantee", liability_amount=100,
                                    abundance_of_caution_claimed=True), **facts)
        return case(related_borrowers=[related(entry)])

    def test_satisfied(self):
        facts = self.claimed(guarantee_analysis_in_file=True, loan_supports_decision_without_guarantee=True)
        self.check(self.ID, SAT, facts)
        self.assertEqual(evaluate_llim(facts)["llim_evaluation"]["recorded_total"], 600)

    def test_not_satisfied_keeps_the_amount(self):
        for facts in (self.claimed(guarantee_analysis_in_file=False),
                      self.claimed(loan_supports_decision_without_guarantee=False)):
            self.check(self.ID, FAIL, facts)
            self.assertEqual(evaluate_llim(facts)["llim_evaluation"]["recorded_total"], 700)

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(related_borrowers=[related()]))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, self.claimed())
        self.check(self.ID, UNKNOWN, self.claimed(guarantee_analysis_in_file=True))

    def test_a_non_guarantee_or_an_unrecorded_kind_keeps_the_liability(self):
        for kind, expected in (("other", FAIL), (DROP, UNKNOWN)):
            with self.subTest(expected=expected):
                facts = self.claimed(liability_kind=kind, guarantee_analysis_in_file=True,
                                     loan_supports_decision_without_guarantee=True)
                record = evaluate_llim(facts)
                self.assertEqual(outcomes(record)[self.ID], expected)
                self.assertEqual(outcomes(record)[LiabilityTests.ID], APPLIES)
                self.assertEqual(record["llim_evaluation"]["recorded_total"], 700)
                self.assertEqual("liability_kind" in missing(record), kind is DROP)


class InterdependenceTests(RuleTest):
    ID = "LLIM-ATTRIBUTION-INTERDEPENDENCE"

    def facts(self, **changes):
        return case(related_borrowers=[related(**changes)])

    def test_applies(self):
        supplier = self.facts(gross_receipts_percent_supplied_by_borrower=50,
                              debt_service_depends_on_borrower_income=True)
        self.check(self.ID, APPLIES, supplier)
        self.check(self.ID, APPLIES, self.facts(assets_or_operations_commingled=True))
        self.assertEqual(evaluate_llim(supplier)["llim_evaluation"]["recorded_total"], 900)

    def test_does_not_apply(self):
        self.check(self.ID, NA, self.facts(gross_receipts_percent_supplied_by_borrower=49.9,
                                           debt_service_depends_on_borrower_income=True))
        self.check(self.ID, NA, self.facts(gross_receipts_percent_supplied_by_borrower=90))
        self.check(self.ID, NA, case())

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(related_borrowers=DROP))
        self.check(self.ID, UNKNOWN, self.facts(assets_or_operations_commingled=DROP))
        self.check(self.ID, UNKNOWN, self.facts(gross_receipts_percent_supplied_by_borrower=DROP,
                                                debt_service_depends_on_borrower_income=True))


class ControlTests(RuleTest):
    ID = "LLIM-ATTRIBUTION-CONTROL"

    def facts(self, **changes):
        return case(related_borrowers=[related(**changes)])

    def test_applies(self):
        self.check(self.ID, APPLIES, self.facts(borrower_stock_percent=50))
        for name in ("common_directorate", "common_management", "borrower_controls_director_election",
                     "borrower_has_controlling_influence"):
            self.check(self.ID, APPLIES, self.facts(borrower_voting_stock_percent=25, **{name: True}))

    def test_does_not_apply(self):
        self.check(self.ID, NA, self.facts(borrower_stock_percent=49, borrower_voting_stock_percent=24,
                                           common_management=True))
        self.check(self.ID, NA, self.facts(borrower_voting_stock_percent=40))
        self.check(self.ID, NA, case())

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(related_borrowers=DROP))
        self.check(self.ID, UNKNOWN, self.facts(borrower_stock_percent=DROP))
        self.check(self.ID, UNKNOWN, self.facts(borrower_voting_stock_percent=30, common_directorate=DROP))


class DesignationTests(RuleTest):
    ID = "LLIM-RELATED-DESIGNATION"

    def facts(self, total=900, **changes):
        entry = related(related_loan(**changes), borrower_stock_percent=60)
        return case(total_in_file=total, related_borrowers=[entry])

    def test_satisfied(self):
        self.check(self.ID, SAT, self.facts())

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, self.facts(designated_related=False))
        self.check(self.ID, FAIL, self.facts(in_total=False))
        self.check(self.ID, FAIL, self.facts(total=899))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(related_borrowers=[related()]))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, self.facts(designated_related=DROP))
        self.check(self.ID, UNKNOWN, self.facts(unpaid_balance=DROP))
        self.check(self.ID, UNKNOWN, case(related_borrowers=DROP))

    def test_unrecorded_liability_amount_blocks_the_designation(self):
        facts = case(related_borrowers=[related(related_loan(borrower_liable=True))])
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)["LLIM-ATTRIBUTION-LIABILITY"], APPLIES)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn({"field": "liability_amount", "reason": f"needed for {self.ID}"}, record["missing_facts"])

    def test_a_shortfall_that_depends_on_an_exclusion_on_an_attributed_loan(self):
        sale = claim("loan_sale", loan_id="R1", sold_without_recourse=DROP)
        facts = change(self.facts(total=700), exclusion_claims=[sale])
        self.check(self.ID, UNKNOWN, facts)
        self.check(self.ID, FAIL, change(facts, total_in_file=699))

    def test_exclusion_reduces_the_loan_before_the_liability_cap(self):
        # P51: 600 of own loans and new credit plus 100 of attributed liability.
        borrower = related(related_loan(unpaid_balance=400, borrower_liable=True, liability_amount=250))
        for excluded, total in ((300, 700), (100, 850)):
            with self.subTest(excluded=excluded):
                sale = claim("loan_sale", loan_id="R1", amount=excluded)
                facts = case(total_in_file=total, related_borrowers=[borrower], exclusion_claims=[sale])
                record = evaluate_llim(facts)
                found = outcomes(record)
                self.assertEqual(found["LLIM-EXCLUSION-LOAN-SALE"], SAT)
                self.assertEqual(found["LLIM-ATTRIBUTION-LIABILITY"], APPLIES)
                self.assertEqual(found[self.ID], SAT)
                self.assertEqual(record["llim_evaluation"]["recorded_total"], total)
                self.check(self.ID, FAIL, change(facts, total_in_file=total - 1))

    def test_attribution_applies_when_any_related_borrower_qualifies(self):
        # P52: a recorded condition takes precedence over an unrecorded condition.
        uncertain = related(related_loan(borrower_liable=DROP), related_loan(id="R2"),
                            assets_or_operations_commingled=DROP, borrower_stock_percent=DROP)
        attributed = related(related_loan(id="R3", borrower_liable=True, liability_amount=200), id="B3",
                             assets_or_operations_commingled=True, borrower_stock_percent=60)
        rule_ids = ("LLIM-ATTRIBUTION-LIABILITY", "LLIM-ATTRIBUTION-INTERDEPENDENCE", "LLIM-ATTRIBUTION-CONTROL")
        without_attributed = outcomes(evaluate_llim(case(related_borrowers=[uncertain])))
        record = evaluate_llim(case(total_in_file=900, related_borrowers=[uncertain, attributed]))
        with_attributed = outcomes(record)
        self.assertEqual(len(record["rule_results"]), len(with_attributed))
        for rule_id in rule_ids:
            with self.subTest(rule_id=rule_id):
                self.assertEqual(without_attributed[rule_id], UNKNOWN)
                self.assertEqual(with_attributed[rule_id], APPLIES)

    def test_a_recorded_designation_failure_takes_precedence_over_a_missing_designation(self):
        # P52: each attributed loan needs its own designation.
        other = related(related_loan(id="R3"), id="B3", borrower_stock_percent=60)
        for first, second, expected in ((DROP, False, FAIL), (DROP, True, UNKNOWN), (True, True, SAT)):
            with self.subTest(expected=expected):
                borrower = related(related_loan(designated_related=first),
                                   related_loan(id="R2", designated_related=second), borrower_stock_percent=60)
                facts = case(total_in_file=1500, related_borrowers=[borrower, other])
                self.check(self.ID, expected, facts)


class ExclusionTests:
    """The shared tests of the six exclusion rules. `FAILS` and `UNRECORDED` are changes of the claim."""

    def facts(self, **changes):
        return case(exclusion_claims=[claim(self.KIND, **changes)])

    def total(self, facts):
        return evaluate_llim(facts)["llim_evaluation"]["recorded_total"]

    def test_satisfied_subtracts_the_claimed_portion(self):
        self.check(self.ID, SAT, self.facts())
        self.assertEqual(self.total(self.facts()), 400)

    def test_not_satisfied_subtracts_nothing(self):
        for changes in [*self.FAILS, dict(documented_in_loan_file=False)]:
            with self.subTest(changes=changes):
                self.check(self.ID, FAIL, self.facts(**changes))
                self.assertEqual(self.total(self.facts(**changes)), 600)

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(exclusion_claims=[]))

    def test_unable_to_determine_subtracts_nothing(self):
        for name in [*self.UNRECORDED, "documented_in_loan_file", "amount", "loan_id"]:
            with self.subTest(name=name):
                self.check(self.ID, UNKNOWN, self.facts(**{name: DROP}))
                self.assertEqual(self.total(self.facts(**{name: DROP})), 600)


class UsGuarantyTests(ExclusionTests, RuleTest):
    ID, KIND = "LLIM-EXCLUSION-US-GUARANTY", "us_guaranty"
    FAILS = [dict(full_faith_and_credit_us_agency_guaranty=False), dict(evidence_guaranty_unenforceable=True),
             dict(can_demonstrate_guaranty_compliance=False)]
    UNRECORDED = ["full_faith_and_credit_us_agency_guaranty", "evidence_guaranty_unenforceable",
                  "can_demonstrate_guaranty_compliance"]


class SystemGuarantyTests(ExclusionTests, RuleTest):
    ID, KIND = "LLIM-EXCLUSION-SYSTEM-GUARANTY", "system_guaranty"
    FAILS = [dict(guarantor_is_system_institution=False), dict(agreement_under_614_4345=False),
             dict(reviewing_institution_is_guarantor=True)]
    UNRECORDED = ["guarantor_is_system_institution", "agreement_under_614_4345", "reviewing_institution_is_guarantor"]


class UsObligationTests(ExclusionTests, RuleTest):
    ID, KIND = "LLIM-EXCLUSION-US-OBLIGATIONS", "us_obligations"
    FAILS = [dict(collateral_kind="other"), dict(current_market_value=199)]
    UNRECORDED = ["collateral_kind", "current_market_value"]


class LoanSaleTests(ExclusionTests, RuleTest):
    ID, KIND = "LLIM-EXCLUSION-LOAN-SALE", "loan_sale"
    FAILS = [dict(sold_without_recourse=False), dict(agreement_shares_pro_rata=False)]
    UNRECORDED = ["sold_without_recourse", "agreement_shares_pro_rata"]

    def test_a_failed_claim_takes_precedence_over_an_unresolved_claim(self):
        # P52: each claim changes only the amount of its own item.
        permitted = claim("loan_sale", loan_id="new", amount=50)
        unresolved = claim("loan_sale", loan_id="P1", amount=40, sold_without_recourse=DROP)
        failed = claim("loan_sale", loan_id="R1", amount=70, sold_without_recourse=False)
        borrower = related(borrower_stock_percent=60)
        for claims, expected in (([permitted, unresolved], UNKNOWN), ([permitted, unresolved, failed], FAIL)):
            with self.subTest(expected=expected):
                record = evaluate_llim(case(total_in_file=970, purchased_interests=[interest()],
                                            related_borrowers=[borrower], exclusion_claims=claims))
                self.assertEqual(outcomes(record)[self.ID], expected)
                self.assertEqual(record["llim_evaluation"]["recorded_total"], 970)
                self.assertEqual(record["llim_evaluation"]["recorded_total_less_unproven_exclusions"], 930)


class LeaseSaleTests(ExclusionTests, RuleTest):
    ID, KIND = "LLIM-EXCLUSION-LEASE-SALE", "lease_sale"
    FAILS = [dict(lease_interest_kind="other"), dict(sold_without_recourse=False),
             dict(lease_payments_shared_pro_rata=False)]
    UNRECORDED = ["lease_interest_kind", "sold_without_recourse", "lease_payments_shared_pro_rata"]


class PoolerSaleTests(ExclusionTests, RuleTest):
    ID, KIND = "LLIM-EXCLUSION-POOLER-SALE", "pooler_sale"
    FAILS = [dict(sold_in_entirety=False), dict(pooler_certified_by_farmer_mac=False),
             dict(subordinated_interest_purchased_for_title_viii=False)]
    UNRECORDED = ["sold_in_entirety", "pooler_certified_by_farmer_mac",
                  "subordinated_interest_purchased_for_title_viii"]


class PermissionResultTests(RuleTest):
    def test_exclusion_messages_name_the_failed_conditions(self):
        for kind, changes, reason in (
            ("us_guaranty", {"evidence_guaranty_unenforceable": True}, "is unenforceable"),
            ("system_guaranty", {"reviewing_institution_is_guarantor": True}, "reviewing institution is the guarantor"),
            ("us_obligations", {"current_market_value": 150}, "market value of 150 is below the claimed amount of 200"),
            ("loan_sale", {"sold_without_recourse": False}, "loan sale has recourse"),
            ("lease_sale", {"lease_payments_shared_pro_rata": False}, "lease payments are not shared pro rata"),
            ("pooler_sale", {"pooler_certified_by_farmer_mac": False}, "pooler lacks Farmer Mac certification"),
        ):
            with self.subTest(kind=kind):
                rule_id = "LLIM-EXCLUSION-" + kind.upper().replace("_", "-")
                record = evaluate_llim(case(exclusion_claims=[claim(kind, **changes)]))
                self.assertEqual(outcomes(record)[rule_id], FAIL)
                self.assertIn(reason, message(record, rule_id))

    def test_failed_exclusion_with_the_amount_in_the_total_is_a_potential_issue(self):
        # P7 and P8: the exclusion fails, but the file includes the amount.
        for rule_id, exclusion in (
            (UsGuarantyTests.ID, claim("us_guaranty", can_demonstrate_guaranty_compliance=False)),
            (LoanSaleTests.ID, claim("loan_sale", sold_without_recourse=False)),
        ):
            with self.subTest(rule_id=rule_id):
                facts = case(exclusion_claims=[exclusion])
                record = evaluate_llim(facts)
                self.assertEqual(outcomes(record)[rule_id], FAIL)
                self.assertEqual(outcomes(record)["LLIM-TOTAL-INCLUSIONS"], SAT)
                self.assertEqual(outcomes(record)["LLIM-LIMIT"], SAT)
                self.assertEqual(record["compliance_result"], "Potential Issue")

                omitted = evaluate_llim(change(facts, total_in_file=400))
                self.assertEqual(outcomes(omitted)["LLIM-TOTAL-INCLUSIONS"], FAIL)
                self.assertEqual(omitted["compliance_result"], "Non-Compliant")

    def test_failed_abundance_of_caution_claim_is_a_potential_issue(self):
        guaranteed = related_loan(borrower_liable=True, liability_kind="guarantee", liability_amount=300,
                                  abundance_of_caution_claimed=True,
                                  guarantee_analysis_in_file=False, loan_supports_decision_without_guarantee=True)
        record = evaluate_llim(case(total_in_file=900, related_borrowers=[related(guaranteed)]))
        self.assertEqual(outcomes(record)["LLIM-ABUNDANCE-OF-CAUTION"], FAIL)
        self.assertEqual(outcomes(record)["LLIM-RELATED-DESIGNATION"], SAT)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], SAT)
        self.assertEqual(record["compliance_result"], "Potential Issue")


class LimitTests(RuleTest):
    ID = "LLIM-LIMIT"

    def test_satisfied_includes_a_total_equal_to_the_limit(self):
        self.check(self.ID, SAT, case(new_amount=1000))

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, case(new_amount=1000.01))
        # The recorded amounts alone are over the limit, so a missing list cannot help.
        self.check(self.ID, FAIL, case(new_amount=2000, related_borrowers=DROP))

    def test_a_file_total_above_the_gross_recorded_total_is_a_conflict(self):
        record = evaluate_llim(case(total_in_file=5000))
        self.assertEqual(outcomes(record)["LLIM-TOTAL-INCLUSIONS"], UNKNOWN)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn("total_in_file", missing(record))
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.check(self.ID, FAIL, case(total_in_file=5000, new_amount=1000.01))

    def test_a_file_total_can_equal_the_gross_total_when_an_exclusion_applies(self):
        sale = claim("loan_sale", loan_id="R1")
        attributed = related(related_loan(), borrower_stock_percent=60)
        record = evaluate_llim(case(total_in_file=900, related_borrowers=[attributed], exclusion_claims=[sale]))
        self.assertEqual(outcomes(record)["LLIM-TOTAL-INCLUSIONS"], SAT)
        self.assertEqual(outcomes(record)[self.ID], SAT)
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 700)

    def test_review_required(self):
        self.check(self.ID, REVIEW, case(new_amount=2000, **merger()))
        record = evaluate_llim(case(new_amount=2000, **merger()))
        self.assertEqual(record["determination_status"], "Review Required")

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(limit_base_amount=DROP))
        for name in ("new_amount", "borrower_loans", "purchased_interests", "related_borrowers"):
            self.check(self.ID, UNKNOWN, case(**{name: DROP}))
        unproven = claim("us_guaranty", documented_in_loan_file=DROP)
        self.check(self.ID, UNKNOWN, case(new_amount=1100, exclusion_claims=[unproven]))
        control_unknown = related(related_loan(unpaid_balance=2000), borrower_stock_percent=DROP)
        self.check(self.ID, UNKNOWN, case(related_borrowers=[control_unknown]))
        unmeasured = related(related_loan(unpaid_balance=2000, borrower_liable=True))
        self.check(self.ID, UNKNOWN, case(related_borrowers=[unmeasured]))
        self.assertIn("liability_amount", missing(evaluate_llim(case(related_borrowers=[unmeasured]))))

    def test_the_wrong_base_date_has_a_reason(self):
        record = evaluate_llim(case(limit_base_as_of_date="2026-04-30"))
        self.assertEqual(outcomes(record)["LLIM-LIMIT-BASE"], FAIL)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn({
            "field": "limit_base_as_of_date",
            "reason": "the recorded base date 2026-04-30 is not the last day of the month before the loan date",
        }, record["missing_facts"])

    def test_only_a_fact_that_can_raise_the_total_blocks_satisfied(self):
        small = related(related_loan(), borrower_stock_percent=DROP)
        self.check(self.ID, UNKNOWN, case(related_borrowers=[small]))
        self.check(self.ID, SAT, case(related_borrowers=[related(related_loan(unpaid_balance=DROP))]))

    def test_unrecorded_related_loans_block_the_limit(self):
        facts = case(related_borrowers=[related(loans=DROP)])
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertFalse(record["llim_evaluation"]["all_amounts_recorded"])
        self.assertIn("loans", missing(record))
        self.check(self.ID, SAT, case(related_borrowers=[related(loans=[])]))
        self.check(self.ID, FAIL, change(facts, new_amount=2000))

    def test_claims_on_one_loan_do_not_add(self):
        claims = [claim("us_guaranty"), claim("loan_sale")]
        record = evaluate_llim(case(exclusion_claims=claims))
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 400)
        self.assertEqual(outcomes(record)[self.ID], SAT)

    def test_claims_that_can_change_the_limit_need_evidence_of_separate_portions(self):
        # P50: a guaranty and a sale each cover 400 of a 2000 loan.
        guaranty = claim("us_guaranty", loan_id="new", amount=400)
        sale = claim("loan_sale", loan_id="new", amount=400)
        facts = case(new_amount=2000, borrower_loans=[], total_in_file=1200, exclusion_claims=[guaranty, sale])
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)[UsGuarantyTests.ID], SAT)
        self.assertEqual(outcomes(record)[LoanSaleTests.ID], SAT)
        self.assertEqual(outcomes(record)["LLIM-TOTAL-INCLUSIONS"], UNKNOWN)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 1600)
        self.assertEqual(record["compliance_result"], "Potential Issue")

        separate = evaluate_llim(change(facts, exclusion_claims=[guaranty, change(sale, separate_portion=True)]))
        self.assertEqual(outcomes(separate)["LLIM-TOTAL-INCLUSIONS"], SAT)
        self.assertEqual(outcomes(separate)[self.ID], SAT)
        self.assertEqual(separate["llim_evaluation"]["recorded_total"], 1200)
        self.assertEqual(separate["compliance_result"], "Compliant")

        self.check(self.ID, FAIL, change(facts, limit_base_amount=7000))
        self.check(self.ID, UNKNOWN, change(facts, **merger()))

    def test_separate_claims_on_an_attributed_loan_are_capped_at_the_loan_amount(self):
        guaranteed = related(related_loan(), borrower_stock_percent=60)
        claims = [claim("us_guaranty", loan_id="R1"), claim("loan_sale", loan_id="R1", separate_portion=True)]
        facts = case(related_borrowers=[guaranteed], exclusion_claims=claims)
        record = evaluate_llim(facts)
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 600)
        self.assertEqual(record["llim_evaluation"]["excluded_amount"], 300)
        self.assertEqual(outcomes(record)["LLIM-RELATED-DESIGNATION"], SAT)


class MergerAdvanceTests(RuleTest):
    ID = "LLIM-MERGER-ADVANCE"

    def test_satisfied(self):
        self.check(self.ID, SAT, case(new_amount=2000, **merger()))
        self.check(self.ID, SAT, case(new_amount=2000,
                                     **merger(advances_second_prior_year=DROP, advances_third_prior_year=DROP)))
        self.check(self.ID, SAT, case(new_amount=2000,
                                     **merger(advances_in_merger_period=220, advances_second_prior_year=200,
                                              advances_third_prior_year=300)))

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, case(new_amount=2000, **merger(advances_in_merger_period=111)))
        self.check(self.ID, FAIL, case(new_amount=2000, **merger(extension_or_renewal=False)))
        self.check(self.ID, FAIL, case(new_amount=2000, **merger(merger_or_acquisition_date="2025-06-14",
                                                                extension_or_renewal_end_date=DROP)))

        record = evaluate_llim(case(new_amount=2000, total_in_file=2500, **merger(extension_or_renewal=False)))
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], FAIL)
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_excess_advance_message_names_the_merger_date_and_cap(self):
        record = evaluate_llim(case(new_amount=2000, total_in_file=2500, **merger(advances_in_merger_period=111)))
        self.assertIn("Advances of 111 after the 2025-06-15 merger or acquisition exceed the cap of 110",
                      message(record, self.ID))

    def test_an_extension_ending_after_the_anniversary_does_not_qualify(self):
        facts = case(loan_date="2026-05-15", limit_base_as_of_date="2026-04-30", new_amount=2000,
                     total_in_file=2500, **merger(extension_or_renewal_end_date="2026-06-16"),
                     **violation(violation_plan_in_loan_file=False))
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)[self.ID], FAIL)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], FAIL)
        self.assertEqual(outcomes(record)["LLIM-VIOLATION-PLAN"], FAIL)
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_the_merger_period_after_february_29_ends_on_february_28(self):
        # P40 and P40b: the advance and the extension end on either side of the cutoff.
        dates = (("2025-02-28", "2025-01-31", SAT, REVIEW), ("2025-03-01", "2025-02-28", FAIL, FAIL))
        for loan_date, base_date, permission, limit in dates:
            with self.subTest(loan_date=loan_date):
                facts = case(review_date="2025-03-02", loan_date=loan_date, limit_base_as_of_date=base_date,
                             transaction_kind="new_advance", new_amount=100, total_in_file=1700,
                             borrower_loans=[loan(unpaid_balance=1500)],
                             **merger(merger_or_acquisition_date="2024-02-29", extension_or_renewal_end_date=loan_date))
                found = outcomes(evaluate_llim(facts))
                self.assertEqual(found[self.ID], permission)
                self.assertEqual(found["LLIM-LIMIT"], limit)

    def test_an_unrecorded_end_date_prevents_the_permission(self):
        facts = case(new_amount=2000, total_in_file=2500, **merger(extension_or_renewal_end_date=DROP))
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], FAIL)
        self.assertIn("extension_or_renewal_end_date", missing(record))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(new_amount=2000))

    def test_claimed_merger_excess_conflicts_with_a_total_within_the_limit(self):
        # P21: the recorded total is 600 against a limit of 1500.
        record = evaluate_llim(case(**merger(extension_or_renewal=False)))
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], SAT)
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertNotIn("excess_from_merger_or_acquisition", missing(record))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(excess_from_merger_or_acquisition=DROP))
        for name in ("merger_or_acquisition_date", "extension_or_renewal", "advances_in_merger_period",
                     "advances_prior_year"):
            with self.subTest(name=name):
                self.check(self.ID, UNKNOWN, case(new_amount=2000,
                                                  **merger(advances_second_prior_year=DROP, **{name: DROP})))
        self.check(self.ID, UNKNOWN, case(new_amount=2000, **merger(merger_or_acquisition_date="2026-07-01")))


class TransitionCommitmentTests(RuleTest):
    ID = "LLIM-TRANSITION-COMMITMENT"

    def facts(self, **changes):
        return change(case(transaction_kind="new_advance", new_amount=1100, total_in_file=1600,
                           commitment_date="2012-06-30", commitment_amount=2000, commitment_funded_amount=2000,
                           commitment_within_limit_when_made=True, commitment_terms_unchanged=True), **changes)

    def test_an_advance_within_the_legal_commitment_requires_review(self):
        record = evaluate_llim(self.facts())
        found = outcomes(record)
        self.assertEqual(found[self.ID], SAT)
        self.assertEqual(found["LLIM-LIMIT"], REVIEW)
        self.assertEqual(found["LLIM-VIOLATION-PLAN"], NA)
        self.assertEqual(record["llim_evaluation"]["recorded_total"], 1600)
        self.assertEqual(record["llim_evaluation"]["excluded_amount"], 0)
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertEqual(record["determination_status"], "Review Required")

    def test_transition_review_messages_name_the_recorded_amounts_and_permission(self):
        record = evaluate_llim(self.facts(commitment_amount=2100))
        self.assertIn("2012-06-30 commitment for 2100 has 2000 funded", message(record, self.ID))
        self.assertIn("1600 exceeds the 1500 limit and needs review under LLIM-TRANSITION-COMMITMENT",
                      message(record, "LLIM-LIMIT"))

    def test_a_recorded_violation_still_needs_a_plan(self):
        record = evaluate_llim(self.facts(**violation(violation_plan_in_loan_file=False)))
        found = outcomes(record)
        self.assertEqual(found[self.ID], SAT)
        self.assertEqual(found["LLIM-LIMIT"], REVIEW)
        self.assertEqual(found["LLIM-VIOLATION-PLAN"], FAIL)
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_the_permission_does_not_apply_without_an_earlier_commitment_for_an_advance(self):
        for changes in ({"commitment_date": DROP}, {"commitment_date": "2012-07-01"},
                        {"transaction_kind": "commitment"}):
            with self.subTest(changes=changes):
                found = outcomes(evaluate_llim(self.facts(**changes)))
                self.assertEqual(found[self.ID], NA)
                self.assertEqual(found["LLIM-LIMIT"], FAIL)

    def test_the_permission_does_not_apply_at_the_limit(self):
        found = outcomes(evaluate_llim(self.facts(new_amount=1000, total_in_file=1500)))
        self.assertEqual(found[self.ID], NA)
        self.assertEqual(found["LLIM-LIMIT"], SAT)

    def test_a_missing_fact_blocks_the_permission_and_the_limit_result(self):
        for field in ("commitment_amount", "commitment_funded_amount", "commitment_within_limit_when_made",
                      "commitment_terms_unchanged"):
            with self.subTest(field=field):
                record = evaluate_llim(self.facts(**{field: DROP}))
                found = outcomes(record)
                self.assertEqual(found[self.ID], UNKNOWN)
                self.assertEqual(found["LLIM-LIMIT"], UNKNOWN)
                self.assertIn(field, missing(record))

    def test_a_failed_condition_blocks_the_permission(self):
        for changes in ({"commitment_funded_amount": 2001, "commitment_terms_unchanged": DROP},
                        {"commitment_within_limit_when_made": False}, {"commitment_terms_unchanged": False}):
            with self.subTest(changes=changes):
                found = outcomes(evaluate_llim(self.facts(**changes)))
                self.assertEqual(found[self.ID], FAIL)
                self.assertEqual(found["LLIM-LIMIT"], FAIL)

    def test_a_commitment_after_the_loan_date_conflicts_with_the_claim(self):
        record = evaluate_llim(self.facts(loan_date="2012-06-29", limit_base_as_of_date="2012-05-31"))
        found = outcomes(record)
        self.assertEqual(found[self.ID], UNKNOWN)
        self.assertEqual(found["LLIM-LIMIT"], UNKNOWN)
        self.assertNotIn("commitment_date", missing(record))

    def test_a_failed_transition_permission_does_not_override_a_merger_permission(self):
        record = evaluate_llim(self.facts(commitment_funded_amount=2001, **merger()))
        found = outcomes(record)
        self.assertEqual([rule_id for rule_id, outcome in found.items() if outcome == FAIL], [self.ID])
        self.assertEqual(found["LLIM-MERGER-ADVANCE"], SAT)
        self.assertEqual(found["LLIM-LIMIT"], REVIEW)
        self.assertEqual(record["compliance_result"], "Potential Issue")


class ViolationPlanTests(RuleTest):
    ID = "LLIM-VIOLATION-PLAN"

    def facts(self, **changes):
        return case(new_amount=2000, **violation(**changes))

    def test_a_transaction_that_makes_no_loan_still_checks_a_recorded_violation(self):
        for filed, outcome, compliance in (
            (False, FAIL, "Non-Compliant"),
            (DROP, UNKNOWN, "Potential Issue"),
            (True, SAT, "Compliant"),
        ):
            with self.subTest(filed=filed):
                facts = case(transaction_kind="none_of_these", **violation(
                    violation_identified_date="2026-01-01",
                    violation_plan_in_loan_file=filed,
                    violation_plan_date="2026-01-02" if filed is True else DROP,
                    violation_plan_has_specific_actions=True if filed is True else DROP,
                ))
                record = evaluate_llim(facts)
                self.assertEqual(outcomes(record), {"LLIM-COVERAGE": NA, self.ID: outcome})
                self.assertEqual(record["final_classification"], "Not Covered")
                self.assertEqual(record["determination_status"], "Determined")
                self.assertEqual(record["compliance_result"], compliance)

    def test_a_transaction_that_makes_no_loan_checks_a_recorded_identification_date(self):
        record = evaluate_llim(case(transaction_kind="none_of_these", violation_identified_date="2026-01-01"))
        self.assertEqual(outcomes(record), {"LLIM-COVERAGE": NA, self.ID: UNKNOWN})
        self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_a_transaction_that_makes_no_loan_keeps_the_merger_exemption(self):
        facts = case(transaction_kind="none_of_these", new_amount=0, total_in_file=2000,
                     borrower_loans=[loan(unpaid_balance=1900)], **merger(),
                     **violation(violation_plan_in_loan_file=False))
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record), {"LLIM-COVERAGE": NA, self.ID: NA})
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_no_plan_check_without_a_recorded_violation_or_for_an_excluded_party(self):
        for facts in (
            case(transaction_kind="none_of_these", violation_identified=False),
            case(transaction_kind="none_of_these", lender_kind="other", **violation()),
            case(transaction_kind="none_of_these", **violation(),
                 borrower_kind="system_association_or_other_financing_institution",
                 borrower_complies_with_system_borrower_criteria=True),
        ):
            with self.subTest(facts=facts):
                record = evaluate_llim(facts)
                self.assertEqual(outcomes(record), {"LLIM-COVERAGE": NA})
                self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_satisfied(self):
        self.check(self.ID, SAT, self.facts())
        self.check(self.ID, SAT, self.facts(violation_plan_date="2026-03-21"))
        self.check(self.ID, SAT, self.facts(violation_plan_date="2026-06-19"))

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, self.facts(violation_plan_in_loan_file=False))
        self.check(self.ID, FAIL, self.facts(violation_plan_date="2026-06-20"))
        self.check(self.ID, FAIL, self.facts(violation_plan_has_specific_actions=False))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(new_amount=2000, **merger()))

    def test_unable_to_determine(self):
        for name in ("violation_identified_date", "violation_plan_in_loan_file", "violation_plan_date",
                     "violation_plan_has_specific_actions"):
            with self.subTest(name=name):
                record = evaluate_llim(self.facts(**{name: DROP}))
                self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
                self.assertIn({"field": name, "reason": f"needed for {self.ID}"}, record["missing_facts"])
        self.check(self.ID, UNKNOWN, case(new_amount=2000))
        self.check(self.ID, UNKNOWN, case(violation_identified_date="2026-06-01"))

    def test_the_plan_deadline_has_not_ended(self):
        for name in ("violation_plan_in_loan_file", "violation_plan_has_specific_actions"):
            with self.subTest(name=name):
                record = evaluate_llim(self.facts(violation_identified_date="2026-06-01",
                                                  violation_plan_date="2026-06-02", **{name: False}))
                self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
                self.assertIn({
                    "field": name,
                    "reason": "the time to document a plan with specific actions ends on 2026-08-30",
                }, record["missing_facts"])

    def test_a_missing_plan_is_not_overdue_until_after_day_90(self):
        # P53: 2026-06-19 is 90 days after the violation was identified.
        plan = violation(violation_plan_in_loan_file=False, violation_plan_date=DROP,
                         violation_plan_has_specific_actions=DROP)
        facts = case(new_amount=2000, total_in_file=2500, review_date="2026-06-19", **plan)
        record = evaluate_llim(facts)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn({
            "field": "violation_plan_in_loan_file",
            "reason": "the time to document a plan with specific actions ends on 2026-06-19",
        }, record["missing_facts"])
        self.check(self.ID, FAIL, change(facts, review_date="2026-06-20"))

    def test_no_identified_violation_conflicts_with_a_total_over_the_limit(self):
        record = evaluate_llim(case(new_amount=2000, total_in_file=2500, violation_identified=False))
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], FAIL)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn({
            "field": "violation_identified",
            "reason": "the recorded absence of an identified violation conflicts with the total over the limit",
        }, record["missing_facts"])

    def test_no_identified_violation_with_an_undetermined_limit(self):
        record = evaluate_llim(case(limit_base_amount=DROP, violation_identified=False))
        self.assertEqual(outcomes(record)["LLIM-LIMIT"], UNKNOWN)
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn({
            "field": "violation_identified",
            "reason": "LLIM-LIMIT does not establish that the total is within the limit",
        }, record["missing_facts"])

    def test_no_identified_violation_conflicts_with_an_identification_date(self):
        record = evaluate_llim(case(transaction_kind="none_of_these", violation_identified=False,
                                    violation_identified_date="2026-06-01"))
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn({
            "field": "violation_identified",
            "reason": "the recorded identification date 2026-06-01 conflicts with the recorded value of false",
        }, record["missing_facts"])

    def test_a_plan_dated_before_identification_is_unable_to_determine(self):
        record = evaluate_llim(self.facts(violation_plan_date="2025-01-01"))
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertNotIn("violation_plan_date", missing(record))
        self.assertNotIn("violation_identified_date", missing(record))


CATALOG = Path(__file__).parents[1] / "compliance_common" / "templates" / "catalog" / "llim.yaml"


class SampleCaseTests(unittest.TestCase):
    """The sample cases of the fixture. The shared loan files get them in a later step."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((Path(__file__).parent / "fixtures" / "regimes" / "llim.json").read_text(encoding="utf-8"))

    def test_the_failing_case(self):
        record = evaluate_llim(self.cases["fails"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        # Coverage and the three attribution rules cannot fail.
        self.assertEqual(found.pop("LLIM-COVERAGE"), APPLIES)
        for name in ("LIABILITY", "INTERDEPENDENCE", "CONTROL"):
            self.assertEqual(found.pop(f"LLIM-ATTRIBUTION-{name}"), APPLIES)
        # The limit base has the wrong date, so the limit has no result.
        self.assertEqual(found.pop("LLIM-LIMIT"), UNKNOWN)
        self.assertEqual(found.pop("LLIM-TRANSITION-COMMITMENT"), NA)
        self.assertEqual(found, {rule_id: FAIL for rule_id in found})
        self.assertEqual(len(found), 13)
        self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("llim", m["field"]).generic], [])
        self.assertEqual([r for r in outcomes(record) if resolve_rule(r).generic], [])
        findings = examiner.render(record, "llim")
        self.assertTrue(findings)
        self.assertEqual([line["rule_id"] for line in findings if line["over_limit"]], [])

    def test_the_case_that_is_not_covered(self):
        record = evaluate_llim(self.cases["not_applicable"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_the_catalog_follows_the_specification(self):
        data = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
        spec = regime_spec(Path(__file__).parents[1], "llim")
        self.assertEqual({entry["match"]: entry["cite"] for entry in data["rules"]},
                         {item["id"]: "; ".join(item["citations"]) for item in spec})
        for entry in data["rules"]:
            self.assertNotIn("refer", entry, entry["match"])
            self.assertLessEqual(len(entry["requirement"].split()), 25, entry["match"])
            self.assertLessEqual(len(entry["action"].split()), 14, entry["match"])
        for entry in data["fields"]:
            self.assertEqual(entry["route"], "refer", entry["match"])
            self.assertLessEqual(len(entry["label"].split()), 6, entry["match"])
            self.assertLessEqual(len(entry["why"].split()), 14, entry["match"])

    def test_each_fact_of_the_input_has_a_field_entry(self):
        def names(node):
            found = set()
            if isinstance(node, dict):
                found |= set(node.get("properties", {}))
                for value in node.values():
                    found |= names(value)
            return found

        schema = json.loads((Path(__file__).parents[1] / "compliance_mcp" / "llim" / "pack" / "input.schema.json")
                            .read_text(encoding="utf-8"))
        # These inputs are not facts that the evaluator reports as missing.
        facts = names(schema) - {"case_id", "review_date", "id", "type", "evidence", "charged_off_not_legally_collectible",
                                 "abundance_of_caution_claimed"}
        self.assertEqual(sorted(name for name in facts if resolve_field("llim", name).generic), [])


if __name__ == "__main__":
    unittest.main()


class D16ContinuityEvidenceTest(unittest.TestCase):
    def evidence(self):
        return {'event_date': '2027-03-03', 'portfolio_complete': True, 'extract_id': 'synthetic',
                'independent_total_verified': True, 'independent_total': '20000000.00',
                'finance_signed': True, 'finance_as_of': '2027-02-28', 'base': '200000000.00',
                'finance_capital': '200000000.00', 'finance_adjustment': '0',
                'finance_independently_verified': True, 'portfolio_as_of': '2027-03-03',
                'obligations': [{'id': 'synthetic', 'amount': '20000000.00', 'included': True,
                                 'guarantors': [], 'prior_inclusion_documented': True,
                                 'exclusions_documented': True}]}

    def test_boundaries_and_expired_base(self):
        from compliance_mcp.llim.d16 import evaluate_d16_evidence
        evidence = self.evidence()
        for amount, warning, legal in [('20000000.00', 'within', 'within'),
                                       ('20000000.01', 'exceeded', 'within'),
                                       ('30000000.00', 'exceeded', 'within'),
                                       ('30000000.01', 'exceeded', 'exceeded')]:
            evidence['independent_total'] = evidence['obligations'][0]['amount'] = amount
            result = evaluate_d16_evidence(evidence)
            self.assertEqual((result['policy_warning'], result['legal_result']), (warning, legal))
        evidence['event_date'] = '2027-07-01'
        evidence['finance_as_of'] = '2027-06-30'
        self.assertEqual(evaluate_d16_evidence(evidence)['policy_warning'], 'review')

    def test_missing_independent_evidence_holds(self):
        from compliance_mcp.llim.d16 import evaluate_d16_evidence
        evidence = self.evidence()
        evidence['finance_independently_verified'] = False
        self.assertEqual(evaluate_d16_evidence(evidence)['legal_result'], 'review')
        evidence = self.evidence()
        evidence['obligations'][0]['included'] = False
        evidence['independent_total'] = '0'
        self.assertEqual(evaluate_d16_evidence(evidence)['legal_result'], 'review')

    def test_warning_and_legal_sources_are_independent(self):
        from compliance_mcp.llim import d16
        evidence = self.evidence()
        evidence['independent_total'] = evidence['obligations'][0]['amount'] = '30000000.01'
        select = d16.select_setting_with_continuity
        for absent, expected in [('policy.native.internal_hold_limit_pct', ('review', 'exceeded')),
                                 ('llim.borrower.maximum_fraction', ('exceeded', 'review'))]:
            def selected(root, key, day):
                return None if key == absent else select(root, key, day)
            with self.subTest(absent=absent), patch.object(d16, 'select_setting_with_continuity', side_effect=selected):
                result = d16.evaluate_d16_evidence(evidence)
                self.assertEqual((result['policy_warning'], result['legal_result']), expected)

    def test_exclusion_needs_independent_dated_analysis(self):
        from compliance_mcp.llim.d16 import evaluate_d16_evidence
        evidence = self.evidence()
        excluded = {'id': 'excluded', 'amount': '1.00', 'included': False, 'guarantors': [],
                    'prior_inclusion_documented': True, 'exclusions_documented': True,
                    'analysis_documented': True, 'independent_approval': True,
                    'analyst_id': 'analyst', 'approver_id': 'approver',
                    'analysis_date': '2027-03-01', 'approval_date': '2027-03-02'}
        evidence['obligations'].append(excluded)
        self.assertEqual(evaluate_d16_evidence(evidence)['legal_result'], 'within')
        excluded['approver_id'] = 'analyst'
        self.assertEqual(evaluate_d16_evidence(evidence)['legal_result'], 'review')
        excluded['approver_id'] = 'approver'
        excluded['approval_date'] = '2027-03-04'
        self.assertEqual(evaluate_d16_evidence(evidence)['legal_result'], 'review')
