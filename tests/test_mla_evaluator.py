"""Tests of the MLA evaluator: each requirement of specs/regimes/mla.md, each outcome."""
import copy
import json
import unittest
from pathlib import Path

from compliance_common.templates import examiner
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.mla import evaluate_mla, validate_mla_decision_record, validate_mla_rule_pack
from compliance_mcp.mla.server import server
from evaluator_contract import contract_tests, outcomes

DROP = object()
COVERAGE = {"MLA-COVERAGE-PURPOSE", "MLA-COVERAGE-EXCEPTION", "MLA-COVERAGE-BORROWER"}
STATUS = {"MLA-STATUS-SAFE-HARBOR", "MLA-STATUS-NO-LOOKBACK"}


def good_case():
    """A covered borrower on active duty, with a loan that meets each duty."""
    disclosure = {"provided": True, "date": "2026-11-02", "in_writing": True, "consumer_can_keep": True}
    return {
        "case_id": "MLA-TEST-1", "review_date": "2026-11-30", "obligation_date": "2026-11-10", "obligation_time": "14:00",
        "borrower_is_natural_person": True, "primary_purpose": "consumer", "has_finance_charge": True, "installments": 24,
        "secured_by_dwelling": False, "vehicle_purchase_express": False, "property_purchase_express": False,
        "regulation_z_exempt_or_not_subject": False,
        "borrowers": [{
            "id": "b1", "active_duty": True, "active_duty_order_30_days_or_fewer": False, "active_guard_reserve": False,
            "dependent_of_covered_member": False,
            "status_check": {"method": "dod_database", "result": "covered", "date": "2026-11-01", "record_kept": True},
        }],
        "application_date": "2026-11-01",
        "database_queries": [{"query_date": "2026-11-01", "status_as_of_date": "2026-11-01"}],
        "credit_type": "closed_end", "mapr": 18.5,
        "lender_is_federal_credit_union_or_insured_depository": False, "short_term_small_amount_loan": False,
        "credit_card_account": False,
        "charges": [{"id": "interest", "type": "finance_charge", "included_in_mapr": True, "stated_in_agreement": True,
                     "permitted_by_law": True}],
        "disclosures": {
            "mapr_statement": dict(disclosure), "payment_obligation": dict(disclosure),
            "regulation_z": {"provided": True, "date": "2026-11-02"},
            "oral": {"in_person": False, "toll_free_number_provided": True, "number_on_application_form": True,
                     "number_on_written_disclosure": False},
        },
        "refinance": {"refinances_same_lender_credit": False},
        "lender_chartered_bank_savings_or_credit_union": False,
        "terms": {
            "requires_waiver_of_legal_recourse": False, "requires_arbitration": False, "notice_provision_review": "none",
            "prepayment_permitted": True, "prepayment_penalty_fee": False},
        "account_access": [],
        "vehicle_title_secures_credit": False,
        "lender_is_military_welfare_or_relief_society": False, "allotment_required": False,
    }


def make(base=None, **changes):
    """The base case with changes. A double underscore goes down into an object. DROP removes a fact."""
    value = copy.deepcopy(base or good_case())
    for path, change in changes.items():
        *parents, name = path.split("__")
        target = value
        for part in parents:
            target = target.setdefault(part, {})
        if change is DROP:
            target.pop(name, None)
        else:
            target[name] = change
    return value


def borrower(check=None, **changes):
    """The good case with changes to its one borrower and to the status check of that borrower."""
    value = good_case()
    item = value["borrowers"][0]
    for target, updates in ((item, changes), (item["status_check"], check or {})):
        for name, change in updates.items():
            if change is DROP:
                target.pop(name, None)
            else:
                target[name] = change
    return value


def civilian(check=None, **changes):
    """A borrower who is not covered, with a safe harbor determination."""
    return borrower({"result": "not_covered", **(check or {})},
                    **{"active_duty": False, "active_guard_reserve": False, "dependent_of_covered_member": False, **changes})


def charge(**changes):
    value = {"id": "c", "type": "finance_charge", "included_in_mapr": False, "stated_in_agreement": True,
             "permitted_by_law": True}
    value.update(changes)
    return {name: item for name, item in value.items() if item is not DROP}


class CaseTest(unittest.TestCase):
    def check(self, case, rule_id, expected):
        record = evaluate_mla(case)
        self.assertEqual(outcomes(record).get(rule_id), expected, rule_id)
        return record

    def table(self, rule_id, rows):
        for number, (case, expected) in enumerate(rows):
            with self.subTest(row=number, expected=expected):
                self.check(case, rule_id, expected)


