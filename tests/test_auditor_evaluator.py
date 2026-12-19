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
from compliance_common.pack import load_yaml
from compliance_mcp.auditor.adapter import tool_arguments
from compliance_mcp.auditor.rules import (ESCROW_OTHER_FIELDS, LENDER_KIND_FIELDS, MARITAL_PAIRS, NATURAL_PERSON_FIELDS, OPEN_DAYS_PAIRS, RESPA_ESCROW_FIELD,
                                          COVERAGE_FACTS, ELIG_AQUATIC_FIELDS, ELIG_BORROWER_TYPE, ELIG_FARMER_FIELDS, ESIGN_CONSUMER_FIELDS,
                                          ESIGN_USED_FIELD, HMDA_REGZ_FIELD, HVCRE_FARMER_FIELD, MLA_REGZ_FIELD, REGZ_CLASSIFICATION_FIELDS,
                                          RESPA_COUNSELING_CONSENT_FIELD, RESPA_COUNSELING_METHOD_FIELD, RESPA_ELECTRONIC_CONSENT_FIELD,
                                          RESPA_ELECTRONIC_FIELD, SHARED_FACTS, TRID_DISCLOSURE_FIELDS, YBS_OBLIGOR_FIELD)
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


def decision_dates_agree(loan):
    """The sample loan gives the closing date as the CEV and ELIG transaction date. The decision date comparison of AUD-DATES reads
    these fields, so the audit of a test sees the date of the credit decision there. Plan regaudit repairs the sample loan."""
    for name in ("cev_case", "elig_case"):
        loan[name]["transaction_date"] = loan["ecoa_case"]["decision_date"]


def borrower_counts_agree(loan):
    """The sample loan lists one consumer in the FCRA case, and the ECOA, HMDA and BRR cases say two borrowers. AUD-BORROWERS reads
    both, so the audit of a test sees two consumers. Plan regaudit repairs the sample loan."""
    loan["fcra_case"]["consumers"] = [{"id": "c1"}, {"id": "c2"}]


def audit(loan=None, drop=(), mutate=None, view=None):
    """`mutate` changes the facts that the domain agents evaluate. `view` changes only the loan that the audit reads."""
    loan = copy.deepcopy(loan or SAMPLE)
    if mutate:
        mutate(loan)
    results = assembled(loan)
    for key in drop:
        results.pop(key)
    loan = copy.deepcopy(loan)
    decision_dates_agree(loan)
    borrower_counts_agree(loan)
    if view:
        view(loan)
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
        self.assertNotIn("HMDA-LAR-12", isolated["hmda"])
        self.assertNotIn("HMDA-LAR-10", isolated["hmda"])
        self.assertIn("VMI-REQUEST-MARITAL-STATUS", isolated["vmi"])

    def test_priorities_put_cross_regime_issues_first(self):
        priorities = audit()["auditor_evaluation"]["remediation_priorities"]
        self.assertEqual([p["priority"] for p in priorities], list(range(1, len(priorities) + 1)))
        self.assertTrue(priorities[0]["issue"].startswith("The HMDA rate spread differs"))

    def test_fixing_the_two_conflicts_leaves_only_isolated_findings(self):
        def fix(loan):
            loan["hmda_case"]["reported_rate_spread"] = 1.26
            loan["hmda_case"]["lar"].update(applicant={"ethnicity": ["Not Hispanic or Latino"], "race": ["White"], "sex": ["male"], "collected_by_visual_observation_or_surname": False}, age=34)
        r = audit(mutate=fix)
        self.assertEqual((r["final_classification"], cross_ids(r)), ("Isolated Findings", []))


class AuditorChecksTests(unittest.TestCase):
    def test_each_consistency_check_catches_its_conflict(self):
        cases = {
            "AUD-PRICING-APR": lambda l: l["hmda_case"].update(apr=9.5),
            "AUD-AMOUNT": lambda l: l["hmda_case"].update(amount=430000),
            "AUD-DATES-APPLICATION": lambda l: l["trid_case"].update(application_received_date="2024-03-10"),
            "AUD-CASE-ID": lambda l: l["ecoa_case"].update(case_id="OTHER-LOAN"),
            "AUD-OCCUPANCY": lambda l: l["vmi_case"].update(principal_residence=False),
        }
        for rule_id, mutate in cases.items():
            with self.subTest(rule_id=rule_id):
                r = audit(mutate=mutate)
                self.assertIn(rule_id, cross_ids(r))

    def test_closing_date_conflict_across_trid_flood_and_hvcre(self):
        r = audit(mutate=lambda l: l["fzd_case"].update(transaction_date="2024-05-02"))
        finding = [c for c in r["auditor_evaluation"]["cross_regime_findings"] if "Consummation date" in c["impact_summary"]][0]
        self.assertIn("fzd", finding["affected_agents"])

    def test_scope_disagreement_between_vmi_and_hmda(self):
        def covered(loan):
            loan["hmda_case"]["agricultural_purpose"] = "not_primarily"
            loan["hmda_case"]["dwelling_on_agricultural_property"] = "no"      # HMDA: the exclusion tests the use prong and the property prong
            loan["vmi_case"]["hmda_reportable"] = False
        self.assertIn("AUD-SCOPE", cross_ids(audit(mutate=covered)))

    def test_a_fact_missing_in_the_sample_loan_gives_no_shared_gap_without_a_shared_fact(self):
        r = audit()
        self.assertEqual([i for i in cross_ids(r) if i.startswith("AUD-SHARED-GAP")], [])

    def test_the_occupancy_message_shows_the_recorded_occupancy_type(self):
        r = audit(mutate=lambda l: l["hmda_case"]["lar"].update(occupancy_type="second_residence"))
        summary = [c["impact_summary"] for c in r["auditor_evaluation"]["cross_regime_findings"] if c["id"] == "AUD-OCCUPANCY"][0]
        self.assertIn("second residence", summary)
        for word in ("True", "False", "hmda_case", "vmi_case"):
            self.assertNotIn(word, summary)

    def test_the_rate_spread_and_scope_messages_say_agrees_or_differs(self):
        r = audit()
        self.assertIn("differs", [x["message"] for x in r["rule_results"] if x["rule_id"] == "AUD-RATE-SPREAD"][0])
        r = audit(mutate=lambda l: l["hmda_case"].update(reported_rate_spread=1.26))
        self.assertIn("agrees", [x["message"] for x in r["rule_results"] if x["rule_id"] == "AUD-RATE-SPREAD"][0])

    def test_booleans_are_never_compared_as_numbers(self):
        """Regression: bool is an int subclass; comparing True to a number crashed Decimal()."""
        r = audit(mutate=lambda l: l["hpml_case"].update(secured_by_principal_dwelling=True))
        self.assertNotIn("AUD-OCCUPANCY", cross_ids(r))


def small_case(cases=None, results=None, **extra):
    """A canonical audit case with only the facts that one check needs."""
    base = {key: {"classification": "Covered", "compliance_result": "Compliant", "rules": []} for key in DOMAINS}
    base.update(results or {})
    return evaluate_auditor({"results": base, "cases": cases or {}, **extra})


def shared_pair(fact, path, value, other):
    """Two cases that give one shared fact: the field under test and the first other field of the table, with `other`."""
    paths = [p for p in SHARED_FACTS[fact] if p != path]
    cases = {"hmda_case": {"action_taken": "originated"}, "brr_case": {"decision": "approved"}}      # the conditions of two fields are true
    for field, v in ((path, value), (paths[0], other)):
        name, _, rest = field.partition(".")
        node = cases.setdefault(name, {})
        *parents, leaf = rest.split(".")
        for key in parents:
            node = node.setdefault(key, {})
        node[leaf] = v
    return cases


class AuditorSharedFactTests(unittest.TestCase):
    """AUD-AMOUNT, AUD-DATES and AUD-PRICING read each field of the table of shared facts (AUD-F02, AUD-F03, AUD-F04)."""

    def assert_compared(self, fact, rule_id, good, bad):
        for path in SHARED_FACTS[fact]:
            with self.subTest(path=path):
                r = small_case(shared_pair(fact, path, bad, good))
                self.assertEqual(cross_ids(r), [rule_id])
                summary = r["auditor_evaluation"]["cross_regime_findings"][0]["impact_summary"]
                self.assertIn(path.partition("_case.")[0].upper(), summary)      # the message names the regime, never the field path
                self.assertNotIn(path, summary)
                self.assertEqual(outcomes(small_case(shared_pair(fact, path, good, good)))[rule_id], "satisfied")

    def test_the_atr_loan_amount_is_compared(self):
        r = small_case({"atr_case": {"loan_amount": 999999}, "hmda_case": {"amount": 425000}})
        self.assertEqual(cross_ids(r), ["AUD-AMOUNT"])
        self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["atr", "hmda"])

    def test_the_adapter_passes_each_field_of_the_table(self):
        loan = copy.deepcopy(SAMPLE)
        args, _ = tool_arguments({"loan_data": loan, "agent_results": assembled(loan)})
        for facts in SHARED_FACTS.values():
            for path in facts:
                name, _, rest = path.partition(".")
                source = loan.get(name, {})
                for key in rest.split("."):
                    source = source.get(key) if isinstance(source, dict) else None
                if source is not None:
                    with self.subTest(path=path):
                        kept = args["case"]["cases"][name]
                        for key in rest.split("."):
                            kept = kept.get(key) if isinstance(kept, dict) else None
                        self.assertEqual(kept, source)

    def test_each_loan_amount_field_is_compared(self):
        self.assert_compared("loan_amount", "AUD-AMOUNT", 425000, 300000)

    def test_each_application_date_field_is_compared(self):
        self.assert_compared("application_date", "AUD-DATES-APPLICATION", "2024-03-15", "2024-01-02")

    def test_each_consummation_date_field_is_compared(self):
        self.assert_compared("consummation_date", "AUD-DATES-CONSUMMATION", "2024-05-01", "2024-07-01")

    def test_each_decision_date_field_is_compared(self):
        self.assert_compared("decision_date", "AUD-DATES-DECISION", "2024-04-10", "2024-05-01")

    def test_the_atr_apr_and_apor_are_compared(self):
        for fact, good, bad in (("apr", 8.12, 9.99), ("apor", 6.86, 5.0)):
            with self.subTest(fact=fact):
                r = small_case({"hpml_case": {fact: good}, "atr_case": {fact: bad}})
                self.assertEqual(cross_ids(r), ["AUD-PRICING-" + fact.upper()])
                self.assertEqual(small_case({"hpml_case": {fact: good}, "atr_case": {fact: good}})["rule_results"][-1]["outcome"], "satisfied")

    def test_the_approved_amount_counts_only_for_an_approved_decision(self):
        cases = {"brr_case": {"approved_amount": 500000, "decision": "denied"}, "hmda_case": {"amount": 425000}}
        self.assertNotIn("AUD-AMOUNT", outcomes(small_case(cases)))
        cases["brr_case"]["decision"] = "approved"
        self.assertEqual(cross_ids(small_case(cases)), ["AUD-AMOUNT"])

    def test_a_new_amount_of_zero_is_not_compared(self):
        cases = {"llim_case": {"new_amount": 0}, "hmda_case": {"amount": 425000}}
        self.assertNotIn("AUD-AMOUNT", outcomes(small_case(cases)))
        cases["llim_case"]["new_amount"] = 100000
        self.assertEqual(cross_ids(small_case(cases)), ["AUD-AMOUNT"])

    def test_an_action_date_counts_only_for_an_originated_loan(self):
        cases = {"hmda_case": {"action_taken": "denied", "action_taken_date": "2024-04-10"}, "trid_case": {"consummation_date": "2024-05-01"}}
        self.assertEqual([i for i in outcomes(small_case(cases)) if i.startswith("AUD-DATES")], [])

    def test_a_field_that_is_not_in_the_table_is_not_compared(self):
        cases = {"atr_case": {"total_loan_amount": 415500}, "hmda_case": {"amount": 425000}}
        self.assertNotIn("AUD-AMOUNT", outcomes(small_case(cases)))

    def test_the_field_lists_of_the_code_are_the_table_of_the_pack(self):
        facts = load_yaml(Path(__file__).resolve().parents[1] / "compliance_mcp" / "auditor" / "pack" / "audit-policy.yaml")["shared_facts"]
        for fact in ("loan_amount", "apr", "apor", "application_date", "consummation_date", "decision_date"):
            with self.subTest(fact=fact):
                self.assertEqual(sorted(SHARED_FACTS[fact]), sorted(facts[fact]["fields"]))
        self.assertEqual(sorted(SHARED_FACTS["apor_table_date"] + SHARED_FACTS["apor_product"]), sorted(facts["apor_reference"]["fields"]))


