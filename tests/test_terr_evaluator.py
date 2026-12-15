"""The chartered territory evaluator against specs/regimes/terr.md. A test states the facts and the expected outcome."""
import json
import unittest
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError
from compliance_common.templates import examiner, loan_officer
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.terr import evaluate_terr, validate_terr_decision_record, validate_terr_rule_pack
from compliance_mcp.terr.adapter import tool_arguments, unavailable
from compliance_mcp.terr.server import server as terr_server
from evaluator_contract import contract_tests, outcomes

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "regimes" / "terr.json"
SAT, FAIL, UNKNOWN, NA ="satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES = "applies"
DROP = object()  # A change with this value removes the fact.


def change(base, **changes):
    value = {**base, **changes}
    return {k: v for k, v in value.items() if v is not DROP}


def institution(**changes):
    """An institution that got notice and gave concurrence before the date of the loan."""
    base = dict(id="I1", notice_given=True, notice_date="2026-06-01", concurrence_given=True,
                concurrence_date="2026-06-01")
    return change(base, **changes)


def case(**changes):
    """A loan for operations partly outside the territory, headquarters within it, notice given."""
    base = dict(case_id="terr-1", review_date="2026-06-20", loan_date="2026-06-15",
                lender_kind="agricultural_credit_association", transaction_kind="loan",
                operations_location="partly_outside", headquarters_location="within",
                similar_credit_institutions=[institution()])
    return change(base, **changes)


def outside(**changes):
    """A loan for operations wholly outside the territory that meets each condition."""
    base = dict(operations_location="wholly_outside", policies_authorize_loan=True,
                volume_shift_determination="no_significant_shift", designated_out_of_territory=True,
                included_in_out_of_territory_monitoring=True, lender_monitors_out_of_territory_loans=True)
    return case(**{**base, **changes})


def missing(record):
    return {m["field"] for m in record["missing_facts"]}


Contract = contract_tests("terr", evaluate_terr, validate_terr_rule_pack, validate_terr_decision_record, terr_server,
                          case, ["wholly within its chartered territory regardless of the residence",
                                 "provided notice is given", "significant shift in loan volume",
                                 "shall be monitored"])


class FixtureTests(unittest.TestCase):
    """The sample cases of the agent (tests/fixtures/regimes/terr.json)."""

    def setUp(self):
        self.cases = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_the_failing_case_is_not_compliant_and_each_out_of_territory_duty_fails(self):
        record = evaluate_terr(self.cases["fails"])
        validate_terr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        failed = sorted(rule_id for rule_id, outcome in found.items() if outcome == FAIL)
        self.assertEqual(failed, sorted(rule_id for rule_id in found if rule_id.startswith("TERR-OUTSIDE-")))
        self.assertEqual(len(failed), 5)
        # The operations are wholly outside the territory, so the two rules for partly outside operations cannot fail.
        self.assertEqual((found["TERR-PARTIAL-NOTICE"], found["TERR-PARTIAL-CONCURRENCE"]), (NA, NA))

    def test_the_partial_case_fails_the_notice_and_names_only_the_notice(self):
        record = evaluate_terr(self.cases["partial"])
        validate_terr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        self.assertEqual(found["TERR-PARTIAL-NOTICE"], FAIL)
        self.assertEqual(found["TERR-PARTIAL-CONCURRENCE"], NA)
        summary = record["terr_evaluation"]
        self.assertEqual(summary["institutions_without_timely_notice"], ["institution-2"])
        self.assertEqual(summary["institutions_without_timely_concurrence"], [])

    def test_the_loan_of_another_lender_is_not_applicable(self):
        record = evaluate_terr(self.cases["not_applicable"])
        validate_terr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_the_records_render_within_the_paragraph_limits(self):
        for facts in self.cases.values():
            examiner.render(evaluate_terr(facts), "terr")  # strict: raises if a paragraph cannot fit