class CoverageTests(CaseTest):
    def test_the_good_case_is_covered_and_compliant(self):
        record = evaluate_mla(good_case())
        self.assertEqual(record["final_classification"], "Covered")
        self.assertEqual(record["compliance_result"], "Compliant")
        self.assertEqual(record["determination_status"], "Determined")
        self.assertEqual(len(record["rule_results"]), 23)

    def test_purpose(self):
        self.table("MLA-COVERAGE-PURPOSE", (
            (good_case(), "applies"),
            (make(has_finance_charge=False, installments=5), "applies"),
            (make(installments=DROP), "applies"),
            (make(borrower_is_natural_person=False), "does_not_apply"),
            (make(primary_purpose="agricultural"), "does_not_apply"),
            (make(has_finance_charge=False, installments=4), "does_not_apply"),
            (make(primary_purpose=DROP), "unable_to_determine"),
            (make(has_finance_charge=False, installments=DROP), "unable_to_determine"),
        ))

    def test_a_loan_for_another_purpose_gets_one_rule_only(self):
        record = evaluate_mla(make(primary_purpose="business"))
        self.assertEqual(set(outcomes(record)), {"MLA-COVERAGE-PURPOSE"})
        self.assertEqual(record["final_classification"], "Not Covered")
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_exception(self):
        purchase = {"vehicle_purchase_express": True, "secured_by_purchased_vehicle": True}
        self.table("MLA-COVERAGE-EXCEPTION", (
            (good_case(), "applies"),
            (make(vehicle_purchase_express=True, secured_by_purchased_vehicle=False), "applies"),
            (make(secured_by_dwelling=True), "does_not_apply"),
            (make(regulation_z_exempt_or_not_subject=True), "does_not_apply"),
            (make(**purchase, purchase_credit_has_other_money=False), "does_not_apply"),
            (make(property_purchase_express=True, secured_by_purchased_property=True,
                  purchase_credit_has_other_money=False), "does_not_apply"),
            # Purchase credit that also finances another amount is consumer credit (MLA-F10, probe P3).
            (make(**purchase, purchase_credit_has_other_money=True), "applies"),
            (make(property_purchase_express=True, secured_by_purchased_property=True,
                  purchase_credit_has_other_money=True), "applies"),
            (make(**purchase), "unable_to_determine"),
            (make(secured_by_dwelling=DROP), "unable_to_determine"),
            (make(vehicle_purchase_express=True), "unable_to_determine"),
        ))
        record = evaluate_mla(make(**purchase, purchase_credit_has_other_money=True))
        self.assertNotIn("purchase_credit_has_other_money", str(record["missing_facts"]))
        record = evaluate_mla(make(secured_by_dwelling=True))
        self.assertEqual(set(outcomes(record)), {"MLA-COVERAGE-PURPOSE", "MLA-COVERAGE-EXCEPTION"})
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_borrower(self):
        two = civilian()
        two["borrowers"].append({"id": "b2", "dependent_of_covered_member": True})
        self.table("MLA-COVERAGE-BORROWER", (
            (good_case(), "applies"),
            (borrower(active_duty=False, active_guard_reserve=True), "applies"),
            (borrower(active_duty=False, dependent_of_covered_member=True), "applies"),
            (two, "applies"),
            (civilian(), "does_not_apply"),
            (borrower({"result": "inconclusive"}, active_duty_order_30_days_or_fewer=True), "does_not_apply"),
            # An inconclusive check is no determination. The recorded status decides (MLA-F01).
            (borrower({"result": "inconclusive"}), "applies"),
            (borrower({"result": "inconclusive"}, active_duty=DROP, active_duty_order_30_days_or_fewer=DROP,
                      active_guard_reserve=DROP, dependent_of_covered_member=DROP), "unable_to_determine"),
            (borrower({"result": "inconclusive"}, active_duty=False, dependent_of_covered_member=True), "applies"),
            # A conclusive determination wins over a recorded status.
            (borrower({"result": "not_covered"}), "does_not_apply"),
            (make(borrowers=DROP), "unable_to_determine"),
            (borrower({"method": "own_method"}, active_duty=DROP), "unable_to_determine"),
            (civilian({"method": "own_method"}, dependent_of_covered_member=DROP), "unable_to_determine"),
            # A check that is not conclusive disagrees with the recorded status.
            (borrower({"method": "own_method"}, active_duty=False), "unable_to_determine"),
        ))

    def test_a_borrower_who_is_not_covered_gets_no_cost_or_term_rule(self):
        record = evaluate_mla(civilian())
        self.assertEqual(set(outcomes(record)), COVERAGE | STATUS)
        self.assertEqual(record["final_classification"], "Not Covered")
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_a_lookback_fails_also_when_the_borrower_is_not_covered(self):
        record = evaluate_mla(make(civilian(), database_queries=[
            {"query_date": "2026-11-20", "status_as_of_date": "2026-11-10"}]))
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_a_failed_rule_with_an_unknown_coverage_is_a_potential_issue(self):
        # Probes G1 and G2 (MLA-F03): the coverage is not determined, so the duty is not shown.
        for number, case in enumerate((make(borrowers=[{"id": "b1"}], mapr=48),
                                       make(primary_purpose=DROP, mapr=48))):
            with self.subTest(probe=number):
                record = self.check(case, "MLA-RATE-CAP", "not_satisfied")
                self.assertEqual(record["final_classification"], "Unable To Determine")
                self.assertEqual(record["compliance_result"], "Potential Issue")
                self.assertEqual(record["determination_status"], "Unable To Determine")

    def test_a_failed_rule_for_a_covered_borrower_is_non_compliant(self):
        record = self.check(make(mapr=48), "MLA-RATE-CAP", "not_satisfied")
        self.assertEqual(record["final_classification"], "Covered")
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_an_unknown_lookback_for_a_borrower_who_is_not_covered_is_a_potential_issue(self):
        # Probes P2 and P2b (MLA-F04).
        for number, case in enumerate((make(civilian(), database_queries=DROP),
                                       make(civilian(), database_queries=[{"query_date": "2026-11-20"}]))):
            with self.subTest(probe=number):
                record = self.check(case, "MLA-STATUS-NO-LOOKBACK", "unable_to_determine")
                self.assertEqual(record["final_classification"], "Not Covered")
                self.assertEqual(record["compliance_result"], "Potential Issue")
                self.assertEqual(record["determination_status"], "Unable To Determine")

    def test_an_unknown_coverage_gives_each_rule(self):
        record = evaluate_mla(make(primary_purpose=DROP))
        self.assertEqual(len(record["rule_results"]), 23)
        self.assertEqual(record["final_classification"], "Unable To Determine")
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertIn("primary_purpose", {m["field"] for m in record["missing_facts"]})

    def test_the_obligation_date_selects_the_pack_values_not_the_review_date(self):
        # MLA-F17, probe P13: the values are the same on a review date before 2026, so all rules run.
        record = evaluate_mla(make(review_date="2025-12-31"))
        found = outcomes(record)
        self.assertEqual((found["MLA-COVERAGE-PURPOSE"], found["MLA-RATE-CAP"]), ("applies", "satisfied"))
        self.assertNotIn("pack_values_for_obligation_date", {m["field"] for m in record["missing_facts"]})

    def test_a_date_before_the_compliance_date_is_never_a_pass(self):
        for case in (make(obligation_date="2016-10-02"), make(obligation_date=DROP, application_date="2016-10-02")):
            record = evaluate_mla(case)
            self.assertEqual(outcomes(record)["MLA-RATE-CAP"], "unable_to_determine")
            self.assertIn("pack_values_for_obligation_date", {m["field"] for m in record["missing_facts"]})
            self.assertNotEqual(record["compliance_result"], "Compliant")
        # The first day of the compliance date has values. Without both dates the review date selects them.
        self.assertEqual(outcomes(evaluate_mla(make(obligation_date="2016-10-03")))["MLA-RATE-CAP"], "satisfied")
        self.assertEqual(outcomes(evaluate_mla(make(obligation_date=DROP, application_date=DROP,
                                                    review_date="2016-10-02")))["MLA-RATE-CAP"], "unable_to_determine")


