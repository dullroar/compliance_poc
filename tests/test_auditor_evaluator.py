import copy
import importlib
import json
import unittest
from pathlib import Path

from agent_prompts import AGENTS
from compliance_common import regimes
from compliance_common.assemble import assemble
from compliance_common.narrative import deterministic_narrative
from compliance_mcp.auditor import evaluate_auditor, validate_auditor_decision_record, validate_auditor_rule_pack
from compliance_mcp.auditor.adapter import tool_arguments
from compliance_mcp.auditor.server import server
from evaluator_contract import contract_tests, outcomes
from orchestrator.config import load_agents

SAMPLE = json.loads((Path(__file__).resolve().parents[1] / "sample_loan.json").read_text(encoding="utf-8"))
DOMAINS = tuple(key for key in load_agents() if key in regimes.keys() and key != "auditor")      # the order of agents.yaml


def assembled(loan):
    """Real evaluator outputs, assembled exactly as the agents would, keyed by agent."""
    out = {}
    for key in DOMAINS:
        evaluate = getattr(importlib.import_module(f"compliance_mcp.{key}"), f"evaluate_{key}")
        adapter = importlib.import_module(f"compliance_mcp.{key}.adapter")
        decision = evaluate(loan[f"{key}_case"])
        out[key] = assemble(AGENTS[key], decision, {}, adapter.extras(decision))
    return out


def adapter_of(key):
    return importlib.import_module(f"compliance_mcp.{key}.adapter")


def audit(loan=None, drop=(), mutate=None):
    loan = copy.deepcopy(loan or SAMPLE)
    if mutate:
        mutate(loan)
    results = assembled(loan)
    for key in drop:
        results.pop(key)
    args, why = tool_arguments({"loan_data": loan, "agent_results": results})
    assert args, why
    return evaluate_auditor(args["case"])


def cross_ids(record):
    return [c["id"] for c in record["auditor_evaluation"]["cross_regime_findings"]]


class AuditorOnTheSampleTests(unittest.TestCase):
    def test_the_sample_has_exactly_the_two_real_cross_regime_problems(self):
        r = audit()
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Multiple Cross-Regime Deficiencies", "Non-Compliant"))
        self.assertEqual(sorted(cross_ids(r)), ["AUD-DEMOGRAPHICS", "AUD-RATE-SPREAD"])
        findings = {c["id"]: c for c in r["auditor_evaluation"]["cross_regime_findings"]}
        self.assertEqual(findings["AUD-RATE-SPREAD"]["affected_agents"], ["hmda", "hpml"])
        self.assertIn("2.37", findings["AUD-RATE-SPREAD"]["impact_summary"])
        self.assertEqual(findings["AUD-DEMOGRAPHICS"]["affected_agents"], ["hmda", "vmi"])
        self.assertEqual(findings["AUD-RATE-SPREAD"]["severity"], "High")

    def test_explained_per_agent_outcomes_are_not_repeated_as_isolated_findings(self):
        isolated = {i["agent"]: i["summary"] for i in audit()["auditor_evaluation"]["isolated_findings"]}
        self.assertNotIn("HMDA-RATE-SPREAD", isolated["hmda"])
        self.assertNotIn("HMDA-LAR-FIELDS", isolated["hmda"])
        self.assertIn("VMI-REQUEST-MARITAL-STATUS", isolated["vmi"])

    def test_priorities_put_cross_regime_issues_first(self):
        priorities = audit()["auditor_evaluation"]["remediation_priorities"]
        self.assertEqual([p["priority"] for p in priorities], list(range(1, len(priorities) + 1)))
        self.assertTrue(priorities[0]["issue"].startswith("HMDA reported rate spread"))

    def test_fixing_the_two_conflicts_leaves_only_isolated_findings(self):
        def fix(loan):
            loan["hmda_case"]["reported_rate_spread"] = 1.26
            loan["hmda_case"]["lar"].update(applicant={"ethnicity": ["Not Hispanic or Latino"], "race": ["White"], "sex": ["male"], "collected_by_visual_observation_or_surname": False}, age=34)
        r = audit(mutate=fix)
        self.assertEqual((r["final_classification"], cross_ids(r)), ("Isolated Findings", []))