class CatalogTests(unittest.TestCase):
    def test_each_rule_and_each_missing_fact_has_its_words(self):
        bare = {"review_date": "2026-06-20"}
        unrecorded = [{"id": "I1"}]
        cases = [bare, case(headquarters_location=DROP), case(similar_credit_institutions=unrecorded),
                 case(headquarters_location="outside", similar_credit_institutions=unrecorded),
                 case(operations_location="wholly_outside"),
                 case(similar_credit_institutions=DROP, loan_date=DROP)]
        fields, rules = set(), set()
        for facts in cases:
            record = evaluate_terr(facts)
            fields.update(missing(record))
            rules.update(outcomes(record))
            examiner.render(record, "terr")
        self.assertEqual(len(rules), 9)
        self.assertEqual(len(fields), 14)
        self.assertEqual(sorted(name for name in fields if resolve_field("terr", name).generic), [])
        self.assertEqual(sorted(rule_id for rule_id in rules if resolve_rule(rule_id).generic), [])

    def test_the_institution_list_and_the_loan_date_belong_to_the_notice_rule_also(self):
        # TERR-F04: a notice case with no list or no loan date names the fact for the notice rule.
        for name in ("similar_credit_institutions", "loan_date"):
            entry = resolve_field("terr", name)
            self.assertEqual(entry.rule, "TERR-**CE")
        record = evaluate_terr(case(similar_credit_institutions=DROP))
        self.assertIn("similar_credit_institutions", missing(record))
        self.assertEqual(outcomes(record)["TERR-PARTIAL-NOTICE"], UNKNOWN)
        sheet = loan_officer.render(record)["refer_to_compliance"]
        item = next(i for i in sheet if i["field"] == "similar_credit_institutions")
        self.assertEqual(item["rule_ids"], ["TERR-PARTIAL-NOTICE"])
        self.assertEqual(item["who"], "loan officer")


class RuleTest(unittest.TestCase):
    def check(self, rule_id, expected, facts):
        self.assertEqual(outcomes(evaluate_terr(facts))[rule_id], expected)