class StatusTests(CaseTest):
    def test_safe_harbor(self):
        offer = {"application_date": DROP, "firm_offer_date": "2026-09-01"}
        self.table("MLA-STATUS-SAFE-HARBOR", (
            (good_case(), "does_not_apply"),
            (borrower({"method": "none", "result": DROP}), "does_not_apply"),
            (civilian(), "satisfied"),
            (civilian({"method": "consumer_report_indicator", "date": "2026-10-02"}), "satisfied"),
            (make(civilian({"date": "2026-09-01"}), **offer, firm_offer_response_date="2026-10-31"), "satisfied"),
            (make(civilian({"date": "2026-09-01"}), **offer, firm_offer_response_date="2026-11-01"),
             "unable_to_determine"),  # MLA-F18 item 1: no application date, so no limit applies
            (make(civilian({"date": "2026-09-01"}), firm_offer_date="2026-09-01", firm_offer_response_date="2026-11-01",
                  application_date="2026-11-05"), "review_required"),
            (civilian({"method": "own_method"}), "review_required"),
            (civilian({"date": "2026-10-01"}), "review_required"),
            (civilian({"date": "2026-11-02"}), "satisfied"),
            # Probe P12 (MLA-F20): a check up to the obligation date is in time.
            (civilian({"date": "2026-11-05"}), "satisfied"),
            (civilian({"date": "2026-11-10"}), "satisfied"),
            (civilian({"date": "2026-11-11"}), "review_required"),
            (make(civilian({"date": "2026-11-05"}), obligation_date=DROP), "unable_to_determine"),
            (civilian({"record_kept": False}), "review_required"),
            (civilian({"method": DROP}), "unable_to_determine"),
            (civilian({"date": DROP}), "unable_to_determine"),
            (civilian({"record_kept": DROP}), "unable_to_determine"),
            (make(civilian(), application_date=DROP), "unable_to_determine"),
            (make(civilian({"date": "2026-09-01"}), **offer), "unable_to_determine"),
            (borrower({"result": DROP}), "unable_to_determine"),
            # MLA-F18 item 1: a firm offer, a check on another date and no application date.
            (make(civilian({"date": "2026-09-05"}), **offer, firm_offer_response_date="2026-10-31"),
             "unable_to_determine"),
            # MLA-F18 item 2: a dependent with no status check object.
            (make(borrowers=[{"id": "b1", "active_duty": False, "active_guard_reserve": False,
                              "dependent_of_covered_member": True}]), "does_not_apply"),
            # MLA-F20 item 4: initiation date, firm offer with a check on another date, order of outcomes.
            (make(civilian({"date": "2026-10-20"}), application_date=DROP, initiation_date="2026-10-25"), "satisfied"),
            (make(civilian({"date": "2026-09-01"}), initiation_date="2026-10-25"), "review_required"),
            (make(civilian({"date": "2026-11-02"}), firm_offer_date="2026-09-01", firm_offer_response_date="2026-10-31"),
             "satisfied"),
            (make(borrowers=[civilian()["borrowers"][0], civilian({"date": "2026-11-11"})["borrowers"][0]]),
             "review_required"),
            (make(borrowers=[civilian()["borrowers"][0], civilian({"method": DROP})["borrowers"][0]]),
             "unable_to_determine"),
            (make(borrowers=[civilian({"method": DROP})["borrowers"][0], civilian({"date": "2026-11-11"})["borrowers"][0]]),
             "review_required"),
        ))

    def test_no_lookback(self):
        def queries(*pairs):
            return make(database_queries=[dict(zip(("query_date", "status_as_of_date"), pair)) for pair in pairs])

        self.table("MLA-STATUS-NO-LOOKBACK", (
            (good_case(), "satisfied"),
            (make(database_queries=[]), "satisfied"),
            (queries(("2026-11-20", "2026-11-20")), "satisfied"),
            (queries(("2026-11-20", "2026-11-10")), "not_satisfied"),
            (make(database_queries=DROP), "unable_to_determine"),
            # MLA-F16 item 1: a query on the obligation date is never a lookback.
            (queries(("2026-11-10", "2026-11-10")), "satisfied"),
            (queries(("2026-11-10", "2026-11-05")), "satisfied"),
            # MLA-F16 item 2: a query after the obligation that asks a status date before it.
            (queries(("2026-11-20", "2026-11-05")), "not_satisfied"),
            (queries(("2026-11-20", "2026-11-10")), "not_satisfied"),
            (queries(("2026-11-20",)), "unable_to_determine"),
            (make(obligation_date=DROP), "unable_to_determine"),
            (make(database_queries=[{"status_as_of_date": "2026-11-01"}]), "unable_to_determine"),
        ))


class CostTests(CaseTest):
    def test_rate_cap(self):
        open_end = make(credit_type="open_end", billing_cycle_maprs=[20, 36])
        self.table("MLA-RATE-CAP", (
            (make(mapr=36), "satisfied"),
            (open_end, "satisfied"),
            (make(mapr=36.01), "not_satisfied"),
            (make(open_end, billing_cycle_maprs=[20, 37]), "not_satisfied"),
            (make(open_end, mapr=DROP, billing_cycle_maprs=[20, 37]), "not_satisfied"),
            (make(mapr=DROP), "unable_to_determine"),
            (make(open_end, billing_cycle_maprs=[20, None]), "unable_to_determine"),
            (make(credit_type=DROP), "unable_to_determine"),
            # P4b: closed-end credit with no `mapr` and one stray billing cycle value.
            (make(mapr=DROP, billing_cycle_maprs=[20]), "unable_to_determine"),
            # P4: open-end credit with `mapr` only is satisfied; with no `mapr` it is not.
            (make(credit_type="open_end"), "satisfied"),
            (make(open_end, mapr=DROP), "unable_to_determine"),
            # P4c: open-end credit with no `mapr` and an empty list of cycles.
            (make(credit_type="open_end", mapr=DROP, billing_cycle_maprs=[]), "unable_to_determine"),
        ))

    def test_mapr_charges(self):
        small = {"lender_is_federal_credit_union_or_insured_depository": True, "short_term_small_amount_loan": True}
        fee = charge(type="application_fee", charged_not_more_than_once_in_12_months=True)
        bona_fide = charge(type="participation_fee", excluded_as_bona_fide_fee=True, periodic_rate=False)
        listed = charge(included_in_mapr=True)
        self.table("MLA-MAPR-CHARGES", (
            (good_case(), "satisfied"),
            (make(charges=[], has_finance_charge=False, installments=5), "satisfied"),
            (make(charges=[listed, charge(type="other")]), "satisfied"),
            (make(**small, charges=[listed, fee]), "satisfied"),
            (make(charges=[listed, charge(type="debt_cancellation", included_in_mapr=True)]), "satisfied"),
            (make(charges=[listed, charge(type="debt_suspension", included_in_mapr=True)]), "satisfied"),
            (make(charges=[listed, charge(type="debt_cancellation")]), "not_satisfied"),
            (make(charges=[listed, charge(type="debt_suspension")]), "not_satisfied"),
            (make(charges=[listed, charge(type="debt_cancellation", excluded_as_bona_fide_fee=True)]), "not_satisfied"),
            (make(charges=[listed, charge(type="debt_suspension", excluded_as_bona_fide_fee=True)]), "not_satisfied"),
            (make(charges=[listed, charge(type="debt_cancellation", included_in_mapr=DROP)]), "unable_to_determine"),
            (make(charges=[listed, charge(type="debt_suspension", included_in_mapr=DROP)]), "unable_to_determine"),
            # P5: a finance charge is recorded and the list has no charge of that type (conflict).
            (make(charges=[]), "unable_to_determine"),
            (make(charges=[charge(type="other")]), "unable_to_determine"),
            (make(**small, charges=[fee]), "unable_to_determine"),
            (make(charges=[charge()]), "not_satisfied"),
            (make(charges=[charge(type="credit_insurance", excluded_as_bona_fide_fee=True)]), "not_satisfied"),
            (make(charges=[charge(type="ancillary_product")]), "not_satisfied"),
            (make(charges=[fee]), "not_satisfied"),
            (make(**small, charges=[dict(fee, charged_not_more_than_once_in_12_months=False)]), "not_satisfied"),
            (make(charges=[bona_fide]), "not_satisfied"),
            (make(credit_card_account=True, charges=[dict(bona_fide, periodic_rate=True)]), "not_satisfied"),
            (make(credit_card_account=True, charges=[bona_fide]), "review_required"),
            (make(charges=DROP), "unable_to_determine"),
            (make(charges=[charge(type=DROP)]), "unable_to_determine"),
            (make(charges=[charge(included_in_mapr=DROP)]), "unable_to_determine"),
            (make(credit_card_account=DROP, charges=[bona_fide]), "unable_to_determine"),
            (make(**small, charges=[charge(type="application_fee")]), "unable_to_determine"),
        ))
        record = evaluate_mla(make(credit_card_account=True, charges=[bona_fide]))
        self.assertEqual(record["determination_status"], "Review Required")
        self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_charges_agreed(self):
        self.table("MLA-CHARGES-AGREED", (
            (good_case(), "satisfied"),
            (make(charges=[charge(stated_in_agreement=False)]), "not_satisfied"),
            (make(charges=[charge(permitted_by_law=False)]), "not_satisfied"),
            (make(charges=[charge(permitted_by_law=DROP)]), "unable_to_determine"),
            (make(charges=DROP), "unable_to_determine"),
            # P5: a finance charge is recorded and the list has no charge of that type (conflict).
            (make(charges=[]), "unable_to_determine"),
            (make(charges=[charge(type="other")]), "unable_to_determine"),
            (make(charges=[], has_finance_charge=False, installments=5), "satisfied"),
        ))


