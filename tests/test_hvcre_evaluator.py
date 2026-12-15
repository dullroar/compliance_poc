import unittest

from compliance_mcp.hvcre import evaluate_hvcre, validate_hvcre_decision_record, validate_hvcre_rule_pack
from compliance_mcp.hvcre.server import server
from evaluator_contract import contract_tests, outcomes

PROPERTY = {"one_to_four_family_residential": False, "agricultural_or_aquatic_land": False, "agricultural_or_aquatic_needs": False, "bona_fide_farmer": False, "existing_income_producing": False, "improvement_to_existing_income_producing": False,
            "commercial_real_property_project": True}
AGRI = {"agricultural_or_aquatic_land": True, "agricultural_or_aquatic_needs": True, "bona_fide_farmer": True}
CAPITAL = {"as_completed_value": 1000000, "value_basis": "appraisal", "ltv_ratio": 70, "loan_category": "construction_commercial", "contributions": {"cash": 100000},
           "contributed_before_advances": True, "contractually_retained_until_reclassified": True}


def case(**changes):
    """An ADC project that meets the definition and fails every exclusion (so: HVCRE)."""
    value = dict(loan_date="2026-06-01", credit_facility_amount=900000, secured_by_land_or_improved_real_property=True, primarily_finances_adc=True,
                 purpose_income_producing=True, dependent_on_future_income_or_sales=True, property=dict(PROPERTY), capital=dict(CAPITAL))
    value.update(changes)
    return value


def without(value, *path):
    """A copy of the case with one fact not recorded."""
    out = dict(value)
    if len(path) == 1:
        del out[path[0]]
    else:
        out[path[0]] = without(out[path[0]], *path[1:])
    return out


def cls(**changes):
    return evaluate_hvcre(case(**changes))["final_classification"]


def verdict(record):
    return (record["final_classification"], record["determination_status"])


def missing_fields(record):
    return {m["field"] for m in record["missing_facts"]}


class HVCRECurrentTableTests(unittest.TestCase):
    def test_agriculture_authorities_are_pinned_but_facts_are_supplied(self):
        from compliance_mcp.hvcre.rules import _pack
        ids = {source["id"] for source in _pack().manifest["sources"]}
        self.assertIn("ecfr-12-cfr-619-9025-2026-12-10", ids)
        self.assertIn("ecfr-12-cfr-613-3000-2026-12-10", ids)
        value = case(property={**PROPERTY, "agricultural_or_aquatic_land": True,
                               "agricultural_or_aquatic_needs": True, "bona_fide_farmer": None})
        self.assertEqual(outcomes(evaluate_hvcre(value))["HVCRE-EXCL-AGRICULTURAL"], "unable_to_determine")

    def test_dated_category_boundaries_and_absence(self):
        from compliance_mcp.hvcre.current import select_ltv_limit as check
        for category, limit in (("raw_land", "65"), ("construction_commercial", "80")):
            result = check("2026-02-25", category, limit)
            self.assertEqual((result["row"], result["outcome"]), ("hvcre-ltv-snapshot", "within_limit"))
        self.assertEqual(check("2026-02-25", "raw_land", "65.01")["outcome"], "above_limit")
        self.assertEqual(check("2026-02-25", "owner_occupied_residential", "85.01")["outcome"], "review_required")
        for day in ("2024-12-31", None):
            self.assertEqual(check(day, "raw_land", "65")["outcome"], "unable_to_determine")

    def test_registry_category_mutation(self):
        from unittest.mock import patch
        from compliance_mcp.hvcre import current
        original = current._release
        def changed():
            lock, settings = original()
            table = settings["hvcre.appendix_a.ltv_limits"]["rows"][0]["value"]
            next(v for v in table if v["category"] == "raw_land")["percent"] = "60"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed):
            self.assertEqual(current.select_ltv_limit("2026-02-25", "raw_land", "65")["outcome"], "above_limit")
            self.assertEqual(current.select_ltv_limit("2026-02-25", "construction_commercial", "65")["outcome"], "within_limit")

    def test_legal_and_adoption_dates_remain_distinct(self):
        from compliance_mcp.hvcre.current import review_transition
        for day, legal, adoption in (("2024-12-31", "before", "unknown"),
                                     ("2025-01-01", "on_or_after", "unknown"),
                                     ("2025-01-02", "on_or_after", "unknown"),
                                     ("2025-12-31", "on_or_after", "unknown"),
                                     ("2026-01-01", "on_or_after", "on_or_after"),
                                     ("2026-01-02", "on_or_after", "on_or_after")):
            result = review_transition(day, "2026-10-07", False)
            self.assertEqual((result["legal_boundary"], result["adoption"]), (legal, adoption))
            if day != "2026-01-02":
                self.assertEqual(result["outcome"], "review_required")
        self.assertEqual(review_transition("2026-01-02", "2026-10-08", False)["outcome"], "supported")
        self.assertEqual(review_transition("2026-01-02", "2026-10-07", True)["outcome"], "review_required")

    def test_legal_boundary_mutation_does_not_change_adoption(self):
        from unittest.mock import patch
        from compliance_mcp.hvcre import current
        original = current._release
        def changed():
            lock, settings = original()
            settings["hvcre.definition.conditions"]["rows"][0]["value"]["origination_exclusion_before"] = "2025-07-01"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed):
            result = current.review_transition("2025-06-01", "2026-10-07", False)
        self.assertEqual((result["legal_boundary"], result["adoption"]), ("before", "unknown"))

    def test_current_review_retains_failed_reclassification_and_date_hold(self):
        from compliance_mcp.hvcre.current import review_hvcre_current
        value = case(loan_date="2027-03-03", reclassified_to_non_hvcre=True,
                     development_substantially_complete=False,
                     property={**PROPERTY, "cash_flow_sufficient_for_permanent": True})
        result = review_hvcre_current(value, "2027-03-03")
        self.assertEqual(result["outcome"], "review_required")
        self.assertEqual(result["ltv_review"]["outcome"], "within_limit")
        self.assertEqual(result["transition_review"]["adoption"], "on_or_after")
        self.assertEqual(result["transition_review"]["legal_boundary"], "on_or_after")
        self.assertEqual(outcomes(result["historical_native_decision"])["HVCRE-RECLASS-CONDITIONS"], "not_satisfied")