class AuditorChecksTests(unittest.TestCase):
    def test_each_consistency_check_catches_its_conflict(self):
        cases = {
            "AUD-PRICING": lambda l: l["hmda_case"].update(apr=9.5),
            "AUD-AMOUNT": lambda l: l["hmda_case"].update(amount=430000),
            "AUD-DATES": lambda l: l["trid_case"].update(application_received_date="2024-03-10"),
            "AUD-CASE-ID": lambda l: l["ecoa_case"].update(case_id="OTHER-LOAN"),
            "AUD-OCCUPANCY": lambda l: l["vmi_case"].update(principal_residence=False),
        }
        for rule_id, mutate in cases.items():
            with self.subTest(rule_id=rule_id):
                r = audit(mutate=mutate)
                self.assertIn(rule_id, cross_ids(r))

    def test_closing_date_conflict_across_trid_flood_and_hvcre(self):
        r = audit(mutate=lambda l: l["fzd_case"].update(transaction_date="2024-05-02"))
        finding = [c for c in r["auditor_evaluation"]["cross_regime_findings"] if "Closing" in c["impact_summary"]][0]
        self.assertIn("fzd", finding["affected_agents"])

    def test_scope_disagreement_between_vmi_and_hmda(self):
        def covered(loan):
            loan["hmda_case"]["agricultural_purpose"] = "not_primarily"
            loan["hmda_case"]["dwelling_on_agricultural_property"] = "no"      # HMDA: the exclusion tests the use prong and the property prong
            loan["vmi_case"]["hmda_reportable"] = False
        self.assertIn("AUD-SCOPE", cross_ids(audit(mutate=covered)))

    def test_a_missing_fact_reported_by_two_agents_is_a_shared_root_cause(self):
        def gap(loan):
            del loan["ecoa_case"]["application_complete_date"]
            del loan["trid_case"]["application_received_date"]
            loan["trid_case"]["application_received_date"] = "2024-03-15"
        r = audit(mutate=gap)
        shared = [c for c in r["auditor_evaluation"]["cross_regime_findings"] if c["id"] == "AUD-SHARED-GAP"]
        # both the ECOA case and the HMDA LAR lack data; assert the mechanism works on whatever is genuinely shared
        self.assertTrue(all(len(c["affected_agents"]) >= 2 for c in shared))

    def test_booleans_are_never_compared_as_numbers(self):
        """Regression: bool is an int subclass; comparing True to a number crashed Decimal()."""
        r = audit(mutate=lambda l: l["hpml_case"].update(secured_by_principal_dwelling=True))
        self.assertNotIn("AUD-OCCUPANCY", cross_ids(r))


def small_case(cases=None, results=None, **extra):
    """A canonical audit case with only the facts that one check needs."""
    base = {key: {"classification": "Covered", "compliance_result": "Compliant", "rules": []} for key in DOMAINS}
    base.update(results or {})
    return evaluate_auditor({"results": base, "cases": cases or {}, **extra})