class DisclosureTests(CaseTest):
    def test_mapr_statement_and_payment_obligation(self):
        for rule_id, name in (("MLA-DISCLOSURE-MAPR-STATEMENT", "mapr_statement"),
                              ("MLA-DISCLOSURE-PAYMENT-OBLIGATION", "payment_obligation")):
            self.table(rule_id, (
                (good_case(), "satisfied"),
                (make(**{f"disclosures__{name}__provided": False}), "not_satisfied"),
                (make(**{f"disclosures__{name}__provided": DROP}), "unable_to_determine"),
            ))

    def test_timing(self):
        same = {"disclosures__mapr_statement__date": "2026-11-10"}
        self.table("MLA-DISCLOSURE-TIMING", (
            (good_case(), "satisfied"),
            (make(**same, disclosures__mapr_statement__time="14:00"), "satisfied"),
            (make(**same, disclosures__mapr_statement__given_at_obligation=True), "satisfied"),
            (make(**same, disclosures__mapr_statement__time="14:01"), "not_satisfied"),
            (make(disclosures__mapr_statement__date="2026-11-11"), "not_satisfied"),
            (make(disclosures__payment_obligation__provided=False), "not_satisfied"),
            (make(**same), "unable_to_determine"),
            (make(disclosures__mapr_statement__date=DROP), "unable_to_determine"),
            (make(obligation_date=DROP), "unable_to_determine"),
        ))

    def test_timing_oral_in_person(self):
        person = {"in_person": True, "toll_free_number_provided": False}
        late = {"disclosures__oral": dict(person, date="2026-11-11")}
        self.table("MLA-DISCLOSURE-TIMING", (
            # G6 of MLA-F07: the oral information in person after the obligation.
            (make(**late), "not_satisfied"),
            (make(disclosures__oral=dict(person, date="2026-11-10", time="14:01"), obligation_time="14:00"), "not_satisfied"),
            (make(disclosures__oral=dict(person, date="2026-11-01")), "satisfied"),
            (make(disclosures__oral=dict(person, date="2026-11-10", given_at_obligation=True)), "satisfied"),
            (make(disclosures__oral=dict(person, date="2026-11-10")), "unable_to_determine"),
            (make(disclosures__oral=person), "unable_to_determine"),
            # A number has no time of its own, and no person gave the information.
            (make(disclosures__oral={"in_person": False, "toll_free_number_provided": True}), "satisfied"),
            (make(disclosures__oral={"toll_free_number_provided": True, "date": "2026-11-11"}), "satisfied"),
        ))

    def test_timing_regulation_z_later_time(self):
        person = {"in_person": True, "date": "2026-11-11"}
        self.table("MLA-DISCLOSURE-TIMING", (
            (make(disclosures__mapr_statement__date="2026-11-11", disclosures__regulation_z_permits_later_time=True),
             "review_required"),
            (make(disclosures__oral=person, disclosures__regulation_z_permits_later_time=True), "review_required"),
            (make(disclosures__mapr_statement__date="2026-11-11", disclosures__regulation_z_permits_later_time=False),
             "not_satisfied"),
            (make(disclosures__mapr_statement__date="2026-11-11"), "not_satisfied"),
            (make(disclosures__mapr_statement__date="2026-11-11", disclosures__payment_obligation__provided=False,
                  disclosures__regulation_z_permits_later_time=True), "not_satisfied"),
            (make(disclosures__regulation_z_permits_later_time=True), "satisfied"),
        ))

    def test_regulation_z_disclosures(self):
        given = {"provided": True, "date": "2026-11-10"}
        self.table("MLA-DISCLOSURE-REGULATION-Z", (
            (good_case(), "satisfied"),
            (make(disclosures__regulation_z=dict(given, time="14:00")), "satisfied"),
            (make(disclosures__regulation_z=dict(given, given_at_obligation=True)), "satisfied"),
            (make(disclosures__regulation_z=dict(given, time="14:01")), "not_satisfied"),
            (make(disclosures__regulation_z={"provided": True, "date": "2026-11-11"}), "not_satisfied"),
            (make(disclosures__regulation_z={"provided": False}), "not_satisfied"),
            (make(disclosures__regulation_z=given), "unable_to_determine"),
            (make(disclosures__regulation_z={"provided": True}), "unable_to_determine"),
            (make(disclosures__regulation_z=DROP), "unable_to_determine"),
            (make(obligation_date=DROP), "unable_to_determine"),
            # Regulation Z permits a later time: a reviewer decides.
            (make(disclosures__regulation_z={"provided": True, "date": "2026-11-11"},
                  disclosures__regulation_z_permits_later_time=True), "review_required"),
            (make(disclosures__regulation_z={"provided": True, "date": "2026-11-11"},
                  disclosures__regulation_z_permits_later_time=False), "not_satisfied"),
            (make(disclosures__regulation_z={"provided": False}, disclosures__regulation_z_permits_later_time=True),
             "not_satisfied"),
        ))

    def test_refinance_that_is_not_a_new_transaction(self):
        # 232.6(e): with the fact recorded as false, no disclosure rule has a duty. Each one is does_not_apply.
        rules = ("MLA-DISCLOSURE-MAPR-STATEMENT", "MLA-DISCLOSURE-PAYMENT-OBLIGATION", "MLA-DISCLOSURE-TIMING",
                 "MLA-DISCLOSURE-REGULATION-Z", "MLA-DISCLOSURE-WRITTEN", "MLA-DISCLOSURE-ORAL",
                 "MLA-DISCLOSURE-TOLL-FREE-NUMBER")
        bare = make(disclosures=DROP, refinance__new_transaction_under_regulation_z=False)
        for rule_id in rules:
            self.table(rule_id, ((bare, "does_not_apply"),))
        # With the fact true or not recorded, the rules stay as before.
        no_disclosures = make(disclosures=DROP)
        for rule_id in rules:
            self.table(rule_id, (
                (make(no_disclosures, refinance__new_transaction_under_regulation_z=True), "unable_to_determine"),
                (no_disclosures, "unable_to_determine"),
            ))

    def test_written(self):
        self.table("MLA-DISCLOSURE-WRITTEN", (
            (good_case(), "satisfied"),
            (make(disclosures__mapr_statement__in_writing=False), "not_satisfied"),
            (make(disclosures__payment_obligation__consumer_can_keep=False), "not_satisfied"),
            (make(disclosures__mapr_statement__provided=False), "not_satisfied"),
            (make(disclosures__mapr_statement__in_writing=DROP), "unable_to_determine"),
        ))

    def test_oral(self):
        self.table("MLA-DISCLOSURE-ORAL", (
            (good_case(), "satisfied"),
            (make(disclosures__oral={"in_person": True}), "satisfied"),
            (make(disclosures__oral={"in_person": False, "toll_free_number_provided": False}), "not_satisfied"),
            (make(disclosures__oral={"in_person": False}), "unable_to_determine"),
        ))

    def test_toll_free_number(self):
        self.table("MLA-DISCLOSURE-TOLL-FREE-NUMBER", (
            (make(disclosures__oral={"in_person": True, "toll_free_number_provided": False}), "does_not_apply"),
            (good_case(), "satisfied"),
            (make(disclosures__oral__number_on_application_form=False,
                  disclosures__oral__number_on_written_disclosure=True), "satisfied"),
            (make(disclosures__oral__number_on_application_form=False), "not_satisfied"),
            (make(disclosures__oral__number_on_application_form=DROP), "unable_to_determine"),
            (make(disclosures__oral__toll_free_number_provided=DROP), "unable_to_determine"),
            (make(disclosures__oral={"toll_free_number_provided": False}), "unable_to_determine"),
            # P6 of MLA-F14: the information in person, and a number that is on neither document.
            (make(disclosures__oral={"in_person": True, "toll_free_number_provided": True,
                                     "number_on_application_form": False, "number_on_written_disclosure": False}),
             "does_not_apply"),
            (make(disclosures__oral={"in_person": True}), "does_not_apply"),
            # In-person fact not recorded, and the number is on neither document.
            (make(disclosures__oral={"toll_free_number_provided": True, "number_on_application_form": False,
                                     "number_on_written_disclosure": False}), "unable_to_determine"),
            (make(disclosures__oral={"in_person": False, "toll_free_number_provided": True,
                                     "number_on_application_form": False, "number_on_written_disclosure": False}),
             "not_satisfied"),
        ))