class HVCREDefinitionTests(unittest.TestCase):
    def test_project_meeting_the_definition_with_no_exclusion_is_hvcre(self):
        r = evaluate_hvcre(case())
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("HVCRE", "Compliant"))
        self.assertEqual(r["hvcre_evaluation"]["capital_required"], "150000.00")

    def test_definition_not_recorded_small_loan(self):
        r = evaluate_hvcre(without(case(credit_facility_amount=100000), "purpose_income_producing"))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Non-HVCRE", "Determined"), "Compliant"))
        self.assertEqual(outcomes(r)["HVCRE-DEFINITION"], "unable_to_determine")
        self.assertEqual(outcomes(r)["HVCRE-EXCL-SMALL-LOAN"], "applies")

    def test_definition_not_recorded_agricultural_exclusion(self):
        value = without(case(property={**PROPERTY, **AGRI,
                                       "farm_property_construction_or_land_development": False}), "primarily_finances_adc")
        r = evaluate_hvcre(value)
        self.assertEqual((verdict(r), r["compliance_result"]), (("Non-HVCRE", "Determined"), "Compliant"))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-AGRICULTURAL"], "applies")

    def test_a_definition_that_does_not_apply_is_not_applicable(self):
        r = evaluate_hvcre(case(primarily_finances_adc=False))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Non-HVCRE", "Determined"), "Not Applicable"))
        r = evaluate_hvcre(case(loan_date="2024-12-31", material_change_after_closing=False))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Non-HVCRE", "Determined"), "Not Applicable"))

    def test_loans_made_before_2025_are_not_hvcre(self):
        self.assertEqual(cls(loan_date="2024-12-31", material_change_after_closing=False), "Non-HVCRE")
        self.assertEqual(cls(loan_date="2026-01-01"), "HVCRE")