class RecordTests(RuleTest):
    def test_a_clean_case_is_compliant_with_each_rule_one_time(self):
        for facts in (case(), outside()):
            record = evaluate_terr(facts)
            ids = [r["rule_id"] for r in record["rule_results"]]
            self.assertEqual(len(ids), 9)
            self.assertEqual(len(set(ids)), 9)
            self.assertEqual(record["final_classification"], "Covered")
            self.assertEqual(record["compliance_result"], "Compliant")
            self.assertTrue(record["authorities"])

    def test_a_failed_rule_is_non_compliant(self):
        record = evaluate_terr(outside(policies_authorize_loan=False))
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_a_missing_fact_is_a_potential_issue(self):
        record = evaluate_terr(outside(policies_authorize_loan=DROP))
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertIn("policies_authorize_loan", missing(record))

    def test_a_loan_outside_the_regime_is_not_applicable(self):
        record = evaluate_terr(case(lender_kind="other"))
        self.assertEqual(list(outcomes(record)), ["TERR-COVERAGE"])
        self.assertEqual(record["final_classification"], "Not Covered")
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_unknown_coverage_gives_the_other_rules_and_no_result(self):
        record = evaluate_terr(case(lender_kind=DROP))
        self.assertEqual(len(record["rule_results"]), 9)
        self.assertEqual(record["compliance_result"], "Unable To Determine")

    def test_the_summary_names_the_institutions_that_fail(self):
        late = institution(id="I2", notice_date="2026-06-16", concurrence_given=False)
        record = evaluate_terr(case(similar_credit_institutions=[institution(), late]))
        self.assertEqual(record["terr_evaluation"]["institutions_without_timely_notice"], ["I2"])
        # The concurrence rule does not apply to a notice case, so it names no institution (TERR-F03, P2).
        self.assertEqual(outcomes(record)["TERR-PARTIAL-CONCURRENCE"], NA)
        self.assertEqual(record["terr_evaluation"]["institutions_without_timely_concurrence"], [])

    def test_p2_a_refused_concurrence_is_not_named_when_only_notice_is_a_duty(self):
        refused = institution(concurrence_given=False)
        record = evaluate_terr(case(similar_credit_institutions=[refused]))
        self.assertEqual(record["compliance_result"], "Compliant")
        summary = record["terr_evaluation"]
        self.assertEqual((summary["institutions_without_timely_concurrence"],
                          summary["institutions_without_timely_notice"]), ([], []))

    def test_p2b_a_refused_notice_is_not_named_when_operations_are_wholly_outside(self):
        record = evaluate_terr(outside(similar_credit_institutions=[institution(notice_given=False)]))
        self.assertEqual(record["compliance_result"], "Compliant")
        summary = record["terr_evaluation"]
        self.assertEqual((summary["institutions_without_timely_notice"], summary["institutions_with_unrecorded_notice"],
                          summary["institutions_with_planned_notice"]), ([], [], []))

    def test_p1c_a_planned_date_has_its_own_reason_and_is_not_a_missing_date(self):
        planned = institution(notice_date="2026-06-25")
        record = evaluate_terr(case(similar_credit_institutions=[planned], loan_date="2026-06-30"))
        self.assertEqual(outcomes(record)["TERR-PARTIAL-NOTICE"], UNKNOWN)
        reasons = {m["field"]: m["reason"] for m in record["missing_facts"]}
        self.assertIn("after the date of the review", reasons["notice_date"])
        summary = record["terr_evaluation"]
        self.assertEqual((summary["institutions_with_planned_notice"], summary["institutions_with_unrecorded_notice"]),
                         (["I1"], []))
        # A date that is not recorded keeps the plain reason.
        record = evaluate_terr(case(similar_credit_institutions=[institution(notice_date=DROP)]))
        reasons = {m["field"]: m["reason"] for m in record["missing_facts"]}
        self.assertNotIn("after the date of the review", reasons["notice_date"])

    def test_p4_a_second_institution_with_no_record_is_named(self):
        record = evaluate_terr(case(similar_credit_institutions=[institution(), {"id": "I2"}]))
        self.assertEqual(outcomes(record)["TERR-PARTIAL-NOTICE"], UNKNOWN)
        summary = record["terr_evaluation"]
        self.assertEqual(summary["institutions_with_unrecorded_notice"], ["I2"])
        self.assertEqual(summary["institutions_with_planned_notice"], [])
        # The concurrence rule does not apply, so it names nobody.
        self.assertEqual(summary["institutions_with_unrecorded_concurrence"], [])

    def test_p1c_a_not_given_record_before_the_loan_is_named_as_unrecorded(self):
        refused = institution(notice_given=False, notice_date="2026-06-10")
        record = evaluate_terr(case(similar_credit_institutions=[refused], loan_date="2026-06-30"))
        summary = record["terr_evaluation"]
        self.assertEqual((summary["institutions_without_timely_notice"], summary["institutions_with_unrecorded_notice"]),
                         ([], ["I1"]))

    def test_p8_the_finding_of_no_institution_is_in_the_record(self):
        finding = {"no_institution_provides_similar_credit": True}
        record = evaluate_terr(outside(similar_credit_institutions=DROP, **finding))
        self.assertEqual(outcomes(record)["TERR-OUTSIDE-CONCURRENCE"], NA)
        self.assertEqual(record["compliance_result"], "Compliant")
        summary = record["terr_evaluation"]
        self.assertIs(summary["no_institution_finding"], True)
        self.assertIn("does not verify", summary["no_institution_finding_note"])

    def test_p8_the_finding_is_not_carried_when_the_location_removes_the_rule(self):
        finding = {"no_institution_provides_similar_credit": True}
        record = evaluate_terr(case(operations_location="wholly_within", similar_credit_institutions=DROP, **finding))
        self.assertIs(record["terr_evaluation"]["no_institution_finding"], False)
        self.assertNotIn("no_institution_finding_note", record["terr_evaluation"])
        record = evaluate_terr(outside(similar_credit_institutions=DROP))
        self.assertIs(record["terr_evaluation"]["no_institution_finding"], False)

    def test_a_listed_institution_removes_the_effect_of_the_finding(self):
        finding = {"no_institution_provides_similar_credit": True}
        record = evaluate_terr(outside(similar_credit_institutions=[institution()], **finding))
        self.assertIs(record["terr_evaluation"]["no_institution_finding"], False)

    def test_s1_a_recorded_failure_with_unknown_coverage_is_a_potential_issue(self):
        record = evaluate_terr(outside(lender_kind=DROP, policies_authorize_loan=False))
        self.assertEqual(outcomes(record)["TERR-OUTSIDE-POLICY"], FAIL)
        self.assertEqual((record["final_classification"], record["determination_status"],
                          record["compliance_result"]), ("Unable To Determine", "Unable To Determine",
                                                         "Potential Issue"))
        # With no recorded failure the result stays Unable To Determine.
        record = evaluate_terr(outside(lender_kind=DROP))
        self.assertEqual(record["compliance_result"], "Unable To Determine")

    def test_p7_unknown_coverage_with_a_late_notice_is_a_potential_issue(self):
        late = institution(notice_date="2026-06-16")
        record = evaluate_terr(case(lender_kind=DROP, similar_credit_institutions=[late]))
        self.assertEqual(outcomes(record)["TERR-PARTIAL-NOTICE"], FAIL)
        self.assertEqual(record["compliance_result"], "Potential Issue")

    def test_an_institution_id_is_used_one_time(self):
        with self.assertRaisesRegex(EvaluatorValidationError, "unique"):
            evaluate_terr(case(similar_credit_institutions=[institution(), institution()]))

    def test_the_adapter_needs_the_case(self):
        self.assertEqual(tool_arguments({"terr_case": case()})[0], {"case": case()})
        arguments, reason = tool_arguments({})
        self.assertIsNone(arguments)
        self.assertEqual(unavailable(reason, {})["compliance_result"], "Unable To Determine")


