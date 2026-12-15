"""The borrower eligibility evaluator against specs/regimes/elig.md. A test states the facts and the expected outcome."""
import json
import unittest
import unittest.mock
from unittest.mock import patch
from pathlib import Path

import yaml

from compliance_common.pack import EvaluatorValidationError
from compliance_common.templates import examiner
from compliance_common.templates.catalog import _regex, resolve_field, resolve_rule
from compliance_mcp.elig import evaluate_elig, validate_elig_decision_record, validate_elig_rule_pack
from compliance_mcp.elig.adapter import tool_arguments, unavailable
from compliance_mcp.elig.server import server as elig_server
from compliance_mcp.elig.current import evaluate_d15_screen, release_settings
from evaluator_contract import contract_tests, outcomes

SAT, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
REVIEW = "review_required"
DROP = object()  # A change with this value removes the fact.

LOAN = dict(case_id="elig-1", transaction_date="2026-06-01", act_title="II", lender_kind="association",
            similar_entity_participation=False, speculative_appreciation_primary_factor=False)
NOT_PM = dict(finances_processing_marketing=False)
NOT_A_PRODUCER = dict(owns_agricultural_land=False, produces_agricultural_products=False,
                      produces_or_harvests_aquatic_products=False)
PRODUCTION = dict(full_time_farmer=True, includes_nonagricultural_credit=False, total_credit_primarily_agricultural=True,
                  preferred_part_time_farmer=False, business_essentially_other_than_farming=False)


ALL_RULES = ("ELIG-COVERAGE", "ELIG-BORROWER-CATEGORY", "ELIG-PERSON-STATUS", "ELIG-LEGAL-ENTITY", "ELIG-FARMER",
             "ELIG-AQUATIC", "ELIG-SPECULATION", "ELIG-TOTAL-AGRICULTURAL", "ELIG-NONFARM-PURPOSE", "ELIG-PM-ELIGIBILITY",
             "ELIG-PM-BASIS", "ELIG-PM-DOCUMENTATION", "ELIG-PM-INTENT", "ELIG-PM-INTEGRATION", "ELIG-SERVICE-BORROWER",
             "ELIG-SERVICE-PURPOSE", "ELIG-SERVICE-LIMIT", "ELIG-RURAL-HOMEOWNER", "ELIG-RURAL-AREA", "ELIG-RURAL-DWELLING",
             "ELIG-RURAL-PRICE", "ELIG-RURAL-PURPOSE", "ELIG-RURAL-ONE-HOME")
# The rules that read each fact that two or more rules read (`compliance_mcp/elig/rules.py`).
_PRODUCER_READERS = ("ELIG-FARMER", "ELIG-PM-ELIGIBILITY", "ELIG-RURAL-HOMEOWNER")
_AQUATIC_READERS = ("ELIG-AQUATIC", "ELIG-PM-ELIGIBILITY", "ELIG-RURAL-HOMEOWNER")
_PREFERRED_READERS = ("ELIG-TOTAL-AGRICULTURAL", "ELIG-NONFARM-PURPOSE")
SHARED_FIELDS = {
    "borrower_type": ("ELIG-PERSON-STATUS", "ELIG-LEGAL-ENTITY", "ELIG-PM-ELIGIBILITY", "ELIG-PM-DOCUMENTATION",
                      "ELIG-PM-INTENT", "ELIG-RURAL-HOMEOWNER"),
    "transaction_date": ("ELIG-PM-ELIGIBILITY", "ELIG-SERVICE-PURPOSE", "ELIG-RURAL-AREA"),
    "owns_agricultural_land": _PRODUCER_READERS,
    "produces_agricultural_products": _PRODUCER_READERS,
    "produces_or_harvests_aquatic_products": _AQUATIC_READERS,
    "aquatic_for_economic_gain": _AQUATIC_READERS,
    "aquatic_in_open_waters_uncontrolled": _AQUATIC_READERS,
    "includes_nonagricultural_credit": _PREFERRED_READERS,
    "other_credit_kinds": _PREFERRED_READERS,
    "preferred_part_time_farmer": _PREFERRED_READERS,
    "loan_closed": ("ELIG-PM-DOCUMENTATION", "ELIG-PM-INTENT"),
    "closing_date": ("ELIG-PM-DOCUMENTATION", "ELIG-PM-INTENT"),
    "borrower_will_occupy_as_principal_residence": ("ELIG-RURAL-HOMEOWNER", "ELIG-RURAL-DWELLING"),
}


def rule_id_matches(glob, rule_id):
    return bool(_regex(glob).match(rule_id))


def change(base, **changes):
    value = {**base, **changes}
    return {k: v for k, v in value.items() if v is not DROP}


def farmer(**changes):
    base = dict(LOAN, eligibility_basis="farmer", borrower_type="individual", citizenship_status="us_citizen",
                owns_agricultural_land=True, produces_agricultural_products=True, **NOT_PM, **PRODUCTION)
    return change(base, **changes)


def aquatic(**changes):
    base = dict(LOAN, eligibility_basis="aquatic", borrower_type="individual", citizenship_status="permanent_resident",
                produces_or_harvests_aquatic_products=True, aquatic_for_economic_gain=True,
                aquatic_in_open_waters_uncontrolled=True, **NOT_PM, **PRODUCTION)
    return change(base, **changes)


def processing(**changes):
    """A legal entity on path 2."""
    base = dict(LOAN, eligibility_basis="processing_marketing", borrower_type="legal_entity",
                entity_established_under_us_state_or_tribal_law=True, entity_authorized_to_conduct_business=True,
                pm_relied_path=2, eligible_owner_percent=60, eligible_owners_regularly_produce_throughput=True,
                eligibility_documentation_in_file=True, eligibility_documentation_date="2026-05-01",
                maintenance_plan_in_file=True, maintenance_plan_date="2026-05-01", loan_closed=True,
                closing_date="2026-06-01")
    return change(base, **changes)


def extension(**changes):
    """A legal entity on path 5 with no eligible ownership."""
    base = processing(pm_relied_path=5, eligible_owner_percent=0, eligible_owners_regularly_produce_throughput=False,
                      eligible_owner_regular_throughput_percent=0, direct_extension_of_eligible_borrower=True,
                      created_primarily_for_eligible_borrower_throughput=True, supports_eligible_borrower_operation=True,
                      functionally_integrated=True, eligible_borrower_percent_of_entity_throughput=20,
                      percent_of_eligible_borrower_output_received=0, integration_considered_shared_resources=True,
                      integration_considered_coordination_or_reliance=True,
                      integration_considered_economic_dependence=True)
    return change(base, **changes)


def service(**changes):
    # Section 1.7(a) of the Act is in title I (ELIG-F21).
    base = dict(LOAN, act_title="I", eligibility_basis="farm_related_service", borrower_type="individual",
                furnishes_services_to_farmers=True, services_directly_related_to_agricultural_production=True,
                farm_service_income_percent=60, service_financed_activity="farm_related_service",
                lender_operates_under_section_1_7a=True, loan_proceeds_uses=["equipment", "initial_working_capital"],
                **NOT_PM)
    return change(base, **changes)