def coverage_case(values):
    """The cases and the results for a dict of field path -> value. `hpml_result.classification` is a classification of an agent result."""
    cases, results = {}, {}
    for field, v in values.items():
        name, _, rest = field.partition(".")
        if name.endswith("_result"):
            results[name.removesuffix("_result")] = {"classification": v, "compliance_result": "Compliant", "rules": []}
            continue
        node = cases.setdefault(name, {})
        *parents, leaf = rest.split(".")
        for key in parents:
            node = node.setdefault(key, {})
        node[leaf] = v
    return cases, results


ONE, TWO = [{}], [{}, {}]
# (rule ID, the fact, the values that agree, the values that state the opposite). One value for each field path of the fact.
COVERAGE_RULES = (
    ("AUD-HPML-FLAG", "higher_priced_mortgage_loan", {"atr_case.higher_priced_mortgage_loan": True, "hpml_result.classification": "HPML"},
     {"atr_case.higher_priced_mortgage_loan": False, "hpml_result.classification": "Not HPML"}),
    ("AUD-PURPOSE", "purpose",
     {"hpml_case.consumer_purpose": True, "trid_case.consumer_purpose": True, "atr_case.primary_purpose": "consumer", "respa_case.primary_purpose": "consumer",
      "mla_case.primary_purpose": "consumer", "fcra_case.primary_purpose": "consumer", "fzd_case.credit_purpose": "consumer",
      "hmda_case.business_commercial_purpose": "not_primarily", "esign_case.primary_purpose": "personal_family_household"},
     {"hpml_case.consumer_purpose": False, "trid_case.consumer_purpose": False, "atr_case.primary_purpose": "business", "respa_case.primary_purpose": "commercial",
      "mla_case.primary_purpose": "agricultural", "fcra_case.primary_purpose": "business", "fzd_case.credit_purpose": "agricultural",
      "hmda_case.business_commercial_purpose": "primarily", "esign_case.primary_purpose": "business"}),
    ("AUD-LIEN", "lien_position",
     {"hpml_case.lien_position": "first", "fzd_case.lien_position": "first", "atr_case.lien_position": "first", "respa_case.security.lien_position": "first",
      "hmda_case.lar.lien_status": "first_lien"},
     {"hpml_case.lien_position": "subordinate", "fzd_case.lien_position": "subordinate", "atr_case.lien_position": "subordinate",
      "respa_case.security.lien_position": "subordinate", "hmda_case.lar.lien_status": "subordinate_lien"}),
    ("AUD-DWELLING-SECURED", "secured_by_dwelling",
     {"hmda_case.secured_by_dwelling": True, "vmi_case.secured_by_dwelling": True, "atr_case.secured_by_dwelling": True, "mla_case.secured_by_dwelling": True,
      "hpml_case.secured_by_principal_dwelling": True},
     {"hmda_case.secured_by_dwelling": False, "vmi_case.secured_by_dwelling": False, "atr_case.secured_by_dwelling": False, "mla_case.secured_by_dwelling": False,
      "hpml_case.secured_by_principal_dwelling": False}),
    ("AUD-DWELLING-UNITS", "dwelling_units", {"hpml_case.units": 1, "vmi_case.dwelling_units": 1, "hmda_case.lar.total_units": 1},
     {"hpml_case.units": 3, "vmi_case.dwelling_units": 3, "hmda_case.lar.total_units": 3}),
    ("AUD-CREDIT-TYPE", "closed_end",
     {"hpml_case.closed_end": True, "trid_case.closed_end": True, "hmda_case.credit_structure": "closed_end", "fcra_case.credit_type": "closed_end", "mla_case.credit_type": "closed_end"},
     {"hpml_case.closed_end": False, "trid_case.closed_end": False, "hmda_case.credit_structure": "open_end", "fcra_case.credit_type": "open_end", "mla_case.credit_type": "open_end"}),
    ("AUD-TERM", "loan_term_months", {"hmda_case.lar.loan_term_months": 360, "fzd_case.term_months": 360, "atr_case.loan_term_months": 360},
     {"hmda_case.lar.loan_term_months": 120, "fzd_case.term_months": 120, "atr_case.loan_term_months": 120}),
    ("AUD-BORROWERS", "borrower_count",
     {"ecoa_case.joint_application": False, "hmda_case.lar_context.co_applicant_present": False, "brr_case.borrower_count": 1, "fcra_case.consumers": ONE},
     {"ecoa_case.joint_application": True, "hmda_case.lar_context.co_applicant_present": True, "brr_case.borrower_count": 2, "fcra_case.consumers": TWO}),
    ("AUD-DECISION", "credit_decision",
     {"ecoa_case.decision_type": "approved_as_requested", "brr_case.decision": "approved", "fcra_case.action": "approved", "hmda_case.action_taken": "originated"},
     {"ecoa_case.decision_type": "denied", "brr_case.decision": "denied", "fcra_case.action": "denied", "hmda_case.action_taken": "denied"}),
    ("AUD-COVERAGE-FLAGS-TRID", "coverage_flags_trid", {"hmda_case.lar_context.subject_to_1026_19f": True, "trid_result.classification": "Covered"},
     {"hmda_case.lar_context.subject_to_1026_19f": False, "trid_result.classification": "Not Covered"}),
    ("AUD-COVERAGE-FLAGS-ATR", "coverage_flags_atr", {"hmda_case.lar_context.subject_to_1026_43c": True, "atr_result.classification": "Covered"},
     {"hmda_case.lar_context.subject_to_1026_43c": False, "atr_result.classification": "Not Covered"}),
)
# A value of false of the HPML principal dwelling fact gives no statement, and so does a classification that is not Covered or Not Covered.
NO_STATEMENT = {"hpml_case.secured_by_principal_dwelling"}


def audit_values(values):
    cases, results = coverage_case(values)
    return small_case(cases, results)