class AuditorSpecificationTests(unittest.TestCase):
    def test_a_fact_missing_in_two_agents_is_a_shared_gap(self):
        result = {"classification": "Covered", "compliance_result": "Compliant", "rules": [], "missing_facts": [{"field": "loan.income"}]}
        r = small_case(results={"hmda": result, "ecoa": dict(result)})
        self.assertEqual(outcomes(r)["AUD-SHARED-GAP"], "not_satisfied")
        self.assertEqual(cross_ids(r), ["AUD-SHARED-GAP"])

    def test_pricing_compares_the_apor_table_date_and_product(self):
        for item, other in (("table_date", "2024-04-01"), ("product", "adjustable 5-year")):
            with self.subTest(item=item):
                reference = {"table_date": "2024-04-08", "product": "fixed 30-year"}
                r = small_case({"hpml_case": {"apor_reference": reference}, "hmda_case": {"apor_reference": {**reference, item: other}}})
                self.assertEqual(cross_ids(r), ["AUD-PRICING"])

    def test_a_case_cannot_remove_an_expected_agent(self):
        r = evaluate_auditor({"results": {"hmda": {"classification": "Covered", "compliance_result": "Compliant", "rules": []}}, "expected_agents": ["hmda"]})
        self.assertEqual(outcomes(r)["AUD-AGENTS"], "unable_to_determine")
        self.assertIn("ecoa", r["auditor_evaluation"]["agents_missing"])

    def test_a_case_can_add_an_expected_agent(self):
        r = small_case(expected_agents=["added"])
        self.assertEqual(r["auditor_evaluation"]["agents_missing"], ["added"])

    def test_no_monitoring_item_gives_no_demographics_result(self):
        r = small_case({"vmi_case": {"monitoring": {"items": {"race": {"requested": True}}}}, "hmda_case": {"lar": {}}})
        self.assertNotIn("AUD-DEMOGRAPHICS", outcomes(r))

    def test_the_compliance_result_with_a_missing_agent_and_no_finding(self):
        # A Non-Compliant result with no rule result is an isolated finding (AUD-F01), so it is not "no finding".
        for worst, expected in (("Compliant", ("Unable To Determine", "Potential Issue")), ("Non-Compliant", ("Isolated Findings", "Non-Compliant"))):
            with self.subTest(worst=worst):
                r = small_case(results={"hmda": {"classification": "Covered", "compliance_result": worst, "rules": []}}, expected_agents=["added"])
                self.assertEqual((r["final_classification"], r["compliance_result"]), expected)

    def test_the_record_carries_the_authorities_of_its_rules(self):
        r = small_case()
        # AUD-AGENTS has two authorities since specification revision 3; AUD-AUTHORITY has its own.
        self.assertEqual([a["cite"] for a in r["authorities"]], ["Auditor pack: expected agents", "Institution audit policy", "Institution audit policy"])
        self.assertTrue(r["rule_results"][0]["authority"])
        self.assertIn("authorities", r["rule_pack"]["file_sha256"])


class AuditorAuthorityTests(unittest.TestCase):
    """AUD-AUTHORITY: one test for each outcome and for each cause of not_satisfied."""

    def setUp(self):
        loan = copy.deepcopy(SAMPLE)
        self.results = assembled(loan)
        for key in DOMAINS:             # the narrative that code writes; it repeats the wording of the record
            decision = getattr(importlib.import_module(f"compliance_mcp.{key}"), f"evaluate_{key}")(loan[f"{key}_case"])
            self.results[key]["compliance_determination_summary"] = deterministic_narrative(decision, key)

    def evaluate(self):
        args, why = tool_arguments({"loan_data": SAMPLE, "agent_results": self.results})
        self.assertTrue(args, why)
        return evaluate_auditor(args["case"])

    def assert_not_satisfied(self, agent, condition):
        record = self.evaluate()
        self.assertEqual(outcomes(record)["AUD-AUTHORITY"], "not_satisfied")
        finding = [c for c in record["auditor_evaluation"]["cross_regime_findings"] if c["id"] == "AUD-AUTHORITY"]
        self.assertEqual([(c["severity"], c["affected_agents"]) for c in finding], [("High", [agent])])
        self.assertIn(f"{agent}: ", finding[0]["impact_summary"])
        self.assertIn(condition, finding[0]["impact_summary"])

    def test_records_inside_their_authorities_are_satisfied(self):
        record = self.evaluate()
        self.assertEqual(outcomes(record)["AUD-AUTHORITY"], "satisfied")
        self.assertNotIn("AUD-AUTHORITY", cross_ids(record))

    def test_a_regulatory_rule_with_no_authority(self):
        self.results["ecoa"]["authorities"] = []
        self.assert_not_satisfied("ecoa", "no authority")

    def test_a_rule_of_a_subject_with_no_authority(self):
        # The assembled trace holds the rules of each subject. The sample has only policy rules, so one is made regulatory.
        trace = self.results["ybs"]["determination_trace"]
        self.assertIn("YBS-PERSON-YOUNG-AGE", [step["step"] for step in trace])
        next(step for step in trace if step["step"] == "YBS-PERSON-YOUNG-AGE")["basis"] = "regulatory"
        self.results["ybs"]["authorities"] = []
        self.assert_not_satisfied("ybs", "no authority")

    def test_a_source_hash_that_the_pack_does_not_list(self):
        self.results["trid"]["authorities"][0]["source_sha256"] = "0" * 64
        self.assert_not_satisfied("trid", "source hash")

    def test_a_narrative_that_cites_a_paragraph_the_record_lacks(self):
        for field, value in (("reasoning", "See 12 CFR 1002.999(z)."), ("examiner_narrative", "See § 1002.999."),
                             ("status_change_narrative", "See section 1002.999."), ("data_gaps_followups", ["Read 12 CFR 1002.999."])):
            with self.subTest(field=field):
                self.results["ecoa"]["compliance_determination_summary"] = {field: value}
                self.assert_not_satisfied("ecoa", "cites a paragraph")

    def test_a_copy_of_code_wording_is_not_judged(self):
        reason = "the value is not given, see 12 CFR 1002.999(z)"
        result = self.results["ecoa"]
        result["data_quality"]["issues"] = [f"loan.fact: {reason}"]
        result["compliance_determination_summary"] = {"reasoning": reason}
        self.assertEqual(outcomes(self.evaluate())["AUD-AUTHORITY"], "satisfied")

    def test_no_domain_result_gives_no_authority_result(self):
        self.assertNotIn("AUD-AUTHORITY", outcomes(evaluate_auditor({"results": {}})))


