import asyncio
import hashlib
import json
import unittest
from decimal import Decimal
from pathlib import Path

import yaml

from compliance_common.mcp_client import call_tool, list_tool_specs, stdio_target
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_common.tools import (native_definition, run_anthropic_tool_loop, run_ollama_tool_loop,
                                     run_openai_tool_loop, seed_anthropic, seed_ollama, seed_openai)
from compliance_mcp.ybs import (
    YBSValidationError,
    evaluate_ybs,
    validate_ybs_decision_record,
    validate_ybs_rule_pack,
)
from compliance_mcp.ybs.server import server as ybs_server


FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "ybs"


def person(subject_id="p1", **changes):
    value = {
        "id": subject_id,
        "type": "person",
        "is_agricultural_producer": True,
        "date_of_birth": "1991-06-02",
        "years_farming": 10,
        "annual_gross_cash_farm_income": 300000,
    }
    value.update(changes)
    return value


def case(subjects, evaluation_date="2026-06-01", target_ids=None, origination="same"):
    value = {
        "case_id": "YBS-TEST",
        "evaluation_date": evaluation_date,
        "loan_origination_date": evaluation_date if origination == "same" else origination,
        "subjects": subjects,
        "primary_obligor_ids": target_ids or [subject["id"] for subject in subjects],
        "evidence": [{"id": "app", "type": "application"}],
    }
    if value["loan_origination_date"] is None:
        del value["loan_origination_date"]
    return value


class _ToolUse:
    type = "tool_use"
    id = "call-1"
    name = "ybs_evaluate"

    def __init__(self, payload):
        self.input = payload


class _Response:
    def __init__(self, content):
        self.content = content


class _FakeMessages:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return next(self.responses)


class _FakeAnthropic:
    def __init__(self, responses):
        self.messages = _FakeMessages(responses)


class _OpenAIResponse:
    def __init__(self, output, output_text=""):
        self.output = output
        self.output_text = output_text


class _FakeOpenAIResponses:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return next(self.responses)


class _FakeOpenAI:
    def __init__(self, responses):
        self.responses = _FakeOpenAIResponses(responses)


class YBSFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenarios = json.loads((FIXTURE_ROOT / "scenarios.json").read_text(encoding="utf-8"))
        cls.regressions = json.loads((FIXTURE_ROOT / "representative_loan_cases.json").read_text(encoding="utf-8"))

    def assert_fixture(self, fixture):
        result = evaluate_ybs(fixture["case"])
        expected = fixture["expected"]
        self.assertEqual(result["final_classification"], expected["classification"])
        if "threshold_id" in expected:
            actual = result["threshold_record"]["id"] if result["threshold_record"] else None
            self.assertEqual(actual, expected["threshold_id"])
        results = {item["subject_id"]: item for item in result["subject_results"]}
        for subject_id, categories in expected.get("categories", {}).items():
            for name, expected_outcome in categories.items():
                self.assertEqual(results[subject_id]["categories"][name], expected_outcome)
        missing_fields = {fact["field"] for fact in result["missing_facts"]}
        self.assertTrue(set(expected.get("missing_fields", [])).issubset(missing_fields))
        validate_ybs_decision_record(result)

    def test_every_threshold_boundary_date_transition_missing_conflict_and_historical_fixture(self):
        for fixture in self.scenarios:
            with self.subTest(fixture=fixture["id"]):
                self.assert_fixture(fixture)

    def test_representative_loan_regression_fixtures(self):
        for fixture in self.regressions:
            with self.subTest(fixture=fixture["id"]):
                self.assert_fixture(fixture)


class YBSContractTests(unittest.TestCase):
    def test_rule_pack_sources_and_contracts_validate(self):
        validate_ybs_rule_pack()
        root = Path(__file__).resolve().parents[1]
        manifest = yaml.safe_load((root / "compliance_mcp/ybs/pack/manifest.yaml").read_text(encoding="utf-8"))
        for source in manifest["sources"]:
            with self.subTest(source=source["id"]):
                self.assertEqual(hashlib.sha256((root / source["local_path"]).read_bytes()).hexdigest(), source["sha256"])

    def test_schema_rejects_malformed_canonical_input_and_decision_output(self):
        invalid_input = case([person()])
        invalid_input["subjects"][0]["unexpected"] = "not in contract"
        with self.assertRaisesRegex(YBSValidationError, "Additional properties"):
            evaluate_ybs(invalid_input)
        valid = evaluate_ybs(case([person()]))
        del valid["rule_pack"]
        with self.assertRaisesRegex(YBSValidationError, "rule_pack"):
            validate_ybs_decision_record(valid)

    def test_all_provider_and_mcp_tools_share_one_contract_and_decision(self):
        input_case = case([person()])
        expected = evaluate_ybs(input_case)
        spec = asyncio.run(list_tool_specs(ybs_server))[0]
        self.assertEqual(spec["name"], "ybs_evaluate")
        self.assertEqual(native_definition(spec, "anthropic")["input_schema"], spec["inputSchema"])
        self.assertEqual(native_definition(spec, "ollama")["function"]["parameters"], spec["inputSchema"])
        openai = native_definition(spec, "openai")
        self.assertEqual((openai["type"], openai["name"], openai["parameters"], openai["strict"]),
                         ("function", "ybs_evaluate", spec["inputSchema"], False))
        for transport, target in (("in_process", ybs_server), ("stdio", stdio_target("ybs"))):
            with self.subTest(transport=transport):
                result = asyncio.run(call_tool(target, "ybs_evaluate", {"case": input_case}))
                self.assertEqual(result["decision_id"], expected["decision_id"])
                self.assertEqual(result["final_classification"], expected["final_classification"])

    def test_replay_is_identical_across_repeated_direct_and_mcp_execution(self):
        input_case = case([person()])
        decisions = [
            evaluate_ybs(input_case),
            evaluate_ybs(json.loads(json.dumps(input_case))),
            asyncio.run(call_tool(ybs_server, "ybs_evaluate", {"case": input_case})),
        ]
        self.assertEqual({item["decision_id"] for item in decisions}, {decisions[0]["decision_id"]})
        self.assertEqual({item["final_classification"] for item in decisions}, {"Young + Beginning + Small"})

    def test_anthropic_and_ollama_tool_loops_use_the_same_evaluator(self):
        input_case = case([person()])
        expected = evaluate_ybs(input_case)["decision_id"]
        spec = asyncio.run(list_tool_specs(ybs_server))[0]
        execute = lambda name, args: asyncio.run(call_tool(ybs_server, name, args))  # noqa: E731
        calls = []
        anthropic = _FakeAnthropic([_Response([_ToolUse({"case": input_case})]), _Response([])])
        response = run_anthropic_tool_loop(
            anthropic, spec, execute, model="fake", system="system", messages=[], max_tokens=1, calls_made=calls,
        )
        self.assertEqual(response.content, [])
        tool_result = anthropic.messages.requests[1]["messages"][-1]["content"][0]
        self.assertEqual(json.loads(tool_result["content"])["decision_id"], expected)
        self.assertEqual(calls[0]["result"]["decision_id"], expected)

        responses = iter([
            {"message": {"role": "assistant", "tool_calls": [{"function": {"name": "ybs_evaluate", "arguments": {"case": input_case}}}]}},
            {"message": {"role": "assistant", "content": "explained"}},
        ])
        result = run_ollama_tool_loop(lambda _: next(responses), spec, execute, {"model": "tool-model", "messages": []})
        self.assertEqual(result["message"]["content"], "explained")


    def test_openai_tool_loop_uses_the_same_deterministic_evaluator_offline(self):
        input_case = case([person()])
        expected = evaluate_ybs(input_case)["decision_id"]
        spec = {"name": "ybs_evaluate", "description": "YBS evaluator", "inputSchema": {"type": "object"}}
        call = type("FunctionCall", (), {"type": "function_call", "name": "ybs_evaluate",
                                           "arguments": json.dumps({"case": input_case}), "call_id": "call-1"})()
        openai = _FakeOpenAI([_OpenAIResponse([call]), _OpenAIResponse([], "explained")])
        response = run_openai_tool_loop(openai, spec, lambda name, args: evaluate_ybs(args["case"]),
                                        model="tool-model", system="system", messages=[], max_tokens=1, force_first=True)
        self.assertEqual(response.output_text, "explained")
        first, second = openai.responses.requests
        self.assertEqual((first["tool_choice"], first["parallel_tool_calls"], first["store"]),
                         ({"type": "function", "name": "ybs_evaluate"}, False, False))
        self.assertEqual(second["input"][-1]["type"], "function_call_output")
        self.assertEqual(json.loads(second["input"][-1]["output"])["decision_id"], expected)