class AuditorCoverageFactTests(unittest.TestCase):
    """AUD-HPML-FLAG and the coverage facts that the regimes share (AUD-F04, AUD-F05): one test for each outcome of each rule and each field."""

    def test_each_field_of_each_coverage_fact_is_compared(self):
        for rule_id, fact, good, bad in COVERAGE_RULES:
            for path in COVERAGE_FACTS[fact]:
                other = next(p for p in COVERAGE_FACTS[fact] if p != path)
                with self.subTest(rule_id=rule_id, path=path):
                    self.assertEqual(outcomes(audit_values({path: good[path], other: good[other]}))[rule_id], "satisfied")
                    if path in NO_STATEMENT:
                        continue
                    r = audit_values({path: bad[path], other: good[other]})
                    self.assertEqual(cross_ids(r), [rule_id])
                    self.assertEqual(outcomes(r)[rule_id], "not_satisfied")
                    summary = r["auditor_evaluation"]["cross_regime_findings"][0]["impact_summary"]
                    self.assertIn(path.partition(".")[0].removesuffix("_case").removesuffix("_result").upper(), summary)      # the regime, never the field path
                    self.assertNotIn(path, summary)

    def test_the_findings_have_the_severity_of_the_specification(self):
        high = {"AUD-HPML-FLAG", "AUD-PURPOSE", "AUD-LIEN", "AUD-DWELLING-SECURED", "AUD-DWELLING-UNITS", "AUD-CREDIT-TYPE", "AUD-DECISION",
                "AUD-COVERAGE-FLAGS-TRID", "AUD-COVERAGE-FLAGS-ATR"}
        for rule_id, fact, good, bad in COVERAGE_RULES:
            path, other = COVERAGE_FACTS[fact][:2]
            with self.subTest(rule_id=rule_id):
                finding = audit_values({path: bad[path], other: good[other]})["auditor_evaluation"]["cross_regime_findings"][0]
                self.assertEqual(finding["severity"], "High" if rule_id in high else "Moderate")

    def test_one_statement_gives_no_rule_result(self):
        for rule_id, fact, good, bad in COVERAGE_RULES:
            path = COVERAGE_FACTS[fact][0]
            # A result path is set to a classification that gives no statement, because a test audit gives each agent the classification Covered.
            silent = {p: "Unable To Determine" for p in COVERAGE_FACTS[fact] if p.endswith("_result.classification")}
            with self.subTest(rule_id=rule_id):
                self.assertNotIn(rule_id, outcomes(audit_values({**silent, path: bad[path]})))

    def test_the_atr_flag_is_compared_with_the_hpml_classification_only_for_hpml_and_not_hpml(self):
        for classification in ("Potentially HPML", "Unable To Determine", None):
            with self.subTest(classification=classification):
                r = audit_values({"atr_case.higher_priced_mortgage_loan": True, "hpml_result.classification": classification})
                self.assertNotIn("AUD-HPML-FLAG", outcomes(r))
        r = audit_values({"atr_case.higher_priced_mortgage_loan": True, "hpml_result.classification": "Not HPML"})
        self.assertEqual(cross_ids(r), ["AUD-HPML-FLAG"])
        self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["atr", "hpml"])

    def test_a_value_in_no_row_of_the_table_gives_no_statement(self):
        for fact_values in ({"hmda_case.business_commercial_purpose": "undetermined", "atr_case.primary_purpose": "consumer"},
                            {"mla_case.primary_purpose": "other", "atr_case.primary_purpose": "consumer"},
                            {"respa_case.security.lien_position": "none", "atr_case.lien_position": "first"},
                            {"hmda_case.lar.lien_status": "other_lien", "atr_case.lien_position": "first"},
                            {"fcra_case.action": "counteroffer", "hmda_case.action_taken": "denied"},
                            {"ecoa_case.decision_type": "counteroffer", "hmda_case.action_taken": "denied"},
                            {"hmda_case.action_taken": "denied", "fcra_case.action": None},
                            {"hmda_case.lar_context.subject_to_1026_19f": False, "trid_result.classification": "Potentially Covered"},
                            {"hmda_case.lar_context.subject_to_1026_43c": False, "atr_result.classification": "Unable To Determine"}):
            with self.subTest(values=fact_values):
                r = audit_values(fact_values)
                self.assertEqual(cross_ids(r), [])
                self.assertFalse({"AUD-PURPOSE", "AUD-LIEN", "AUD-DECISION", "AUD-COVERAGE-FLAGS-TRID", "AUD-COVERAGE-FLAGS-ATR"} & set(outcomes(r)))

    def test_the_purpose_of_the_cev_case_and_the_installments_of_the_mla_case_are_not_compared(self):
        self.assertNotIn("AUD-PURPOSE", outcomes(audit_values({"cev_case.business_loan": True, "atr_case.primary_purpose": "consumer"})))
        r = audit_values({"mla_case.installments": 120, "fzd_case.term_months": 360})
        self.assertNotIn("AUD-TERM", outcomes(r))

    def test_the_dwelling_comparisons_have_their_own_rule_ids(self):
        r = audit_values({"hmda_case.secured_by_dwelling": True, "atr_case.secured_by_dwelling": False, "hpml_case.units": 1, "vmi_case.dwelling_units": 1})
        self.assertEqual(cross_ids(r), ["AUD-DWELLING-SECURED"])
        self.assertEqual(outcomes(r)["AUD-DWELLING-UNITS"], "satisfied")

    def test_the_borrower_count_reads_one_borrower_and_two_or_more(self):
        r = audit_values({"brr_case.borrower_count": 3, "ecoa_case.joint_application": True, "fcra_case.consumers": TWO})
        self.assertEqual(outcomes(r)["AUD-BORROWERS"], "satisfied")
        self.assertEqual(cross_ids(audit_values({"brr_case.borrower_count": 3, "fcra_case.consumers": ONE})), ["AUD-BORROWERS"])

    def test_the_decision_groups_are_approved_denied_and_not_decided(self):
        r = audit_values({"ecoa_case.decision_type": "withdrawn_by_applicant", "brr_case.decision": "withdrawn_before_decision", "hmda_case.action_taken": "closed_incomplete"})
        self.assertEqual(outcomes(r)["AUD-DECISION"], "satisfied")
        self.assertEqual(cross_ids(audit_values({"ecoa_case.decision_type": "approved_as_requested", "hmda_case.action_taken": "withdrawn"})), ["AUD-DECISION"])

    def test_the_adapter_passes_each_field_that_a_coverage_rule_reads(self):
        loan = copy.deepcopy(SAMPLE)
        args, _ = tool_arguments({"loan_data": loan, "agent_results": assembled(loan)})
        for fact, paths in COVERAGE_FACTS.items():
            for path in paths:
                name, _, rest = path.partition(".")
                if name.endswith("_result"):
                    continue
                source, kept = loan.get(name, {}), args["case"]["cases"][name]
                for key in rest.split("."):
                    source = source.get(key) if isinstance(source, dict) else None
                    kept = kept.get(key) if isinstance(kept, dict) else None
                if source is not None:
                    with self.subTest(path=path):
                        self.assertEqual(len(kept) if isinstance(source, list) else kept, len(source) if isinstance(source, list) else source)

    def test_the_field_lists_of_the_code_are_the_table_of_the_pack(self):
        facts = load_yaml(Path(__file__).resolve().parents[1] / "compliance_mcp" / "auditor" / "pack" / "audit-policy.yaml")["shared_facts"]
        for fact in ("higher_priced_mortgage_loan", "purpose", "lien_position", "secured_by_dwelling", "dwelling_units", "closed_end", "loan_term_months",
                     "borrower_count", "credit_decision"):
            with self.subTest(fact=fact):
                self.assertEqual(sorted(COVERAGE_FACTS[fact]), sorted(facts[fact]["fields"]))
        self.assertEqual(sorted(COVERAGE_FACTS["coverage_flags_trid"] + COVERAGE_FACTS["coverage_flags_atr"]), sorted(facts["coverage_flags"]["fields"]))


class AuditorSpecificationTests(unittest.TestCase):
    def test_the_apor_gap_of_hpml_and_hmda_is_one_shared_gap(self):
        base = {"classification": "Covered", "compliance_result": "Compliant", "rules": []}
        r = small_case(results={"hpml": {**base, "missing_facts": [{"field": "apor"}]}, "hmda": {**base, "missing_facts": [{"field": "apr/apor"}]}})
        self.assertEqual(outcomes(r)["AUD-SHARED-GAP-APOR"], "not_satisfied")
        self.assertEqual(cross_ids(r), ["AUD-SHARED-GAP-APOR"])
        self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["hmda", "hpml"])

    def test_two_different_dates_are_not_a_shared_gap(self):
        base = {"classification": "Covered", "compliance_result": "Compliant", "rules": []}
        r = small_case(results={"brr": {**base, "missing_facts": [{"field": "date"}]}, "fzd": {**base, "missing_facts": [{"field": "date"}]}})
        self.assertEqual(cross_ids(r), [])
        self.assertFalse([k for k in outcomes(r) if k.startswith("AUD-SHARED-GAP")])

    def test_a_missing_fact_with_no_row_in_the_table_is_not_shared(self):
        base = {"classification": "Covered", "compliance_result": "Compliant", "rules": []}
        r = small_case(results={"hmda": {**base, "missing_facts": [{"field": "loan.income"}]}, "ecoa": {**base, "missing_facts": [{"field": "loan.income"}]}})
        self.assertEqual(cross_ids(r), [])

    def test_a_fact_missing_in_one_agent_is_not_a_shared_gap(self):
        base = {"classification": "Covered", "compliance_result": "Compliant", "rules": []}
        r = small_case(results={"hpml": {**base, "missing_facts": [{"field": "apor"}]}})
        self.assertEqual(cross_ids(r), [])

    def test_pricing_compares_the_apor_table_date_and_product(self):
        for item, other in (("table_date", "2024-04-01"), ("product", "adjustable 5-year")):
            with self.subTest(item=item):
                reference = {"table_date": "2024-04-08", "product": "fixed 30-year"}
                r = small_case({"hpml_case": {"apor_reference": reference}, "hmda_case": {"apor_reference": {**reference, item: other}}})
                self.assertEqual(cross_ids(r), ["AUD-PRICING-" + item.upper().replace("_", "-")])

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

    def test_an_authority_id_that_the_pack_table_does_not_have(self):          # probe A1 of AUD-F19
        self.results["ecoa"]["authorities"].append({"id": "invented:00000000", "cite": "12 CFR 1002.999(z)",
                                                    "source_sha256": self.results["ecoa"]["authorities"][0]["source_sha256"]})
        self.results["ecoa"]["compliance_determination_summary"] = {"reasoning": "See 12 CFR 1002.999(z)."}
        self.assert_not_satisfied("ecoa", "authority table of the pack")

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


class AuditorRecordFactTests(unittest.TestCase):
    """The evaluation date, the case ID of the loan file and the checks that did not run (AUD-F07, AUD-F08)."""

    def test_the_review_date_of_the_loan_file_is_the_evaluation_date(self):
        loan = copy.deepcopy(SAMPLE)
        args, _ = tool_arguments({"loan_data": loan, "agent_results": assembled(loan)})
        self.assertEqual(args["case"]["review_date"], loan["case_information"]["review_date"])
        self.assertEqual(evaluate_auditor(args["case"])["evaluation_date"], loan["case_information"]["review_date"])

    def test_a_bad_date_in_a_case_does_not_stop_the_audit(self):
        def bad(loan):
            loan["hvcre_case"]["loan_date"] = "TBD"
        r = audit(view=bad)                                       # the HVCRE agent ran on the good loan; only the audit input has the bad date
        self.assertEqual(r["evaluation_date"], SAMPLE["case_information"]["review_date"])

    def test_a_bad_or_absent_review_date_gives_no_evaluation_date(self):
        for value in ("TBD", "2024-13-40", "20240601", 5):
            with self.subTest(value=value):
                r = small_case(review_date=value)
                self.assertIsNone(r["evaluation_date"])
                entry = [c for c in r["auditor_evaluation"]["checks_not_run"] if c["check"] == "evaluation date"]
                self.assertEqual(entry[0]["value"], str(value))
        r = small_case(cases={"hvcre_case": {"loan_date": "2024-06-01"}})
        self.assertIsNone(r["evaluation_date"])
        self.assertEqual([c["value"] for c in r["auditor_evaluation"]["checks_not_run"] if c["check"] == "evaluation date"], [None])

    def test_the_loan_file_case_id_is_compared(self):
        r = small_case({"hmda_case": {"case_id": "L-1"}, "hpml_case": {"case_id": "L-1"}}, case_id="OTHER-LOAN-9")
        self.assertEqual(cross_ids(r), ["AUD-CASE-ID"])
        self.assertIn("loan file record OTHER-LOAN-9", r["auditor_evaluation"]["cross_regime_findings"][0]["impact_summary"])
        self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["hmda", "hpml"])
        self.assertEqual(outcomes(small_case({"hmda_case": {"case_id": "L-1"}}, case_id="L-1"))["AUD-CASE-ID"], "satisfied")
        self.assertEqual(cross_ids(small_case({"hmda_case": {"case_id": "L-1"}}, case_id="L-2")), ["AUD-CASE-ID"])

    def test_a_check_with_one_value_is_recorded_as_not_run(self):
        r = small_case({"hmda_case": {"amount": 425000}})
        self.assertNotIn("AUD-AMOUNT", outcomes(r))
        entry = {c["check"]: c for c in r["auditor_evaluation"]["checks_not_run"]}["AUD-AMOUNT"]
        self.assertIn("hpml_case.principal_obligation", entry["values_lacked"])
        self.assertNotIn("hmda_case.amount", entry["values_lacked"])
        r = small_case({"hmda_case": {"amount": 425000}, "hpml_case": {"principal_obligation": 425000}})
        self.assertNotIn("AUD-AMOUNT", [c["check"] for c in r["auditor_evaluation"]["checks_not_run"]])