class ProhibitionTests(CaseTest):
    def test_rollover(self):
        payday = make(refinance={"refinances_same_lender_credit": True, "borrower_covered_at_original_transaction": True,
                                 "lender_subject_to_payday_law": True})
        self.table("MLA-PROHIBIT-ROLLOVER", (
            (good_case(), "does_not_apply"),
            (make(payday, refinance__lender_subject_to_payday_law=False), "does_not_apply"),
            (make(payday, refinance__borrower_covered_at_original_transaction=False), "does_not_apply"),
            (make(payday, lender_chartered_bank_savings_or_credit_union=True), "does_not_apply"),
            (payday, "not_satisfied"),
            (make(payday, refinance__lender_subject_to_payday_law=DROP), "unable_to_determine"),
            (make(refinance=DROP), "unable_to_determine"),
        ))

    def test_terms(self):
        for rule_id, name, bad in (("MLA-PROHIBIT-WAIVER", "terms__requires_waiver_of_legal_recourse", True),
                                   ("MLA-PROHIBIT-ARBITRATION", "terms__requires_arbitration", True),
                                   ("MLA-PROHIBIT-NOTICE-PROVISIONS", "terms__notice_provision_review",
                                    "onerous_or_unreasonable")):
            self.table(rule_id, (
                (good_case(), "satisfied"),
                (make(**{name: bad}), "not_satisfied"),
                (make(**{name: DROP}), "unable_to_determine"),
            ))
        # MLA-F18 item 5: the savings clause covers the four terms. Probe P18 keeps `satisfied`.
        self.check(make(terms__requires_arbitration=True, terms__savings_clause_excludes_covered_borrowers=True),
                   "MLA-PROHIBIT-ARBITRATION", "satisfied")
        self.check(make(terms__requires_arbitration=DROP, terms__savings_clause_excludes_covered_borrowers=True),
                   "MLA-PROHIBIT-ARBITRATION", "satisfied")
        for rule_id, name, bad in (("MLA-PROHIBIT-WAIVER", "terms__requires_waiver_of_legal_recourse", True),
                                   ("MLA-PROHIBIT-ARBITRATION", "terms__requires_arbitration", True),
                                   ("MLA-PROHIBIT-NOTICE-PROVISIONS", "terms__notice_provision_review",
                                    "onerous_or_unreasonable"),
                                   ("MLA-PROHIBIT-PREPAYMENT", "terms__prepayment_penalty_fee", True)):
            self.table(rule_id, (
                (make(**{name: bad, "terms__savings_clause_excludes_covered_borrowers": True}), "satisfied"),
                (make(**{name: bad, "terms__savings_clause_excludes_covered_borrowers": False}), "not_satisfied"),
                (make(**{name: bad, "terms__savings_clause_excludes_covered_borrowers": DROP}), "not_satisfied"),
            ))
        self.check(make(terms__notice_provision_review="not_judged"), "MLA-PROHIBIT-NOTICE-PROVISIONS", "review_required")

    def test_account_access(self):
        transfer = {"type": "electronic_fund_transfer_repayment", "other_law": "does_not_prohibit"}
        deposit = {"type": "security_interest_in_deposits", "other_law": "does_not_prohibit"}
        authorized = {"type": "borrower_authorized_payment", "other_law": "does_not_prohibit"}
        self.table("MLA-PROHIBIT-ACCOUNT-ACCESS", (
            (good_case(), "satisfied"),
            (make(account_access=[transfer, dict(transfer, type="direct_deposit_salary"), deposit]), "satisfied"),
            # Probe P14 (MLA-F02): a security interest with a MAPR within the limit is not prohibited.
            (make(account_access=[deposit]), "satisfied"),
            (make(account_access=[authorized]), "satisfied"),
            (make(account_access=[authorized], mapr=37), "satisfied"),  # The MAPR limit does not apply to it.
            (make(account_access=[deposit], mapr=37), "not_satisfied"),
            (make(account_access=[dict(transfer, type="direct_deposit_salary")], mapr=37), "not_satisfied"),
            (make(account_access=[{"type": "electronic_fund_transfer_repayment"}]), "unable_to_determine"),
            (make(account_access=[{"type": "remotely_created_check_or_payment_order"}]), "not_satisfied"),
            (make(account_access=[{"type": "post_dated_check"}]), "not_satisfied"),
            (make(account_access=[{"type": "other_method"}]), "review_required"),
            (make(account_access=[transfer], mapr=37), "not_satisfied"),
            (make(account_access=[dict(transfer, other_law="prohibits")]), "not_satisfied"),
            (make(account_access=[dict(authorized, other_law="prohibits")]), "not_satisfied"),
            (make(account_access=[{"type": "borrower_authorized_payment"}]), "unable_to_determine"),
            # Probe P14b (MLA-F02): the record that other law may prohibit the use.
            (make(account_access=[dict(deposit, other_law="may_prohibit")]), "review_required"),
            (make(account_access=[dict(transfer, other_law="may_prohibit")]), "review_required"),
            (make(account_access=DROP), "unable_to_determine"),
            (make(account_access=[{}]), "unable_to_determine"),
            (make(account_access=[transfer], mapr=DROP), "unable_to_determine"),
            (make(account_access=[{"type": "security_interest_in_deposits"}]), "unable_to_determine"),
        ))

    def test_vehicle_title(self):
        self.table("MLA-PROHIBIT-VEHICLE-TITLE", (
            (make(lender_chartered_bank_savings_or_credit_union=True), "does_not_apply"),
            (good_case(), "satisfied"),
            (make(vehicle_title_secures_credit=True), "not_satisfied"),
            (make(vehicle_title_secures_credit=DROP), "unable_to_determine"),
            (make(vehicle_title_secures_credit=True, lender_chartered_bank_savings_or_credit_union=DROP),
             "unable_to_determine"),
        ))

    def test_allotment(self):
        self.table("MLA-PROHIBIT-ALLOTMENT", (
            (make(lender_is_military_welfare_or_relief_society=True), "does_not_apply"),
            (good_case(), "satisfied"),
            (make(allotment_required=True), "not_satisfied"),
            (make(allotment_required=DROP), "unable_to_determine"),
            # MLA-F18 item 3: a society fact that is not recorded is not a pass.
            (make(allotment_required=True, lender_is_military_welfare_or_relief_society=False), "not_satisfied"),
            (make(allotment_required=True, lender_is_military_welfare_or_relief_society=DROP), "unable_to_determine"),
        ))

    def test_prepayment(self):
        self.table("MLA-PROHIBIT-PREPAYMENT", (
            (good_case(), "satisfied"),
            (make(terms__prepayment_permitted=False), "not_satisfied"),
            (make(terms__prepayment_penalty_fee=True), "not_satisfied"),
            (make(terms__prepayment_penalty_fee=DROP), "unable_to_determine"),
        ))