class YBSSpecificationTests(unittest.TestCase):
    """Outcomes of specs/regimes/ybs.md that the fixtures do not produce."""

    def outcomes(self, result, rule_prefix):
        return {r["rule_id"]: r["outcome"] for r in result["rule_results"] if r["rule_id"].startswith(rule_prefix)}

    def entity(self, **changes):
        value = {"id": "e1", "type": "entity", "entity_kind": "organization", "closely_held": True,
                 "annual_gross_cash_farm_income": 300000, "attribution_documented": True,
                 "attribution": [{"subject_id": "p1", "role": "owner", "material_ownership_interest": True}]}
        value.update(changes)
        return value

    def owners(self, *pairs):
        """Attribution of owners: each pair is (subject id, material ownership interest or None)."""
        return [{"subject_id": subject_id, "role": "owner", **({} if interest is None else {"material_ownership_interest": interest})}
                for subject_id, interest in pairs]

    def entity_categories(self, subjects, **changes):
        result = evaluate_ybs(case([*subjects, self.entity(**changes)], target_ids=["e1"]))
        return result, next(s for s in result["subject_results"] if s["subject_id"] == "e1")["categories"]

    def test_entity_kind_not_recorded_is_never_compliance(self):
        entity = self.entity()
        del entity["entity_kind"]
        result = evaluate_ybs(case([person(), entity], target_ids=["e1"]))
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-"), {
            f"YBS-ENTITY-{name}-ATTRIBUTION": "review_required" for name in ("YOUNG", "BEGINNING", "SMALL")})
        self.assertEqual(result["final_classification"], "Review Required")
        self.assertIn("entity_kind", {item["field"] for item in result["missing_facts"]})
        validate_ybs_decision_record(result)

    def test_entity_not_closely_held_is_not_eligible(self):
        # The closely held rule is first in the order, before the conflict rule.
        result, categories = self.entity_categories([person()], closely_held=False, attribution_conflict=True)
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-"), {
            f"YBS-ENTITY-{name}-CLOSELY-HELD": "not_eligible" for name in ("YOUNG", "BEGINNING", "SMALL")})
        self.assertEqual(result["final_classification"], "Not Eligible")
        validate_ybs_decision_record(result)

    def test_closely_held_not_recorded_is_never_compliance(self):
        entity = self.entity()
        del entity["closely_held"]
        result = evaluate_ybs(case([person(), entity], target_ids=["e1"]))
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-"), {
            f"YBS-ENTITY-{name}-CLOSELY-HELD": "unable_to_determine" for name in ("YOUNG", "BEGINNING", "SMALL")})
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertIn("closely_held", {item["field"] for item in result["missing_facts"]})
        # A review rule comes before it.
        undocumented = self.entity(attribution_documented=None)
        del undocumented["closely_held"]
        del undocumented["attribution_documented"]
        result = evaluate_ybs(case([person(), undocumented], target_ids=["e1"]))
        self.assertEqual(result["final_classification"], "Review Required")

    def test_one_owner_with_material_interest_decides_the_entity(self):
        old = person("p2", date_of_birth="1970-01-01", years_farming=30)
        # Probe P3: a 99 percent owner who qualifies and a 1 percent owner who does not.
        result, categories = self.entity_categories(
            [person(), old], attribution=self.owners(("p1", True), ("p2", True)))
        self.assertEqual((categories["young"], categories["beginning"]), ("eligible", "eligible"))
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-YOUNG"), {"YBS-ENTITY-YOUNG-ATTRIBUTION": "eligible"})
        # An owner who is not determined does not block an owner who qualifies.
        _, categories = self.entity_categories(
            [person(), person("p2", years_farming=None)], attribution=self.owners(("p1", True), ("p2", True)))
        self.assertEqual(categories["beginning"], "eligible")
        # No owner with a material interest qualifies.
        _, categories = self.entity_categories(
            [person(), old], attribution=self.owners(("p1", False), ("p2", True)))
        self.assertEqual((categories["young"], categories["beginning"]), ("not_eligible", "not_eligible"))
        # An owner who is not determined and has an interest can decide the category.
        _, categories = self.entity_categories(
            [person(years_farming=None), old], attribution=self.owners(("p1", True), ("p2", True)))
        self.assertEqual(categories["beginning"], "unable_to_determine")

    def test_ownership_interest_not_recorded_never_makes_an_entity_eligible(self):
        old = person("p2", date_of_birth="1970-01-01", years_farming=30)
        result, categories = self.entity_categories([person(), old], attribution=self.owners(("p1", None), ("p2", True)))
        self.assertEqual((categories["young"], categories["beginning"]), ("unable_to_determine", "unable_to_determine"))
        self.assertIn("material_ownership_interest", {item["field"] for item in result["missing_facts"]})
        self.assertEqual(result["final_classification"], "Unable To Determine")
        # An owner who does not qualify cannot decide the category, even without a recorded interest.
        _, categories = self.entity_categories([person(), old], attribution=self.owners(("p1", False), ("p2", None)))
        self.assertEqual(categories["young"], "not_eligible")

    def test_small_uses_the_income_of_the_entity(self):
        _, categories = self.entity_categories([person(annual_gross_cash_farm_income=1000)], annual_gross_cash_farm_income=5000000)
        self.assertEqual(categories["small"], "not_eligible")
        _, categories = self.entity_categories([person(annual_gross_cash_farm_income=5000000)], annual_gross_cash_farm_income=349999)
        self.assertEqual(categories["small"], "eligible")
        entity = self.entity()
        del entity["annual_gross_cash_farm_income"]
        result = evaluate_ybs(case([person(), entity], target_ids=["e1"]))
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-SMALL"), {"YBS-ENTITY-SMALL-ATTRIBUTION": "unable_to_determine"})
        self.assertEqual(result["final_classification"], "Unable To Determine")

    def test_an_attributed_subject_that_is_unknown_or_an_entity_needs_review(self):
        other = {"id": "e2", "type": "entity", "entity_kind": "organization", "closely_held": True}
        for subjects, owner_id in (([person()], "nobody"), ([person(), other], "e2")):
            with self.subTest(owner_id=owner_id):
                result, categories = self.entity_categories(subjects, attribution=self.owners((owner_id, True)))
                self.assertEqual(categories, {name: "review_required" for name in ("young", "beginning", "small")})
                self.assertIn("attribution.subject_id", {item["field"] for item in result["missing_facts"]})
                self.assertEqual(result["final_classification"], "Review Required")

    def test_a_person_who_is_not_a_producer_is_not_eligible(self):
        result = evaluate_ybs(case([person(is_agricultural_producer=False)]))
        self.assertEqual(self.outcomes(result, "YBS-PERSON-"), {
            f"YBS-PERSON-{name}-PRODUCER": "not_eligible" for name in ("YOUNG", "BEGINNING", "SMALL")})
        self.assertEqual(result["final_classification"], "Not Eligible")

    def categories(self, result):
        return result["subject_results"][0]["categories"]

    def test_age_35_and_364_days_is_young_and_the_36th_birthday_is_not(self):
        young = evaluate_ybs(case([person(date_of_birth="1990-06-02")]))
        self.assertEqual(self.categories(young)["young"], "eligible")
        old = evaluate_ybs(case([person(date_of_birth="1990-06-01")]))
        self.assertEqual(self.categories(old)["young"], "not_eligible")

    def test_ten_years_of_farming_is_beginning_and_ten_and_a_half_is_not(self):
        self.assertEqual(self.categories(evaluate_ybs(case([person(years_farming=10)])))["beginning"], "eligible")
        self.assertEqual(self.categories(evaluate_ybs(case([person(years_farming=10.5)])))["beginning"], "not_eligible")

    def test_the_record_that_is_effective_on_the_origination_date_sets_the_income_limit(self):
        # Probe P2b: 300000 in 2025 is Small. Probe P2d: 375000 in 2026 is not.
        in_2025 = evaluate_ybs(case([person(annual_gross_cash_farm_income=300000)], evaluation_date="2026-06-01", origination="2025-06-01"))
        self.assertEqual(self.categories(in_2025)["small"], "eligible")
        self.assertEqual(in_2025["threshold_record"]["id"], "ybs-fca-2024")
        in_2026 = evaluate_ybs(case([person(annual_gross_cash_farm_income=375000)]))
        self.assertEqual(self.categories(in_2026)["small"], "not_eligible")

    def test_the_income_limit_is_below_350000(self):
        for income, outcome in ((349999, "eligible"), (350000, "not_eligible")):
            with self.subTest(income=income):
                result = evaluate_ybs(case([person(annual_gross_cash_farm_income=income)]))
                self.assertEqual(self.outcomes(result, "YBS-PERSON-SMALL"), {"YBS-PERSON-SMALL-INCOME": outcome})

    def test_age_is_measured_at_the_date_the_loan_is_made(self):
        # Probe M3: age 34 on the origination date, 37 on the evaluation date.
        result = evaluate_ybs(case([person(date_of_birth="1989-05-15")], evaluation_date="2026-06-01", origination="2024-05-01"))
        self.assertEqual(self.categories(result)["young"], "eligible")
        age = next(f for f in result["facts_used"] if f["field"] == "calculated_age")
        self.assertEqual(age["value"], 34)
        # An origination date on the 36th birthday is not Young.
        after = evaluate_ybs(case([person(date_of_birth="1989-05-15")], evaluation_date="2026-06-01", origination="2025-05-15"))
        self.assertEqual(self.categories(after)["young"], "not_eligible")

    def test_origination_date_2024_01_01_has_a_threshold_record(self):
        result = evaluate_ybs(case([person()], origination="2024-01-01"))
        self.assertIsNotNone(result["threshold_record"])
        self.assertNotEqual(result["rule_results"], [])

    def test_origination_date_not_recorded_is_never_a_pass(self):
        result = evaluate_ybs(case([person()], origination=None))
        self.assertEqual(self.categories(result), {name: "unable_to_determine" for name in ("young", "beginning", "small")})
        self.assertEqual(self.outcomes(result, "YBS-PERSON-"), {
            "YBS-PERSON-YOUNG-DOB": "unable_to_determine",
            "YBS-PERSON-BEGINNING-EXPERIENCE": "unable_to_determine",
            "YBS-PERSON-SMALL-INCOME": "unable_to_determine"})
        self.assertEqual(result["final_classification"], "Unable To Determine")
        validate_ybs_decision_record(result)

    def test_origination_date_before_2024_has_no_threshold_record(self):
        result = evaluate_ybs(case([person()], origination="2023-12-31"))
        self.assertIsNone(result["threshold_record"])
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertEqual(result["rule_results"], [])

    def test_years_of_farming_not_recorded_or_in_conflict(self):
        for changes in ({"years_farming": None}, {"conflicting_fields": ["years_farming"]}):
            with self.subTest(changes=changes):
                result = evaluate_ybs(case([person(**changes)]))
                self.assertEqual(self.outcomes(result, "YBS-PERSON-BEGINNING"),
                                 {"YBS-PERSON-BEGINNING-EXPERIENCE": "unable_to_determine"})

    def test_a_date_of_birth_after_the_evaluation_date_gives_no_age(self):
        result = evaluate_ybs(case([person(date_of_birth="2026-06-02")]))
        self.assertEqual(self.outcomes(result, "YBS-PERSON-YOUNG"), {"YBS-PERSON-YOUNG-DOB": "unable_to_determine"})
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertIn("date_of_birth", {item["field"] for item in result["missing_facts"]})
        self.assertNotIn("calculated_age", {item["field"] for item in result["facts_used"]})
        self.assertNotIn("date_of_birth", {item["field"] for item in result["facts_used"]})
        validate_ybs_decision_record(result)

    def test_entity_with_an_undetermined_person(self):
        result = evaluate_ybs(case([person(years_farming=None), self.entity()], target_ids=["e1"]))
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-BEGINNING"),
                         {"YBS-ENTITY-BEGINNING-ATTRIBUTION": "unable_to_determine"})

    def test_successor_with_documentation_not_recorded(self):
        entity = self.entity(entity_kind="successor")
        del entity["attribution_documented"]
        result = evaluate_ybs(case([person(), entity], target_ids=["e1"]))
        self.assertEqual(self.outcomes(result, "YBS-ENTITY-"), {
            f"YBS-ENTITY-{name}-SUCCESSION": "review_required" for name in ("YOUNG", "BEGINNING", "SMALL")})

    def test_documentation_not_recorded_is_never_compliance(self):
        for kind in ("organization", "trust"):
            with self.subTest(kind=kind):
                entity = self.entity(entity_kind=kind, attribution=[
                    {"subject_id": "p1", "role": "trustee"}, {"subject_id": "p1", "role": "controlling_person"}])
                del entity["attribution_documented"]
                result = evaluate_ybs(case([person(), entity], target_ids=["e1"]))
                self.assertEqual(self.outcomes(result, "YBS-ENTITY-"), {
                    f"YBS-ENTITY-{name}-ATTRIBUTION": "review_required" for name in ("YOUNG", "BEGINNING", "SMALL")})
                self.assertEqual(result["final_classification"], "Review Required")

    def test_the_record_carries_the_authorities_of_its_rules(self):
        result = evaluate_ybs(case([person(is_agricultural_producer=False)]))
        self.assertIn("authorities", result["rule_pack"]["file_sha256"])
        self.assertEqual({item["cite"] for item in result["authorities"]},
                         {"12 CFR 614.4165(b)(1)(i)", "12 CFR 614.4165(d)",
                          "12 CFR 613.3000(a)(1)", "12 CFR 613.3000(a)(4)",
                          "FCA YBS FAQ, question 1", "FCA YBS FAQ, question 3", "FCA YBS FAQ, question 7",
                          "YBS pilot attribution policy v0.1, primary obligors"})

    def obligor_outcomes(self, result):
        return {r["rule_id"]: r["outcome"] for r in result["rule_results"] if r["rule_id"].startswith("YBS-CASE-")}

    def test_one_young_primary_obligor_makes_the_loan_young(self):
        old = person("p2", date_of_birth="1960-01-01", years_farming=40)
        result = evaluate_ybs(case([person(years_farming=20), old], target_ids=["p1", "p2"]))
        self.assertEqual(self.obligor_outcomes(result), {
            "YBS-CASE-YOUNG-OBLIGORS": "eligible", "YBS-CASE-BEGINNING-OBLIGORS": "not_eligible",
            "YBS-CASE-SMALL-OBLIGORS": "not_eligible"})
        self.assertEqual(result["final_classification"], "Young")

    def test_the_combined_income_of_the_primary_obligors_decides_small(self):
        two = [person(annual_gross_cash_farm_income=200000), person("p2", annual_gross_cash_farm_income=200000)]
        result = evaluate_ybs(case(two))
        self.assertEqual(self.obligor_outcomes(result)["YBS-CASE-SMALL-OBLIGORS"], "not_eligible")
        self.assertEqual(result["final_classification"], "Young + Beginning")
        # A sum at the limit is not Small. A sum under it is.
        for incomes, outcome in (((175000, 175000), "not_eligible"), ((175000, 174999), "eligible")):
            with self.subTest(incomes=incomes):
                pair = [person(annual_gross_cash_farm_income=incomes[0]), person("p2", annual_gross_cash_farm_income=incomes[1])]
                self.assertEqual(self.obligor_outcomes(evaluate_ybs(case(pair)))["YBS-CASE-SMALL-OBLIGORS"], outcome)
        # A recorded sum over the limit decides, even when another income is not recorded.
        pair = [person(annual_gross_cash_farm_income=400000), person("p2", annual_gross_cash_farm_income=None)]
        self.assertEqual(self.obligor_outcomes(evaluate_ybs(case(pair)))["YBS-CASE-SMALL-OBLIGORS"], "not_eligible")
        pair = [person(annual_gross_cash_farm_income=100000), person("p2", annual_gross_cash_farm_income=None)]
        result = evaluate_ybs(case(pair))
        self.assertEqual(self.obligor_outcomes(result)["YBS-CASE-SMALL-OBLIGORS"], "unable_to_determine")

    def test_combined_small_income_cent_boundaries_and_order(self):
        for second, expected, phrase in ((174999.99, "eligible", "$349,999.99 is below $350,000.00"),
                                         (175000, "not_eligible", "$350,000.00 is equal to $350,000.00"),
                                         (175000.01, "not_eligible", "$350,000.01 is above $350,000.00")):
            for reverse in (False, True):
                with self.subTest(second=second, reverse=reverse):
                    subjects = [person(annual_gross_cash_farm_income=175000),
                                person("p2", annual_gross_cash_farm_income=second)]
                    result = evaluate_ybs(case(list(reversed(subjects)) if reverse else subjects))
                    entry = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-CASE-SMALL-OBLIGORS")
                    self.assertEqual(entry["outcome"], expected)
                    self.assertIn(phrase, entry["message"])
                    self.assertEqual(entry["recorded_income_sum"], float(Decimal("175000") + Decimal(str(second))))

    def test_small_is_not_eligible_when_no_primary_obligor_is_a_farmer(self):
        result = evaluate_ybs(case([person(is_agricultural_producer=False)]))
        self.assertEqual(self.obligor_outcomes(result)["YBS-CASE-SMALL-OBLIGORS"], "not_eligible")

    def test_a_guarantor_is_not_a_primary_obligor(self):
        result = evaluate_ybs(case([person(date_of_birth="1960-01-01", years_farming=40, annual_gross_cash_farm_income=100000),
                                    person("g1")], target_ids=["p1"]))
        self.assertEqual(result["final_classification"], "Small")

    def test_primary_obligors_not_recorded_is_never_a_category(self):
        for value in (None, []):
            with self.subTest(value=value):
                subject = case([person()])
                del subject["primary_obligor_ids"]
                if value is not None:
                    subject["primary_obligor_ids"] = value
                result = evaluate_ybs(subject)
                self.assertEqual(set(self.obligor_outcomes(result).values()), {"unable_to_determine"})
                self.assertEqual(result["final_classification"], "Unable To Determine")
                self.assertIn("primary_obligor_ids", {item["field"] for item in result["missing_facts"]})
                validate_ybs_decision_record(result)

    def test_an_unknown_primary_obligor_is_a_validation_error(self):
        with self.assertRaisesRegex(YBSValidationError, "primary_obligor_ids"):
            evaluate_ybs(case([person()], target_ids=["nobody"]))

    def test_an_entity_obligor_that_is_not_closely_held_makes_the_loan_not_eligible(self):
        entity = {"id": "e1", "type": "entity", "closely_held": False, "entity_kind": "organization"}
        result = evaluate_ybs(case([person(), entity]))
        self.assertEqual(set(self.obligor_outcomes(result).values()), {"not_eligible"})
        self.assertEqual(result["final_classification"], "Not Eligible")

    def test_an_obligor_that_needs_review_makes_the_loan_review_required_with_a_rule(self):
        entity = {"id": "e1", "type": "entity", "closely_held": True, "entity_kind": "organization", "attribution_conflict": True}
        result = evaluate_ybs(case([person(date_of_birth="1960-01-01", years_farming=40), entity], target_ids=["e1"]))
        self.assertEqual(result["final_classification"], "Review Required")
        self.assertEqual(self.obligor_outcomes(result), {
            "YBS-CASE-YOUNG-OBLIGORS": "review_required", "YBS-CASE-BEGINNING-OBLIGORS": "review_required",
            "YBS-CASE-SMALL-OBLIGORS": "review_required"})

    def test_a_potential_issue_always_has_a_rule_and_a_finding(self):
        # Probes P4, P8 and P12: a record "Potential Issue" is never without a finding.
        from compliance_common.templates.examiner import findings
        fixtures = json.loads((FIXTURE_ROOT / "scenarios.json").read_text(encoding="utf-8"))
        fixtures += json.loads((FIXTURE_ROOT / "representative_loan_cases.json").read_text(encoding="utf-8"))
        conflict = self.entity(attribution_conflict=True)
        fixtures.append({"id": "entity-conflict", "case": case([person(), conflict], target_ids=["e1"])})
        potential = 0
        for fixture in fixtures:
            with self.subTest(fixture=fixture["id"]):
                result = evaluate_ybs(fixture["case"])
                if result["compliance_result"] == "Potential Issue":
                    potential += 1
                    self.assertTrue(any(r["outcome"] == "review_required" for r in result["rule_results"]))
                    self.assertGreaterEqual(len(findings(result)), 1)
        self.assertGreaterEqual(potential, 3)

    def test_the_compliance_result_follows_the_classification(self):
        # YBS-F07: the mapping of the specification, one case for each kind of classification.
        entity = self.entity(attribution_conflict=True)
        cases = (
            ("determined, three categories", case([person()]), "Young + Beginning + Small", "Compliant"),
            ("determined, one category", case([person(date_of_birth="1960-01-01", years_farming=40)]), "Small", "Compliant"),
            ("none of the three categories", case([person(is_agricultural_producer=False)]), "Not Eligible", "Not Applicable"),
            ("a fact is not recorded", case([person(years_farming=None)]), "Unable To Determine", "Unable To Determine"),
            ("needs review", case([person(), entity], target_ids=["e1"]), "Review Required", "Potential Issue"),
        )
        for label, value, classification, compliance in cases:
            with self.subTest(label):
                result = evaluate_ybs(value)
                self.assertEqual((result["final_classification"], result["compliance_result"]), (classification, compliance))
                validate_ybs_decision_record(result)

    def test_a_status_follows_the_classification(self):
        self.assertEqual(evaluate_ybs(case([person()]))["determination_status"], "Determined")
        for value in (case([person(years_farming=None)]), case([person(), self.entity(attribution_conflict=True)], target_ids=["e1"])):
            result = evaluate_ybs(value)
            self.assertEqual(result["determination_status"], result["final_classification"])

    def test_a_duplicate_subject_id_is_a_validation_error(self):
        # Probe P9: two persons with the id p1 gave one result, with no error.
        with self.assertRaisesRegex(YBSValidationError, "Duplicate subject id 'p1'"):
            evaluate_ybs(case([person(), person(years_farming=1)], target_ids=["p1"]))

    def test_an_unknown_attributed_subject_adds_its_missing_fact_once(self):
        # Probe P14: one missing fact, not one for each category.
        result, _ = self.entity_categories([person()], attribution=self.owners(("nobody", True)))
        unknown = [item for item in result["missing_facts"] if item["field"] == "attribution.subject_id"]
        self.assertEqual(len(unknown), 1)
        twice = self.owners(("nobody", True), ("nobody", True))
        result, _ = self.entity_categories([person()], attribution=twice)
        self.assertEqual(len([item for item in result["missing_facts"] if item["field"] == "attribution.subject_id"]), 1)

    def test_a_date_of_birth_in_conflict_gives_no_age(self):
        result = evaluate_ybs(case([person(conflicting_fields=["date_of_birth"])]))
        self.assertEqual(self.outcomes(result, "YBS-PERSON-YOUNG"), {"YBS-PERSON-YOUNG-DOB": "unable_to_determine"})
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertIn("date_of_birth", {item["field"] for item in result["missing_facts"]})
        self.assertNotIn("date_of_birth", {item["field"] for item in result["facts_used"]})
        validate_ybs_decision_record(result)

    def test_a_producer_status_in_conflict_is_not_determined(self):
        result = evaluate_ybs(case([person(conflicting_fields=["is_agricultural_producer"])]))
        self.assertEqual(self.outcomes(result, "YBS-PERSON-"), {
            f"YBS-PERSON-{name}-PRODUCER": "unable_to_determine" for name in ("YOUNG", "BEGINNING", "SMALL")})
        self.assertEqual(result["final_classification"], "Unable To Determine")
        self.assertIn("is_agricultural_producer", {item["field"] for item in result["missing_facts"]})

    def test_a_29_february_date_of_birth(self):
        # Born 1988-02-29: the 36th birthday is 2024-02-29. Born 1992-02-29: it is 2028-02-29.
        for born, day, outcome in (("1988-02-29", "2024-02-28", "eligible"), ("1988-02-29", "2024-02-29", "not_eligible"),
                                   ("1992-02-29", "2028-02-28", "eligible"), ("1992-02-29", "2028-02-29", "not_eligible")):
            with self.subTest(born=born, day=day):
                result = evaluate_ybs(case([person(date_of_birth=born)], evaluation_date=day))
                self.assertEqual(self.categories(result)["young"], outcome)
        # In a year with no 29 February, the birthday is reached on 1 March.
        not_yet = evaluate_ybs(case([person(date_of_birth="1992-02-29")], evaluation_date="2027-02-28"))
        self.assertEqual(next(f for f in not_yet["facts_used"] if f["field"] == "calculated_age")["value"], 34)
        reached = evaluate_ybs(case([person(date_of_birth="1992-02-29")], evaluation_date="2027-03-01"))
        self.assertEqual(next(f for f in reached["facts_used"] if f["field"] == "calculated_age")["value"], 35)

    def test_each_rule_family_gives_its_rule_ids(self):
        names = ("YOUNG", "BEGINNING", "SMALL")

        def family(prefix, suffix):
            return {f"YBS-{prefix}-{name}-{suffix}" for name in names}
        entity_only = lambda entity: {  # noqa: E731
            r["rule_id"] for r in evaluate_ybs(case([person(), entity], target_ids=["e1"]))["rule_results"]
            if r["rule_id"].startswith("YBS-ENTITY-")}
        trust = self.entity(entity_kind="trust", attribution=[{"subject_id": "p1", "role": "trustee"}])
        successor = self.entity(entity_kind="successor")
        del successor["attribution_documented"]
        expected = (
            ("closely held", self.entity(closely_held=False), family("ENTITY", "CLOSELY-HELD")),
            ("conflict", self.entity(attribution_conflict=True), family("ENTITY", "CONFLICT")),
            ("trust", trust, family("ENTITY", "TRUST")),
            ("succession", successor, family("ENTITY", "SUCCESSION")),
            ("attribution", self.entity(), family("ENTITY", "ATTRIBUTION")),
        )
        for label, entity, rule_ids in expected:
            with self.subTest(label):
                self.assertEqual(entity_only(entity), rule_ids)
        producer = evaluate_ybs(case([person(is_agricultural_producer=False)]))
        self.assertEqual({r["rule_id"] for r in producer["rule_results"] if r["rule_id"].startswith("YBS-PERSON-")},
                         family("PERSON", "PRODUCER"))
        full = evaluate_ybs(case([person()]))
        self.assertEqual({r["rule_id"] for r in full["rule_results"]},
                         {"YBS-PERSON-YOUNG-AGE", "YBS-PERSON-BEGINNING-EXPERIENCE", "YBS-PERSON-SMALL-INCOME"} | family("CASE", "OBLIGORS"))