YES_ELIG = {"elig_case.owns_agricultural_land": True, "elig_case.produces_agricultural_products": False}
NO_ELIG = {"elig_case.owns_agricultural_land": False, "elig_case.produces_agricultural_products": False,
           "elig_case.produces_or_harvests_aquatic_products": False}


def ybs_values(*producers, obligors=None):
    """The YBS case: one subject for each producer value, all of them primary obligors unless `obligors` names them."""
    subjects = [{"id": f"P{i}", "type": "person", "is_agricultural_producer": v} for i, v in enumerate(producers)]
    return {"ybs_case": {"subjects": subjects, "primary_obligor_ids": [s["id"] for s in subjects] if obligors is None else obligors}}


def not_run(r):
    return {c["check"]: c["values_lacked"] for c in r["auditor_evaluation"]["checks_not_run"]}


class AuditorFarmerStatusTests(unittest.TestCase):
    """AUD-FARMER-HVCRE and AUD-FARMER-YBS compare the farmer status of the ELIG case (AUD-F05)."""

    def run_case(self, elig, hvcre=None, ybs=None, borrower="individual"):
        cases = {"elig_case": {**{k.partition(".")[2]: v for k, v in elig.items()}, "borrower_type": borrower}}
        if hvcre is not None:
            cases["hvcre_case"] = {"property": {"bona_fide_farmer": hvcre}}
        cases.update(ybs or {})
        return small_case(cases)

    def test_hvcre_facts_that_agree(self):
        for elig, hvcre in ((YES_ELIG, True), (NO_ELIG, False)):
            r = self.run_case(elig, hvcre)
            self.assertEqual(outcomes(r)["AUD-FARMER-HVCRE"], "satisfied")
            self.assertNotIn("AUD-FARMER-HVCRE", cross_ids(r))

    def test_hvcre_facts_that_differ(self):
        for elig, hvcre in ((YES_ELIG, False), (NO_ELIG, True)):
            r = self.run_case(elig, hvcre)
            self.assertEqual(cross_ids(r), ["AUD-FARMER-HVCRE"])
            finding = r["auditor_evaluation"]["cross_regime_findings"][0]
            self.assertEqual(finding["affected_agents"], ["elig", "hvcre"])
            self.assertEqual(finding["severity"], "Moderate")

    def test_the_aquatic_facts_make_a_yes(self):
        aquatic = {"elig_case.owns_agricultural_land": False, "elig_case.produces_agricultural_products": False, "elig_case.produces_or_harvests_aquatic_products": True,
                   "elig_case.aquatic_for_economic_gain": True, "elig_case.aquatic_in_open_waters_uncontrolled": True}
        self.assertEqual(outcomes(self.run_case(aquatic, True))["AUD-FARMER-HVCRE"], "satisfied")
        self.assertEqual(cross_ids(self.run_case(aquatic, False)), ["AUD-FARMER-HVCRE"])

    def test_an_absent_farmer_fact_gives_no_result_of_the_two_rules(self):
        r = self.run_case({}, True, ybs_values(True))
        self.assertNotIn("AUD-FARMER-HVCRE", outcomes(r))
        self.assertNotIn("AUD-FARMER-YBS", outcomes(r))
        self.assertEqual(cross_ids(r), [])
        lacked = not_run(r)
        self.assertIn("elig_case.owns_agricultural_land", lacked["AUD-FARMER-HVCRE"])
        self.assertIn("elig_case.owns_agricultural_land", lacked["AUD-FARMER-YBS"])
        r = self.run_case(YES_ELIG)
        self.assertEqual(not_run(r)["AUD-FARMER-HVCRE"], ["hvcre_case.property.bona_fide_farmer"])
        self.assertEqual(not_run(r)["AUD-FARMER-YBS"], ["ybs_case.primary_obligor_ids"])
        self.assertEqual(not_run(self.run_case(YES_ELIG, True, ybs_values(None)))["AUD-FARMER-YBS"], ["ybs_case.subjects.is_agricultural_producer"])

    def test_a_partial_elig_status_is_not_recorded(self):
        r = self.run_case({"elig_case.owns_agricultural_land": False, "elig_case.produces_agricultural_products": False}, True)
        self.assertNotIn("AUD-FARMER-HVCRE", outcomes(r))
        self.assertIn("elig_case.aquatic_for_economic_gain", not_run(r)["AUD-FARMER-HVCRE"])

    def test_ybs_facts_that_agree(self):
        for elig, producers in ((YES_ELIG, (True,)), (YES_ELIG, (False, True)), (NO_ELIG, (False,)), (NO_ELIG, (False, False))):
            r = self.run_case(elig, None, ybs_values(*producers))
            self.assertEqual(outcomes(r)["AUD-FARMER-YBS"], "satisfied")

    def test_ybs_facts_that_differ(self):
        for elig, producers in ((YES_ELIG, (False,)), (NO_ELIG, (False, True))):
            r = self.run_case(elig, None, ybs_values(*producers))
            self.assertEqual(cross_ids(r), ["AUD-FARMER-YBS"])
            self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["elig", "ybs"])

    def test_only_the_primary_obligors_count(self):
        ybs = ybs_values(False, True, obligors=["P0"])             # P1 is a guarantor
        self.assertEqual(cross_ids(self.run_case(YES_ELIG, None, ybs)), ["AUD-FARMER-YBS"])

    def test_a_legal_entity_borrower_gives_no_ybs_result_and_no_entry_of_checks_not_run(self):
        r = self.run_case(YES_ELIG, True, ybs_values(False), borrower="legal_entity")
        self.assertNotIn("AUD-FARMER-YBS", outcomes(r))
        self.assertNotIn("AUD-FARMER-YBS", not_run(r))
        self.assertEqual(outcomes(r)["AUD-FARMER-HVCRE"], "satisfied")

    def test_the_adapter_passes_the_farmer_facts(self):
        loan = {"elig_case": {**{k.partition(".")[2]: v for k, v in YES_ELIG.items()}, "borrower_type": "individual", "unrelated": 1},
                "hvcre_case": {"property": {"bona_fide_farmer": True, "other": 2}},
                "ybs_case": {"primary_obligor_ids": ["P0"], "subjects": [{"id": "P0", "type": "person", "is_agricultural_producer": True, "date_of_birth": "2000-01-01"}]}}
        case = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(case["elig_case"], {"owns_agricultural_land": True, "produces_agricultural_products": False, "borrower_type": "individual"})
        self.assertEqual(case["hvcre_case"]["property"], {"bona_fide_farmer": True})
        self.assertEqual(case["ybs_case"], {"primary_obligor_ids": ["P0"], "subjects": [{"id": "P0", "type": "person", "is_agricultural_producer": True}]})

    def test_the_field_paths_of_the_code_are_in_the_pack_policy(self):
        policy = load_yaml(Path(__file__).resolve().parents[1] / "compliance_mcp" / "auditor" / "pack" / "audit-policy.yaml")["related_facts"]["farmer_status"]
        text = " ".join(str(v) for v in policy.values())
        for path in (*ELIG_FARMER_FIELDS, *ELIG_AQUATIC_FIELDS, HVCRE_FARMER_FIELD, ELIG_BORROWER_TYPE, YBS_OBLIGOR_FIELD):
            self.assertIn(path, text)


def classified(**values):
    """The results of the three agents that AUD-REGZ-COVERAGE reads. A key that is not given keeps a classification that gives no statement."""
    return {key: {"classification": values.get(key, "Not Covered"), "compliance_result": "Compliant", "rules": []} for key in ("trid", "atr", "hpml")}