MLAContractTests = contract_tests(
    "mla", evaluate_mla, validate_mla_rule_pack, validate_mla_decision_record, server, good_case,
    ("MAPR greater than 36 percent", "more than four installments", "30 days prior to that time",
     "later than 60 days after the time", "30 days or fewer"))


class SampleCaseTests(unittest.TestCase):
    """The sample cases of the fixture. The shared loan files get them in a later step."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((Path(__file__).parent / "fixtures" / "regimes" / "mla.json").read_text(encoding="utf-8"))

    def test_the_failing_case(self):
        record = evaluate_mla(self.cases["fails"])
        validate_mla_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        # The three coverage rules say what applies. The safe harbor rule has no outcome that fails.
        self.assertEqual([found.pop(rule_id) for rule_id in sorted(COVERAGE)], ["applies"] * 3)
        self.assertEqual(found.pop("MLA-STATUS-SAFE-HARBOR"), "review_required")
        self.assertEqual({r: o for r, o in found.items() if o not in ("not_satisfied", "unable_to_determine")}, {})
        self.assertEqual(len(record["rule_results"]), 23)
        self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("mla", m["field"]).generic], [])
        self.assertEqual([r for r in outcomes(record) if resolve_rule(r).generic], [])
        examiner.render(record, "mla")  # Raises LimitError when a paragraph does not fit the word limit of the regime.

    def test_the_case_that_is_not_covered(self):
        record = evaluate_mla(self.cases["not_applicable"])
        validate_mla_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_the_catalog_names_each_fact_and_fits_each_finding(self):
        bare = {"case_id": "MLA-TEST-2", "review_date": "2026-11-30"}
        open_rules = make(borrowers=[{"id": "b1", "status_check": {}}], charges=[{}], database_queries=[{}], mapr=DROP,
                          disclosures={"mapr_statement": {}, "payment_obligation": {}, "oral": {}}, refinance={}, terms={},
                          account_access=[{}, {"type": "security_interest_in_deposits"}], vehicle_title_secures_credit=DROP,
                          lender_chartered_bank_savings_or_credit_union=DROP, allotment_required=DROP)
        dated = make(obligation_date=DROP, disclosures__mapr_statement={"provided": True, "date": "2026-11-10"},
                     database_queries=[{"query_date": "2026-11-20"}], application_date=DROP,
                     borrowers=[{"id": "b1", "status_check": {"method": "dod_database", "result": "not_covered"}}])
        fee = make(charges=[charge(type="application_fee", excluded_as_bona_fide_fee=True)],
                   lender_is_federal_credit_union_or_insured_depository=DROP, short_term_small_amount_loan=DROP,
                   credit_card_account=DROP)
        for case in (bare, open_rules, dated, fee, make(review_date="2000-01-01"), self.cases["fails"]):
            record = evaluate_mla(case)
            self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("mla", m["field"]).generic], [])
            examiner.render(record, "mla")

    def labels(self, case, rule_id):
        """The labels of the facts that the examiner paragraph of an unable_to_determine rule names."""
        record = evaluate_mla(case)
        self.assertEqual(outcomes(record)[rule_id], "unable_to_determine", rule_id)
        finding = next(r for r in record["rule_results"] if r["rule_id"] == rule_id)
        return examiner.not_recorded(finding, record, "mla")

    def test_each_unable_to_determine_paragraph_names_one_missing_fact(self):
        # MLA-F10 part 2: a fact that two rules need has a rule-specific name for the second rule.
        cases = (
            ("MLA-STATUS-SAFE-HARBOR", make(borrowers=[{"id": "b1", "status_check": {
                "method": "dod_database", "result": "not_covered", "date": "2026-11-05", "record_kept": True}}],
                obligation_date=DROP, application_date="2026-11-01"), "obligation date for the status check"),
            ("MLA-STATUS-NO-LOOKBACK", make(obligation_date=DROP), "obligation date for database queries"),
            ("MLA-PROHIBIT-ACCOUNT-ACCESS", make(mapr=DROP, account_access=[
                {"type": "security_interest_in_deposits", "other_law": "does_not_prohibit"}]),
             "the MAPR for the access test"),
            ("MLA-PROHIBIT-ACCOUNT-ACCESS", make(credit_type=DROP, account_access=[
                {"type": "security_interest_in_deposits", "other_law": "does_not_prohibit"}]),
             "credit type for the access test"),
            ("MLA-PROHIBIT-ACCOUNT-ACCESS", make(billing_cycle_maprs=[None], account_access=[
                {"type": "security_interest_in_deposits", "other_law": "does_not_prohibit"}]),
             "access test billing cycle MAPRs"),
            ("MLA-CHARGES-AGREED", make(charges=DROP), "charges for the agreement test"),
            ("MLA-CHARGES-AGREED", make(charges=[charge(type="other")], has_finance_charge=True),
             "the finance charge, agreement test"),
            ("MLA-PROHIBIT-VEHICLE-TITLE", make(vehicle_title_secures_credit=True,
                                                lender_chartered_bank_savings_or_credit_union=DROP),
             "creditor charter for the title test"),
            ("MLA-PROHIBIT-ALLOTMENT", make(allotment_required=True, lender_is_military_welfare_or_relief_society=DROP),
             "military relief society status"),
        )
        for rule_id, case, label in cases:
            with self.subTest(rule=rule_id, label=label):
                self.assertEqual(self.labels(case, rule_id), [label])

    def test_the_shared_fact_is_named_for_each_rule_that_needs_it(self):
        record = evaluate_mla(make(mapr=DROP, account_access=[{"type": "security_interest_in_deposits",
                                                                "other_law": "does_not_prohibit"}]))
        fields = {m["field"] for m in record["missing_facts"]}
        self.assertEqual({"mapr", "account_access.mapr"} - fields, set())
        for rule_id, label in (("MLA-RATE-CAP", "the MAPR"), ("MLA-PROHIBIT-ACCOUNT-ACCESS", "the MAPR for the access test")):
            finding = next(r for r in record["rule_results"] if r["rule_id"] == rule_id)
            self.assertEqual(examiner.not_recorded(finding, record, "mla"), [label])

    def test_every_unable_to_determine_rule_of_a_sample_names_a_missing_fact(self):
        sparse = make(borrowers=[{"id": "b1", "status_check": {}}], charges=[{}], database_queries=[{}], mapr=DROP,
                      obligation_date=DROP, application_date=DROP, vehicle_title_secures_credit=True,
                      lender_chartered_bank_savings_or_credit_union=DROP,
                      account_access=[{}, {"type": "security_interest_in_deposits"}])
        bare_terms = make(disclosures={"mapr_statement": {}, "payment_obligation": {}, "oral": {}, "regulation_z": {}},
                          refinance={}, terms={}, allotment_required=True, credit_type=DROP,
                          lender_is_military_welfare_or_relief_society=DROP)
        for case in (sparse, bare_terms, self.cases["fails"]):
            record = evaluate_mla(case)
            for finding in (r for r in record["rule_results"] if r["outcome"] == "unable_to_determine"):
                self.assertTrue(examiner.not_recorded(finding, record, "mla"), finding["rule_id"])

    def test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue(self):
        # Suite convention S-1: the duty is not shown, so a failure is not a violation.
        record = evaluate_mla(make(mapr=40, primary_purpose=DROP))
        self.assertEqual(outcomes(record)["MLA-RATE-CAP"], "not_satisfied")
        self.assertEqual(outcomes(record)["MLA-COVERAGE-PURPOSE"], "unable_to_determine")
        self.assertEqual((record["compliance_result"], record["determination_status"]),
                         ("Potential Issue", "Unable To Determine"))


if __name__ == "__main__":
    unittest.main()


class MLACurrentEvidenceTests(unittest.TestCase):
    def status(self):
        return {"event_date": "2026-12-07", "review_date": "2026-12-07", "application_date": "2026-12-07",
                "obligation_date": "2026-12-07", "subject_ref": "p1", "record_subject_ref": "p1", "method": "dod_database",
                "result": "covered", "check_date": "2026-12-07", "status_as_of_date": "2026-12-07", "record_id": "status-record",
                "source_verified": True, "record_retained": True, "scope_confirmed": True, "offer_kind": "application"}

    def mapr(self):
        return {"event_date": "2026-12-07", "review_date": "2026-12-07", "subject_ref": "p1", "covered_status": "covered",
                "covered_status_evidence_id": "status-record", "covered_credit": True, "coverage_evidence_id": "coverage", "coverage_transaction_ref": "t1", "coverage_term_version": "v1",
                "credit_type": "closed_end", "transaction_ref": "t1", "term_version": "v1", "term_version_verified": True,
                "term_effective_date": "2026-12-07", "calculation_transaction_ref": "t1", "calculation_term_version": "v1",
                "calculation_date": "2026-12-07", "mapr_percent": "36.000000", "calculation_document_id": "calc",
                "calculation_verified": True, "fee_inventory_complete": True, "finance_charge_present": True,
                "fees": [{"fee_id": "interest", "kind": "finance_charge", "amount": "100.00", "included_in_mapr": True},
                         {"fee_id": "insurance", "kind": "credit_insurance", "amount": "20.00", "included_in_mapr": True}]}

    def purchase(self):
        return {"event_date": "2026-12-07", "review_date": "2026-12-07", "transaction_ref": "t1", "term_version": "v1",
                "record_transaction_ref": "t1", "record_term_version": "v1", "property_type": "personal_property",
                "express_purchase": True, "secured_by_purchased_property": True, "purchase_price": "100000.00",
                "financed_principal": "80000.00", "use_inventory_complete": True,
                "financed_uses": [{"use_id": "goods", "kind": "acquisition", "amount": "80000.00"}]}

    def test_person_matched_covered_and_safe_harbor_are_separate(self):
        from compliance_mcp.mla.current import review_status
        data = self.status()
        result = review_status(data)
        self.assertEqual((result["outcome"], result["safe_harbor"]), ("covered", "not_invoked"))
        data["result"] = "not_covered"
        result = review_status(data)
        self.assertEqual((result["outcome"], result["safe_harbor"]), ("not_covered", "supported"))
        data["record_subject_ref"] = "spouse"
        self.assertEqual(review_status(data)["outcome"], "unable_to_determine")
        data["record_subject_ref"] = "p1"
        data["check_date"] = data["status_as_of_date"] = "2026-11-06"
        self.assertEqual(review_status(data)["outcome"], "review_required")
        data.update(event_date="2027-03-03", review_date="2027-03-03", method="institution_simulator")
        self.assertEqual(review_status(data)["safe_harbor"], "not_established")
        data.update(method="dod_database", application_date="2027-03-03", obligation_date="2027-03-03", check_date="2027-03-03", status_as_of_date="2027-03-03")
        held = review_status(data)
        self.assertEqual(held["outcome"], "not_covered")
        self.assertEqual(len(held["policy_rows"]), 5)

    def test_exact_mapr_version_and_required_fee(self):
        from compliance_mcp.mla.current import review_mapr
        data, status = self.mapr(), self.status()
        self.assertEqual(review_mapr(data, status)["outcome"], "satisfied")
        data["mapr_percent"] = "36.000001"
        self.assertEqual(review_mapr(data, status)["outcome"], "not_satisfied")
        data["mapr_percent"] = "36.000000"
        data["fees"][1]["included_in_mapr"] = False
        self.assertEqual(review_mapr(data, status)["outcome"], "not_satisfied")
        data["fees"][1].update(kind="participation_fee", claimed_exemption=True)
        self.assertEqual(review_mapr(data, status)["outcome"], "review_required")
        data["calculation_term_version"] = "v2"
        self.assertEqual(review_mapr(data, status)["outcome"], "unable_to_determine")
        self.assertEqual(review_mapr(self.mapr())["outcome"], "unable_to_determine")
        data = self.mapr()
        data["credit_type"] = "open_end"
        self.assertEqual(review_mapr(data, status)["outcome"], "unable_to_determine")
        data["billing_cycle_id"] = "cycle1"
        self.assertEqual(review_mapr(data, status)["outcome"], "satisfied")
        data["coverage_term_version"] = "v2"
        self.assertEqual(review_mapr(data, status)["outcome"], "unable_to_determine")

    def test_purchase_cash_out_and_ancillary_are_not_conflated(self):
        from compliance_mcp.mla.current import review_purchase_exception
        data = self.purchase()
        self.assertEqual(review_purchase_exception(data)["outcome"], "applies")
        data["financed_principal"] = "80100.00"
        data["financed_uses"].append({"use_id": "cash", "kind": "cash_out", "amount": "100.00"})
        self.assertEqual(review_purchase_exception(data)["outcome"], "does_not_apply")
        data["property_type"] = "vehicle"
        self.assertEqual(review_purchase_exception(data)["outcome"], "review_required")
        data["financed_uses"][1]["kind"] = "ancillary"
        self.assertEqual(review_purchase_exception(data)["outcome"], "review_required")
        data["record_term_version"] = "v2"
        self.assertEqual(review_purchase_exception(data)["outcome"], "unable_to_determine")
        data = self.purchase()
        data["financed_uses"] = [{"use_id": "cash", "kind": "cash_out", "amount": "80000.00"}]
        self.assertEqual(review_purchase_exception(data)["outcome"], "unable_to_determine")

    def test_local_review_preserves_separate_supported_results_and_overall_hold(self):
        from compliance_mcp.mla.current import review_mla_current
        data = self.purchase()
        result = review_mla_current(good_case(), self.status(), self.mapr(), data)
        self.assertEqual((result["outcome"], result["evidence_linkage"]), ("review_required", "matched"))
        self.assertEqual(result["mapr_review"]["outcome"], "satisfied")
        self.assertEqual(result["purchase_review"]["outcome"], "applies")
        data["term_version"] = data["record_term_version"] = "v2"
        self.assertEqual(review_mla_current(good_case(), self.status(), self.mapr(), data)["evidence_linkage"], "unresolved")

    def test_2027_and_source_or_cap_drift_hold(self):
        import shutil
        import tempfile
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.mla import current
        data, status = self.mapr(), self.status()
        data.update(event_date="2027-03-03", review_date="2027-03-03")
        self.assertEqual(current.review_mapr(data, status)["outcome"], "unable_to_determine")
        original = current._release
        def changed():
            lock, pack, settings = original()
            settings["mla.mapr.maximum"]["rows"][0]["value"] = "37"
            return lock, pack, settings
        with patch.object(current, "_release", side_effect=changed), self.assertRaisesRegex(EvaluatorValidationError, "conflicts with the pinned rule"):
            current.review_mapr(self.mapr(), self.status())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(current.ROOT / "suite_data", root / "suite_data")
            shutil.copy2(current.ROOT / "suite.lock.json", root / "suite.lock.json")
            path = root / "suite_data/config/lending.json"
            path.write_bytes(path.read_bytes() + b" ")
            with patch.object(current, "ROOT", root), self.assertRaisesRegex(ValueError, "payload mismatch"):
                current.review_mapr(self.mapr(), self.status())




class MLAContinuityTest(unittest.TestCase):
    def test_march_selection_threshold_and_missing(self):
        from compliance_mcp.mla import current
        from unittest.mock import patch
        select = current.select_setting_with_continuity
        for day in ('2027-03-01', '2027-03-03'):
            data = good_case()
            data.update(obligation_date=day, application_date=day, review_date=day, mapr=36)
            data['borrowers'][0]['status_check']['date'] = day
            data['database_queries'][0].update(query_date=day, status_as_of_date=day)
            result = current.evaluate_mla_continuity(data)
            self.assertEqual(outcomes(result)['MLA-RATE-CAP'], 'satisfied')
            data['mapr'] = 36.01
            self.assertEqual(outcomes(current.evaluate_mla_continuity(data))['MLA-RATE-CAP'], 'not_satisfied')
            with patch.object(current, 'select_setting_with_continuity', side_effect=lambda root, key, event: None if key == 'mla.compliance_dates' else select(root, key, event)):
                self.assertIsNone(current.evaluate_mla_continuity(data))
            data['mapr'] = 36
            def changed(root, key, event):
                value = select(root, key, event)
                return {**value, 'value': '35'} if key == 'mla.mapr.maximum' else value
            with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                self.assertEqual(outcomes(current.evaluate_mla_continuity(data))['MLA-RATE-CAP'], 'not_satisfied')
            data.pop('mapr')
            self.assertEqual(outcomes(current.evaluate_mla_continuity(data))['MLA-RATE-CAP'], 'unable_to_determine')

    def test_historical_card_exemption_without_card_fact_holds(self):
        from compliance_mcp.mla.current import evaluate_mla_continuity
        data = good_case()
        data.update(obligation_date='2017-05-01', application_date='2017-05-01', review_date='2017-05-01')
        data['credit_card_account'] = True
        self.assertIsNone(evaluate_mla_continuity(data))
        del data['credit_card_account']
        self.assertIsNone(evaluate_mla_continuity(data))

    def test_march_purchase_exception_retains_cash_out_hold(self):
        from compliance_mcp.mla.current import review_purchase_exception
        for day in ('2027-03-01', '2027-03-03'):
            data = MLACurrentEvidenceTests().purchase()
            data.update(event_date=day, review_date=day)
            self.assertEqual(review_purchase_exception(data)['outcome'], 'applies')
            data['financed_uses'] = [{'use_id': 'goods', 'kind': 'acquisition', 'amount': '70000.00'},
                                     {'use_id': 'cash', 'kind': 'cash_out', 'amount': '10000.00'}]
            self.assertEqual(review_purchase_exception(data)['outcome'], 'does_not_apply')
            data['use_inventory_complete'] = False
            self.assertEqual(review_purchase_exception(data)['outcome'], 'unable_to_determine')

    def test_march_status_and_complete_mapr_evidence(self):
        from compliance_mcp.mla.current import review_mapr
        fixture = MLACurrentEvidenceTests()
        for day in ('2027-03-01', '2027-03-03'):
            status, data = fixture.status(), fixture.mapr()
            status.update(event_date=day, review_date=day, application_date=day, obligation_date=day,
                          check_date=day, status_as_of_date=day)
            data.update(event_date=day, review_date=day, term_effective_date=day, calculation_date=day)
            self.assertEqual(review_mapr(data, status)['outcome'], 'satisfied')
            data['mapr_percent'] = '36.000001'
            self.assertEqual(review_mapr(data, status)['outcome'], 'not_satisfied')
            data['mapr_percent'] = '36.0'
            data['fee_inventory_complete'] = False
            self.assertEqual(review_mapr(data, status)['outcome'], 'unable_to_determine')


class MLARolloverAndPreemptionTest(unittest.TestCase):
    def test_rollover_requires_matched_covered_credit(self):
        from compliance_mcp.mla.current import review_rollover
        status = MLACurrentEvidenceTests().status()
        day = '2027-03-03'
        status.update(event_date=day, review_date=day, application_date=day, obligation_date=day,
                      check_date=day, status_as_of_date=day)
        data = {'event_date': day, 'review_date': day, 'subject_ref': 'p1',
                'covered_status_evidence_id': 'status-record', 'transaction_ref': 't1',
                'coverage_transaction_ref': 't1', 'coverage_evidence_id': 'coverage', 'covered_credit': True,
                'same_lender_refinance': True, 'covered_at_original': True, 'original_status_evidence_id': 'original-status', 'payday_lender': True,
                'chartered_bank_savings_or_credit_union': False}
        original = dict(status, event_date='2027-03-01', review_date='2027-03-01', application_date='2027-03-01',
                        obligation_date='2027-03-01', check_date='2027-03-01', status_as_of_date='2027-03-01',
                        record_id='original-status')
        self.assertEqual(review_rollover(data, status)['outcome'], 'review_required')
        self.assertEqual(review_rollover(data, status, original)['outcome'], 'not_satisfied')
        data['covered_at_original'] = None
        self.assertEqual(review_rollover(data, status)['outcome'], 'review_required')
        data['covered_at_original'] = True
        data['payday_lender'] = False
        self.assertEqual(review_rollover(data, status)['outcome'], 'review_required')
        data['covered_credit'] = None
        self.assertEqual(review_rollover(data, status)['outcome'], 'unable_to_determine')
        data.update(covered_credit=True, payday_lender=True, same_lender_refinance=False)
        self.assertEqual(review_rollover(data, status)['outcome'], 'does_not_apply')
        status['record_subject_ref'] = 'another-person'
        self.assertEqual(review_rollover(data, status)['outcome'], 'unable_to_determine')

    def test_preemption_keeps_missing_state_law_open(self):
        from compliance_mcp.mla.current import review_preemption
        result = review_preemption({'event_date': '2027-03-03', 'review_date': '2027-03-03'})
        self.assertEqual(result['outcome'], 'review_required')
        self.assertEqual(result['federal_source'], '32 CFR 232.7; 10 USC 987(d)')
        self.assertTrue(any('State-law source' in item for item in result['issues']))


class MLAMinimalEvidenceTest(unittest.TestCase):
    def test_missing_off_file_evidence_is_structured_hold(self):
        from compliance_mcp.mla.current import review_mla_current
        result = review_mla_current(good_case(), None, None, None)
        self.assertEqual(result['outcome'], 'review_required')
        self.assertEqual(result['evidence_linkage'], 'unresolved')
        for key in ('status_review', 'mapr_review', 'purchase_review'):
            self.assertEqual((result[key]['outcome'], result[key]['stage']), ('unable_to_determine', 'evidence_gap'))