class YBSCurrentEvidenceTests(unittest.TestCase):
    def current_case(self, subjects=None, targets=None, day="2027-03-03"):
        return case(subjects or [person()], evaluation_date=day, target_ids=targets)

    def income(self, *sources):
        return {"signed": True, "records_available": True, "operation": "normal",
                "assessment_date": "2027-03-01", "records_through": "2026-12-31",
                "projection_documented": False, "independent_approval": False,
                "sources": [{"id": key, "amount": amount} for key, amount in sources]}

    def evidence(self):
        return {"income": {"p1": self.income(("farm", "100000"))},
                "experience": {"p1": {"earliest_start": "2020-01-01", "latest_start": "2020-01-01"}}}

    def entity_case(self):
        return self.current_case([person(), person("p2", is_agricultural_producer=False),
                                  {"id": "e1", "type": "entity", "entity_kind": "organization"}], ["e1"])

    def entity_evidence(self, ownership="10", votes="51"):
        data = self.evidence()
        data["income"] = {"e1": self.income(("entity", "100000"))}
        data["entities"] = {"e1": {"complete": True, "ambiguous_control": False, "overlap": False,
                                   "mixed_structure": False, "owners": [{"subject_id": "p1", "votes": votes,
                                   "beneficial_ownership": ownership, "active_producer": True},
                                   {"subject_id": "p2", "votes": str(Decimal(100) - Decimal(votes)),
                                    "beneficial_ownership": str(Decimal(100) - Decimal(ownership)), "active_producer": False}]}}
        return data

    def evaluate(self, value, evidence):
        from compliance_mcp.ybs.current import evaluate_ybs_current
        return evaluate_ybs_current(value, evidence)

    def test_dated_legacy_and_current_evidence(self):
        old = self.current_case(day="2027-03-02")
        self.assertEqual(self.evaluate(old, {})["decision"]["decision_id"], evaluate_ybs(old)["decision_id"])
        current = self.evaluate(self.current_case(), {})
        self.assertEqual(current["decision"]["final_classification"], "Unable To Determine")
        self.assertTrue(current["limitations"])
        current = self.evaluate(self.current_case(), self.evidence())
        self.assertEqual(current["decision"]["final_classification"], "Young + Beginning + Small")
        self.assertEqual(current["decision"]["threshold_record"]["id"], "ybs-fca-2024")
        self.assertEqual(current["policy_rows"]["policy.native.ybs_small_max_income"], "native-ybs-small-max-income")
        self.assertEqual(current["evidence"]["income"]["p1"]["sources"][0]["id"], "farm")
        changed = self.evidence()
        changed["income"]["p1"]["sources"][0]["id"] = "other-farm"
        other = self.evaluate(self.current_case(), changed)
        self.assertNotEqual(current["decision"]["decision_id"], other["decision"]["decision_id"])

    def test_deduplicates_and_holds_conflicting_source_and_missing_approval(self):
        value = self.current_case([person(), person("p2")])
        data = self.evidence()
        data["income"]["p2"] = self.income(("farm", "100000"))
        data["experience"]["p2"] = dict(data["experience"]["p1"])
        result = self.evaluate(value, data)["decision"]
        small = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-CASE-SMALL-OBLIGORS")
        self.assertEqual(small["recorded_income_sum"], 100000)
        data["income"]["p2"]["sources"][0]["amount"] = "100001"
        self.assertEqual(self.evaluate(value, data)["decision"]["final_classification"], "Unable To Determine")
        data = self.evidence()
        data["income"]["p1"]["operation"] = "new"
        self.assertEqual(self.evaluate(self.current_case(), data)["decision"]["final_classification"], "Unable To Determine")
        data["income"]["p1"].update(projection_documented=True, independent_approval=True)
        self.assertEqual(self.evaluate(self.current_case(), data)["decision"]["final_classification"], "Young + Beginning + Small")
        data["income"]["p1"]["assessment_date"] = "2027-03-04"
        self.assertEqual(self.evaluate(self.current_case(), data)["decision"]["final_classification"], "Unable To Determine")

    def test_experience_anniversary_and_crossing(self):
        data = self.evidence()
        for earliest, latest, outcome in (("2017-03-03", "2017-03-03", "eligible"),
                                          ("2017-03-02", "2017-03-02", "not_eligible"),
                                          ("2017-03-02", "2017-03-03", "review_required")):
            data["experience"]["p1"] = {"earliest_start": earliest, "latest_start": latest}
            result = self.evaluate(self.current_case(), data)["decision"]
            entry = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-CASE-BEGINNING-OBLIGORS")
            self.assertEqual(entry["outcome"], outcome)

    def test_owner_boundaries_inventory_and_specialist_review(self):
        for ownership, outcome in (("9.99", "not_eligible"), ("10", "eligible")):
            result = self.evaluate(self.entity_case(), self.entity_evidence(ownership))["decision"]
            entry = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-ENTITY-YOUNG-ATTRIBUTION")
            self.assertEqual(entry["outcome"], outcome)
        people = [person(f"p{i}") for i in range(10)]
        value = self.current_case(people + [{"id": "e1", "type": "entity", "entity_kind": "organization"}], ["e1"])
        data = self.entity_evidence()
        data["experience"] = {f"p{i}": {"earliest_start": "2020-01-01", "latest_start": "2020-01-01"} for i in range(10)}
        data["entities"]["e1"]["owners"] = [{"subject_id": f"p{i}", "votes": "10", "beneficial_ownership": "10", "active_producer": True} for i in range(10)]
        result = self.evaluate(value, data)["decision"]
        self.assertEqual(result["final_classification"], "Not Eligible")
        data = self.entity_evidence()
        data["entities"]["e1"]["complete"] = False
        self.assertEqual(self.evaluate(self.entity_case(), data)["decision"]["final_classification"], "Review Required")
        data["entities"]["e1"].update(complete=True, overlap=True)
        self.assertEqual(self.evaluate(self.entity_case(), data)["decision"]["final_classification"], "Review Required")

    def test_material_policy_mutation_changes_result(self):
        from unittest.mock import patch
        from compliance_mcp.ybs import current
        original = current._release
        def changed(day):
            lock, settings, threshold = original(day)
            settings["lender.d07.material_owner"]["rows"][0]["value"] = "11"
            return lock, settings, threshold
        with patch.object(current, "_release", side_effect=changed):
            result = self.evaluate(self.entity_case(), self.entity_evidence("10"))["decision"]
        entry = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-ENTITY-YOUNG-ATTRIBUTION")
        self.assertEqual(entry["outcome"], "not_eligible")

    def test_income_policy_mutation_and_missing_proof(self):
        from unittest.mock import patch
        from compliance_mcp.ybs import current
        value = self.current_case()
        data = self.evidence()
        self.assertEqual(self.evaluate(value, data)["decision"]["final_classification"], "Young + Beginning + Small")
        original = current._release
        def changed(day):
            lock, settings, threshold = original(day)
            threshold["small_farmer_income_limit"] = 100000
            return lock, settings, threshold
        with patch.object(current, "_release", side_effect=changed):
            result = self.evaluate(value, data)["decision"]
        self.assertEqual(result["final_classification"], "Young + Beginning")
        data["income"]["p1"]["sources"][0]["amount"] = "400000"
        data["income"]["p1"]["signed"] = False
        result = self.evaluate(value, data)["decision"]
        entry = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-CASE-SMALL-OBLIGORS")
        self.assertEqual(entry["outcome"], "unable_to_determine")

    def test_source_overlap_affects_case_not_person_facts(self):
        value = self.current_case([person(), person("p2")])
        data = self.evidence()
        data["income"]["p1"] = self.income(("farm", "200000"))
        data["income"]["p2"] = self.income(("farm", "200000"))
        data["experience"]["p2"] = dict(data["experience"]["p1"])
        result = self.evaluate(value, data)["decision"]
        self.assertEqual(result["final_classification"], "Young + Beginning + Small")
        people = [s for s in result["subject_results"] if s["subject_type"] == "person"]
        self.assertTrue(all(s["categories"]["small"] == "eligible" for s in people))
        self.assertNotIn("years_farming", {f["field"] for f in result["facts_used"]})

    def test_current_aggregate_cent_boundaries(self):
        value = self.current_case([person(), person("p2")])
        data = self.evidence()
        data["income"]["p1"] = self.income(("one", "175000"))
        data["experience"]["p2"] = dict(data["experience"]["p1"])
        for amount, outcome, display in (("174999.99", "eligible", "$349,999.99 is below $350,000.00"),
                                         ("175000.00", "not_eligible", "$350,000.00 is equal to $350,000.00"),
                                         ("175000.01", "not_eligible", "$350,000.01 is above $350,000.00")):
            data["income"]["p2"] = self.income(("two", amount))
            result = self.evaluate(value, data)["decision"]
            entry = next(r for r in result["rule_results"] if r["rule_id"] == "YBS-CASE-SMALL-OBLIGORS")
            self.assertEqual(entry["outcome"], outcome)
            self.assertIn(display, entry["message"])

    def test_missing_owner_and_trust_require_review(self):
        data = self.entity_evidence()
        del data["entities"]
        self.assertEqual(self.evaluate(self.entity_case(), data)["decision"]["final_classification"], "Review Required")
        data = self.entity_evidence()
        value = self.entity_case()
        value["subjects"][-1]["entity_kind"] = "trust"
        self.assertEqual(self.evaluate(value, data)["decision"]["final_classification"], "Review Required")
        data["entities"]["e1"]["owners"][0]["votes"] = "101"
        with self.assertRaises(YBSValidationError):
            self.evaluate(self.entity_case(), data)

    def test_source_drift_fails_closed(self):
        import shutil
        import tempfile
        from unittest.mock import patch
        from compliance_mcp.ybs import current
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(current.REPO_ROOT / "suite_data", root / "suite_data")
            shutil.copy2(current.REPO_ROOT / "suite.lock.json", root / "suite.lock.json")
            target = root / "suite_data/config/lending.json"
            target.write_bytes(target.read_bytes() + b" ")
            with patch.object(current, "REPO_ROOT", root), self.assertRaisesRegex(ValueError, "payload mismatch"):
                self.evaluate(self.current_case(), self.evidence())