def rural(**changes):
    base = dict(LOAN, eligibility_basis="rural_home", borrower_type="individual", resides_in_rural_area=True,
                home_in_state_or_puerto_rico=True, home_setting="town_or_village", town_population=2500,
                dwelling_single_family=True, borrower_will_own_home=True,
                borrower_will_occupy_as_principal_residence=True, price_determination_basis="housing_data",
                home_value=250000, housing_data_75th_percentile_value=250000,
                price_data_source_credible_independent_recognized=True, rural_loan_purpose="buy",
                rural_homes_with_system_loan_after_loan=1, **NOT_PM, **NOT_A_PRODUCER)
    return change(base, **changes)


class CurrentD15Tests(unittest.TestCase):
    def test_part_time_and_other_needs_evidence(self):
        part = {"applies": True, "second_approval": True, "second_approval_date": "2027-03-03",
                "stressed_cash_flow": True, "stressed_cash_flow_date": "2027-03-03"}
        other = {"applies": True, "repayment_source_verified": True, "repayment_source_date": "2027-03-03",
                 "verified_need": "100.00", "verified_need_date": "2027-03-03",
                 "repayment_capacity": "90.00", "repayment_capacity_date": "2027-03-03", "proposed_amount": "90.00"}
        evidence = {"event_date": "2027-03-03", "borrowers": [{"id": "a", "part_time": part, "other_needs": other}]}
        found = evaluate_d15_screen(evidence)
        self.assertEqual((found["borrowers"][0]["part_time"], found["borrowers"][0]["other_needs"]), ("met", "met"))
        self.assertEqual(found["overall_policy"], "review")
        self.assertEqual(found["legal_result"], "not_evaluated")
        other["proposed_amount"] = "90.01"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["other_needs"], "review")
        other["proposed_amount"] = "90.00"
        other["repayment_capacity"] = "120.00"
        other["proposed_amount"] = "100.00"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["other_needs"], "met")
        other["proposed_amount"] = "100.01"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["other_needs"], "review")
        part.pop("second_approval_date")
        other["repayment_source_verified"] = False
        found = evaluate_d15_screen(evidence)["borrowers"][0]
        self.assertEqual((found["part_time"], found["other_needs"]), ("review", "review"))
        part["second_approval_date"] = "2027-03-03"
        part["second_approval_date"] = "2027-03-04"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["part_time"], "review")
        part["second_approval_date"] = "2027-03-03"
        part.pop("stressed_cash_flow")
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["part_time"], "review")
        part["stressed_cash_flow"] = True
        other["repayment_source_verified"] = True
        other["proposed_amount"] = "100.00"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["other_needs"], "met")
        other["repayment_source_date"] = "2027-03-04"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["other_needs"], "review")
        other["repayment_source_date"] = "2027-03-03"
        other.pop("repayment_capacity")
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["other_needs"], "review")
        part["applies"] = False
        other["applies"] = False
        found = evaluate_d15_screen(evidence)["borrowers"][0]
        self.assertEqual((found["part_time"], found["other_needs"]), ("does_not_apply", "does_not_apply"))
        measure = {"agricultural": "60", "total": "100", "as_of": "2027-03-03", "independently_reviewed": True}
        evidence["borrowers_complete"] = True
        evidence["borrowers"][0].update(request=measure, aggregate=measure)
        self.assertEqual(evaluate_d15_screen(evidence)["overall_policy"], "met")

    def test_part_time_and_other_needs_unsupported_policy_hold(self):
        evidence = {"event_date": "2027-03-03", "borrowers": [{"id": "a", "part_time": {"applies": False},
                     "other_needs": {"applies": False}}]}
        lock, settings = release_settings()
        with patch("compliance_mcp.elig.current.release_settings", return_value=(lock, settings)):
            settings["lender.d15.part_time_approval"]["rows"][0]["value"] = "unknown alternate"
            settings["lender.d15.other_needs_cap"]["rows"][0]["value"] = "unknown alternate"
            found = evaluate_d15_screen(evidence)["borrowers"][0]
            self.assertEqual((found["part_time"], found["other_needs"]), ("review", "review"))
        evidence["event_date"] = "2027-03-02"
        found = evaluate_d15_screen(evidence)["borrowers"][0]
        self.assertEqual((found["part_time"], found["other_needs"]), ("review", "review"))

    def test_processing_boundary_on_the_sealed_snapshot(self):
        _, settings = release_settings()
        row = settings["elig.processing_marketing.ownership"]["rows"][0]
        self.assertEqual((row["start"], row["end"], row["value"]["minority_min_percent"],
                          row["value"]["minority_throughput_percent"]), ("2026-12-07", "2026-12-08", "25", "20"))
        facts = dict(transaction_date="2026-12-07", eligible_owner_percent=25,
                     eligible_owner_regular_throughput_percent=20, eligible_owners_regularly_produce_throughput=True,
                     eligible_owners_have_management_representation=True,
                     eligible_owners_have_majority_voting_control=False,
                     eligible_owners_are_majority_of_controlling_persons=False,
                     direct_extension_of_eligible_borrower=False, **NOT_A_PRODUCER)
        self.assertIn(4, evaluate_elig(processing(**facts))["elig_evaluation"]["processing_marketing_paths_met"])
        facts["eligible_owner_percent"] = 24.99
        self.assertNotIn(4, evaluate_elig(processing(**facts))["elig_evaluation"]["processing_marketing_paths_met"])
        facts["eligible_owner_percent"] = 25
        facts["eligible_owner_regular_throughput_percent"] = 19.99
        self.assertNotIn(4, evaluate_elig(processing(**facts))["elig_evaluation"]["processing_marketing_paths_met"])

    def test_each_borrower_and_both_documented_measures(self):
        measure = {"agricultural": "50.01", "total": "100.00", "as_of": "2027-03-03", "independently_reviewed": True}
        evidence = {"event_date": "2027-03-03", "borrowers_complete": True,
                    "borrowers": [{"id": "a", "request": measure, "aggregate": measure},
                                  {"id": "b", "request": {**measure, "agricultural": "50.00"}, "aggregate": measure}]}
        found = evaluate_d15_screen(evidence)
        self.assertEqual([b["result"] for b in found["borrowers"]], ["meets_screen", "review"])
        self.assertEqual(found["legal_result"], "not_evaluated")
        self.assertEqual(found["borrower_inventory"], "complete")
        evidence["borrowers"][0]["aggregate"] = {**measure, "independently_reviewed": False}
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["result"], "review")
        evidence["borrowers_complete"] = False
        self.assertEqual(evaluate_d15_screen(evidence)["borrower_inventory"], "review")

    def test_dated_policy_and_changed_value(self):
        measure = {"agricultural": "55", "total": "100", "as_of": "2027-03-03", "independently_reviewed": True}
        evidence = {"event_date": "2027-03-03", "borrowers": [{"id": "a", "request": measure, "aggregate": measure}]}
        lock, settings = release_settings()
        with patch("compliance_mcp.elig.current.release_settings", return_value=(lock, settings)):
            self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["result"], "meets_screen")
            settings["lender.d15.request_proceeds_screen"]["rows"][0]["value"] = "more than 60 percent agricultural request allocated proceeds"
            self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["result"], "review")
            settings["lender.d15.request_proceeds_screen"]["rows"][0]["value"] = "more than 50 percent agricultural request allocated proceeds"
            settings["lender.d15.aggregate_credit_screen"]["rows"][0]["value"] = "more than 60 percent agricultural documented aggregate credit"
            self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["aggregate"], "review")
        evidence["event_date"] = "2027-03-02"
        self.assertEqual(evaluate_d15_screen(evidence)["borrowers"][0]["result"], "review")
        with patch("compliance_mcp.elig.current.verify_release", side_effect=ValueError("release drift")):
            with self.assertRaisesRegex(ValueError, "release drift"):
                evaluate_d15_screen(evidence)