class AuditorRegZCoverageTests(unittest.TestCase):
    """AUD-REGZ-COVERAGE compares the statements of the cases about Regulation Z (AUD-F05)."""

    RULE = "AUD-REGZ-COVERAGE"

    def run_case(self, mla=None, hmda=None, **classes):
        cases = {}
        if mla is not None:
            cases["mla_case"] = {"regulation_z_exempt_or_not_subject": mla}
        if hmda is not None:
            cases["hmda_case"] = {"subject_to_reg_z": hmda}
        return small_case(cases, classified(**classes))

    def test_an_exempt_mla_fact_against_a_covered_trid_result_is_not_satisfied(self):
        r = self.run_case(mla=True, trid="TRID Covered")
        self.assertEqual(outcomes(r)[self.RULE], "not_satisfied")
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("High", ["mla", "trid"]))

    def test_each_covered_classification_says_subject(self):
        for classification in ("TRID Covered", "Covered", "Exempt From Repayment Ability", "HPML", "Not HPML"):
            with self.subTest(classification):
                self.assertEqual(outcomes(self.run_case(mla=True, atr=classification))[self.RULE], "not_satisfied")
                self.assertEqual(outcomes(self.run_case(mla=False, atr=classification))[self.RULE], "satisfied")

    def test_other_classifications_give_no_statement(self):
        for classification in ("Not Covered", "Potentially Covered", "Unable To Determine", None):
            with self.subTest(classification):
                r = self.run_case(mla=True, trid=classification)
                self.assertNotIn(self.RULE, outcomes(r))
                self.assertIn("trid_result.classification", not_run(r)[self.RULE])

    def test_a_case_fact_and_a_classification_that_agree_are_satisfied(self):
        self.assertEqual(outcomes(self.run_case(mla=False, trid="TRID Covered"))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(hmda=True, hpml="HPML"))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(mla=False, hmda=True))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(mla=True, hmda=False))[self.RULE], "satisfied")

    def test_the_hmda_fact_against_a_classification(self):
        r = self.run_case(hmda=False, hpml="HPML")
        self.assertEqual(cross_ids(r), [self.RULE])
        self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["hmda", "hpml"])
        self.assertEqual(cross_ids(self.run_case(mla=False, hmda=False)), [self.RULE])

    def test_two_classifications_alone_give_no_result(self):
        r = self.run_case(trid="TRID Covered", atr="Covered", hpml="HPML")
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(cross_ids(r), [])
        self.assertEqual(not_run(r)[self.RULE], [MLA_REGZ_FIELD, HMDA_REGZ_FIELD])

    def test_fewer_than_two_statements_give_no_result(self):
        for r in (self.run_case(mla=True), self.run_case(hmda=False), self.run_case()):
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertIn(self.RULE, not_run(r))
        self.assertEqual(not_run(self.run_case(mla=True))[self.RULE], [HMDA_REGZ_FIELD, *REGZ_CLASSIFICATION_FIELDS])

    def test_the_adapter_passes_the_regulation_z_facts(self):
        loan = {"mla_case": {"regulation_z_exempt_or_not_subject": True, "unrelated": 1}, "hmda_case": {"subject_to_reg_z": False, "unrelated": 2}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(cases["mla_case"], {"regulation_z_exempt_or_not_subject": True})
        self.assertEqual(cases["hmda_case"], {"subject_to_reg_z": False})


FIRST = "2026-03-10"
CONSENT_OK = {"given": True, "date": "2026-03-01"}
NO_WITHDRAWAL = {"withdrew": False}


def esign(used=True, consent=None, withdrawal=None, consumers=None):
    case = {}
    if used is not None:
        case["electronic_record_used"] = used
    if consent is not None:
        case["consent"] = consent
    if withdrawal is not None:
        case["withdrawal"] = withdrawal
    if consumers is not None:
        case["consumers"] = consumers
    return {"esign_case": case}


def trid_delivery(method="electronic", date=FIRST, key="loan_estimate"):
    return {"trid_case": {key: {"delivery_method": method, "delivery_date": date}}}


class AuditorEsignTridTests(unittest.TestCase):
    """AUD-ESIGN-TRID compares the first electronic delivery of a TRID disclosure with the E-Sign consent (AUD-F05)."""

    RULE = "AUD-ESIGN-TRID"

    def run_case(self, esign_case=None, trid=None):
        return small_case({**(trid_delivery() if trid is None else trid), **(esign_case or {})})

    def test_a_consent_on_or_before_the_first_electronic_delivery_is_satisfied(self):
        for consent in (CONSENT_OK, {"given": True, "date": FIRST}):
            r = self.run_case(esign(True, consent, NO_WITHDRAWAL))
            self.assertEqual(outcomes(r)[self.RULE], "satisfied")
            self.assertEqual(cross_ids(r), [])

    def test_no_electronic_record_is_not_satisfied(self):
        r = self.run_case(esign(False, CONSENT_OK, NO_WITHDRAWAL))
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("High", ["esign", "trid"]))

    def test_a_consent_that_was_not_given_is_not_satisfied(self):
        self.assertEqual(cross_ids(self.run_case(esign(True, {"given": False}, NO_WITHDRAWAL))), [self.RULE])
        self.assertEqual(cross_ids(self.run_case(esign(None, {"given": False}))), [self.RULE])

    def test_a_consent_dated_after_the_electronic_delivery_is_not_satisfied(self):
        r = self.run_case(esign(True, {"given": True, "date": "2026-03-11"}, NO_WITHDRAWAL))
        self.assertEqual(cross_ids(r), [self.RULE])
        self.assertIn(FIRST, r["auditor_evaluation"]["cross_regime_findings"][0]["impact_summary"])

    def test_a_consent_withdrawn_before_the_electronic_delivery_is_not_satisfied(self):
        for withdrawal in ({"withdrew": True, "effective_date": "2026-03-05"},
                           {"withdrew": True, "received_date": "2026-03-05"},
                           {"withdrew": True, "effective_date": "2026-03-05", "received_date": "2026-03-12"}):
            with self.subTest(withdrawal):
                self.assertEqual(cross_ids(self.run_case(esign(True, CONSENT_OK, withdrawal))), [self.RULE])

    def test_a_withdrawal_on_or_after_the_electronic_delivery_does_not_count_against_the_consent(self):
        for withdrawal in ({"withdrew": True, "effective_date": FIRST}, {"withdrew": True, "received_date": "2026-03-20"},
                           {"withdrew": True, "effective_date": "2026-03-20", "received_date": "2026-03-05"}):
            with self.subTest(withdrawal):
                self.assertEqual(outcomes(self.run_case(esign(True, CONSENT_OK, withdrawal)))[self.RULE], "satisfied")

    def test_one_consumer_with_a_consent_that_counts_is_enough(self):
        late = {"consent": {"given": True, "date": "2026-04-01"}, "withdrawal": NO_WITHDRAWAL}
        good = {"consent": CONSENT_OK, "withdrawal": NO_WITHDRAWAL}
        self.assertEqual(outcomes(self.run_case(esign(True, consumers=[late, good])))[self.RULE], "satisfied")
        self.assertEqual(cross_ids(self.run_case(esign(True, consumers=[late, {"consent": {"given": False}}]))), [self.RULE])

    def test_the_earliest_electronic_disclosure_decides(self):
        trid = {"trid_case": {"loan_estimate": {"delivery_method": "mail", "delivery_date": "2026-03-01"},
                              "closing_disclosure": {"delivery_method": "electronic", "delivery_date": "2026-03-20"},
                              "corrected_closing_disclosures": [{"delivery_method": "electronic", "delivery_date": "2026-03-10"}]}}
        self.assertEqual(cross_ids(self.run_case(esign(True, {"given": True, "date": "2026-03-15"}, NO_WITHDRAWAL), trid)), [self.RULE])
        self.assertEqual(outcomes(self.run_case(esign(True, CONSENT_OK, NO_WITHDRAWAL), trid))[self.RULE], "satisfied")
        for key in ("closing_disclosure", "revised_closing_disclosure"):
            r = self.run_case(esign(True, {"given": True, "date": "2026-03-15"}, NO_WITHDRAWAL), trid_delivery(key=key))
            self.assertEqual(cross_ids(r), [self.RULE])

    def test_no_electronic_delivery_gives_no_result_and_no_entry_of_checks_not_run(self):
        for trid in (trid_delivery("mail"), trid_delivery("in_person"), {"trid_case": {}}, {}):
            r = self.run_case(esign(True, CONSENT_OK, NO_WITHDRAWAL), trid)
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertNotIn(self.RULE, not_run(r))
            self.assertEqual(cross_ids(r), [])

    def test_an_absent_esign_case_with_an_electronic_delivery_gives_no_result(self):
        r = self.run_case({})
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(cross_ids(r), [])
        self.assertEqual(not_run(r)[self.RULE], [ESIGN_USED_FIELD])

    def test_a_fact_that_is_not_recorded_gives_no_result(self):
        cases = {"consent without a date": esign(True, {"given": True}, NO_WITHDRAWAL),
                 "consent without given": esign(True, {"date": "2026-03-01"}, NO_WITHDRAWAL),
                 "withdrawal not recorded": esign(True, CONSENT_OK),
                 "withdrawal without a date": esign(True, CONSENT_OK, {"withdrew": True}),
                 "no consumer": esign(True)}
        for name, case in cases.items():
            with self.subTest(name):
                r = self.run_case(case)
                self.assertNotIn(self.RULE, outcomes(r))
                self.assertTrue(not_run(r)[self.RULE])
        self.assertEqual(not_run(self.run_case(esign(None, CONSENT_OK, NO_WITHDRAWAL)))[self.RULE], [ESIGN_USED_FIELD])

    def test_a_bad_date_counts_as_not_recorded_and_does_not_stop_the_audit(self):
        for bad in ("10/03/2026", "2026-02-30", 20260310, ""):
            r = self.run_case(esign(True, {"given": True, "date": bad}, NO_WITHDRAWAL))
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertEqual(not_run(r)[self.RULE], ["esign_case.consent.date"])
            r = self.run_case(esign(True, CONSENT_OK, NO_WITHDRAWAL), trid_delivery(date=bad))
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertEqual(not_run(r)[self.RULE], ["trid_case.loan_estimate.delivery_date"])

    def test_the_adapter_passes_the_delivery_and_consent_facts(self):
        loan = {"trid_case": {"loan_estimate": {"delivery_method": "electronic", "delivery_date": FIRST, "other": 1},
                              "corrected_closing_disclosures": [{"delivery_method": "mail", "delivery_date": FIRST, "other": 2}], "unrelated": 3},
                "esign_case": {"electronic_record_used": True, "consent": {"given": True, "date": "2026-03-01", "manner": "paper"},
                               "withdrawal": {"withdrew": False, "elected_after_change_failure": True}}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        listed = {"esign_case": {"consumers": [{"id": "C1", "consent": {"given": False, "form_used": "x"}, "withdrawal": {"withdrew": True, "other": 1}}]}}
        self.assertEqual(tool_arguments({"loan_data": listed, "agent_results": {}})[0]["case"]["cases"]["esign_case"],
                         {"consumers": [{"consent": {"given": False}, "withdrawal": {"withdrew": True}}]})
        self.assertEqual(cases["trid_case"]["loan_estimate"], {"delivery_method": "electronic", "delivery_date": FIRST})
        self.assertEqual(cases["trid_case"]["corrected_closing_disclosures"], [{"delivery_method": "mail", "delivery_date": FIRST}])
        self.assertNotIn("unrelated", cases["trid_case"])
        self.assertEqual(cases["esign_case"], {"electronic_record_used": True, "consent": CONSENT_OK, "withdrawal": NO_WITHDRAWAL})
        self.assertEqual(outcomes(small_case(cases))["AUD-ESIGN-TRID"], "satisfied")


def respa_case(ab=None, consent=None, method=None, counseling_consent=None):
    case = {}
    if ab is not None or consent is not None:
        case["affiliated_business"] = {"disclosure": {k: v for k, v in (("electronic", ab), ("electronic_consent_recorded", consent)) if v is not None}}
    if method is not None or counseling_consent is not None:
        case["counseling_list"] = {k: v for k, v in (("delivery_method", method), ("electronic_consent_recorded", counseling_consent)) if v is not None}
    return {"respa_case": case}


class AuditorEsignRespaTests(unittest.TestCase):
    """AUD-ESIGN-RESPA compares the consent facts of the RESPA case and of the E-Sign case (AUD-F05)."""

    RULE = "AUD-ESIGN-RESPA"
    GIVEN = {"given": True}
    NOT_GIVEN = {"given": False}

    def run_case(self, respa, esign_case=None):
        return small_case({**respa, **(esign_case or {})})

    def test_consent_facts_that_agree_are_satisfied(self):
        self.assertEqual(outcomes(self.run_case(respa_case(True, True), esign(True, self.GIVEN)))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(respa_case(method="electronic", counseling_consent=True), esign(True, self.GIVEN)))[self.RULE], "satisfied")
        r = self.run_case(respa_case(True, False), esign(True, self.NOT_GIVEN))
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")

    def test_no_electronic_record_is_not_satisfied(self):
        r = self.run_case(respa_case(True, True), esign(False, self.GIVEN))
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("Moderate", ["esign", "respa"]))

    def test_consent_facts_that_differ_are_not_satisfied(self):
        self.assertEqual(cross_ids(self.run_case(respa_case(True, True), esign(True, self.NOT_GIVEN))), [self.RULE])
        self.assertEqual(cross_ids(self.run_case(respa_case(True, False), esign(True, self.GIVEN))), [self.RULE])
        self.assertEqual(cross_ids(self.run_case(respa_case(method="electronic", counseling_consent=True), esign(None, self.NOT_GIVEN))), [self.RULE])

    def test_one_consumer_with_a_consent_gives_a_true_esign_fact(self):
        consumers = [{"consent": self.NOT_GIVEN}, {"consent": self.GIVEN}]
        self.assertEqual(outcomes(self.run_case(respa_case(True, True), esign(True, consumers=consumers)))[self.RULE], "satisfied")
        self.assertEqual(cross_ids(self.run_case(respa_case(True, False), esign(True, consumers=consumers))), [self.RULE])

    def test_only_the_consent_of_an_electronic_disclosure_counts(self):
        r = self.run_case(respa_case(True, True, "mailed", False), esign(True, self.GIVEN))
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")
        r = self.run_case(respa_case(True, True, "electronic", False), esign(True, self.GIVEN))
        self.assertEqual(cross_ids(r), [self.RULE])

    def test_no_electronic_disclosure_gives_no_result_and_no_entry_of_checks_not_run(self):
        for respa in (respa_case(False, True), respa_case(method="mailed", counseling_consent=True), {"respa_case": {}}, {}):
            r = self.run_case(respa, esign(False))
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertNotIn(self.RULE, not_run(r))
            self.assertEqual(cross_ids(r), [])

    def test_an_absent_esign_case_with_an_electronic_disclosure_gives_no_result(self):
        r = self.run_case(respa_case(True, True))
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(not_run(r)[self.RULE], [ESIGN_USED_FIELD, "esign_case.consent.given"])

    def test_a_fact_that_is_not_recorded_gives_no_result(self):
        r = self.run_case(respa_case(True), esign(True, self.GIVEN))
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(not_run(r)[self.RULE], [RESPA_ELECTRONIC_CONSENT_FIELD])
        r = self.run_case(respa_case(True, True), esign(True, {}))
        self.assertEqual(not_run(r)[self.RULE], ["esign_case.consent.given"])
        r = self.run_case(respa_case(True, True), esign(None, self.GIVEN))
        self.assertEqual(not_run(r)[self.RULE], [ESIGN_USED_FIELD])

    def test_the_adapter_passes_the_delivery_and_consent_facts(self):
        loan = {"respa_case": {"affiliated_business": {"disclosure": {"electronic": True, "electronic_consent_recorded": True, "given": True}, "referred_by": "lender"},
                               "counseling_list": {"delivery_method": "electronic", "electronic_consent_recorded": False, "provided": True}}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(cases["respa_case"], {"affiliated_business": {"disclosure": {"electronic": True, "electronic_consent_recorded": True}},
                                               "counseling_list": {"delivery_method": "electronic", "electronic_consent_recorded": False}})


class AuditorRegZEsignPolicyTests(unittest.TestCase):
    def test_the_field_paths_of_the_code_are_in_the_pack_policy(self):
        policy = load_yaml(Path(__file__).resolve().parents[1] / "compliance_mcp" / "auditor" / "pack" / "audit-policy.yaml")["related_facts"]
        text = " ".join(str(v) for key in ("regulation_z_coverage", "electronic_delivery_trid", "electronic_delivery_respa") for v in policy[key].values())
        for path in (MLA_REGZ_FIELD, HMDA_REGZ_FIELD, RESPA_ELECTRONIC_FIELD, RESPA_ELECTRONIC_CONSENT_FIELD, RESPA_COUNSELING_METHOD_FIELD,
                     RESPA_COUNSELING_CONSENT_FIELD, ESIGN_USED_FIELD, *(p.partition(".")[0] for p in REGZ_CLASSIFICATION_FIELDS)):
            self.assertIn(path, text)
        for path in (*TRID_DISCLOSURE_FIELDS, *ESIGN_CONSUMER_FIELDS):
            self.assertIn(path, text)


RELATED_RULES = ("AUD-FARMER-HVCRE", "AUD-FARMER-YBS", "AUD-REGZ-COVERAGE", "AUD-ESIGN-TRID", "AUD-ESIGN-RESPA",
                 "AUD-MARITAL", "AUD-ESCROW", "AUD-NATURAL-PERSON", "AUD-OPEN-DAYS", "AUD-LENDER-KIND")
ROOT = Path(__file__).resolve().parents[1]


def ecoa_marital(community=None, credit_type=None):
    return {"marital_status_inquiry": {k: v for k, v in (("community_property", community), ("credit_type", credit_type)) if v is not None}}


class AuditorMaritalTests(unittest.TestCase):
    RULE = "AUD-MARITAL"

    def run_case(self, ecoa=None, vmi=None):
        return small_case({"ecoa_case": ecoa or {}, "vmi_case": vmi or {}})

    def test_facts_that_agree_are_satisfied(self):
        r = self.run_case(ecoa_marital(True, "individual_unsecured"), {"community_property": True, "individual_unsecured": True})
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")
        r = self.run_case(ecoa_marital(False, "other"), {"community_property": False, "individual_unsecured": False})
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")

    def test_a_community_property_fact_that_differs_is_not_satisfied(self):
        r = self.run_case(ecoa_marital(True, "other"), {"community_property": False, "individual_unsecured": False})
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("Moderate", ["ecoa", "vmi"]))

    def test_a_credit_type_that_differs_is_not_satisfied(self):
        for credit_type, flag in (("individual_unsecured", False), ("other", True)):
            r = self.run_case(ecoa_marital(False, credit_type), {"community_property": False, "individual_unsecured": flag})
            self.assertEqual(cross_ids(r), [self.RULE])

    def test_a_pair_with_a_value_that_is_not_recorded_is_not_compared(self):
        r = self.run_case(ecoa_marital(True), {"community_property": True, "individual_unsecured": False})
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")
        r = self.run_case(ecoa_marital(True, "other"), {"community_property": False})
        self.assertEqual(cross_ids(r), [self.RULE])

    def test_no_recorded_pair_gives_no_result_and_one_entry(self):
        r = self.run_case(ecoa_marital(True), {"individual_unsecured": True})
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(not_run(r)[self.RULE], ["vmi_case.community_property", "ecoa_case.marital_status_inquiry.credit_type"])
        self.assertEqual(len([c for c in r["auditor_evaluation"]["checks_not_run"] if c["check"] == self.RULE]), 1)

    def test_the_adapter_passes_the_facts(self):
        loan = {"ecoa_case": {"marital_status_inquiry": {"asked": True, "community_property": True, "credit_type": "other"}},
                "vmi_case": {"community_property": False, "individual_unsecured": True, "unrelated": 1}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(cases["ecoa_case"], {"marital_status_inquiry": {"community_property": True, "credit_type": "other"}})
        self.assertEqual(cases["vmi_case"], {"community_property": False, "individual_unsecured": True})


class AuditorEscrowTests(unittest.TestCase):
    RULE = "AUD-ESCROW"

    def run_case(self, respa=None, fzd=None, hpml=None):
        cases = {}
        if respa is not None:
            cases["respa_case"] = {"escrow": {"account_established": respa}}
        if fzd is not None:
            cases["fzd_case"] = {"escrow": {"escrowed": fzd}}
        if hpml is not None:
            cases["hpml_case"] = {"escrow_established_before_consummation": hpml}
        return small_case(cases)

    def test_no_respa_escrow_and_an_escrow_elsewhere_is_not_satisfied(self):
        for kwargs, agents in (({"fzd": True}, ["fzd", "respa"]), ({"hpml": True}, ["hpml", "respa"]), ({"fzd": True, "hpml": True}, ["fzd", "hpml", "respa"])):
            r = self.run_case(False, **kwargs)
            self.assertEqual(cross_ids(r), [self.RULE])
            finding = r["auditor_evaluation"]["cross_regime_findings"][0]
            self.assertEqual((finding["severity"], finding["affected_agents"]), ("Moderate", agents))

    def test_a_respa_escrow_and_an_escrow_elsewhere_is_satisfied(self):
        self.assertEqual(outcomes(self.run_case(True, fzd=True))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(True, hpml=True))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(True, fzd=False, hpml=True))[self.RULE], "satisfied")

    def test_a_respa_escrow_and_no_escrow_elsewhere_gives_no_result_and_no_entry(self):
        for r in (self.run_case(True), self.run_case(True, fzd=False), self.run_case(True, fzd=False, hpml=False)):
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertNotIn(self.RULE, not_run(r))

    def test_each_other_combination_gives_no_result_and_one_entry(self):
        r = self.run_case(False, fzd=False)
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(not_run(r)[self.RULE], ["hpml_case.escrow_established_before_consummation"])
        r = self.run_case(None, fzd=True)
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(not_run(r)[self.RULE], ["respa_case.escrow.account_established", "hpml_case.escrow_established_before_consummation"])
        self.assertEqual(not_run(self.run_case())[self.RULE], ["respa_case.escrow.account_established", *[
            "fzd_case.escrow.escrowed", "hpml_case.escrow_established_before_consummation"]])

    def test_the_adapter_passes_the_facts(self):
        loan = {"respa_case": {"escrow": {"account_established": True, "condition_of_loan": True}}, "fzd_case": {"escrow": {"escrowed": False, "x": 1}},
                "hpml_case": {"escrow_established_before_consummation": True}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(cases["respa_case"]["escrow"], {"account_established": True})
        self.assertEqual(cases["fzd_case"]["escrow"], {"escrowed": False})
        self.assertEqual(cases["hpml_case"]["escrow_established_before_consummation"], True)


class AuditorNaturalPersonTests(unittest.TestCase):
    RULE = "AUD-NATURAL-PERSON"

    def run_case(self, atr=None, mla=None, trid=None):
        cases = {}
        for name, field, value in (("atr_case", "borrower_is_natural_person", atr), ("mla_case", "borrower_is_natural_person", mla),
                                   ("trid_case", "consumer_natural_person", trid)):
            if value is not None:
                cases[name] = {field: value}
        return small_case(cases)

    def test_equal_facts_are_satisfied(self):
        self.assertEqual(outcomes(self.run_case(True, True, True))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(False, None, False))[self.RULE], "satisfied")

    def test_facts_that_are_not_all_equal_are_not_satisfied(self):
        r = self.run_case(True, True, False)
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("Moderate", ["atr", "mla", "trid"]))
        self.assertEqual(cross_ids(self.run_case(True, False)), [self.RULE])

    def test_fewer_than_two_facts_give_no_result_and_one_entry(self):
        for r in (self.run_case(True), self.run_case()):
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertIn(self.RULE, not_run(r))
        self.assertEqual(not_run(self.run_case(mla=True))[self.RULE], ["atr_case.borrower_is_natural_person", "trid_case.consumer_natural_person"])

    def test_the_adapter_passes_the_facts(self):
        loan = {"atr_case": {"borrower_is_natural_person": True, "x": 1}, "mla_case": {"borrower_is_natural_person": False},
                "trid_case": {"consumer_natural_person": True, "y": 2}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(cases["atr_case"], {"borrower_is_natural_person": True})
        self.assertEqual(cases["mla_case"], {"borrower_is_natural_person": False})
        self.assertEqual(cases["trid_case"], {"consumer_natural_person": True})


class AuditorOpenDaysTests(unittest.TestCase):
    RULE = "AUD-OPEN-DAYS"
    WEEK = ["monday", "tuesday", "wednesday", "thursday", "friday"]

    def run_case(self, trid=None, hpml=None, trid_closed=None, hpml_closed=None):
        cases = {"trid_case": {}, "hpml_case": {}}
        for name, days, closed in (("trid_case", trid, trid_closed), ("hpml_case", hpml, hpml_closed)):
            if days is not None:
                cases[name]["creditor_open_days"] = days
            if closed is not None:
                cases[name]["creditor_closed_dates"] = closed
        return small_case(cases)

    def test_equal_sets_of_days_are_satisfied_in_any_order(self):
        self.assertEqual(outcomes(self.run_case(self.WEEK, list(reversed(self.WEEK))))[self.RULE], "satisfied")

    def test_different_sets_of_days_are_not_satisfied(self):
        r = self.run_case(self.WEEK, [*self.WEEK, "saturday"])
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("Low", ["hpml", "trid"]))

    def test_the_closed_dates_are_compared_when_both_cases_record_them(self):
        r = self.run_case(self.WEEK, self.WEEK, ["2026-12-25"], ["2026-12-25"])
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")
        r = self.run_case(self.WEEK, self.WEEK, ["2026-12-25"], ["2026-12-24"])
        self.assertEqual(cross_ids(r), [self.RULE])
        r = self.run_case(self.WEEK, self.WEEK, ["2026-12-25"])           # only one case records them: not compared
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")

    def test_a_pair_that_is_not_recorded_is_not_compared(self):
        r = self.run_case(self.WEEK, None, ["2026-12-25"], ["2026-12-25"])
        self.assertEqual(outcomes(r)[self.RULE], "satisfied")
        r = self.run_case(self.WEEK, None, ["2026-12-25"], ["2026-12-24"])
        self.assertEqual(cross_ids(r), [self.RULE])

    def test_no_compared_pair_gives_no_result_and_one_entry(self):
        for r in (self.run_case(self.WEEK), self.run_case(None, self.WEEK), self.run_case()):
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertIn(self.RULE, not_run(r))
        self.assertEqual(not_run(self.run_case(self.WEEK))[self.RULE], ["hpml_case.creditor_open_days"])

    def test_hpml_closed_dates_are_typed_but_optional(self):
        schema = json.loads((ROOT / "compliance_mcp" / "hpml" / "pack" / "input.schema.json").read_text(encoding="utf-8"))
        closed_dates = schema["properties"]["creditor_closed_dates"]
        self.assertEqual(closed_dates["type"], "array")
        self.assertEqual(closed_dates["items"], {"type": "string", "format": "date"})
        self.assertTrue(closed_dates["uniqueItems"])
        self.assertNotIn("creditor_closed_dates", schema.get("required", []))

    def test_the_adapter_passes_the_lists_of_text(self):
        loan = {"trid_case": {"creditor_open_days": self.WEEK, "creditor_closed_dates": ["2026-12-25"]},
                "hpml_case": {"creditor_open_days": [1, 2], "creditor_closed_dates": ["2026-12-25"], "x": 1}}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        self.assertEqual(cases["trid_case"], {"creditor_open_days": self.WEEK, "creditor_closed_dates": ["2026-12-25"]})
        self.assertEqual(cases["hpml_case"], {"creditor_closed_dates": ["2026-12-25"]})