class CoverageTests(RuleTest):
    ID = "TERR-COVERAGE"

    def test_applies(self):
        for kind in ("farm_credit_bank", "agricultural_credit_bank", "federal_land_bank_association",
                     "federal_land_credit_association", "production_credit_association",
                     "agricultural_credit_association"):
            self.check(self.ID, APPLIES, case(lender_kind=kind))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case(lender_kind="other", transaction_kind=DROP))
        for kind in ("loan_participation", "loan_sale", "loan_purchase", "lease"):
            self.check(self.ID, NA, case(transaction_kind=kind, lender_kind=DROP))

    def test_a_lease_is_not_a_covered_transaction(self):
        self.check(self.ID, NA, case(transaction_kind="lease", operations_location="wholly_outside"))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(lender_kind=DROP))
        self.check(self.ID, UNKNOWN, case(transaction_kind=DROP))


class DateBoundaryTests(RuleTest):
    """TERR-F11 point 1 and point 4: the dates at the limits."""

    def test_p9a_a_notice_dated_on_the_date_of_the_review_with_a_later_loan_is_given(self):
        entry = institution(notice_date="2026-06-20")
        self.check("TERR-PARTIAL-NOTICE", SAT, case(similar_credit_institutions=[entry], loan_date="2026-06-25"))

    def test_p9b_a_notice_dated_one_day_after_the_review_is_planned(self):
        entry = institution(notice_date="2026-06-21")
        record = evaluate_terr(case(similar_credit_institutions=[entry], loan_date="2026-06-25"))
        self.assertEqual(outcomes(record)["TERR-PARTIAL-NOTICE"], UNKNOWN)
        self.assertEqual(record["terr_evaluation"]["institutions_with_planned_notice"], ["I1"])

    def test_a_loan_dated_on_the_date_of_the_review_is_made(self):
        refused = institution(notice_given=False)
        self.check("TERR-PARTIAL-NOTICE", FAIL, case(similar_credit_institutions=[refused], loan_date="2026-06-20"))
        self.check("TERR-PARTIAL-NOTICE", UNKNOWN, case(similar_credit_institutions=[refused], loan_date="2026-06-21"))

    def test_a_notice_dated_on_the_date_of_the_loan_is_in_time(self):
        entry = institution(notice_date="2026-06-15")
        self.check("TERR-PARTIAL-NOTICE", SAT, case(similar_credit_institutions=[entry]))

    def test_the_finding_of_no_institution_with_the_location_not_recorded(self):
        facts = case(operations_location=DROP, similar_credit_institutions=DROP,
                     no_institution_provides_similar_credit=True)
        record = evaluate_terr(facts)
        self.assertEqual(outcomes(record)["TERR-OUTSIDE-CONCURRENCE"], UNKNOWN)
        self.assertIn("operations_location", missing(record))
        self.assertIs(record["terr_evaluation"]["no_institution_finding"], False)