class EligCase(unittest.TestCase):
    def check(self, rule_id, expected, value):
        record = evaluate_elig(value)
        self.assertEqual(outcomes(record)[rule_id], expected)
        return record

    def missing(self, record):
        return {m["field"] for m in record["missing_facts"]}


class GoodCaseTests(EligCase):
    def test_each_category_has_a_compliant_case(self):
        for value in (farmer(), aquatic(), processing(), extension(), service(), rural()):
            with self.subTest(basis=value["eligibility_basis"]):
                record = evaluate_elig(value)
                self.assertEqual((record["final_classification"], record["compliance_result"],
                                  record["determination_status"]), ("Covered", "Compliant", "Determined"))
                self.assertEqual(record["missing_facts"], [])
                self.assertTrue(record["authorities"])

    def test_each_basis_gives_only_its_rules(self):
        common = {"ELIG-COVERAGE", "ELIG-BORROWER-CATEGORY", "ELIG-SPECULATION"}
        person = {"ELIG-PERSON-STATUS", "ELIG-LEGAL-ENTITY"}
        production = {"ELIG-TOTAL-AGRICULTURAL", "ELIG-NONFARM-PURPOSE"}
        guard = {"ELIG-PM-BASIS"}
        expected = {
            "farmer": (farmer(), common | person | production | guard | {"ELIG-FARMER"}),
            "aquatic": (aquatic(), common | person | production | guard | {"ELIG-AQUATIC"}),
            "processing_marketing": (processing(), common | person | {
                "ELIG-PM-ELIGIBILITY", "ELIG-PM-DOCUMENTATION", "ELIG-PM-INTENT", "ELIG-PM-INTEGRATION"}),
            "farm_related_service": (service(), common | guard | {
                "ELIG-LEGAL-ENTITY", "ELIG-SERVICE-BORROWER", "ELIG-SERVICE-PURPOSE", "ELIG-SERVICE-LIMIT"}),
            "rural_home": (rural(), common | guard | {f"ELIG-RURAL-{n}" for n in (
                "HOMEOWNER", "AREA", "DWELLING", "PRICE", "PURPOSE", "ONE-HOME")}),
        }
        for basis, (value, rules) in expected.items():
            with self.subTest(basis=basis):
                self.assertEqual(set(outcomes(evaluate_elig(value))), rules)


class CoverageTests(EligCase):
    rule = "ELIG-COVERAGE"

    def test_applies(self):
        for kind in ("farm_credit_bank", "agricultural_credit_bank", "association"):
            self.check(self.rule, "applies", farmer(lender_kind=kind, act_title="I"))

    def test_does_not_apply(self):
        for value in (farmer(act_title="III", lender_kind="agricultural_credit_bank"),
                      farmer(act_title="III", lender_kind="bank_for_cooperatives"),
                      farmer(lender_kind="bank_for_cooperatives"), farmer(lender_kind="not_farm_credit")):
            record = evaluate_elig(value)
            self.assertEqual(outcomes(record), {self.rule: NA})
            self.assertEqual((record["final_classification"], record["compliance_result"]),
                             ("Not Covered", "Not Applicable"))

    def test_unable_to_determine_gives_the_other_rules(self):
        for changes in ({"act_title": DROP}, {"lender_kind": DROP}, {"similar_entity_participation": DROP},
                        {"lender_kind": "other_financing_institution"}):
            with self.subTest(changes=changes):
                record = self.check(self.rule, UNKNOWN, farmer(**changes))
                self.assertEqual(record["compliance_result"], "Unable To Determine")
                self.assertIn("ELIG-FARMER", outcomes(record))

    def test_title_iii_with_an_association_or_a_bank_keeps_the_other_rules(self):
        # Probes P1b (Farm Credit Bank) and P1c (association): a recorded failure must not be hidden.
        for kind in ("association", "farm_credit_bank"):
            with self.subTest(kind=kind):
                record = evaluate_elig(farmer(act_title="III", lender_kind=kind,
                                              speculative_appreciation_primary_factor=True))
                self.assertEqual(outcomes(record)[self.rule], UNKNOWN)
                self.assertEqual(outcomes(record)["ELIG-SPECULATION"], FAIL)
                self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_a_recorded_failure_with_coverage_not_determined(self):
        # Suite convention S-1: Potential Issue and status Unable To Determine, not Non-Compliant.
        record = evaluate_elig(farmer(act_title=DROP, speculative_appreciation_primary_factor=True))
        self.assertEqual(outcomes(record)[self.rule], UNKNOWN)
        self.assertEqual(outcomes(record)["ELIG-SPECULATION"], FAIL)
        self.assertEqual((record["final_classification"], record["compliance_result"], record["determination_status"]),
                         ("Unable To Determine", "Potential Issue", "Unable To Determine"))

    def test_title_iii_with_an_association_gives_unable_to_determine(self):
        record = self.check(self.rule, UNKNOWN, farmer(act_title="III", lender_kind="association"))
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertIn("ELIG-FARMER", outcomes(record))

    def test_title_iii_with_an_unrecorded_lender_is_not_removed(self):
        self.check(self.rule, UNKNOWN, farmer(act_title="III", lender_kind=DROP))

    def test_a_similar_entity_participation_gives_no_other_rule(self):
        for title in ("II", "III"):
            record = evaluate_elig(farmer(similar_entity_participation=True, act_title=title))
            self.assertEqual(outcomes(record), {self.rule: UNKNOWN})
            self.assertEqual(record["compliance_result"], "Unable To Determine")