class HVCREDateTests(unittest.TestCase):
    def dates(self, **changes):
        r = evaluate_hvcre(case(**changes))
        o = outcomes(r)
        return r, (o["HVCRE-EFFECTIVE"], o["HVCRE-IMPLEMENTATION"])

    def test_closing_dates_with_no_material_change(self):
        for day, expected, classification in (("2024-12-31", ("does_not_apply", "does_not_apply"), "Non-HVCRE"),
                                              ("2025-01-01", ("applies", "does_not_apply"), "Non-HVCRE"),
                                              ("2025-12-31", ("applies", "does_not_apply"), "Non-HVCRE"),
                                              ("2026-01-01", ("applies", "applies"), "HVCRE")):
            with self.subTest(day=day):
                r, got = self.dates(loan_date=day, material_change_after_closing=False)
                self.assertEqual(got, expected)
                self.assertEqual(r["final_classification"], classification)
                self.assertEqual(r["compliance_result"], "Compliant" if classification == "HVCRE" else "Not Applicable")

    def test_a_loan_of_2025_with_no_material_change_is_not_applicable_by_policy(self):
        r, got = self.dates(loan_date="2025-06-30", material_change_after_closing=False)
        self.assertEqual((verdict(r), r["compliance_result"]), (("Non-HVCRE", "Determined"), "Not Applicable"))
        rule_result = next(x for x in r["rule_results"] if x["rule_id"] == "HVCRE-IMPLEMENTATION")
        self.assertEqual((rule_result["outcome"], rule_result["basis"]), ("does_not_apply", "institution_policy"))

    def test_a_material_change_makes_a_new_exposure(self):
        r, got = self.dates(loan_date="2024-06-01", material_change_after_closing=True, material_change_date="2026-03-01")
        self.assertEqual(got, ("applies", "applies"))
        self.assertEqual(verdict(r), ("HVCRE", "Determined"))
        self.assertEqual(self.dates(loan_date="2025-06-01", material_change_after_closing=True, material_change_date="2026-03-01")[1], ("applies", "applies"))
        # A change before the date does not make the loan a new exposure on or after that date.
        self.assertEqual(self.dates(loan_date="2024-06-01", material_change_after_closing=True, material_change_date="2024-09-01")[1],
                         ("does_not_apply", "does_not_apply"))
        self.assertEqual(self.dates(loan_date="2024-06-01", material_change_after_closing=True, material_change_date="2025-09-01")[1],
                         ("applies", "does_not_apply"))

    def test_a_material_change_that_is_not_recorded_is_unable_to_determine(self):
        for day, expected in (("2024-06-01", ("unable_to_determine", "unable_to_determine")), ("2025-06-01", ("applies", "unable_to_determine"))):
            for changes, field in (({}, "material_change_after_closing"),
                                   ({"material_change_after_closing": True}, "material_change_date")):
                with self.subTest(day=day, changes=changes):
                    r, got = self.dates(loan_date=day, **changes)
                    self.assertEqual(got, expected)
                    self.assertEqual(verdict(r), ("Potential HVCRE", "Review Required"))
                    self.assertEqual(r["compliance_result"], "Potential Issue")
                    self.assertIn(field, missing_fields(r))

    def test_a_loan_of_2026_needs_no_material_change_fact(self):
        r, got = self.dates(loan_date="2026-03-01")
        self.assertEqual((got, verdict(r)), (("applies", "applies"), ("HVCRE", "Determined")))

    def test_an_unknown_date_does_not_stop_the_exclusions(self):
        r, got = self.dates(loan_date="2025-06-01", credit_facility_amount=400000)
        self.assertEqual((got[1], verdict(r), r["compliance_result"]), ("unable_to_determine", ("Non-HVCRE", "Determined"), "Compliant"))
        self.assertEqual(self.dates(loan_date="2025-06-01", primarily_finances_adc=False)[0]["compliance_result"], "Not Applicable")

    def test_a_failed_condition_with_an_unknown_date_is_a_potential_issue(self):
        value = case(loan_date="2025-06-01", reclassified_to_non_hvcre=True, development_substantially_complete=False,
                     property={**PROPERTY, "cash_flow_sufficient_for_permanent": True})
        r = evaluate_hvcre(value)
        self.assertEqual((r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Potential Issue"))
        self.assertNotEqual(r["final_classification"], "HVCRE")

    def test_each_part_of_the_definition_is_required(self):
        for part in ("secured_by_land_or_improved_real_property", "primarily_finances_adc", "purpose_income_producing", "dependent_on_future_income_or_sales"):
            with self.subTest(part=part):
                self.assertEqual(cls(**{part: False}), "Non-HVCRE")
                r = evaluate_hvcre(without(case(), part))
                self.assertEqual((r["final_classification"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))
                self.assertIn(part, missing_fields(r))


class HVCREReclassificationTests(unittest.TestCase):
    def reclassified(self, completed=True, cash=True, **changes):
        prop = {**PROPERTY, **changes.pop("property", {})}
        if cash is not None:
            prop["cash_flow_sufficient_for_permanent"] = cash
        value = case(reclassified_to_non_hvcre=True, property=prop, **changes)
        if completed is not None:
            value["development_substantially_complete"] = completed
        return evaluate_hvcre(value)

    def test_reclassified_facilities_are_not_hvcre(self):
        r = self.reclassified()
        self.assertEqual(verdict(r), ("Non-HVCRE", "Determined"))
        self.assertEqual(outcomes(r)["HVCRE-RECLASSIFIED"], "applies")

    def test_a_failed_condition_means_the_facility_is_not_reclassified(self):
        for completed, cash in ((False, True), (True, False), (False, False), (False, None), (None, False)):
            with self.subTest(completed=completed, cash=cash):
                r = self.reclassified(completed=completed, cash=cash)
                self.assertEqual(verdict(r), ("HVCRE", "Determined"))
                self.assertEqual(r["compliance_result"], "Non-Compliant")
                self.assertEqual(outcomes(r)["HVCRE-RECLASSIFIED"], "does_not_apply")
                self.assertEqual(outcomes(r)["HVCRE-RECLASS-CONDITIONS"], "not_satisfied")

    def test_the_message_names_the_failed_condition(self):
        for completed, cash, named in ((True, False, ("cash flow is not sufficient",)), (False, True, ("not substantially complete",)),
                                      (False, False, ("not substantially complete", "cash flow is not sufficient"))):
            with self.subTest(completed=completed, cash=cash):
                r = self.reclassified(completed=completed, cash=cash)
                message = next(x["message"] for x in r["rule_results"] if x["rule_id"] == "HVCRE-RECLASS-CONDITIONS")
                for name in ("not substantially complete", "cash flow is not sufficient"):
                    self.assertEqual(name in message, name in named)

    def test_two_met_conditions_satisfy_the_rule(self):
        r = self.reclassified()
        self.assertEqual(outcomes(r)["HVCRE-RECLASS-CONDITIONS"], "satisfied")
        self.assertEqual(r["compliance_result"], "Compliant")

    def test_a_failed_condition_is_a_potential_issue_when_the_definition_is_not_recorded(self):
        r = self.reclassified(completed=False, primarily_finances_adc=None)
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_a_failed_condition_does_not_hide_an_exclusion(self):
        r = self.reclassified(completed=False, credit_facility_amount=400000)
        self.assertEqual((verdict(r), r["compliance_result"]), (("Non-HVCRE", "Determined"), "Compliant"))

    def test_an_unrecorded_condition_is_not_classified_more_favorably_than_potential_hvcre(self):
        for completed, cash in ((None, True), (True, None), (None, None)):
            with self.subTest(completed=completed, cash=cash):
                r = self.reclassified(completed=completed, cash=cash)
                self.assertEqual(outcomes(r)["HVCRE-RECLASSIFIED"], "unable_to_determine")
                self.assertEqual(outcomes(r)["HVCRE-RECLASS-CONDITIONS"], "unable_to_determine")
                self.assertEqual(verdict(r), ("HVCRE", "Review Required"))
        self.assertIn("development_substantially_complete", missing_fields(self.reclassified(completed=None)))
        # A facility that does not meet the definition is not an HVCRE exposure, so no reclassification can change that.
        self.assertEqual(verdict(self.reclassified(completed=None, primarily_finances_adc=False)), ("Non-HVCRE", "Determined"))
        self.assertEqual(verdict(self.reclassified(completed=None, primarily_finances_adc=None)), ("Potential HVCRE", "Review Required"))

    def test_an_exclusion_still_applies_when_the_reclassification_is_not_decided(self):
        self.assertEqual(verdict(self.reclassified(completed=None, credit_facility_amount=400000)), ("Non-HVCRE", "Determined"))


class HVCREExclusionTests(unittest.TestCase):
    def prop(self, **changes):
        return case(property={**PROPERTY, **changes})

    def outcome(self, rule_id, **changes):
        return outcomes(evaluate_hvcre(self.prop(**changes)))[rule_id]

    def test_one_to_four_family_residential_needs_the_dwelling_at_50_percent(self):
        base = dict(one_to_four_family_residential=True, finances_only_land_improvements=False)
        self.assertEqual(evaluate_hvcre(self.prop(dwelling_percent_of_collateral_value=50, **base))["final_classification"], "Non-HVCRE")
        self.assertEqual(evaluate_hvcre(self.prop(dwelling_percent_of_collateral_value=49.99, **base))["final_classification"], "HVCRE")
        self.assertEqual(evaluate_hvcre(self.prop(**{**base, "dwelling_percent_of_collateral_value": 80, "finances_only_land_improvements": True}))["final_classification"], "HVCRE")
        r = evaluate_hvcre(self.prop(**base))
        self.assertEqual(verdict(r), ("Potential HVCRE", "Review Required"))

    def test_land_improvements_not_recorded_is_not_taken_as_false(self):
        self.assertEqual(self.outcome("HVCRE-EXCL-RESIDENTIAL", one_to_four_family_residential=True, dwelling_percent_of_collateral_value=80), "unable_to_determine")

    def test_agricultural_land_exclusion_not_for_farm_construction_or_land_development(self):
        key = "farm_property_construction_or_land_development"
        self.assertEqual(evaluate_hvcre(self.prop(**AGRI, **{key: False}))["final_classification"], "Non-HVCRE")
        self.assertEqual(evaluate_hvcre(self.prop(**AGRI, **{key: True}))["final_classification"], "HVCRE")

    def test_each_agricultural_fact_alone_defeats_the_exclusion(self):
        for fact in AGRI:
            r = evaluate_hvcre(self.prop(**{**AGRI, fact: False, "farm_property_construction_or_land_development": False}))
            self.assertEqual(outcomes(r)["HVCRE-EXCL-AGRICULTURAL"], "does_not_apply", fact)
            self.assertEqual(r["final_classification"], "HVCRE", fact)

    def test_each_agricultural_fact_not_recorded_is_unable_to_determine(self):
        for fact in AGRI:
            r = evaluate_hvcre(self.prop(**{**AGRI, fact: None, "farm_property_construction_or_land_development": False}))
            self.assertEqual(outcomes(r)["HVCRE-EXCL-AGRICULTURAL"], "unable_to_determine", fact)
            self.assertIn(f"property.{fact}", missing_fields(r))

    def test_farm_construction_not_recorded_is_unable_to_determine(self):
        r = evaluate_hvcre(self.prop(**AGRI))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-AGRICULTURAL"], "unable_to_determine")
        self.assertEqual(verdict(r), ("Potential HVCRE", "Review Required"))
        self.assertIn("property.farm_property_construction_or_land_development", missing_fields(r))

    def test_existing_income_producing_property_needs_a_mortgage_and_sufficient_cash_flow(self):
        for key in ("existing_income_producing", "improvement_to_existing_income_producing"):
            with self.subTest(key=key):
                good = {key: True, "secured_by_mortgage_on_property": True, "cash_flow_sufficient_for_permanent": True}
                self.assertEqual(evaluate_hvcre(self.prop(**good))["final_classification"], "Non-HVCRE")
                self.assertEqual(evaluate_hvcre(self.prop(**{**good, "cash_flow_sufficient_for_permanent": False}))["final_classification"], "HVCRE")
                self.assertEqual(evaluate_hvcre(self.prop(**{**good, "secured_by_mortgage_on_property": False}))["final_classification"], "HVCRE")
                self.assertEqual(evaluate_hvcre(self.prop(**{key: True, "secured_by_mortgage_on_property": True}))["final_classification"], "Potential HVCRE")
                self.assertEqual(evaluate_hvcre(self.prop(**{key: True, "cash_flow_sufficient_for_permanent": True}))["final_classification"], "Potential HVCRE")

    def test_loans_under_500000_are_excluded(self):
        self.assertEqual(cls(credit_facility_amount=499999.99, capital={}), "Non-HVCRE")
        self.assertEqual(cls(credit_facility_amount=500000), "HVCRE")

    def test_an_unrecorded_amount_is_unable_to_determine(self):
        r = evaluate_hvcre(without(case(), "credit_facility_amount"))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-SMALL-LOAN"], "unable_to_determine")
        self.assertEqual(verdict(r), ("Potential HVCRE", "Review Required"))


class HVCRECapitalExclusionTests(unittest.TestCase):
    def capital(self, **changes):
        return evaluate_hvcre(case(capital={**CAPITAL, "contributions": {"cash": 150000}, **changes}))

    def test_fifteen_percent_boundary(self):
        self.assertEqual(self.capital()["final_classification"], "Non-HVCRE")
        self.assertEqual(self.capital(contributions={"cash": 149999.99})["final_classification"], "HVCRE")

    def test_all_contribution_forms_count_and_sum(self):
        mix = {"cash": 50000, "marketable_assets": 40000, "paid_development_expenses": 30000, "contributed_real_property_appraised": 30000}
        r = self.capital(contributions=mix)
        self.assertEqual((r["final_classification"], r["hvcre_evaluation"]["capital_contributed"]), ("Non-HVCRE", "150000"))

    def test_facts_used_lists_the_facts_that_decided_the_exclusion(self):
        r = self.capital()
        used = {f["field"]: f["value"] for f in r["facts_used"]}
        self.assertEqual(r["final_classification"], "Non-HVCRE")
        for field, value in (("capital.ltv_ratio", 70), ("capital.loan_category", "construction_commercial"), ("capital.as_completed_value", 1000000),
                             ("capital.contributions.cash", 150000), ("capital.contributed_before_advances", True),
                             ("property.commercial_real_property_project", True), ("credit_facility_amount", 900000)):
            self.assertEqual(used.get(field), value, field)
        self.assertNotIn("capital.as_is_value", used)
        self.assertEqual(len(used), len(r["facts_used"]))

    def test_a_number_fact_that_is_null_is_not_recorded(self):
        for path in (("credit_facility_amount",), ("property", "dwelling_percent_of_collateral_value"), ("capital", "ltv_ratio"),
                     ("capital", "as_completed_value"), ("capital", "contributions", "cash")):
            value = case(capital={**CAPITAL, "contributions": {"cash": 150000}})
            target = value
            for part in path[:-1]:
                target = target[part]
            target[path[-1]] = None
            r = evaluate_hvcre(value)
            if path[0] == "capital":
                self.assertNotEqual(r["final_classification"], "Non-HVCRE", path)
            self.assertNotIn(".".join(path), {f["field"] for f in r["facts_used"]})

    def test_a_null_amount_is_a_missing_fact(self):
        r = evaluate_hvcre(case(credit_facility_amount=None))
        self.assertIn("credit_facility_amount", missing_fields(r))

    def test_ltv_must_not_exceed_the_limit(self):
        self.assertEqual(self.capital(ltv_ratio=80)["final_classification"], "Non-HVCRE")
        self.assertEqual(self.capital(ltv_ratio=80.01)["final_classification"], "HVCRE")

    def test_capital_must_precede_advances_and_be_retained(self):
        self.assertEqual(self.capital(contributed_before_advances=False)["final_classification"], "HVCRE")
        self.assertEqual(self.capital(contractually_retained_until_reclassified=False)["final_classification"], "HVCRE")

    def test_the_project_must_be_a_commercial_real_property_project(self):
        full = case(capital={**CAPITAL, "contributions": {"cash": 150000}})
        r = evaluate_hvcre({**full, "property": {**PROPERTY, "commercial_real_property_project": False}})
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["final_classification"]), ("does_not_apply", "HVCRE"))
        r = evaluate_hvcre(without(full, "property", "commercial_real_property_project"))
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["final_classification"]), ("unable_to_determine", "Potential HVCRE"))

    def test_as_is_value_is_used_only_when_no_as_completed_value_exists(self):
        capital = {**CAPITAL, "as_is_value": 1000000, "contributions": {"cash": 150000}}
        del capital["as_completed_value"]
        r = evaluate_hvcre(case(capital={**capital, "as_completed_value_not_available": True}))
        self.assertEqual(r["final_classification"], "Non-HVCRE")
        self.assertIn("of the as-is value",[x for x in r["rule_results"] if x["rule_id"] == "HVCRE-EXCL-CAPITAL"][0]["message"])
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(verdict(r), ("Potential HVCRE", "Review Required"))
        self.assertIn("capital.as_completed_value_not_available", missing_fields(r))

    def test_a_recorded_flag_with_no_as_completed_value_names_the_value(self):
        # HVCRE-F11: the flag says a value is available, so the missing fact is the value, not the flag.
        capital = {**CAPITAL, "as_is_value": 900000, "as_completed_value_not_available": False, "contributions": {"cash": 150000}}
        del capital["as_completed_value"]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "unable_to_determine")
        self.assertIn("capital.as_completed_value", missing_fields(r))
        self.assertNotIn("capital.as_completed_value_not_available", missing_fields(r))

    def test_one_missing_ltv_field_is_named_alone(self):
        for field, other in (("ltv_ratio", "loan_category"), ("loan_category", "ltv_ratio")):
            with self.subTest(field=field):
                capital = {**CAPITAL, "contributions": {"cash": 150000}}
                del capital[field]
                fields = missing_fields(evaluate_hvcre(case(capital=capital)))
                self.assertIn(f"capital.{field}", fields)
                self.assertNotIn(f"capital.{other}", fields)

    def test_a_value_of_zero_is_rejected(self):
        # HVCRE-F12: zero capital must not meet 15 percent of a zero value.
        for field in ("as_completed_value", "as_is_value"):
            with self.subTest(field=field):
                with self.assertRaises(Exception):
                    evaluate_hvcre(case(capital={**CAPITAL, field: 0, "contributions": {"cash": 0}}))

    def test_the_basis_of_the_value_is_needed(self):
        capital = {**CAPITAL, "contributions": {"cash": 150000}}
        del capital["value_basis"]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "unable_to_determine")
        self.assertIn("capital.value_basis", missing_fields(r))
        self.assertEqual(r["final_classification"], "Potential HVCRE")

    def test_an_evaluation_needs_the_614_4260c_permission(self):
        r = self.capital(value_basis="evaluation")
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "unable_to_determine")
        self.assertIn("capital.evaluation_permitted_by_614_4260c", missing_fields(r))
        r = self.capital(value_basis="evaluation", evaluation_permitted_by_614_4260c=False)
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["final_classification"]), ("does_not_apply", "HVCRE"))
        r = self.capital(value_basis="evaluation", evaluation_permitted_by_614_4260c=True)
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["hvcre_evaluation"]["value_basis"]), ("applies", "evaluation"))
        validate_hvcre_decision_record(r)

    def test_an_appraisal_needs_no_permission(self):
        r = self.capital(value_basis="appraisal")
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["hvcre_evaluation"]["value_basis"]), ("applies", "appraisal"))

    def test_missing_ltv_limit_is_unable_to_determine_not_assumed(self):
        capital = {**CAPITAL, "contributions": {"cash": 150000}}
        for field in ("ltv_ratio", "loan_category"):
            del capital[field]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(verdict(r), ("Potential HVCRE", "Review Required"))
        self.assertTrue({"capital.ltv_ratio", "capital.loan_category"} <= missing_fields(r))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "unable_to_determine")

    def test_each_category_takes_its_limit_from_table_a(self):
        limits = {"raw_land": 65, "land_development": 75, "construction_commercial": 80, "construction_residential": 85,
                  "improved_property": 85, "owner_occupied_residential": 85}
        for category, limit in limits.items():
            with self.subTest(category=category):
                r = self.capital(loan_category=category, ltv_ratio=limit)
                self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "applies")
                ev = r["hvcre_evaluation"]
                self.assertEqual((ev["loan_category"], ev["ltv_limit_used"], ev["ltv_limit_source"]),
                                 (category, str(limit), "Appendix A to 12 CFR part 628, Table A"))
                r = self.capital(loan_category=category, ltv_ratio=limit + 0.01)
                self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "does_not_apply")
                validate_hvcre_decision_record(r)

    def test_a_missing_category_is_unable_to_determine(self):
        capital = {**CAPITAL, "contributions": {"cash": 150000}}
        del capital["loan_category"]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "unable_to_determine")
        self.assertIn("capital.loan_category", missing_fields(r))
        self.assertNotIn("ltv_limit_used", r["hvcre_evaluation"])

    def test_the_limit_of_the_final_phase_is_used(self):
        # A loan for land development and construction: the case records the final phase, construction.
        r = self.capital(loan_category="construction_commercial", ltv_ratio=79)
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["hvcre_evaluation"]["ltv_limit_used"]), ("applies", "80"))
        r = self.capital(loan_category="land_development", ltv_ratio=79)
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "does_not_apply")

    def test_probe_p3_a_supplied_limit_of_100_is_not_accepted(self):
        for extra in ({"ltv_limit": 100, "ltv_limit_source": "x"},):
            with self.assertRaises(Exception):
                evaluate_hvcre(case(capital={**CAPITAL, "contributions": {"cash": 150000}, "ltv_ratio": 99, **extra}))
        r = self.capital(ltv_ratio=99)
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "does_not_apply")
        self.assertEqual(r["final_classification"], "HVCRE")

    def test_an_unknown_category_is_rejected(self):
        with self.assertRaises(Exception):
            self.capital(loan_category="other")

    def test_the_thresholds_are_reference_data(self):
        from compliance_mcp.hvcre.rules import _pack
        self.assertEqual(_pack().files["thresholds"]["source_type"], "reference_data")