class YBSCatalogTests(unittest.TestCase):
    def test_each_rule_and_each_missing_fact_has_its_own_words(self):
        rule_ids = [f"YBS-PERSON-{n}-PRODUCER" for n in ("YOUNG", "BEGINNING", "SMALL")]
        rule_ids += ["YBS-PERSON-YOUNG-DOB", "YBS-PERSON-YOUNG-AGE", "YBS-PERSON-BEGINNING-EXPERIENCE", "YBS-PERSON-SMALL-INCOME"]
        for kind in ("CLOSELY-HELD", "CONFLICT", "TRUST", "SUCCESSION", "ATTRIBUTION"):
            rule_ids.append(f"YBS-ENTITY-YOUNG-{kind}")
        rule_ids += [f"YBS-CASE-{n}-OBLIGORS" for n in ("YOUNG", "BEGINNING", "SMALL")]
        self.assertEqual([r for r in rule_ids if resolve_rule(r).generic], [])
        fields = ["primary_obligor_ids", "is_agricultural_producer", "date_of_birth", "years_farming",
                  "annual_gross_cash_farm_income", "loan_origination_date", "attribution", "closely_held",
                  "entity_kind", "material_ownership_interest", "attribution.subject_id"]
        self.assertEqual([f for f in fields if resolve_field("ybs", f).generic], [])

    def test_the_producer_entry_names_each_group_and_has_no_only(self):
        rule = resolve_rule("YBS-PERSON-YOUNG-PRODUCER")
        self.assertEqual(rule.requirement, "The YBS program is for farmers, ranchers, and producers or harvesters of aquatic products.")
        why = resolve_field("ybs", "is_agricultural_producer").why
        for group in ("farmers", "ranchers", "owners of agricultural land", "aquatic producers or harvesters"):
            self.assertIn(group, why)

    def test_the_regime_meets_the_second_narrative_contract(self):
        regime = yaml.safe_load((Path(__file__).resolve().parents[1] / "compliance_mcp" / "ybs" / "regime.yaml").read_text(encoding="utf-8"))
        self.assertEqual(regime["narrative_contract"], 2)
        self.assertLessEqual(regime["examiner_limit"], 60)
        self.assertIn("BL-040", regime["scope_note"])
        self.assertIn("territory", regime["scope_note"])