class BorrowerTests(EligCase):
    def test_category(self):
        rule = "ELIG-BORROWER-CATEGORY"
        self.check(rule, SAT, farmer())
        for value, expected in (("none", FAIL), ("cooperative", UNKNOWN), (DROP, UNKNOWN)):
            record = self.check(rule, expected, farmer(eligibility_basis=value))
            self.assertEqual(set(outcomes(record)), {"ELIG-COVERAGE", rule, "ELIG-SPECULATION"})

    def test_person_status(self):
        rule = "ELIG-PERSON-STATUS"
        for status in ("us_citizen", "permanent_resident", "authorizing_visa"):
            self.check(rule, SAT, farmer(citizenship_status=status))
        self.check(rule, FAIL, farmer(citizenship_status="none_of_these"))
        # Probe B3: the basis `aquatic` with a status that fails.
        self.check(rule, FAIL, aquatic(citizenship_status="none_of_these"))
        self.check(rule, UNKNOWN, farmer(citizenship_status=DROP))
        self.check(rule, UNKNOWN, farmer(borrower_type=DROP))
        self.check(rule, NA, processing())

    def test_legal_entity(self):
        rule = "ELIG-LEGAL-ENTITY"
        self.check(rule, SAT, processing())
        self.check(rule, FAIL, processing(entity_established_under_us_state_or_tribal_law=False))
        self.check(rule, FAIL, processing(entity_authorized_to_conduct_business=False,
                                          entity_established_under_us_state_or_tribal_law=DROP))
        self.check(rule, UNKNOWN, processing(entity_authorized_to_conduct_business=DROP))
        self.check(rule, UNKNOWN, processing(borrower_type=DROP))
        self.check(rule, NA, farmer())
        # Probe B4: the basis `farm_related_service` with a legal entity.
        entity = dict(borrower_type="legal_entity", entity_established_under_us_state_or_tribal_law=True,
                      entity_authorized_to_conduct_business=True)
        self.check(rule, SAT, service(**entity))
        self.check(rule, FAIL, service(**{**entity, "entity_authorized_to_conduct_business": False}))

    def test_farmer(self):
        rule = "ELIG-FARMER"
        self.check(rule, SAT, farmer(owns_agricultural_land=False))
        self.check(rule, SAT, farmer(produces_agricultural_products=DROP))
        self.check(rule, FAIL, farmer(owns_agricultural_land=False, produces_agricultural_products=False))
        self.check(rule, UNKNOWN, farmer(owns_agricultural_land=False, produces_agricultural_products=DROP))

    def test_aquatic(self):
        rule = "ELIG-AQUATIC"
        self.check(rule, SAT, aquatic())
        self.check(rule, FAIL, aquatic(aquatic_in_open_waters_uncontrolled=False))
        self.check(rule, UNKNOWN, aquatic(aquatic_for_economic_gain=DROP))

    def test_speculation(self):
        rule = "ELIG-SPECULATION"
        self.check(rule, SAT, farmer())
        record = self.check(rule, FAIL, farmer(speculative_appreciation_primary_factor=True))
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        record = self.check(rule, UNKNOWN, farmer(speculative_appreciation_primary_factor=DROP))
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertIn("speculative_appreciation_primary_factor", self.missing(record))


class ProductionPurposeTests(EligCase):
    def test_total_agricultural(self):
        rule = "ELIG-TOTAL-AGRICULTURAL"
        short = dict(full_time_farmer=False, includes_nonagricultural_credit=True,
                     total_credit_primarily_agricultural=False, preferred_part_time_farmer=False)
        self.check(rule, FAIL, farmer(**short))
        for name, value in (("full_time_farmer", True), ("includes_nonagricultural_credit", False),
                            ("total_credit_primarily_agricultural", True)):
            with self.subTest(met=name):
                self.check(rule, SAT, farmer(**{**short, name: value}))
            with self.subTest(unrecorded=name):
                self.check(rule, UNKNOWN, farmer(**{**short, name: DROP}))
        with self.subTest(unrecorded="preferred_part_time_farmer"):
            self.check(rule, UNKNOWN, farmer(**{**short, "preferred_part_time_farmer": DROP}))

    def test_preferred_position_kinds(self):
        """ELIG-F04, probe P5: the preferred position covers a mortgage and family needs only."""
        rule = "ELIG-TOTAL-AGRICULTURAL"
        short = dict(full_time_farmer=False, includes_nonagricultural_credit=True,
                     total_credit_primarily_agricultural=False, preferred_part_time_farmer=True)
        self.check(rule, SAT, farmer(other_credit_kinds=["mortgage", "family_needs"], **short))
        self.check(rule, FAIL, farmer(other_credit_kinds=["mortgage", "other"], **short))
        self.check(rule, FAIL, farmer(other_credit_kinds=["other"], **short))
        record = self.check(rule, UNKNOWN, farmer(**short))
        self.assertIn("other_credit_kinds", self.missing(record))
        self.check(rule, UNKNOWN, farmer(other_credit_kinds=[], **short))

    def test_nonfarm_purpose(self):
        rule = "ELIG-NONFARM-PURPOSE"
        other = dict(business_essentially_other_than_farming=True, includes_nonagricultural_credit=True)
        self.check(rule, SAT, farmer())
        self.check(rule, SAT, farmer(**{**other, "includes_nonagricultural_credit": False}))
        self.check(rule, FAIL, farmer(**other))
        self.check(rule, UNKNOWN, farmer(**{**other, "business_essentially_other_than_farming": DROP}))
        self.check(rule, UNKNOWN, farmer(**{**other, "includes_nonagricultural_credit": DROP}))

    def test_nonfarm_purpose_preferred_part_time_farmer(self):
        """Probe P5: the three outcomes for a preferred part-time farmer, and kinds that are not recorded."""
        rule = "ELIG-NONFARM-PURPOSE"
        other = dict(business_essentially_other_than_farming=True, includes_nonagricultural_credit=True,
                     preferred_part_time_farmer=True)
        self.check(rule, REVIEW, farmer(other_credit_kinds=["mortgage", "family_needs"], **other))
        self.check(rule, FAIL, farmer(other_credit_kinds=["mortgage", "other"], **other))
        record = self.check(rule, UNKNOWN, farmer(**other))
        self.assertIn("other_credit_kinds", self.missing(record))
        self.check(rule, UNKNOWN, farmer(other_credit_kinds=[], **other))
        self.check(rule, FAIL, farmer(**{**other, "preferred_part_time_farmer": False}))