class AuditorLenderKindTests(unittest.TestCase):
    RULE = "AUD-LENDER-KIND"

    def run_case(self, **values):
        cases = {}
        for name, value in values.items():
            cases[f"{name}_case"] = {("lender_is_system_institution" if name == "cev" else "lender_kind"): value}
        return small_case(cases)

    def test_values_with_a_class_in_common_are_satisfied(self):
        self.assertEqual(outcomes(self.run_case(brr="system_institution", elig="association"))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(llim="other", terr="other", cev=False))[self.RULE], "satisfied")
        self.assertEqual(outcomes(self.run_case(terr="production_credit_association", llim="direct_lender_association", elig="association",
                                                brr="system_institution", cev=True))[self.RULE], "satisfied")

    def test_values_with_no_class_in_common_are_not_satisfied(self):
        r = self.run_case(brr="bank_for_cooperatives", elig="association")
        self.assertEqual(cross_ids(r), [self.RULE])
        finding = r["auditor_evaluation"]["cross_regime_findings"][0]
        self.assertEqual((finding["severity"], finding["affected_agents"]), ("Moderate", ["brr", "elig"]))
        self.assertEqual(cross_ids(self.run_case(cev=False, elig="association")), [self.RULE])
        self.assertEqual(cross_ids(self.run_case(cev=True, llim="other", elig="farm_credit_bank")), [self.RULE])

    def test_each_two_values_need_a_class_in_common(self):
        r = self.run_case(brr="system_institution", elig="association", terr="agricultural_credit_bank")      # brr agrees with both, they do not agree
        self.assertEqual(cross_ids(r), [self.RULE])
        self.assertEqual(r["auditor_evaluation"]["cross_regime_findings"][0]["affected_agents"], ["elig", "terr"])

    def test_a_value_in_no_row_gives_no_statement(self):
        r = self.run_case(brr="made_up_value", elig="association")
        self.assertNotIn(self.RULE, outcomes(r))
        self.assertEqual(not_run(r)[self.RULE], ["brr_case.lender_kind", "llim_case.lender_kind", "terr_case.lender_kind", "cev_case.lender_is_system_institution"])

    def test_fewer_than_two_values_give_no_result_and_one_entry(self):
        for r in (self.run_case(brr="system_institution"), self.run_case()):
            self.assertNotIn(self.RULE, outcomes(r))
            self.assertEqual(len([c for c in r["auditor_evaluation"]["checks_not_run"] if c["check"] == self.RULE]), 1)

    def test_the_adapter_passes_the_values(self):
        loan = {name: {field: value, "x": 1} for name, field, value in (("brr_case", "lender_kind", "system_institution"), ("elig_case", "lender_kind", "association"),
                                                                        ("llim_case", "lender_kind", "other"), ("terr_case", "lender_kind", "other"),
                                                                        ("cev_case", "lender_is_system_institution", True))}
        cases = tool_arguments({"loan_data": loan, "agent_results": {}})[0]["case"]["cases"]
        for name, case in cases.items():
            self.assertEqual(len(case), 1, name)