def message_of(record, rule_id):
    return next(x["message"] for x in record["rule_results"] if x["rule_id"] == rule_id)


class HVCRETestGapTests(unittest.TestCase):
    """HVCRE-F14: cases that the audit names as not exercised."""

    def capital_case(self, **changes):
        return {**CAPITAL, "contributions": {"cash": 150000}, **changes}

    def test_review_required_cases_give_a_potential_issue(self):
        r = evaluate_hvcre(without(case(), "credit_facility_amount"))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Potential HVCRE", "Review Required"), "Potential Issue"))
        prop = {**PROPERTY, **AGRI}
        r = evaluate_hvcre(case(property=prop))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Potential HVCRE", "Review Required"), "Potential Issue"))
        r = evaluate_hvcre(case(reclassified_to_non_hvcre=True, property={**PROPERTY, "cash_flow_sufficient_for_permanent": True}))
        self.assertEqual((verdict(r), r["compliance_result"]), (("HVCRE", "Review Required"), "Potential Issue"))

    def test_unable_to_determine_cases_give_the_unable_to_determine_result(self):
        r = evaluate_hvcre(without(case(), "primarily_finances_adc"))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Unable To Determine", "Unable To Determine"), "Unable To Determine"))
        self.assertEqual(outcomes(r)["HVCRE-DEFINITION"], "unable_to_determine")

    def test_a_recorded_failure_with_coverage_not_determined_is_a_potential_issue(self):
        # Suite convention S-1.
        r = evaluate_hvcre(without(case(reclassified_to_non_hvcre=True, development_substantially_complete=False,
                                         property={**PROPERTY, "cash_flow_sufficient_for_permanent": True}), "primarily_finances_adc"))
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_a_missing_capital_fact_makes_the_capital_exclusion_unable_to_determine(self):
        for field, path in (("contributions", "capital.contributions"), ("contributed_before_advances", "capital.contributed_before_advances"),
                            ("contractually_retained_until_reclassified", "capital.contractually_retained_until_reclassified")):
            with self.subTest(field=field):
                capital = self.capital_case()
                del capital[field]
                r = evaluate_hvcre(case(capital=capital))
                self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "unable_to_determine")
                self.assertIn(path, missing_fields(r))
                self.assertEqual((verdict(r), r["compliance_result"]), (("Potential HVCRE", "Review Required"), "Potential Issue"))

    def test_a_failed_test_wins_over_a_missing_fact_in_the_capital_rule(self):
        capital = self.capital_case(contributed_before_advances=False)
        del capital["contractually_retained_until_reclassified"]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "does_not_apply")
        self.assertIn("not contributed before advances", message_of(r, "HVCRE-EXCL-CAPITAL"))
        self.assertEqual(r["final_classification"], "HVCRE")
        capital = self.capital_case(contributions={"cash": 100000})
        del capital["ltv_ratio"]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "does_not_apply")
        self.assertIn("below 15%", message_of(r, "HVCRE-EXCL-CAPITAL"))
        self.assertEqual((r["final_classification"], r["determination_status"]), ("HVCRE", "Determined"))
        capital = self.capital_case(ltv_ratio=90)
        del capital["contributed_before_advances"]
        r = evaluate_hvcre(case(capital=capital))
        self.assertEqual((outcomes(r)["HVCRE-EXCL-CAPITAL"], r["final_classification"]), ("does_not_apply", "HVCRE"))

    def test_the_reason_of_each_capital_failure_is_named(self):
        for changes, text in (({"ltv_ratio": 81}, "exceeds the 80% Appendix A Table A limit"), ({"contributions": {"cash": 1}}, "is below 15% of the as-completed value"),
                              ({"contributed_before_advances": False}, "not contributed before advances"),
                              ({"contractually_retained_until_reclassified": False}, "not contractually retained until reclassification")):
            with self.subTest(text=text):
                r = evaluate_hvcre(case(capital=self.capital_case(**changes)))
                self.assertEqual(outcomes(r)["HVCRE-EXCL-CAPITAL"], "does_not_apply")
                self.assertIn(text, message_of(r, "HVCRE-EXCL-CAPITAL"))
        r = evaluate_hvcre(case(property={**PROPERTY, "commercial_real_property_project": False}))
        self.assertIn("commercial real property project", message_of(r, "HVCRE-EXCL-CAPITAL"))

    def test_residential_with_the_property_type_not_recorded(self):
        prop = {**PROPERTY, "finances_only_land_improvements": False}
        prop.pop("one_to_four_family_residential")
        under = evaluate_hvcre(case(property={**prop, "dwelling_percent_of_collateral_value": 40}))
        self.assertEqual(outcomes(under)["HVCRE-EXCL-RESIDENTIAL"], "does_not_apply")
        self.assertIn("dwelling is 40%",message_of(under, "HVCRE-EXCL-RESIDENTIAL"))
        r = evaluate_hvcre(case(property={**prop, "dwelling_percent_of_collateral_value": 80}))
        self.assertEqual(outcomes(r)["HVCRE-EXCL-RESIDENTIAL"], "unable_to_determine")
        self.assertIn("property.one_to_four_family_residential", missing_fields(r))
        self.assertEqual((verdict(r), r["compliance_result"]), (("Potential HVCRE", "Review Required"), "Potential Issue"))

    def test_the_dwelling_under_50_percent_is_named_in_the_reason(self):
        prop = {**PROPERTY, "one_to_four_family_residential": True, "finances_only_land_improvements": False}
        r = evaluate_hvcre(case(property={**prop, "dwelling_percent_of_collateral_value": 49}))
        self.assertEqual((outcomes(r)["HVCRE-EXCL-RESIDENTIAL"], r["final_classification"]), ("does_not_apply", "HVCRE"))
        self.assertIn("dwelling is 49%",message_of(r, "HVCRE-EXCL-RESIDENTIAL"))

    def test_the_reason_of_each_residential_does_not_apply(self):
        r = evaluate_hvcre(case())
        self.assertIn("is not a one- to four-family",message_of(r, "HVCRE-EXCL-RESIDENTIAL"))
        r = evaluate_hvcre(case(property={**PROPERTY, "one_to_four_family_residential": True, "dwelling_percent_of_collateral_value": 80,
                                         "finances_only_land_improvements": True}))
        self.assertIn("solely finances land improvements", message_of(r, "HVCRE-EXCL-RESIDENTIAL"))

    def test_the_reason_of_each_agricultural_does_not_apply(self):
        base = {**PROPERTY, **AGRI, "farm_property_construction_or_land_development": False}
        for changes, text in (({"agricultural_or_aquatic_land": False}, "not agricultural land"),
                              ({"agricultural_or_aquatic_needs": False}, "not for the agricultural"),
                              ({"bona_fide_farmer": False}, "not a bona fide"),
                              ({"farm_property_construction_or_land_development": True}, "finances farm property construction or land development")):
            with self.subTest(text=text):
                r = evaluate_hvcre(case(property={**base, **changes}))
                self.assertEqual(outcomes(r)["HVCRE-EXCL-AGRICULTURAL"], "does_not_apply")
                self.assertIn(text, message_of(r, "HVCRE-EXCL-AGRICULTURAL"))

    def test_the_reason_of_each_existing_property_does_not_apply(self):
        for rid, key, text_key in (("HVCRE-EXCL-EXISTING-INCOME", "existing_income_producing", "does not finance acquisition"),
                                   ("HVCRE-EXCL-EXISTING-IMPROVEMENTS", "improvement_to_existing_income_producing", "does not finance improvements")):
            good = {key: True, "secured_by_mortgage_on_property": True, "cash_flow_sufficient_for_permanent": True}
            for changes, text in (({key: False}, text_key), ({"secured_by_mortgage_on_property": False}, "No mortgage"),
                                  ({"cash_flow_sufficient_for_permanent": False}, "Cash flow is not sufficient")):
                with self.subTest(rule=rid, text=text):
                    r = evaluate_hvcre(case(property={**PROPERTY, **good, **changes}))
                    self.assertEqual(outcomes(r)[rid], "does_not_apply")
                    self.assertIn(text, message_of(r, rid))

    def test_the_reason_of_the_small_loan_and_date_rules(self):
        r = evaluate_hvcre(case())
        self.assertIn("not under the 500000 small loan limit", message_of(r, "HVCRE-EXCL-SMALL-LOAN"))
        r = evaluate_hvcre(case(loan_date="2024-12-31", material_change_after_closing=False))
        self.assertIn("before the effective date 2025-01-01", message_of(r, "HVCRE-EFFECTIVE"))
        r = evaluate_hvcre(case(loan_date="2025-06-30", material_change_after_closing=False))
        self.assertIn("before the FCA implementation date 2026-01-01", message_of(r, "HVCRE-IMPLEMENTATION"))

    def test_the_policy_rule_never_gives_a_violation_by_itself(self):
        # Suite convention S-3: the only rule with the basis institution_policy is the implementation date.
        # It gives applies, does_not_apply or unable_to_determine, never not_satisfied.
        for changes in ({}, {"loan_date": "2025-06-30", "material_change_after_closing": False}, {"loan_date": "2025-06-30"}):
            r = evaluate_hvcre(case(**changes))
            for result in r["rule_results"]:
                if result["basis"] == "institution_policy":
                    self.assertNotEqual(result["outcome"], "not_satisfied")
                    self.assertEqual(result["rule_id"], "HVCRE-IMPLEMENTATION")