class ProcessingEligibilityTests(EligCase):
    rule = "ELIG-PM-ELIGIBILITY"

    def path(self, number, value):
        record = self.check(self.rule, SAT, value)
        self.assertEqual(record["elig_evaluation"]["processing_marketing_paths_met"], [number])

    def test_path_one(self):
        self.path(1, farmer(eligibility_basis="processing_marketing", pm_relied_path=1,
                            borrower_regularly_produces_throughput=True))

    def test_path_two(self):
        self.path(2, processing(eligible_owner_percent=50.01))

    def test_path_three(self):
        for control in ("eligible_owners_have_majority_voting_control",
                        "eligible_owners_are_majority_of_controlling_persons"):
            self.path(3, processing(eligible_owner_percent=10, **{control: True}))

    def test_path_four(self):
        self.path(4, processing(eligible_owner_percent=25, eligible_owner_regular_throughput_percent=20,
                                eligible_owners_have_management_representation=True,
                                eligible_owners_have_majority_voting_control=False,
                                eligible_owners_are_majority_of_controlling_persons=False))

    def test_path_five(self):
        self.path(5, extension())
        self.path(5, extension(eligible_borrower_percent_of_entity_throughput=19,
                               percent_of_eligible_borrower_output_received=50))

    def test_not_satisfied(self):
        record = self.check(self.rule, FAIL, extension(eligible_borrower_percent_of_entity_throughput=19.9,
                                                       percent_of_eligible_borrower_output_received=49.9,
                                                       **NOT_A_PRODUCER))
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_unable_to_determine(self):
        record = self.check(self.rule, UNKNOWN, processing(eligible_owner_percent=DROP))
        self.assertIn("eligible_owner_percent", self.missing(record))

    def met_paths(self, value):
        return evaluate_elig(value)["elig_evaluation"]["processing_marketing_paths_met"]

    def test_ownership_of_exactly_50_percent_is_not_path_two(self):
        # Probe B1: path 2 needs more than 50 percent. Path 3 needs control.
        control = dict(eligible_owners_have_majority_voting_control=True)
        record = self.check(self.rule, SAT, processing(eligible_owner_percent=50, **control))
        self.assertEqual(record["elig_evaluation"]["processing_marketing_paths_met"], [3])
        self.assertEqual(self.met_paths(processing(eligible_owner_percent=50.01)), [2])
        record = self.check(self.rule, UNKNOWN, processing(eligible_owner_percent=50, **NOT_A_PRODUCER))
        self.assertIn("eligible_owners_have_majority_voting_control", self.missing(record))

    def test_path_four_just_under_its_limits(self):
        # Probe B2: 24.99 percent of ownership and 19.99 percent of throughput are each under the limit.
        no_other_path = dict(NOT_A_PRODUCER, eligible_owners_regularly_produce_throughput=True,
                             direct_extension_of_eligible_borrower=False,
                             eligible_owners_have_management_representation=True,
                             eligible_owners_have_majority_voting_control=False,
                             eligible_owners_are_majority_of_controlling_persons=False)
        for owner, throughput in ((24.99, 20), (25, 19.99)):
            with self.subTest(owner=owner, throughput=throughput):
                value = processing(eligible_owner_percent=owner, eligible_owner_regular_throughput_percent=throughput,
                                   **no_other_path)
                record = self.check(self.rule, FAIL, value)
                self.assertEqual(record["elig_evaluation"]["processing_marketing_paths_met"], [])
        self.assertEqual(self.met_paths(processing(eligible_owner_percent=25, eligible_owner_regular_throughput_percent=20,
                                                   **no_other_path)), [4])

    def test_facts_of_path_four_that_conflict(self):
        # Probe B5: 20 percent of the throughput, and no owner regularly produces throughput.
        conflict = dict(eligible_owner_percent=25, eligible_owner_regular_throughput_percent=20,
                        eligible_owners_regularly_produce_throughput=False,
                        eligible_owners_have_management_representation=True)
        record = self.check(self.rule, UNKNOWN, processing(**conflict))
        self.assertEqual(self.missing(record), {"eligible_owner_regular_throughput_percent",
                                                "eligible_owners_regularly_produce_throughput"})
        self.assertEqual(record["compliance_result"], "Potential Issue")
        # The same facts under the limit do not conflict.
        under = processing(**{**conflict, "eligible_owner_regular_throughput_percent": 19.99})
        self.assertNotIn("eligible_owner_regular_throughput_percent", self.missing(evaluate_elig(under)))

    def test_a_date_with_no_pack_value(self):
        record = self.check(self.rule, UNKNOWN, processing(transaction_date="2000-01-01"))
        self.assertIn("transaction_date", self.missing(record))
        self.assertIsNone(record["threshold_record"])


class ProcessingFileTests(EligCase):
    def records(self):
        return (("ELIG-PM-DOCUMENTATION", "eligibility_documentation_in_file", "eligibility_documentation_date"),
                ("ELIG-PM-INTENT", "maintenance_plan_in_file", "maintenance_plan_date"))

    def test_the_documentation_and_the_plan(self):
        for rule, flag, date in self.records():
            with self.subTest(rule=rule):
                self.check(rule, SAT, processing(**{date: "2026-06-01"}))
                self.check(rule, SAT, processing(loan_closed=False, closing_date=DROP, **{date: DROP}))
                self.check(rule, FAIL, processing(**{flag: False}))
                self.check(rule, FAIL, processing(**{date: "2026-06-02"}))
                self.check(rule, SAT, processing(pm_relied_path=DROP, **{date: "2026-06-01"}))
                self.check(rule, UNKNOWN, processing(borrower_type=DROP))
                self.check(rule, NA, processing(borrower_type="individual"))
                self.check(rule, UNKNOWN, processing(**{flag: DROP, date: DROP}))
                self.check(rule, UNKNOWN, processing(**{date: DROP}))
                self.check(rule, UNKNOWN, processing(closing_date=DROP))
                self.check(rule, UNKNOWN, processing(loan_closed=DROP, closing_date=DROP))
                self.check(rule, UNKNOWN, processing(loan_closed=False))

    def test_path_one_does_not_remove_the_duty(self):
        # P3: a legal entity on path 1 keeps the duty of 613.3010(d).
        for rule, flag, date in self.records():
            with self.subTest(rule=rule):
                met = dict(pm_relied_path=1, borrower_regularly_produces_throughput=True, owns_agricultural_land=True)
                self.check(rule, SAT, processing(**met))
                self.check(rule, FAIL, processing(**met, **{flag: False}))
                self.check(rule, FAIL, processing(**met, **{date: "2026-06-02"}))
                # P7: path 1 recorded and not shown. The rule reads no path and names no path fact as missing.
                self.check(rule, SAT, processing(pm_relied_path=1))
                self.check(rule, SAT, processing(**{**met, "borrower_regularly_produces_throughput": False}))
                record = self.check(rule, UNKNOWN, processing(**{**met, "borrower_regularly_produces_throughput": False,
                                                                 flag: DROP, date: DROP}))
                self.assertNotIn("pm_relied_path", self.missing(record))
                self.assertIn(flag, self.missing(record))

    def test_no_failure_before_the_loan_is_made(self):
        # P4: no closing and no documentation. The time limit has not passed.
        for rule, flag, date in self.records():
            with self.subTest(rule=rule):
                open_loan = dict(loan_closed=False, closing_date=DROP, **{date: DROP})
                self.check(rule, UNKNOWN, processing(**open_loan, **{flag: False}))
                self.check(rule, SAT, processing(**open_loan, **{flag: True}))
                self.check(rule, FAIL, processing(**{flag: False}))
                self.check(rule, FAIL, processing(loan_closed=DROP, **{flag: False}))
                self.check(rule, UNKNOWN, processing(loan_closed=DROP, closing_date=DROP, **{flag: False}))
                self.check(rule, UNKNOWN, processing(loan_closed=False, **{flag: False}))

    def test_integration(self):
        rule = "ELIG-PM-INTEGRATION"
        factor = "integration_considered_shared_resources"
        self.check(rule, SAT, extension())
        self.check(rule, FAIL, extension(**{factor: False}))
        self.check(rule, UNKNOWN, extension(**{factor: DROP}))
        self.check(rule, UNKNOWN, extension(pm_relied_path=DROP))
        self.check(rule, NA, processing())
        # P2: path 2 is recorded and only path 5 is met. The duty of (d)(3) stays.
        self.check(rule, UNKNOWN, extension(pm_relied_path=2, **{factor: DROP}))
        # P2b: the same, with one factor recorded as not considered.
        self.check(rule, FAIL, extension(pm_relied_path=2, **{factor: False}))
        # Path 5 and path 2 are met: the recorded path 2 removes the duty.
        self.check(rule, NA, extension(pm_relied_path=2, eligible_owner_percent=60,
                                       eligible_owners_regularly_produce_throughput=True))