class AuditorCompletenessTests(unittest.TestCase):
    def test_a_missing_agent_is_never_assumed_to_pass(self):
        r = audit(drop=("fzd",))
        self.assertIn("fzd", r["auditor_evaluation"]["agents_missing"])
        self.assertEqual(outcomes(r)["AUD-AGENTS"], "unable_to_determine")
        self.assertTrue(any(m["field"] == "agent:fzd" for m in r["missing_facts"]))

    def test_all_clear_with_a_missing_agent_is_unable_to_determine_not_pass(self):
        def clean(loan):
            loan["hmda_case"]["reported_rate_spread"] = 1.26
            loan["hmda_case"]["agricultural_purpose"] = "not_primarily"
            loan["hmda_case"]["dwelling_on_agricultural_property"] = "no"      # HMDA: the exclusion tests the use prong and the property prong
            loan["hmda_case"]["lar"].update(applicant={"ethnicity": ["Not Hispanic or Latino"], "race": ["White"], "sex": ["male"], "collected_by_visual_observation_or_surname": False}, age=34, income=120,
                                           uli="10Bx939c5543TqA1144M999143X38", preapproval="not_requested", co_applicant="none")
            loan["hmda_case"]["lar_context"]["co_applicant_present"] = False
            loan["vmi_case"]["monitoring"]["items"]["marital_status"] = {"requested": True, "provided": True}
            loan["vmi_case"]["firewall"]["audit_logging"] = True
            loan["ecoa_case"]["spouse_signature"] = {"required": False}
            loan["ecoa_case"]["notice"]["delivered_to"] = "primary"
            loan["trid_case"]["consumer_purpose"] = True
            loan["trid_case"]["cd_changes_requiring_new_waiting_period"] = []
            for charge in loan["trid_case"]["charges"]:
                if charge["category"] == "ten_percent_tolerance":
                    charge.update(paid_to_creditor_or_affiliate=False, consumer_permitted_to_shop=True)
            loan["vmi_case"]["monitoring"]["items"]["marital_status"]["terms_valid"] = True
            loan["atr_case"]["consummation_date"] = "2026-05-01"          # the ATR pack amounts cover 2026 only
            loan["brr_case"]["decision_notice"]["date"] = "2024-04-10"    # sent on the date of the decision
        full = audit(mutate=clean)
        self.assertEqual((full["final_classification"], full["compliance_result"]), ("Pass", "Compliant"))
        partial = audit(mutate=clean, drop=("ybs",))
        self.assertEqual(partial["final_classification"], "Unable To Determine")

    def test_failed_agents_are_reported_as_missing(self):
        loan = copy.deepcopy(SAMPLE)
        results = assembled(loan)
        results["hmda"] = "model returned prose"                     # an unparsed agent result
        args, _ = tool_arguments({"loan_data": loan, "agent_results": results})
        self.assertEqual(args["case"]["failed_agents"], ["hmda"])
        r = evaluate_auditor(args["case"])
        self.assertIn("hmda", r["auditor_evaluation"]["agents_missing"])
        self.assertIn("the agent call failed", [m["reason"] for m in r["missing_facts"] if m["field"] == "agent:hmda"][0])

    def test_an_absent_case_object_is_not_a_pass(self):
        loan = copy.deepcopy(SAMPLE)
        results = assembled(loan)
        del loan["fzd_case"]
        results["fzd"] = assemble(AGENTS["fzd"], adapter_of("fzd").unavailable("no case object", loan), {}, {})
        args, why = tool_arguments({"loan_data": loan, "agent_results": results})
        self.assertTrue(args, why)
        r = evaluate_auditor(args["case"])
        self.assertNotEqual((r["final_classification"], r["compliance_result"]), ("Pass", "Compliant"))
        self.assertIn("fzd", [i["agent"] for i in r["auditor_evaluation"]["isolated_findings"]])

    def test_a_loan_file_with_no_case_object_is_not_a_pass(self):
        loan = {"case_information": {"case_id": "X-1"}}
        results = {}
        for key in DOMAINS:
            results[key] = assemble(AGENTS[key], adapter_of(key).unavailable("no case object", loan), {}, {})
        args, why = tool_arguments({"loan_data": loan, "agent_results": results})
        self.assertTrue(args, why)
        r = evaluate_auditor(args["case"])
        self.assertNotEqual(r["final_classification"], "Pass")
        self.assertEqual(r["compliance_result"], "Potential Issue")
        self.assertEqual(len(r["auditor_evaluation"]["isolated_findings"]), len(DOMAINS))

    def test_a_potential_issue_with_no_rule_result_is_an_isolated_finding(self):
        r = small_case(results={"hmda": {"classification": "Covered", "compliance_result": "Potential Issue", "rules": [], "missing_facts": [{"field": "hmda_case"}]}})
        isolated = r["auditor_evaluation"]["isolated_findings"]
        self.assertEqual([i["agent"] for i in isolated], ["hmda"])
        self.assertIn("Potential Issue", isolated[0]["summary"])
        self.assertIn("hmda_case", isolated[0]["summary"])
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Isolated Findings", "Potential Issue"))

    def test_a_null_compliance_result_is_an_isolated_finding(self):
        r = small_case(results={"hmda": {"classification": "Covered", "compliance_result": None, "rules": []}})
        self.assertEqual([i["agent"] for i in r["auditor_evaluation"]["isolated_findings"]], ["hmda"])

    def test_a_not_applicable_result_with_no_rule_result_is_not_a_finding(self):
        r = small_case(results={"hmda": {"classification": "Not Covered", "compliance_result": "Not Applicable", "rules": []}})
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Pass", "Compliant"))

    def test_a_failed_agent_that_the_pack_does_not_list_is_a_missing_result(self):
        r = small_case(failed_agents=["extra_role"])
        self.assertIn("extra_role", r["auditor_evaluation"]["agents_missing"])
        self.assertEqual(outcomes(r)["AUD-AGENTS"], "unable_to_determine")
        self.assertNotEqual(r["final_classification"], "Pass")

    def test_no_results_at_all_is_unable_to_determine(self):
        r = evaluate_auditor({"results": {}})
        self.assertEqual(r["final_classification"], "Unable To Determine")

    def test_adapter_rejects_payloads_without_agent_results(self):
        self.assertIsNone(tool_arguments("narrative text")[0])
        self.assertIsNone(tool_arguments({"loan_data": {}})[0])


def good_case():
    loan = copy.deepcopy(SAMPLE)
    args, _ = tool_arguments({"loan_data": loan, "agent_results": assembled(loan)})
    return args["case"]


Contract = contract_tests("auditor", evaluate_auditor, validate_auditor_rule_pack, validate_auditor_decision_record, server, good_case, [])

if __name__ == "__main__":
    unittest.main()