class WithinTerritoryTests(RuleTest):
    ID = "TERR-WITHIN-TERRITORY"

    def test_applies(self):
        self.check(self.ID, APPLIES, case(operations_location="wholly_within"))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, outside())

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, case(operations_location=DROP))


class ApprovalTests:
    """The shared tests of the notice and the two concurrence rules. A subclass gives the base case and the fields."""

    def facts(self, items=DROP, **changes):
        base = self.base(**changes)
        return base if items is DROP else {**base, "similar_credit_institutions": items}

    def test_satisfied(self):
        self.check(self.ID, SAT, self.facts())
        on_the_date = institution(**{self.ON: "2026-06-15"})
        self.check(self.ID, SAT, self.facts([institution(id="I2"), on_the_date]))

    def test_not_satisfied(self):
        for entry in (institution(**{self.GIVEN: False}), institution(**{self.ON: "2026-06-16"}),
                      institution(**{self.GIVEN: DROP, self.ON: "2026-06-16"})):
            self.check(self.ID, FAIL, self.facts([institution(id="I2"), entry]))
        # The loan is made on the date of the review.
        self.check(self.ID, FAIL, self.facts([institution(**{self.GIVEN: False})], loan_date="2026-06-20"))

    def test_a_not_given_record_is_an_open_condition_before_the_loan_is_made(self):
        refused = [institution(**{self.GIVEN: False})]
        dated = [institution(**{self.GIVEN: False, self.ON: "2026-06-10"})]
        # P1 and P1b: the loan is after the date of the review. P1d: the date of the loan is not recorded.
        self.check(self.ID, UNKNOWN, self.facts(refused, loan_date="2026-06-30"))
        self.check(self.ID, UNKNOWN, self.facts(dated, loan_date="2026-06-30"))
        self.check(self.ID, UNKNOWN, self.facts(refused, loan_date=DROP))
        # A date after the date of the loan is still a failure.
        late = [institution(**{self.GIVEN: False, self.ON: "2026-06-25"})]
        self.check(self.ID, FAIL, self.facts(late, loan_date="2026-06-22", review_date="2026-06-30"))

    def test_unable_to_determine(self):
        for items in ([], [institution(**{self.GIVEN: DROP})], [institution(**{self.ON: DROP})]):
            self.check(self.ID, UNKNOWN, self.facts(items))
        self.check(self.ID, UNKNOWN, self.facts(similar_credit_institutions=DROP))
        self.check(self.ID, UNKNOWN, self.facts(loan_date=DROP))
        self.check(self.ID, UNKNOWN, self.facts(operations_location=DROP))

    def test_a_finding_of_no_institution_removes_the_duty(self):
        none = {"no_institution_provides_similar_credit": True}
        self.check(self.ID, NA, self.facts([], **none))
        self.check(self.ID, NA, {**self.base(similar_credit_institutions=DROP), **none})
        # A listed institution is still evaluated.
        self.check(self.ID, FAIL, self.facts([institution(**{self.GIVEN: False})], **none))
        self.check(self.ID, UNKNOWN, self.facts([], no_institution_provides_similar_credit=False))

    def test_a_date_after_the_review_is_not_a_record(self):
        entry = institution(**{self.ON: "2026-06-25"})
        self.check(self.ID, UNKNOWN, self.facts([entry], loan_date="2026-06-30"))