class ProcessingBasisTests(EligCase):
    rule = "ELIG-PM-BASIS"

    def test_each_outcome_on_each_basis(self):
        for build in (farmer, aquatic, service, rural):
            with self.subTest(basis=build()["eligibility_basis"]):
                self.check(self.rule, SAT, build(finances_processing_marketing=False))
                self.check(self.rule, FAIL, build(finances_processing_marketing=True))
                record = self.check(self.rule, UNKNOWN, build(finances_processing_marketing=DROP))
                self.assertEqual(self.missing(record), {"finances_processing_marketing"})

    def test_a_farmer_that_finances_a_processing_plant_is_not_compliant(self):
        # Probe P8: the basis is farmer and the loan finances a processing operation.
        record = self.check(self.rule, FAIL, farmer(finances_processing_marketing=True))
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_not_given_for_the_processing_basis(self):
        self.assertNotIn(self.rule, outcomes(evaluate_elig(processing())))
        self.assertNotIn(self.rule, outcomes(evaluate_elig(processing(finances_processing_marketing=True))))

    def test_a_fact_that_is_not_recorded_is_not_compliance(self):
        record = evaluate_elig(farmer(finances_processing_marketing=DROP))
        self.assertEqual(record["compliance_result"], "Potential Issue")


class ServiceTests(EligCase):
    def test_borrower(self):
        rule = "ELIG-SERVICE-BORROWER"
        self.check(rule, SAT, service())
        self.check(rule, FAIL, service(services_directly_related_to_agricultural_production=False))
        self.check(rule, UNKNOWN, service(furnishes_services_to_farmers=DROP))

    def test_purpose(self):
        rule = "ELIG-SERVICE-PURPOSE"
        other = "other_farm_related_business"
        self.check(rule, SAT, service(farm_service_income_percent=DROP))
        self.check(rule, SAT, service(service_financed_activity=other, farm_service_income_percent=50.1))
        self.check(rule, FAIL, service(service_financed_activity=other, farm_service_income_percent=50))
        self.check(rule, FAIL, service(service_financed_activity="not_farm_related"))
        self.check(rule, UNKNOWN, service(service_financed_activity=DROP))
        self.check(rule, UNKNOWN, service(service_financed_activity=other, farm_service_income_percent=DROP))

    def test_limit(self):
        rule = "ELIG-SERVICE-LIMIT"
        under = "lender_operates_under_section_1_7a"
        self.check(rule, SAT, service())
        self.check(rule, SAT, service(loan_proceeds_uses=["capital_structures"]))
        self.check(rule, SAT, service(**{under: DROP}))
        self.check(rule, FAIL, service(loan_proceeds_uses=["equipment", "other"]))
        self.check(rule, UNKNOWN, service(loan_proceeds_uses=["other"], **{under: DROP}))
        self.check(rule, UNKNOWN, service(loan_proceeds_uses=DROP))
        self.check(rule, NA, service(**{under: False}))


class RuralHomeTests(EligCase):
    def test_homeowner(self):
        rule = "ELIG-RURAL-HOMEOWNER"
        self.check(rule, SAT, rural())
        self.check(rule, FAIL, rural(borrower_type="legal_entity"))
        occupy = "borrower_will_occupy_as_principal_residence"
        self.check(rule, REVIEW, rural(resides_in_rural_area=False, **{occupy: True}))
        self.check(rule, FAIL, rural(resides_in_rural_area=False, **{occupy: False}))
        self.check(rule, UNKNOWN, rural(resides_in_rural_area=False, **{occupy: DROP}))
        self.check(rule, FAIL, rural(resides_in_rural_area=False, borrower_type="legal_entity", **{occupy: True}))
        self.check(rule, FAIL, rural(owns_agricultural_land=True))
        self.check(rule, UNKNOWN, rural(owns_agricultural_land=DROP))
        self.check(rule, UNKNOWN, rural(resides_in_rural_area=DROP))

    def test_area(self):
        rule = "ELIG-RURAL-AREA"
        self.check(rule, SAT, rural())
        self.check(rule, SAT, rural(home_setting="open_country", town_population=DROP))
        self.check(rule, FAIL, rural(town_population=2501))
        self.check(rule, FAIL, rural(home_setting="other"))
        self.check(rule, FAIL, rural(home_in_state_or_puerto_rico=False))
        self.check(rule, UNKNOWN, rural(home_setting=DROP))
        self.check(rule, UNKNOWN, rural(town_population=DROP))
        self.check(rule, UNKNOWN, rural(home_in_state_or_puerto_rico=DROP))

    def test_dwelling(self):
        rule = "ELIG-RURAL-DWELLING"
        self.check(rule, SAT, rural())
        self.check(rule, FAIL, rural(borrower_will_own_home=False))
        self.check(rule, UNKNOWN, rural(dwelling_single_family=DROP))

    def test_price(self):
        rule = "ELIG-RURAL-PRICE"
        self.check(rule, SAT, rural())
        record = self.check(rule, REVIEW, rural(price_determination_basis="section_8_0_criteria"))
        self.assertEqual((record["determination_status"], record["compliance_result"]),
                         ("Review Required", "Potential Issue"))
        self.check(rule, REVIEW, rural(home_value=250001, lender_determined_moderately_priced=True))
        self.check(rule, UNKNOWN, rural(home_value=250001))
        self.check(rule, FAIL, rural(home_value=250001, lender_determined_moderately_priced=False))
        self.check(rule, FAIL, rural(price_determination_basis="none"))
        self.check(rule, FAIL, rural(price_data_source_credible_independent_recognized=False))
        for name in ("price_determination_basis", "home_value", "housing_data_75th_percentile_value",
                     "price_data_source_credible_independent_recognized"):
            with self.subTest(unrecorded=name):
                self.check(rule, UNKNOWN, rural(**{name: DROP}))

    def test_purpose(self):
        rule = "ELIG-RURAL-PURPOSE"
        self.check(rule, SAT, rural(rural_loan_purpose="refinance_rural_home_debt"))
        self.check(rule, FAIL, rural(rural_loan_purpose="other"))
        self.check(rule, UNKNOWN, rural(rural_loan_purpose=DROP))

    def test_one_home(self):
        rule = "ELIG-RURAL-ONE-HOME"
        self.check(rule, SAT, rural())
        self.check(rule, FAIL, rural(rural_homes_with_system_loan_after_loan=2))
        self.check(rule, UNKNOWN, rural(rural_homes_with_system_loan_after_loan=DROP))