class AuditorRelatedFactPathTests(unittest.TestCase):
    """Each field path of the table of related facts is a field of the schema of its regime (AUD-F05)."""

    def schema_has(self, path):
        key, _, rest = path.partition("_case.")
        node = json.loads((ROOT / "compliance_mcp" / key / "pack" / "input.schema.json").read_text(encoding="utf-8"))
        for part in rest.split("."):
            node = (node.get("properties") or {}).get(part)
            if node is None:
                return False
        return True

    def test_each_path_of_the_five_rules_is_in_the_schema_of_its_regime(self):
        paths = [*(p for pair in MARITAL_PAIRS for p in pair), RESPA_ESCROW_FIELD, *ESCROW_OTHER_FIELDS, *NATURAL_PERSON_FIELDS, *LENDER_KIND_FIELDS,
                 *(p for trid, hpml, _ in OPEN_DAYS_PAIRS for p in (trid, hpml))]
        for path in paths:
            with self.subTest(path):
                self.assertTrue(self.schema_has(path))

    def test_each_path_is_in_the_pack_policy(self):
        facts = load_yaml(ROOT / "compliance_mcp" / "auditor" / "pack" / "audit-policy.yaml")["related_facts"]
        text = " ".join(str(v) for key in ("community_property_and_credit_type", "escrow_account", "natural_person", "creditor_open_days", "lender_kind")
                        for v in (facts[key].values() if isinstance(facts[key], dict) else ()))
        text += " ".join(str(k) for k in facts["lender_kind"])
        for path in (*(p for pair in MARITAL_PAIRS for p in pair), RESPA_ESCROW_FIELD, *ESCROW_OTHER_FIELDS, *NATURAL_PERSON_FIELDS, *LENDER_KIND_FIELDS,
                     *(p for pair in OPEN_DAYS_PAIRS for p in pair[:2])):
            with self.subTest(path):
                self.assertIn(path, text)