class PartialNoticeTests(ApprovalTests, RuleTest):
    ID, GIVEN, ON = "TERR-PARTIAL-NOTICE", "notice_given", "notice_date"
    base = staticmethod(case)

    def test_does_not_apply(self):
        self.check(self.ID, NA, case(operations_location="wholly_within"))
        self.check(self.ID, NA, outside())
        self.check(self.ID, NA, case(headquarters_location="outside"))
        self.check(self.ID, NA, case(headquarters_location="outside", operations_location=DROP))

    def test_unknown_headquarters(self):
        record = evaluate_terr(case(headquarters_location=DROP))
        self.assertEqual(outcomes(record)[self.ID], UNKNOWN)
        self.assertIn("headquarters_location", missing(record))


class PartialConcurrenceTests(ApprovalTests, RuleTest):
    ID, GIVEN, ON = "TERR-PARTIAL-CONCURRENCE", "concurrence_given", "concurrence_date"

    @staticmethod
    def base(**changes):
        return case(**{"headquarters_location": "outside", **changes})

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, outside())
        self.check(self.ID, NA, case(operations_location="wholly_within", headquarters_location=DROP))


class OutsideConcurrenceTests(ApprovalTests, RuleTest):
    ID, GIVEN, ON = "TERR-OUTSIDE-CONCURRENCE", "concurrence_given", "concurrence_date"
    base = staticmethod(outside)

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(operations_location="wholly_within"))

    def test_the_headquarters_has_no_effect(self):
        self.check(self.ID, SAT, outside(headquarters_location=DROP))
        self.check(self.ID, SAT, outside(headquarters_location="outside"))


class OutsideFactTests:
    """The shared tests of the rules that read one recorded fact of a loan wholly outside the territory."""

    def test_satisfied(self):
        self.check(self.ID, SAT, outside())

    def test_not_satisfied(self):
        self.check(self.ID, FAIL, outside(**{self.FIELD: self.BAD}))

    def test_does_not_apply(self):
        self.check(self.ID, NA, case())
        self.check(self.ID, NA, case(operations_location="wholly_within"))

    def test_unable_to_determine(self):
        self.check(self.ID, UNKNOWN, outside(**{self.FIELD: DROP}))
        self.check(self.ID, UNKNOWN, outside(operations_location=DROP))


class OutsidePolicyTests(OutsideFactTests, RuleTest):
    ID, FIELD, BAD = "TERR-OUTSIDE-POLICY", "policies_authorize_loan", False


class OutsideVolumeShiftTests(OutsideFactTests, RuleTest):
    ID, FIELD, BAD = "TERR-OUTSIDE-VOLUME-SHIFT", "volume_shift_determination", "significant_shift"


class OutsideDesignationTests(OutsideFactTests, RuleTest):
    ID, FIELD, BAD = "TERR-OUTSIDE-DESIGNATION", "designated_out_of_territory", False


class OutsideMonitoringTests(OutsideFactTests, RuleTest):
    ID, FIELD, BAD = "TERR-OUTSIDE-MONITORING", "included_in_out_of_territory_monitoring", False

    def test_a_lender_that_does_not_monitor_fails(self):
        self.check(self.ID, FAIL, outside(lender_monitors_out_of_territory_loans=False))
        self.check(self.ID, FAIL, outside(lender_monitors_out_of_territory_loans=False,
                                          included_in_out_of_territory_monitoring=DROP))