class MessageTests(EligCase):
    """Each message says what the record shows (ELIG-F09, F11, F13, F14, F15, F19, F23)."""

    def message(self, rule_id, value):
        record = evaluate_elig(value)
        return next(r["message"] for r in record["rule_results"] if r["rule_id"] == rule_id)

    def test_coverage_gives_one_message_for_each_reason(self):
        cases = {
            "title_iii_association": (farmer(act_title="III", lender_kind="association"), "does not lend under it"),
            "title_iii_bank": (farmer(act_title="III", lender_kind="farm_credit_bank"), "a wrong record or a participation"),
            "bank_for_cooperatives": (farmer(lender_kind="bank_for_cooperatives"), "bank for cooperatives"),
            "not_farm_credit": (farmer(lender_kind="not_farm_credit"), "not a Farm Credit institution"),
            "other_financing": (farmer(lender_kind="other_financing_institution"), "other financing institution"),
            "participation": (farmer(similar_entity_participation=True), "similar entity"),
            "not_recorded": (farmer(act_title=DROP), "Not recorded: act_title"),
        }
        seen = set()
        for name, (value, text) in cases.items():
            with self.subTest(reason=name):
                message = self.message("ELIG-COVERAGE", value)
                self.assertIn(text, message)
                seen.add(message)
        self.assertEqual(len(seen), len(cases))

    def test_probes_q5_and_q6_name_no_missing_fact(self):
        # Q5: an other financing institution. Q6: a similar-entity participation. Each coverage fact is recorded.
        for value in (farmer(lender_kind="other_financing_institution"), farmer(similar_entity_participation=True)):
            record = evaluate_elig(value)
            self.assertEqual(record["missing_facts"], [])
            self.assertNotIn("Not recorded", self.message("ELIG-COVERAGE", value))

    def test_the_message_states_the_value_of_the_case(self):
        self.assertIn("2500", self.message("ELIG-RURAL-AREA", rural()))
        self.assertIn("2600", self.message("ELIG-RURAL-AREA", rural(town_population=2600)))
        self.assertIn("persons", self.message("ELIG-RURAL-AREA", rural(town_population=2600)))
        self.assertIn("2 rural homes", self.message("ELIG-RURAL-ONE-HOME", rural(rural_homes_with_system_loan_after_loan=2)))
        self.assertIn("100 percent", self.message("ELIG-SERVICE-PURPOSE", service(
            service_financed_activity="other_farm_related_business", farm_service_income_percent=100)))

    def test_person_status_uses_the_words_of_the_definition(self):
        message = self.message("ELIG-PERSON-STATUS", farmer(citizenship_status="none_of_these"))
        self.assertIn("permanent residency or a visa that authorizes", message)
        self.assertNotIn("lawfully admitted foreign national", message)

    def test_aquatic_names_uncontrolled_conditions(self):
        self.assertIn("uncontrolled conditions", self.message("ELIG-AQUATIC", aquatic()))
        self.assertIn("uncontrolled conditions", self.message("ELIG-AQUATIC", aquatic(aquatic_in_open_waters_uncontrolled=False)))

    def test_integration_names_all_relevant_facts(self):
        message = self.message("ELIG-PM-INTEGRATION", extension())
        self.assertIn("all relevant facts", message)
        self.assertIn("shared resources", message)
        failing = self.message("ELIG-PM-INTEGRATION", extension(integration_considered_economic_dependence=False))
        self.assertIn("economic dependence", failing)

    def test_service_limit_names_the_uses(self):
        message = self.message("ELIG-SERVICE-LIMIT", service(loan_proceeds_uses=["equipment", "other"]))
        self.assertIn("other", message)
        self.assertNotIn("limited authority", message)
        self.assertNotIn("limited authority", self.message("ELIG-SERVICE-LIMIT", service(lender_operates_under_section_1_7a=False)))

    def test_rural_homeowner_review_required_names_the_move(self):
        value = rural(resides_in_rural_area=False)
        self.assertEqual(outcomes(evaluate_elig(value))["ELIG-RURAL-HOMEOWNER"], REVIEW)
        message = self.message("ELIG-RURAL-HOMEOWNER", value)
        self.assertIn("does not reside in a rural area yet", message)
        self.assertIn("reviewer", message)

    def test_other_credit_is_not_agricultural_and_not_aquatic(self):
        value = farmer(full_time_farmer=False, includes_nonagricultural_credit=True,
                       total_credit_primarily_agricultural=False, business_essentially_other_than_farming=True)
        for rule_id in ("ELIG-TOTAL-AGRICULTURAL", "ELIG-NONFARM-PURPOSE"):
            self.assertIn("not agricultural", self.message(rule_id, value).replace("non-agricultural", "not agricultural"))

    def test_file_messages_state_the_dates(self):
        message = self.message("ELIG-PM-DOCUMENTATION", processing(eligibility_documentation_date="2026-07-01"))
        self.assertIn("2026-07-01", message)
        self.assertIn("2026-06-01", message)

    def test_no_message_has_a_modal_or_runs_over_25_words(self):
        for value in (farmer(), farmer(owns_agricultural_land=False, produces_agricultural_products=False),
                      rural(), rural(home_setting="other"), service(), processing()):
            for result in evaluate_elig(value)["rule_results"]:
                self.assertNotIn("must", result["message"].split())
                self.assertLessEqual(len(result["message"].split()), 25)


class RecordTests(unittest.TestCase):
    def test_the_adapter_reads_elig_case(self):
        self.assertEqual(tool_arguments({"elig_case": farmer()})[0], {"case": farmer()})
        self.assertIsNone(tool_arguments({})[0])
        self.assertEqual(unavailable("no case", {})["compliance_result"], "Unable To Determine")