class AuditorRelatedRulesOnTheSampleTests(unittest.TestCase):
    def test_the_ten_rules_on_related_facts_give_no_not_satisfied_on_the_sample(self):
        r = audit()
        found = outcomes(r)
        self.assertEqual([rule_id for rule_id in RELATED_RULES if found.get(rule_id) == "not_satisfied"], [])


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
        def same_date(loan):          # the ATR agent keeps its 2026 date; the audit reads the date that the other cases give
            loan["atr_case"]["consummation_date"] = loan["trid_case"]["consummation_date"]
            # The HMDA agent needs no co-applicant here, but the ECOA, BRR and FCRA cases say two borrowers (AUD-BORROWERS).
            loan["hmda_case"]["lar_context"]["co_applicant_present"] = True
        full = audit(mutate=clean, view=same_date)
        self.assertEqual((full["final_classification"], full["compliance_result"]), ("Pass", "Compliant"))
        partial = audit(mutate=clean, view=same_date, drop=("ybs",))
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


PACK_DIR = Path(__file__).resolve().parents[1] / "compliance_mcp" / "auditor" / "pack"
CLEAN = {"classification": "Covered", "compliance_result": "Compliant", "rules": []}
FINDING = {"rule_id": "HMDA-X", "outcome": "not_satisfied", "basis": "institution_policy"}      # a policy rule needs no authority


class AuditorExpectedAgentsTests(unittest.TestCase):
    def test_the_expected_agents_of_the_pack_are_the_registry(self):
        expected = load_yaml(PACK_DIR / "thresholds.yaml")["expected_agents"]
        self.assertEqual(sorted(expected), sorted(DOMAINS))
        self.assertEqual(sorted(expected), sorted(key for key in load_agents() if key not in ("auditor", "narrative")))
        self.assertEqual(len(expected), len(set(expected)))


class AuditorConclusionTests(unittest.TestCase):
    """The classification, the determination status and the compliance result of each line of the conclusion (AUD-F14)."""

    def conclusion(self, r):
        return r["final_classification"], r["determination_status"], r["compliance_result"]

    def test_no_agent_result_is_unable_to_determine_in_all_three(self):
        self.assertEqual(self.conclusion(evaluate_auditor({"results": {}})), ("Unable To Determine",) * 3)

    def test_two_cross_regime_findings(self):
        r = small_case({"hmda_case": {"amount": 1, "case_id": "A"}, "hpml_case": {"principal_obligation": 2, "case_id": "B"}})
        self.assertEqual(self.conclusion(r), ("Multiple Cross-Regime Deficiencies", "Determined", "Potential Issue"))

    def test_one_cross_regime_finding(self):
        r = small_case({"hmda_case": {"amount": 1}, "hpml_case": {"principal_obligation": 2}})
        self.assertEqual(cross_ids(r), ["AUD-AMOUNT"])
        self.assertEqual(self.conclusion(r), ("Cross-Regime Deficiency", "Determined", "Potential Issue"))

    def test_isolated_findings_only(self):
        r = small_case(results={"hmda": {**CLEAN, "rules": [FINDING]}})
        self.assertEqual(cross_ids(r), [])
        self.assertEqual(self.conclusion(r), ("Isolated Findings", "Determined", "Potential Issue"))

    def test_pass_is_determined(self):
        self.assertEqual(self.conclusion(small_case()), ("Pass", "Determined", "Compliant"))

    def test_no_finding_and_a_missing_agent_is_unable_to_determine(self):
        r = small_case(expected_agents=["added"])
        self.assertEqual(self.conclusion(r), ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_a_finding_and_a_missing_agent_is_determined(self):
        r = small_case({"hmda_case": {"amount": 1}, "hpml_case": {"principal_obligation": 2}}, expected_agents=["added"])
        self.assertEqual(self.conclusion(r), ("Cross-Regime Deficiency", "Determined", "Potential Issue"))

    def test_a_finding_of_this_audit_alone_is_a_potential_issue_not_non_compliant(self):      # suite convention S-3
        r = small_case({"hmda_case": {"amount": 1}, "hpml_case": {"principal_obligation": 2}})
        self.assertEqual(outcomes(r)["AUD-AMOUNT"], "not_satisfied")
        self.assertEqual([x["outcome"] for x in r["rule_results"] if x["rule_id"] != "AUD-AMOUNT"].count("not_satisfied"), 0)
        self.assertEqual(r["compliance_result"], "Potential Issue")

    def test_a_non_compliant_domain_result_gives_non_compliant(self):
        r = small_case(results={"hmda": {**CLEAN, "compliance_result": "Non-Compliant"}})
        self.assertEqual(r["compliance_result"], "Non-Compliant")

    def test_the_priorities_are_by_severity_then_the_isolated_findings(self):
        cases = {"hmda_case": {"amount": 1, "case_id": "A"}, "hpml_case": {"principal_obligation": 2, "case_id": "B", "lien_position": "first"},
                 "fzd_case": {"lien_position": "subordinate"}}
        r = small_case(cases, results={"hmda": {**CLEAN, "rules": [FINDING]}})
        found = {c["id"]: c["severity"] for c in r["auditor_evaluation"]["cross_regime_findings"]}
        self.assertEqual(found, {"AUD-AMOUNT": "Moderate", "AUD-CASE-ID": "Low", "AUD-LIEN": "High"})
        issues = [p["issue"] for p in r["auditor_evaluation"]["remediation_priorities"]]
        self.assertEqual([p["priority"] for p in r["auditor_evaluation"]["remediation_priorities"]], [1, 2, 3, 4])
        self.assertTrue(issues[0].startswith("Lien position"))
        self.assertTrue(issues[1].startswith("Loan amount"))
        self.assertTrue(issues[2].startswith("Case id"))
        self.assertTrue(issues[3].startswith("hmda:"))


class AuditorRateSpreadRoundingTests(unittest.TestCase):
    """Both values are rounded to three decimal places, half up, away from zero (AUD-F17)."""

    def spread(self, reported, computed=1.26):
        r = small_case({"hmda_case": {"reported_rate_spread": reported}}, results={"hpml": {**CLEAN, "evaluation": {"spread": computed}}})
        return outcomes(r)["AUD-RATE-SPREAD"]

    def test_a_value_at_x_xxx5_rounds_up(self):
        self.assertEqual(self.spread(1.2605), "not_satisfied")      # 1.261 against 1.260; half to even would give 1.260
        self.assertEqual(self.spread(1.2615), "not_satisfied")      # 1.262 against 1.260
        self.assertEqual(self.spread(1.261, 1.2605), "satisfied")    # the computed value rounds up too
        self.assertEqual(self.spread(1.262, 1.2615), "satisfied")

    def test_a_value_below_x_xxx5_rounds_down(self):
        self.assertEqual(self.spread(1.2604), "satisfied")
        self.assertEqual(self.spread(1.2595), "satisfied")          # 1.2595 rounds up to 1.260
        self.assertEqual(self.spread(1.2594), "not_satisfied")      # 1.259 against 1.260

    def test_a_negative_value_at_x_xxx5_rounds_away_from_zero(self):
        self.assertEqual(self.spread(-1.2605, -1.261), "satisfied")
        self.assertEqual(self.spread(-1.2605, -1.26), "not_satisfied")


class AuditorCheckGapTests(unittest.TestCase):
    """The test gaps of AUD-F18 that no earlier step closed."""

    def test_demographics_with_a_declined_item(self):
        vmi = {"vmi_case": {"monitoring": {"items": {"race": {"requested": True, "declined": True}}}}}
        r = small_case({**vmi, "hmda_case": {"lar": {}}})
        self.assertEqual(outcomes(r)["AUD-DEMOGRAPHICS"], "not_satisfied")
        r = small_case({**vmi, "hmda_case": {"lar": {"applicant": {"race": ["White"]}}}})
        self.assertEqual(outcomes(r)["AUD-DEMOGRAPHICS"], "satisfied")

    def test_scope_with_vmi_reportable_and_hmda_not_covered(self):
        r = small_case({"vmi_case": {"hmda_reportable": True}}, results={"hmda": {**CLEAN, "classification": "Not Covered", "compliance_result": "Not Applicable"}})
        self.assertEqual(outcomes(r)["AUD-SCOPE"], "not_satisfied")
        self.assertIn("AUD-SCOPE", cross_ids(r))

    def test_scope_with_potentially_covered_gives_no_result(self):
        r = small_case({"vmi_case": {"hmda_reportable": True}}, results={"hmda": {**CLEAN, "classification": "Potentially Covered"}})
        self.assertNotIn("AUD-SCOPE", outcomes(r))

    def test_dates_with_an_hmda_action_that_is_not_originated(self):
        cases = {"hmda_case": {"action_taken": "denied", "action_taken_date": "2024-05-02"}, "trid_case": {"consummation_date": "2024-06-03"}}
        self.assertNotIn("AUD-DATES-CONSUMMATION", outcomes(small_case(cases)))

    def test_occupancy_with_a_second_residence(self):
        r = small_case({"vmi_case": {"principal_residence": True}, "hmda_case": {"lar": {"occupancy_type": "second_residence"}}})
        self.assertEqual(outcomes(r)["AUD-OCCUPANCY"], "not_satisfied")
        r = small_case({"vmi_case": {"principal_residence": True}, "hmda_case": {"lar": {"occupancy_type": "principal_residence"}}})
        self.assertEqual(outcomes(r)["AUD-OCCUPANCY"], "satisfied")

    def test_a_check_with_one_value_gives_no_result(self):
        r = small_case({"vmi_case": {"principal_residence": True}, "hmda_case": {"reported_rate_spread": 1.26}})
        self.assertNotIn("AUD-OCCUPANCY", outcomes(r))
        self.assertNotIn("AUD-RATE-SPREAD", outcomes(r))
        self.assertIn("AUD-OCCUPANCY", [c["check"] for c in r["auditor_evaluation"]["checks_not_run"]])


def good_case():
    loan = copy.deepcopy(SAMPLE)
    args, _ = tool_arguments({"loan_data": loan, "agent_results": assembled(loan)})
    return args["case"]


Contract = contract_tests("auditor", evaluate_auditor, validate_auditor_rule_pack, validate_auditor_decision_record, server, good_case, [])

if __name__ == "__main__":
    unittest.main()