class MessageTests(unittest.TestCase):
    """Each message states the fact of the record, and differs by outcome."""

    def message(self, rule_id, facts):
        return {r["rule_id"]: r["message"] for r in evaluate_terr(facts)["rule_results"]}[rule_id]

    def test_a_late_notice_names_the_institution_the_date_and_the_reading(self):
        text = self.message("TERR-PARTIAL-NOTICE",
                            case(similar_credit_institutions=[institution(id="FCS-2", notice_date="2026-06-16")]))
        self.assertIn("FCS-2", text)
        self.assertIn("after the loan date 2026-06-15", text)
        self.assertIn("reading", text)

    def test_a_late_concurrence_names_the_institution_and_has_no_reading(self):
        text = self.message("TERR-OUTSIDE-CONCURRENCE", outside(
            similar_credit_institutions=[institution(id="FCS-2", concurrence_date="2026-06-16")]))
        self.assertIn("FCS-2", text)
        self.assertNotIn("reading", text)

    def test_a_refusal_of_a_made_loan_is_named(self):
        text = self.message("TERR-PARTIAL-NOTICE",
                            case(similar_credit_institutions=[institution(id="FCS-3", notice_given=False)]))
        self.assertIn("not given by FCS-3", text)

    def test_a_planned_date_is_not_a_missing_date(self):
        text = self.message("TERR-PARTIAL-NOTICE",
                            case(loan_date="2026-06-30",
                                 similar_credit_institutions=[institution(id="FCS-4", notice_date="2026-06-25")]))
        self.assertIn("FCS-4", text)
        self.assertIn("after the review date", text)
        self.assertNotIn("not recorded", text)

    def test_a_missing_date_is_named(self):
        text = self.message("TERR-PARTIAL-NOTICE",
                            case(similar_credit_institutions=[institution(id="FCS-5", notice_date=DROP)]))
        self.assertIn("not recorded as given and dated for FCS-5", text)

    def test_the_finding_of_the_lender_is_stated_as_the_finding_of_the_lender(self):
        text = self.message("TERR-OUTSIDE-CONCURRENCE",
                            outside(similar_credit_institutions=DROP, no_institution_provides_similar_credit=True))
        self.assertIn("The lender recorded", text)
        self.assertIn("does not verify", text)

    def test_the_location_gives_the_reason_for_a_rule_that_does_not_apply(self):
        text = self.message("TERR-OUTSIDE-POLICY", case())
        self.assertIn("partly outside", text)
        self.assertIn("within", text)

    def test_the_reason_of_not_covered_is_named(self):
        self.assertIn("other than", self.message("TERR-COVERAGE", case(lender_kind="other")))
        text = self.message("TERR-COVERAGE", case(transaction_kind="loan_purchase"))
        self.assertIn("loan purchase", text)

    def test_a_pass_counts_the_institutions(self):
        self.assertIn("Each of the 1 listed institutions gave notice", self.message("TERR-PARTIAL-NOTICE", case()))

    def test_a_recorded_fact_is_stated(self):
        self.assertIn("significant shift", self.message(
            "TERR-OUTSIDE-VOLUME-SHIFT", outside(volume_shift_determination="significant_shift")))
        self.assertIn("does not monitor", self.message(
            "TERR-OUTSIDE-MONITORING", outside(lender_monitors_out_of_territory_loans=False)))


if __name__ == "__main__":
    unittest.main()


class D05NamedSignoffTest(unittest.TestCase):
    def test_named_signoff_matches_independent_record(self):
        from compliance_mcp.terr.current import evaluate_d05_policy
        from test_terr_current_reader import case
        evidence = case()
        evidence['peers'] = []
        evidence['no_peer_signoff'] = {'signer_ref': 'ref-independent', 'source_ref': 'ref-signoff',
            'source_version': 'ref-v1', 'signed_at': '2027-03-05T10:30:00Z', 'signed': True}
        evidence['no_peer_search_signed_by'] = 'ref-independent'
        self.assertEqual(evaluate_d05_policy(evidence)['no_peer_search_signed_by'], 'ref-independent')
        evidence['no_peer_search_signed_by'] = 'ref-other'
        self.assertIsNone(evaluate_d05_policy(evidence))
        evidence['no_peer_signoff'] = None
        self.assertIsNone(evaluate_d05_policy(evidence))