class SampleCaseTests(unittest.TestCase):
    """The sample cases of the fixture. `sample_loan.json` holds the case `elig_case`."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((Path(__file__).parent / "fixtures" / "regimes" / "elig.json").read_text(encoding="utf-8"))

    def test_the_failing_case(self):
        record = evaluate_elig(self.cases["fails"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        # Coverage and the category cannot fail in a covered loan that reaches the rules of a category.
        self.assertEqual((found.pop("ELIG-COVERAGE"), found.pop("ELIG-BORROWER-CATEGORY")), ("applies", SAT))
        self.assertEqual({rule_id: o for rule_id, o in found.items() if o not in (FAIL, UNKNOWN)}, {})
        self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("elig", m["field"]).generic], [])
        self.assertEqual([r for r in outcomes(record) if resolve_rule(r).generic], [])
        examiner.render(record, "elig")  # Raises LimitError when a paragraph does not fit the word limit of the regime.

    def test_the_case_that_fails_the_basis_guard(self):
        record = evaluate_elig(self.cases["fails_pm_basis"])
        self.assertEqual(outcomes(record)["ELIG-PM-BASIS"], FAIL)
        self.assertEqual(record["compliance_result"], "Non-Compliant")
        self.assertFalse(resolve_rule("ELIG-PM-BASIS").generic)
        examiner.render(record, "elig")

    def test_the_case_that_is_not_covered(self):
        record = evaluate_elig(self.cases["not_applicable"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_the_catalog_text_is_short(self):
        path = Path(__file__).parents[1] / "compliance_common" / "templates" / "catalog" / "elig.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for entry in data["rules"]:
            self.assertNotIn("refer", entry, entry["match"])
            self.assertLessEqual(len(entry["action"].split()), 14, entry["match"])
        for entry in data["fields"]:
            self.assertTrue(any(rule_id_matches(entry["rule"], rule_id) for rule_id in ALL_RULES), entry["match"])
            self.assertLessEqual(len(entry["label"].split()), 6, entry["match"])
            self.assertLessEqual(len(entry["why"].split()), 14, entry["match"])

    def test_a_shared_field_names_each_rule_that_reads_it(self):
        """ELIG-F10 item 2: the `rule` glob of a field matches each rule that reads the field."""
        for name, readers in SHARED_FIELDS.items():
            entry = resolve_field("elig", name)
            for rule_id in readers:
                with self.subTest(field=name, rule=rule_id):
                    self.assertTrue(rule_id_matches(entry.rule, rule_id), entry.rule)

    def test_each_unable_to_determine_paragraph_names_its_missing_fact(self):
        """ELIG-F10: drop each fact in turn. Each rule that is then `unable_to_determine` names a missing fact."""
        for build in (farmer, aquatic, processing, extension, service, rural):
            base = build()
            for name in base:
                if name in ("case_id", "transaction_date"):
                    continue
                with self.subTest(case=build.__name__, dropped=name):
                    record = evaluate_elig(change(base, **{name: DROP}))
                    for result in record["rule_results"]:
                        if result["outcome"] != UNKNOWN:
                            continue
                        finding = {"rule_id": result["rule_id"], "subject_id": None}
                        self.assertTrue(examiner.not_recorded(finding, record, "elig"), result["rule_id"])

    def test_the_catalog_uses_the_words_of_the_text(self):
        coverage = resolve_rule("ELIG-COVERAGE").action
        for words in ("other financing institutions", "similar-entity participations", "title III"):
            self.assertIn(words, coverage)
        self.assertEqual(resolve_rule("ELIG-TOTAL-AGRICULTURAL").cite.count("12 CFR 613.3005"), 1)
        self.assertNotIn("must", resolve_rule("ELIG-TOTAL-AGRICULTURAL").requirement.split())
        self.assertIn("move to the home", resolve_rule("ELIG-RURAL-HOMEOWNER").action)
        self.assertIn("resides", resolve_field("elig", "resides_in_rural_area").label)
        self.assertEqual(resolve_field("elig", "business_essentially_other_than_farming").route, "refer")
        self.assertIn("essentially other than farming", resolve_field("elig", "business_essentially_other_than_farming").label)
        self.assertIn("not agricultural and not aquatic", resolve_field("elig", "includes_nonagricultural_credit").why)
        self.assertIn("agricultural", resolve_field("elig", "owns_agricultural_land").why)
        self.assertIn("principal residence", resolve_field("elig", "borrower_will_occupy_as_principal_residence").why)
        self.assertIn("section 1.7(a)", resolve_rule("ELIG-SERVICE-LIMIT").requirement)
        self.assertNotIn("foreign national lawfully", resolve_rule("ELIG-PERSON-STATUS").requirement)
        self.assertIn("qualifying visa", resolve_rule("ELIG-PERSON-STATUS").requirement)

    def test_the_regime_file_follows_the_forms(self):
        meta = yaml.safe_load((Path(__file__).parents[1] / "compliance_mcp" / "elig" / "regime.yaml").read_text(encoding="utf-8"))
        self.assertEqual(meta["narrative_contract"], 2)
        self.assertLessEqual(meta["examiner_limit"], 60)
        self.assertEqual(meta["title"], "Eligibility of the borrower and scope of financing")
        for limit in ("other financing institution", "similar-entity participation", "policy and procedures", "meaning of a recorded finding"):
            self.assertIn(limit, meta["scope_note"])

    def test_each_fact_of_the_input_has_a_field_entry(self):
        schema = json.loads((Path(__file__).parents[1] / "compliance_mcp" / "elig" / "pack" / "input.schema.json")
                            .read_text(encoding="utf-8"))
        # These two inputs are not facts that the evaluator reports as missing.
        facts = set(schema["properties"]) - {"case_id", "evidence"}
        self.assertEqual(sorted(name for name in facts if resolve_field("elig", name).generic), [])


EligContractTests = contract_tests(
    "elig", evaluate_elig, validate_elig_rule_pack, validate_elig_decision_record, elig_server, farmer,
    ("more than 50 percent", "at least 25 percent", "20 percent or more", "At least 20 percent", "At least 50 percent",
     "not more than 2,500 persons"))


if __name__ == "__main__":
    unittest.main()


class CurrentEligibilityThresholdTest(unittest.TestCase):
    @unittest.mock.patch('compliance_common.decision.datetime')
    def test_population_change_drives_current_rule_and_preserves_historical(self, clock):
        from datetime import datetime, UTC
        clock.now.return_value = datetime(2026, 1, 1, tzinfo=UTC)
        from compliance_mcp.elig import current
        case = rural(transaction_date='2027-03-03')
        historical = evaluate_elig(case)
        result = current.evaluate_elig_current(case)
        def outcome(record):
            return next(row['outcome'] for row in record['rule_results'] if row['rule_id'] == 'ELIG-RURAL-AREA')
        self.assertEqual(outcome(result), SAT)
        select = current.select_setting_with_continuity
        def mutated(root, key, day):
            selected = select(root, key, day)
            return dict(selected, value='2499') if key == 'elig.rural_area.population' else selected
        with patch.object(current, 'select_setting_with_continuity', side_effect=mutated):
            self.assertEqual(outcome(current.evaluate_elig_current(case)), FAIL)
        self.assertEqual(evaluate_elig(case), historical)