class ToolEnforcementFormatTests(unittest.TestCase):
    SPEC = {"name": "ybs_evaluate", "description": "d", "inputSchema": {"type": "object"}}

    def test_anthropic_first_request_can_force_the_tool_and_later_ones_cannot(self):
        client = _FakeAnthropic([_Response([_ToolUse({"case": {}})]), _Response([])])
        execute = lambda name, args: {"decision_id": "x" * 64}  # noqa: E731
        run_anthropic_tool_loop(client, self.SPEC, execute, model="m", system="s", messages=[], max_tokens=1, force_first=True)
        first, second = client.messages.requests
        self.assertEqual((first["tool_choice"]["type"], first["tool_choice"]["name"]), ("tool", "ybs_evaluate"))
        self.assertEqual(second["tool_choice"]["type"], "auto")
        free = _FakeAnthropic([_Response([])])
        run_anthropic_tool_loop(free, self.SPEC, execute, model="m", system="s", messages=[], max_tokens=1)
        self.assertEqual(free.messages.requests[0]["tool_choice"]["type"], "auto")

    def test_seed_formats_are_the_providers_native_tool_exchange(self):
        anth = seed_anthropic(self.SPEC, {"case": {"a": 1}}, {"decision_id": "d"})
        self.assertEqual((anth[0]["role"], anth[0]["content"][0]["type"], anth[0]["content"][0]["input"]), ("assistant", "tool_use", {"case": {"a": 1}}))
        self.assertEqual((anth[1]["role"], anth[1]["content"][0]["type"], anth[1]["content"][0]["tool_use_id"]), ("user", "tool_result", anth[0]["content"][0]["id"]))
        oll = seed_ollama(self.SPEC, {"case": {"a": 1}}, {"decision_id": "d"})
        self.assertEqual(oll[0]["tool_calls"][0]["function"], {"name": "ybs_evaluate", "arguments": {"case": {"a": 1}}})
        self.assertEqual((oll[1]["role"], oll[1]["tool_name"], json.loads(oll[1]["content"])), ("tool", "ybs_evaluate", {"decision_id": "d"}))
        openai = seed_openai(self.SPEC, {"case": {"a": 1}}, {"decision_id": "d"})
        self.assertEqual((openai[0]["type"], openai[0]["name"], json.loads(openai[0]["arguments"])),
                         ("function_call", "ybs_evaluate", {"case": {"a": 1}}))
        self.assertEqual((openai[1]["type"], openai[1]["call_id"], json.loads(openai[1]["output"])),
                         ("function_call_output", openai[0]["call_id"], {"decision_id": "d"}))

    def test_a_seeded_ollama_conversation_goes_straight_to_the_final_answer(self):
        seen = []
        def request(payload):
            seen.append(payload["messages"])
            return {"message": {"role": "assistant", "content": "narrative"}}
        payload = {"model": "m", "messages": [{"role": "user", "content": "u"}, *seed_ollama(self.SPEC, {}, {"decision_id": "d"})]}
        out = run_ollama_tool_loop(request, self.SPEC, lambda n, a: {}, payload)
        self.assertEqual((out["message"]["content"], len(seen)), ("narrative", 1))
        self.assertEqual([m["role"] for m in seen[0]], ["user", "assistant", "tool"])


if __name__ == "__main__":
    unittest.main()