class HVCREAuthorityTests(unittest.TestCase):
    def test_the_record_carries_the_authorities_and_the_pack_file_hash(self):
        r = evaluate_hvcre(case())
        self.assertIn("authorities", r["rule_pack"]["file_sha256"])
        self.assertTrue(all(result["authority"] for result in r["rule_results"]))
        self.assertTrue(r["authorities"])


Contract = contract_tests("hvcre", evaluate_hvcre, validate_hvcre_rule_pack, validate_hvcre_decision_record, server, case,
                          ["The borrower has contributed capital of at least 15 percent of the real property's appraised",
                           "An HVCRE exposure does not include any loan made prior to January 1, 2025",
                           "Loans originated for less than $500,000", "at least 50 percent of the total appraised value of the collateral",
                           "does not apply to loans for farm property construction and land development"])

if __name__ == "__main__":
    unittest.main()

class HVCREContinuityEvidenceTests(unittest.TestCase):
    def test_risk_weight_rule_and_enforcement_windows(self):
        from compliance_mcp.hvcre.current import review_risk_weight
        for day, enforcement in [('2025-01-01', False), ('2025-12-31', False), ('2026-01-01', True), ('2027-03-03', True)]:
            result = review_risk_weight(day, True)
            self.assertEqual(result['risk_weight_percent'], '150')
            self.assertEqual(result['fca_enforcement'], enforcement)
        self.assertEqual(review_risk_weight('2027-03-03', None)['outcome'], 'review')
        self.assertEqual(review_risk_weight('2027-03-03', False)['outcome'], 'does_not_apply')
