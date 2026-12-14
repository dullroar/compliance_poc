"""Deterministic cross-regime audit evaluator.

Consumes the other agents' results (classification, compliance result, rule outcomes, missing facts, evaluation
extras) and the canonical cases from the loan payload, and applies explicit checks. It never re-decides any
regime: it looks for places where regimes disagree about the same fact, share a root cause, or are missing.

Checks (each a rule; a failed check is a cross-regime finding):
  AUD-AGENTS        expected agents present (a missing agent is never assumed to pass; a case can only add agents)
  AUD-RATE-SPREAD   HMDA's reported rate spread vs the spread HPML computed from APR - APOR
  AUD-PRICING-*     APR and APOR equal across the HPML, HMDA and ATR cases; APOR table date and product equal across HPML and HMDA
  AUD-AMOUNT        loan amount equal across each case of the table of shared facts
  AUD-HPML-FLAG     the ATR higher-priced mortgage loan flag agrees with the HPML classification
  AUD-PURPOSE, AUD-LIEN, AUD-DWELLING-SECURED, AUD-DWELLING-UNITS, AUD-CREDIT-TYPE, AUD-TERM, AUD-BORROWERS, AUD-DECISION
                    the coverage facts that the regimes share agree (the table of values that agree is in the pack policy file)
  AUD-COVERAGE-FLAGS-TRID, AUD-COVERAGE-FLAGS-ATR
                    the HMDA coverage flags agree with the TRID and ATR classifications
  AUD-DATES-*       application, consummation and decision dates equal across each case of the table of shared facts
  AUD-FARMER-HVCRE, AUD-FARMER-YBS
                    the farmer status of the ELIG case agrees with the HVCRE fact and with the YBS producer fact (related facts)
  AUD-REGZ-COVERAGE the statements of the cases about Regulation Z agree (related facts)
  AUD-ESIGN-TRID, AUD-ESIGN-RESPA
                    an electronic delivery of a TRID or RESPA disclosure has an E-Sign electronic record and a consent (related facts)
  AUD-MARITAL, AUD-ESCROW, AUD-NATURAL-PERSON, AUD-OPEN-DAYS, AUD-LENDER-KIND
                    the community property state, the escrow account, the natural person, the open days and the lender kind (related facts)
  AUD-CASE-ID       one loan, one case id
  AUD-DEMOGRAPHICS  VMI says monitoring data was provided/declined-and-noted while the HMDA register lacks it
  AUD-OCCUPANCY     principal-residence facts agree across VMI, HPML and HMDA
  AUD-SCOPE         VMI's HMDA-reportable flag agrees with HMDA coverage
  AUD-SHARED-GAP-*  the same fact of the table of shared facts, missing in two or more agent results
  AUD-AUTHORITY     each domain record stays inside its authorities: every regulatory rule has one, each source hash is
                    one that the pack of the record lists, and the narrative cites no other paragraph
Per-agent problems that no check links across regimes are reported as isolated findings.
The regime specification is specs/regimes/auditor.md.
"""
from __future__ import annotations

import re
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path
from typing import Any

from compliance_common import authority, narrative, regimes
from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import REPO_ROOT, EvaluatorValidationError, Pack, load_pack, load_yaml, validate_instance

EVALUATOR_VERSION = "0.3.11"
CLEAN_RESULTS = ("Compliant", "Not Applicable")      # Pass needs each domain result to be one of these
PACK_DIR = Path(__file__).resolve().parent / "pack"
BAD = {"not_satisfied", "unable_to_determine", "review_required", "not_eligible"}
DEMOGRAPHIC_ITEMS = ("ethnicity", "race", "sex", "age")
# A cross-regime finding already explains these per-agent rule outcomes, so they are not repeated as isolated findings.
EXPLAINS = {"AUD-RATE-SPREAD": {"HMDA-RATE-SPREAD", "HMDA-LAR-12"}, "AUD-DEMOGRAPHICS": {"HMDA-LAR-10"}}
# The field paths of the table of shared facts in pack/audit-policy.yaml (`shared_facts`). A test compares both lists.
SHARED_FACTS: dict[str, tuple[str, ...]] = {
    "loan_amount": ("hpml_case.principal_obligation", "hmda_case.amount", "fzd_case.loan_balance", "hvcre_case.credit_facility_amount",
                    "atr_case.loan_amount", "brr_case.requested_amount", "brr_case.approved_amount", "cev_case.transaction_value", "llim_case.new_amount"),
    "apr": ("hpml_case.apr", "hmda_case.apr", "atr_case.apr"),
    "apor": ("hpml_case.apor", "hmda_case.apor", "atr_case.apor"),
    "apor_table_date": ("hpml_case.apor_reference.table_date", "hmda_case.apor_reference.table_date"),
    "apor_product": ("hpml_case.apor_reference.product", "hmda_case.apor_reference.product"),
    "application_date": ("hmda_case.application_date", "trid_case.application_received_date", "ecoa_case.application_received_date",
                         "respa_case.application_date", "brr_case.application_date", "hpml_case.application_date", "mla_case.application_date"),
    "consummation_date": ("trid_case.consummation_date", "fzd_case.transaction_date", "hvcre_case.loan_date", "hmda_case.action_taken_date",
                          "atr_case.consummation_date", "fcra_case.consummation_date", "respa_case.settlement_date", "mla_case.obligation_date",
                          "brr_case.closing_date", "terr_case.loan_date", "llim_case.loan_date", "hpml_case.consummation_date", "elig_case.closing_date"),
    "decision_date": ("ecoa_case.decision_date", "fcra_case.decision_date", "brr_case.decision_date", "cev_case.transaction_date", "elig_case.transaction_date"),
}
# (fact, rule ID, label, severity, action) of each comparison that reads the table of shared facts.
SHARED_COMPARISONS = (
    ("apr", "AUD-PRICING-APR", "APR", "High", "Reconcile the APR between the cases that give it."),
    ("apor", "AUD-PRICING-APOR", "APOR", "High", "Use one APOR lookup (apor_reference) for the regimes."),
    ("apor_table_date", "AUD-PRICING-TABLE-DATE", "APOR table date", "High", "Use one APOR lookup (apor_reference) for both regimes."),
    ("apor_product", "AUD-PRICING-PRODUCT", "APOR product", "High", "Use one APOR lookup (apor_reference) for both regimes."),
    ("loan_amount", "AUD-AMOUNT", "Loan amount", "Moderate", "Confirm the loan amount at closing and correct the inputs that differ."),
    ("application_date", "AUD-DATES-APPLICATION", "Application date", "Moderate", "Correct the date that differs between the cases."),
    ("consummation_date", "AUD-DATES-CONSUMMATION", "Consummation date", "Moderate", "Correct the date that differs between the cases."),
    ("decision_date", "AUD-DATES-DECISION", "Decision date", "Moderate", "Correct the date that differs between the cases."),
)
# The coverage facts that the regimes share (AUD-F04, AUD-F05). Each fact lists its field paths, as in `shared_facts` of the pack
# policy file. A test compares both lists. A path that ends in `_result.classification` is the classification of an agent result.
COVERAGE_FACTS: dict[str, tuple[str, ...]] = {
    "higher_priced_mortgage_loan": ("atr_case.higher_priced_mortgage_loan", "hpml_result.classification"),
    "purpose": ("hpml_case.consumer_purpose", "trid_case.consumer_purpose", "atr_case.primary_purpose", "respa_case.primary_purpose",
                "mla_case.primary_purpose", "fcra_case.primary_purpose", "fzd_case.credit_purpose", "hmda_case.business_commercial_purpose",
                "esign_case.primary_purpose"),
    "lien_position": ("hpml_case.lien_position", "fzd_case.lien_position", "atr_case.lien_position", "respa_case.security.lien_position",
                      "hmda_case.lar.lien_status"),
    "secured_by_dwelling": ("hmda_case.secured_by_dwelling", "vmi_case.secured_by_dwelling", "atr_case.secured_by_dwelling",
                            "mla_case.secured_by_dwelling", "hpml_case.secured_by_principal_dwelling"),
    "dwelling_units": ("hpml_case.units", "vmi_case.dwelling_units", "hmda_case.lar.total_units"),
    "closed_end": ("hpml_case.closed_end", "trid_case.closed_end", "hmda_case.credit_structure", "fcra_case.credit_type", "mla_case.credit_type"),
    "loan_term_months": ("hmda_case.lar.loan_term_months", "fzd_case.term_months", "atr_case.loan_term_months"),
    "borrower_count": ("ecoa_case.joint_application", "hmda_case.lar_context.co_applicant_present", "brr_case.borrower_count", "fcra_case.consumers"),
    "credit_decision": ("ecoa_case.decision_type", "brr_case.decision", "fcra_case.action", "hmda_case.action_taken"),
    "coverage_flags_trid": ("hmda_case.lar_context.subject_to_1026_19f", "trid_result.classification"),
    "coverage_flags_atr": ("hmda_case.lar_context.subject_to_1026_43c", "atr_result.classification"),
}
_CONSUMER, _NOT_CONSUMER = "consumer purpose", "not a consumer purpose"
_PURPOSE_WORDS = {"consumer": _CONSUMER, "personal_family_household": _CONSUMER, "not_primarily": _CONSUMER,
                  "business": _NOT_CONSUMER, "commercial": _NOT_CONSUMER, "agricultural": _NOT_CONSUMER, "primarily": _NOT_CONSUMER}
_DECISION_GROUPS = {"approved_as_requested": "approved", "approved": "approved", "originated": "approved", "approved_not_accepted": "approved",
                    "denied": "denied",
                    "withdrawn_by_applicant": "not decided", "closed_incomplete": "not decided", "withdrawn_before_decision": "not decided", "withdrawn": "not decided"}
_ONE, _MANY = "one borrower", "two or more borrowers"
# (rule ID, label, severity, action, the fact) of each comparison of the coverage facts. A check with more than one comparison has one rule ID for each.
COVERAGE_COMPARISONS = (
    ("AUD-PURPOSE", "Purpose of the credit", "High", "Confirm the purpose of the credit and correct the inputs that differ.", "purpose"),
    ("AUD-LIEN", "Lien position", "High", "Confirm the lien position and correct the inputs that differ.", "lien_position"),
    ("AUD-DWELLING-SECURED", "Secured by a dwelling", "High", "Confirm the security and correct the inputs that differ.", "secured_by_dwelling"),
    ("AUD-DWELLING-UNITS", "Dwelling units", "High", "Confirm the number of dwelling units and correct the inputs that differ.", "dwelling_units"),
    ("AUD-CREDIT-TYPE", "Closed-end credit", "High", "Confirm the credit structure and correct the inputs that differ.", "closed_end"),
    ("AUD-TERM", "Loan term in months", "Moderate", "Confirm the loan term and correct the inputs that differ.", "loan_term_months"),
    ("AUD-BORROWERS", "Number of borrowers", "Moderate", "Confirm the number of borrowers and correct the inputs that differ.", "borrower_count"),
    ("AUD-DECISION", "Credit decision", "High", "Confirm the credit decision and correct the inputs that differ.", "credit_decision"),
)
# The farmer status (AUD-F05). The field paths are the ones of `related_facts.farmer_status` in pack/audit-policy.yaml. A test compares both.
ELIG_FARMER_FIELDS = ("elig_case.owns_agricultural_land", "elig_case.produces_agricultural_products")
ELIG_AQUATIC_FIELDS = ("elig_case.produces_or_harvests_aquatic_products", "elig_case.aquatic_for_economic_gain", "elig_case.aquatic_in_open_waters_uncontrolled")
HVCRE_FARMER_FIELD = "hvcre_case.property.bona_fide_farmer"
YBS_PRODUCER_FIELD = "is_agricultural_producer"           # of each subject of ybs_case.subjects whose id is in ybs_case.primary_obligor_ids
YBS_OBLIGOR_FIELD = "ybs_case.primary_obligor_ids"
YBS_SUBJECT_FIELD = "ybs_case.subjects." + YBS_PRODUCER_FIELD
ELIG_BORROWER_TYPE = "elig_case.borrower_type"
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# The Regulation Z coverage statements and the electronic delivery facts (AUD-F05). The field paths are the ones of
# `related_facts.regulation_z_coverage`, `electronic_delivery_trid` and `electronic_delivery_respa` in pack/audit-policy.yaml. A test compares both.
MLA_REGZ_FIELD = "mla_case.regulation_z_exempt_or_not_subject"      # true: not subject
HMDA_REGZ_FIELD = "hmda_case.subject_to_reg_z"                       # true: subject
REGZ_CLASSIFICATION_FIELDS = ("trid_result.classification", "atr_result.classification", "hpml_result.classification")
TRID_DISCLOSURE_FIELDS = ("trid_case.loan_estimate", "trid_case.closing_disclosure", "trid_case.corrected_closing_disclosures",
                          "trid_case.revised_closing_disclosure")
ESIGN_USED_FIELD = "esign_case.electronic_record_used"
ESIGN_CONSUMER_FIELDS = ("esign_case.consumers", "esign_case.consent", "esign_case.withdrawal")
CONSENT_GIVEN, CONSENT_DATE = "consent.given", "consent.date"
WITHDRAWN, WITHDRAWAL_EFFECTIVE, WITHDRAWAL_RECEIVED = "withdrawal.withdrew", "withdrawal.effective_date", "withdrawal.received_date"
RESPA_ELECTRONIC_FIELD = "respa_case.affiliated_business.disclosure.electronic"
RESPA_ELECTRONIC_CONSENT_FIELD = "respa_case.affiliated_business.disclosure.electronic_consent_recorded"
RESPA_COUNSELING_METHOD_FIELD = "respa_case.counseling_list.delivery_method"
RESPA_COUNSELING_CONSENT_FIELD = "respa_case.counseling_list.electronic_consent_recorded"
# The related facts of AUD-MARITAL, AUD-ESCROW, AUD-NATURAL-PERSON, AUD-OPEN-DAYS and AUD-LENDER-KIND (AUD-F05). The field paths are the ones of
# `related_facts` in pack/audit-policy.yaml. A test compares both lists, and compares each path with the schema of its regime.
MARITAL_PAIRS = (("ecoa_case.marital_status_inquiry.community_property", "vmi_case.community_property"),
                 ("ecoa_case.marital_status_inquiry.credit_type", "vmi_case.individual_unsecured"))
ECOA_CREDIT_TYPES = {"individual_unsecured": True, "other": False}
RESPA_ESCROW_FIELD = "respa_case.escrow.account_established"
ESCROW_OTHER_FIELDS = ("fzd_case.escrow.escrowed", "hpml_case.escrow_established_before_consummation")
NATURAL_PERSON_FIELDS = ("atr_case.borrower_is_natural_person", "mla_case.borrower_is_natural_person", "trid_case.consumer_natural_person")
# (TRID field, HPML field, the field is required). The HPML schema has no creditor_closed_dates, so that pair is compared only when both cases record it.
OPEN_DAYS_PAIRS = (("trid_case.creditor_open_days", "hpml_case.creditor_open_days", True),
                   ("trid_case.creditor_closed_dates", "hpml_case.creditor_closed_dates", False))
LENDER_KIND_FIELDS = ("brr_case.lender_kind", "elig_case.lender_kind", "llim_case.lender_kind", "terr_case.lender_kind", "cev_case.lender_is_system_institution")


def _evaluation_date(value: Any) -> date | None:
    """The review date of the loan file, only when it is a calendar date in the form YYYY-MM-DD. Never a date of a case."""
    if not isinstance(value, str) or not _ISO_DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _pack() -> Pack:
    return load_pack("auditor", PACK_DIR, ("thresholds", "authorities"))


def validate_auditor_rule_pack() -> None:
    _pack()


def validate_auditor_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "auditor decision record")


def _get(cases: dict[str, Any], name: str, *path: str) -> Any:
    value: Any = cases.get(name)
    for key in path:
        value = value.get(key) if isinstance(value, dict) else None
    return value


def _lar_has(lar: dict[str, Any], item: str) -> bool:
    """Does the HMDA LAR carry this monitoring item (ethnicity / race / sex inside the applicant block, age on its own)?"""
    if item == "age":
        return lar.get("age") not in (None, "", [])
    applicant = lar.get("applicant")
    return isinstance(applicant, dict) and applicant.get(item) not in (None, "", [])


def _equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):          # bool is an int subclass; never compare it as a number
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return Decimal(str(a)) == Decimal(str(b))
    return a == b


class _Findings:
    def __init__(self) -> None:
        self.rules: list[dict[str, Any]] = []
        self.cross: list[dict[str, Any]] = []
        self.not_run: list[dict[str, Any]] = []        # each check that did not run, with the values that it lacked

    def check(self, rule_id: str, ok: bool | None, message: str, *, agents: list[str], severity: str, root_cause: str, action: str) -> None:
        """ok True: consistent; False: conflict (finding); None: not enough data to compare (silent, no rule)."""
        if ok is None:
            return
        self.rules.append(rule(rule_id, "satisfied" if ok else "not_satisfied", "institution_policy", message))
        if not ok:
            self.cross.append({"id": rule_id, "root_cause": root_cause, "affected_agents": sorted(agents), "impact_summary": message, "severity": severity, "recommended_action": action})


def _say(value: Any) -> str:
    """One recorded value in words: no Python value and no internal name."""
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value).replace("_", " ")


def _who(names: list[str]) -> str:
    """The regimes of one value: the names, or the count when there are more than three."""
    names = list(dict.fromkeys(names))
    return ", ".join(names) if len(names) <= 3 else f"{len(names)} cases"


def _compare(f: _Findings, rule_id: str, label: str, values: dict[str, Any], agents: dict[str, str], severity: str, action: str,
             shown: dict[str, str] | None = None) -> None:
    """`shown` gives the words of a key whose compared value is derived, so that the message shows the recorded value."""
    present = {k: v for k, v in values.items() if v is not None}
    if len(present) < 2:
        f.not_run.append({"check": rule_id, "values_lacked": [k for k, v in values.items() if v is None]})
        return
    first = next(iter(present.values()))
    ok = all(_equal(first, v) for v in present.values())
    groups: list[tuple[Any, list[str], str]] = []
    for k, v in present.items():
        name = agents[k].upper() if k in agents else k.replace("_", " ")
        for seen, names, _ in groups:
            if _equal(seen, v):
                names.append(name)
                break
        else:
            groups.append((v, [name], (shown or {}).get(k, _say(v))))
    if ok:
        message = f"{label} agrees across {_who(groups[0][1])}: {_say(first)}."
    else:
        message = f"{label} differs: " + "; ".join(f"{_who(names)} record {text}" for _, names, text in groups) + "."
        if len(message.split()) > 30:         # a long list of the cases: write the verb once, so that the finding line stays inside its limit
            message = f"{label} differs: " + "; ".join(f"{_who(names)}: {text}" for _, names, text in groups) + "."
    f.check(rule_id, ok, message, agents=sorted({agents[k] for k in present if k in agents}),
            severity=severity, root_cause=f"{label} is recorded differently in different regimes' inputs", action=action)


def _fact_value(cases: dict[str, Any], path: str) -> Any:
    """The value of one field path of the table of shared facts. A path with a condition gives its value only when the condition is true."""
    value = _get(cases, *path.split("."))
    if path == "brr_case.approved_amount" and _get(cases, "brr_case", "decision") != "approved":
        return None
    if path == "llim_case.new_amount" and not (isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0):
        return None
    if path == "hmda_case.action_taken_date" and _get(cases, "hmda_case", "action_taken") != "originated":
        return None
    return value if isinstance(value, (str, int, float, bool)) else None


def _compare_fields(f: _Findings, cases: dict[str, Any], rule_id: str, label: str, paths: tuple[str, ...], severity: str, action: str) -> None:
    values = {path: _fact_value(cases, path) for path in paths}
    _compare(f, rule_id, label, values, {path: path.split("_case.")[0] for path in paths}, severity, action)


def _compare_scoped(f: _Findings, cases: dict[str, Any], evidence: list[dict[str, Any]], active: bool,
                    rule_id: str, label: str, paths: tuple[str, ...], severity: str, action: str) -> None:
    """Compare only explicit, unambiguous identity matches in the dated review policy."""
    values = {p: _fact_value(cases, p) for p in paths}
    present = {p: v for p, v in values.items() if v is not None}
    keys = ("subject_ref", "request_ref", "source_type", "source_ref", "source_version", "effective_at", "recorded_at", "event", "purpose", "meaning", "unit")
    groups: dict[tuple[str, ...], dict[str, Any]] = {}
    skipped = []
    for path, value in present.items():
        domain, field = path.split("_case.", 1)
        matches = [e for e in evidence if e["domain"] == domain and e["field"] == "/" + field.replace(".", "/")]
        if not active or len(matches) != 1 or matches[0]["meaning"] == "other" or matches[0]["event"] == "other":
            skipped.append(path)
            continue
        identity = tuple(matches[0][k] for k in keys)
        groups.setdefault(identity, {})[path] = value
    comparable = [g for g in groups.values() if len(g) >= 2]
    if skipped or len(groups) > 1 or not comparable:
        reason = "comparison policy unavailable" if not active else "missing, ambiguous, or different scoped evidence"
        f.not_run.append({"check": rule_id, "values_lacked": [reason, *skipped]})
    if comparable:
        # A conflict in any identity group takes precedence over a matching group.
        selected = next((g for g in comparable if any(not _equal(next(iter(g.values())), v) for v in g.values())), comparable[0])
        _compare(f, rule_id, label, selected, {p: p.split("_case.")[0] for p in selected}, severity, action)


def _number(value: Any) -> Any:
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def _statement(fact: str, path: str, value: Any) -> Any:
    """What one value says about a coverage fact, by the table of values that agree in the pack policy file. None: it gives no statement."""
    if fact in ("dwelling_units", "loan_term_months"):
        return _number(value)
    if fact == "purpose":
        if isinstance(value, bool):
            return (_CONSUMER if value else _NOT_CONSUMER) if path.endswith(".consumer_purpose") else None
        return _PURPOSE_WORDS.get(value) if isinstance(value, str) and not path.endswith(".consumer_purpose") else None
    if fact == "lien_position":
        words = {"first_lien": "first", "subordinate_lien": "subordinate"} if path.startswith("hmda_case.") else {"first": "first", "subordinate": "subordinate"}
        return words.get(value) if isinstance(value, str) else None
    if fact == "secured_by_dwelling":
        if not isinstance(value, bool):
            return None
        return "secured by a dwelling" if value else (None if path.startswith("hpml_case.") else "not secured by a dwelling")
    if fact == "closed_end":
        if isinstance(value, bool):
            return "closed-end" if value else "open-end"
        return {"closed_end": "closed-end", "open_end": "open-end"}.get(value) if isinstance(value, str) else None
    if fact == "borrower_count":
        if isinstance(value, list):
            count: Any = len(value)
        elif isinstance(value, bool):
            return _MANY if value else _ONE
        else:
            count = _number(value)
        return None if count is None or count < 1 else (_ONE if count == 1 else _MANY)
    if fact == "credit_decision":
        return _DECISION_GROUPS.get(value) if isinstance(value, str) else None
    if fact.startswith("coverage_flags") or fact == "higher_priced_mortgage_loan":
        if path.endswith("_result.classification"):
            yes, no = ("HPML", "Not HPML") if fact == "higher_priced_mortgage_loan" else ("Covered", "Not Covered")
            return True if value == yes else (False if value == no else None)
        return value if isinstance(value, bool) else None
    return None


def _coverage_value(cases: dict[str, Any], results: dict[str, Any], path: str) -> Any:
    if path.endswith("_result.classification"):
        return (results.get(path.partition("_result.")[0]) or {}).get("classification")
    return _get(cases, *path.split("."))


def _agent_of(path: str) -> str:
    return path.partition(".")[0].removesuffix("_case").removesuffix("_result")


def _compare_coverage(f: _Findings, cases: dict[str, Any], results: dict[str, Any], rule_id: str, label: str, fact: str, severity: str, action: str) -> None:
    paths = COVERAGE_FACTS[fact]
    values = {p: _statement(fact, p, _coverage_value(cases, results, p)) for p in paths}
    _compare(f, rule_id, label, values, {p: _agent_of(p) for p in paths}, severity, action)


def _flag(cases: dict[str, Any], path: str) -> bool | None:
    value = _get(cases, *path.split("."))
    return value if isinstance(value, bool) else None


def _elig_farmer(cases: dict[str, Any]) -> tuple[bool | None, list[str]]:
    """(the ELIG farmer status, the facts that it lacks). The status is None when it is not recorded."""
    flags = {path: _flag(cases, path) for path in (*ELIG_FARMER_FIELDS, *ELIG_AQUATIC_FIELDS)}
    if any(flags[p] for p in ELIG_FARMER_FIELDS) or all(flags[p] for p in ELIG_AQUATIC_FIELDS):
        return True, []
    if all(flags[p] is False for p in ELIG_FARMER_FIELDS) and any(flags[p] is False for p in ELIG_AQUATIC_FIELDS):
        return False, []
    return None, [p for p, v in flags.items() if v is None]


def _ybs_farmer(cases: dict[str, Any]) -> tuple[bool | None, list[str]]:
    """(the YBS producer status of the primary obligors, the facts that it lacks)."""
    ids, subjects = _get(cases, "ybs_case", "primary_obligor_ids"), _get(cases, "ybs_case", "subjects")
    if not isinstance(ids, list) or not ids or not isinstance(subjects, list):
        return None, [YBS_OBLIGOR_FIELD if not isinstance(ids, list) or not ids else YBS_SUBJECT_FIELD]
    flags = [s.get(YBS_PRODUCER_FIELD) for s in subjects if isinstance(s, dict) and s.get("id") in ids]
    flags = [v if isinstance(v, bool) else None for v in flags]
    if any(v is True for v in flags):
        return True, []
    if flags and all(v is False for v in flags):
        return False, []
    return None, [YBS_SUBJECT_FIELD]


def _farmer_check(f: _Findings, rule_id: str, other: str, other_field: str, elig: tuple[bool | None, list[str]], theirs: tuple[bool | None, list[str]]) -> None:
    """Compare two farmer statuses. A status that is not recorded gives no rule result, and the check is listed as not run."""
    lacked = [*elig[1], *theirs[1]]
    if elig[0] is None or theirs[0] is None:
        f.not_run.append({"check": rule_id, "values_lacked": lacked})
        return
    word = {True: "yes", False: "no"}
    ok = elig[0] is theirs[0]
    f.check(rule_id, ok, f"Farmer status {'agrees' if ok else 'differs'}: ELIG records {word[elig[0]]}; {other.upper()} records {word[theirs[0]]}.",
            agents=["elig", other], severity="Moderate", root_cause="The farmer status is recorded differently in different regimes' inputs",
            action="Confirm the farmer status of the borrower and correct the inputs that differ.")


def _farmer_checks(f: _Findings, cases: dict[str, Any]) -> None:
    elig = _elig_farmer(cases)
    _farmer_check(f, "AUD-FARMER-HVCRE", "hvcre", HVCRE_FARMER_FIELD, elig,
                  (_flag(cases, HVCRE_FARMER_FIELD), [] if _flag(cases, HVCRE_FARMER_FIELD) is not None else [HVCRE_FARMER_FIELD]))
    borrower = _get(cases, "elig_case", "borrower_type")
    if borrower == "individual":
        _farmer_check(f, "AUD-FARMER-YBS", "ybs", YBS_SUBJECT_FIELD, elig, _ybs_farmer(cases))
    elif borrower != "legal_entity":                  # a legal entity is out of the scope of the check; a borrower type that is not recorded is a fact that is lacking
        f.not_run.append({"check": "AUD-FARMER-YBS", "values_lacked": [ELIG_BORROWER_TYPE]})


@lru_cache(maxsize=None)
def _covered_classifications() -> frozenset[str]:
    """The classifications that say subject to Regulation Z, as the pack policy file lists them. A classification that is not in the list gives no statement."""
    policy = load_yaml(PACK_DIR / "audit-policy.yaml")
    return frozenset(policy["related_facts"]["regulation_z_coverage"]["covered_classifications"])


def _regz_check(f: _Findings, cases: dict[str, Any], results: dict[str, Any]) -> None:
    """AUD-REGZ-COVERAGE. A statement is True for subject and False for not subject. Two classifications alone give no rule result."""
    statements: dict[str, bool] = {}
    lacked: list[str] = []
    mla, hmda = _flag(cases, MLA_REGZ_FIELD), _flag(cases, HMDA_REGZ_FIELD)
    for path, statement in ((MLA_REGZ_FIELD, None if mla is None else not mla), (HMDA_REGZ_FIELD, hmda)):
        if statement is None:
            lacked.append(path)
        else:
            statements[path] = statement
    case_facts = len(statements)
    for path in REGZ_CLASSIFICATION_FIELDS:
        classification = (results.get(path.partition(".")[0].removesuffix("_result")) or {}).get("classification")
        if classification in _covered_classifications():
            statements[f"{path} ({classification})"] = True
        else:
            lacked.append(path)
    if case_facts == 0 or len(statements) < 2:
        f.not_run.append({"check": "AUD-REGZ-COVERAGE", "values_lacked": lacked})
        return
    ok = len(set(statements.values())) == 1
    said = {True: [], False: []}
    for path, value in statements.items():
        said[value].append(_agent_of(path).upper())
    if ok:
        message = f"Regulation Z coverage agrees across {_who(next(n for n in said.values() if n))}: {'subject' if True in statements.values() else 'not subject'}."
    else:
        message = f"Regulation Z coverage differs: {_who(said[True])} say subject; {_who(said[False])} say not subject."
    f.check("AUD-REGZ-COVERAGE", ok, message,
            agents=[_agent_of(path) for path in statements], severity="High",
            root_cause="The coverage of Regulation Z is recorded differently in different regimes' inputs",
            action="Confirm the coverage of Regulation Z and correct the inputs that differ.")


def _marital_check(f: _Findings, cases: dict[str, Any]) -> None:
    """AUD-MARITAL. A pair with a value that is not recorded is not compared. With no compared pair the check is listed as not run."""
    compared, differing, lacked = [], [], []
    for ecoa_path, vmi_path in MARITAL_PAIRS:
        ecoa, vmi = _get(cases, *ecoa_path.split(".")), _get(cases, *vmi_path.split("."))
        if ecoa_path.endswith(".credit_type"):
            ecoa = ECOA_CREDIT_TYPES.get(ecoa) if isinstance(ecoa, str) else None
        ecoa, vmi = (ecoa if isinstance(ecoa, bool) else None), (vmi if isinstance(vmi, bool) else None)
        lacked += [p for p, v in ((ecoa_path, ecoa), (vmi_path, vmi)) if v is None]
        if ecoa is None or vmi is None:
            continue
        fact = "individual unsecured credit" if ecoa_path.endswith(".credit_type") else "community property"
        compared.append(f"{fact} {_say(ecoa)}" if ecoa is vmi else f"{fact} {_say(ecoa)} in ECOA, {_say(vmi)} in VMI")
        if ecoa is not vmi:
            differing.append(compared[-1])
    if not compared:
        f.not_run.append({"check": "AUD-MARITAL", "values_lacked": lacked})
        return
    ok = not differing
    f.check("AUD-MARITAL", ok, (f"ECOA and VMI agree: {'; '.join(compared)}." if ok
                                else f"ECOA and VMI differ: {'; '.join(differing)}."),
            agents=["ecoa", "vmi"], severity="Moderate", root_cause="The community property state and the credit type are recorded differently in different regimes' inputs",
            action="Confirm the community property state and the credit type, and correct the inputs that differ.")


def _escrow_check(f: _Findings, cases: dict[str, Any]) -> None:
    """AUD-ESCROW. Only RESPA false with an escrow elsewhere gives not_satisfied, and RESPA true with an escrow elsewhere gives satisfied."""
    respa = _flag(cases, RESPA_ESCROW_FIELD)
    others = {path: _flag(cases, path) for path in ESCROW_OTHER_FIELDS}
    established = [path for path, v in others.items() if v is True]
    if respa is True and not established:
        return                  # no other case records an escrow: no rule result and no entry
    if respa is None or not established:
        f.not_run.append({"check": "AUD-ESCROW", "values_lacked": [p for p, v in {RESPA_ESCROW_FIELD: respa, **others}.items() if v is None]})
        return
    ok = respa is True
    names = ", ".join(_agent_of(p).upper() for p in established)
    f.check("AUD-ESCROW", ok, (f"Escrow account agrees: RESPA records an escrow account, and so does {names}." if ok
                               else f"Escrow account differs: RESPA records no escrow account, and {names} records one."),
            agents=["respa", *(_agent_of(p) for p in established)], severity="Moderate",
            root_cause="The escrow account is recorded differently in different regimes' inputs",
            action="Confirm the escrow account and correct the inputs that differ.")


def _day_set(cases: dict[str, Any], path: str) -> frozenset[str] | None:
    value = _get(cases, *path.split("."))
    return frozenset(value) if isinstance(value, list) and all(isinstance(v, str) for v in value) else None


def _open_days_check(f: _Findings, cases: dict[str, Any]) -> None:
    """AUD-OPEN-DAYS. Each pair of sets is compared when both cases record it. With no compared pair the check is listed as not run."""
    compared, differing, lacked = [], [], []
    for trid_path, hpml_path, required in OPEN_DAYS_PAIRS:
        trid, hpml = _day_set(cases, trid_path), _day_set(cases, hpml_path)
        if trid is None or hpml is None:
            if required:
                lacked += [p for p, v in ((trid_path, trid), (hpml_path, hpml)) if v is None]
            continue
        fact = "days when the creditor is open" if trid_path.endswith("open_days") else "dates when the creditor is closed"
        compared.append(fact)
        if trid != hpml:
            differing.append(f"{fact} {', '.join(sorted(trid)) or 'none'} in TRID, {', '.join(sorted(hpml)) or 'none'} in HPML")
    if not compared:
        f.not_run.append({"check": "AUD-OPEN-DAYS", "values_lacked": lacked})
        return
    ok = not differing
    f.check("AUD-OPEN-DAYS", ok, (f"TRID and HPML record the same {' and '.join(compared)}." if ok
                                  else f"TRID and HPML differ: {'; '.join(differing)}."),
            agents=["trid", "hpml"], severity="Low", root_cause="The days on which the creditor is open are recorded differently in different regimes' inputs",
            action="Confirm the days on which the creditor is open and the dates on which it was closed, and correct the inputs that differ.")


@lru_cache(maxsize=None)
def _lender_table() -> dict[str, dict[str, frozenset[str]]]:
    """The table of lender classes of the pack policy file: for each field, the classes that each value can mean."""
    policy = load_yaml(PACK_DIR / "audit-policy.yaml")["related_facts"]["lender_kind"]
    return {path: {str(value): frozenset(classes) for value, classes in policy[path].items()} for path in LENDER_KIND_FIELDS}


def _lender_check(f: _Findings, cases: dict[str, Any]) -> None:
    """AUD-LENDER-KIND. A value that is not recorded, or that is in no row of the table, gives no statement."""
    statements: dict[str, frozenset[str]] = {}
    shown: dict[str, Any] = {}
    for path, rows in _lender_table().items():
        value = _get(cases, *path.split("."))
        key = str(value).lower() if isinstance(value, bool) else value
        if isinstance(key, str) and key in rows:
            statements[path], shown[path] = rows[key], value
    if len(statements) < 2:
        f.not_run.append({"check": "AUD-LENDER-KIND", "values_lacked": [p for p in LENDER_KIND_FIELDS if p not in statements]})
        return
    items = list(statements.items())
    apart = [(a, b) for i, (a, x) in enumerate(items) for b, y in items[i + 1:] if not x & y]
    ok = not apart
    detail = ", ".join(f"{_agent_of(p).upper()} {_say(v)}" for p, v in shown.items())
    f.check("AUD-LENDER-KIND", ok, f"Lender kind {'agrees' if ok else 'differs'}: {detail}.",
            agents=[_agent_of(p) for p in (statements if ok else {x for pair in apart for x in pair})], severity="Moderate",
            root_cause="The kind of lender is recorded differently in different regimes' inputs",
            action="Confirm the kind of lender and correct the inputs that differ.")


def _text(value: Any) -> Any:
    return value if isinstance(value, str) else None


def _consumers(cases: dict[str, Any]) -> list[dict[str, Any]]:
    """The E-Sign consumers: each entry of `esign_case.consumers`, or the single consent and withdrawal objects as one consumer."""
    listed = _get(cases, "esign_case", "consumers")
    if isinstance(listed, list):
        return [c for c in listed if isinstance(c, dict)]
    consent, withdrawal = _get(cases, "esign_case", "consent"), _get(cases, "esign_case", "withdrawal")
    return [{"consent": consent, "withdrawal": withdrawal}] if isinstance(consent, dict) or isinstance(withdrawal, dict) else []


def _consent_given(consumer: dict[str, Any]) -> bool | None:
    given = (consumer.get("consent") or {}).get("given") if isinstance(consumer.get("consent"), dict) else None
    return given if isinstance(given, bool) else None


def _consent_state(consumer: dict[str, Any], first: date) -> tuple[str, list[str]]:
    """(counts, fails or unknown, the facts that it lacks) of one consumer against the first electronic delivery date."""
    given = _consent_given(consumer)
    if given is False:
        return "fails", []
    if given is None:
        return "unknown", ["esign_case." + CONSENT_GIVEN]
    consent_date = _evaluation_date((consumer.get("consent") or {}).get("date"))
    if consent_date is None:
        return "unknown", ["esign_case." + CONSENT_DATE]
    if consent_date > first:
        return "fails", []
    withdrawal = consumer.get("withdrawal") if isinstance(consumer.get("withdrawal"), dict) else {}
    withdrew = withdrawal.get("withdrew")
    if withdrew is False:
        return "counts", []
    if not isinstance(withdrew, bool):
        return "unknown", ["esign_case." + WITHDRAWN]
    effective, received = _evaluation_date(withdrawal.get("effective_date")), _evaluation_date(withdrawal.get("received_date"))
    when = effective or received
    if when is None:
        return "unknown", ["esign_case." + WITHDRAWAL_EFFECTIVE]
    return ("fails", []) if when < first else ("counts", [])


def _first_electronic_delivery(cases: dict[str, Any]) -> tuple[bool, date | None, list[str]]:
    """(the check runs, the first electronic delivery date, the facts that it lacks). A bad date is not recorded."""
    found: list[tuple[str, Any]] = []
    for path in TRID_DISCLOSURE_FIELDS:
        value = _get(cases, *path.split("."))
        found.extend((path, v) for v in (value if isinstance(value, list) else [value]))
    electronic = [(path, d) for path, d in found if isinstance(d, dict) and d.get("delivery_method") == "electronic"]
    if not electronic:
        return False, None, []
    dates = [_evaluation_date(d.get("delivery_date")) for _, d in electronic]
    lacked = sorted({path + ".delivery_date" for (path, _), when in zip(electronic, dates) if when is None})
    return True, (None if lacked else min(d for d in dates if d)), lacked


def _esign_trid_check(f: _Findings, cases: dict[str, Any]) -> None:
    """AUD-ESIGN-TRID. It runs only when a TRID disclosure has the delivery method electronic."""
    runs, first, lacked = _first_electronic_delivery(cases)
    if not runs:
        return
    used = _flag(cases, ESIGN_USED_FIELD)
    if first is None:
        f.not_run.append({"check": "AUD-ESIGN-TRID", "values_lacked": lacked})
        return
    states = [_consent_state(c, first) for c in _consumers(cases)]
    counts = any(s == "counts" for s, _ in states)
    all_fail = bool(states) and all(s == "fails" for s, _ in states)
    if used is False:
        reason = "the E-Sign case records no electronic record"
    elif all_fail:
        reason = "no consent of the E-Sign case counts"
    elif used is True and counts:
        reason = ""
    else:
        missing = [] if used is not None else [ESIGN_USED_FIELD]
        missing += [p for s, ps in states if s == "unknown" for p in ps] if not counts else []
        f.not_run.append({"check": "AUD-ESIGN-TRID", "values_lacked": missing or list(ESIGN_CONSUMER_FIELDS)})
        return
    ok = not reason
    f.check("AUD-ESIGN-TRID", ok, (f"The E-Sign case records an electronic record and a consent that counts at the first electronic delivery on {first.isoformat()}." if ok
                                   else f"The TRID case first delivers electronically on {first.isoformat()}, and {reason}."),
            agents=["esign", "trid"], severity="High", root_cause="The consent to electronic delivery is recorded differently in different regimes' inputs",
            action="Confirm the electronic delivery and the consent, and correct the inputs that differ.")


def _respa_consent(cases: dict[str, Any]) -> tuple[bool | None, list[str]]:
    """(the RESPA consent fact, the electronic disclosures that have no recorded consent). Only a field of an electronic disclosure counts."""
    parts = []
    if _flag(cases, RESPA_ELECTRONIC_FIELD) is True:
        parts.append((RESPA_ELECTRONIC_CONSENT_FIELD, _flag(cases, RESPA_ELECTRONIC_CONSENT_FIELD)))
    if _get(cases, "respa_case", "counseling_list", "delivery_method") == "electronic":
        parts.append((RESPA_COUNSELING_CONSENT_FIELD, _flag(cases, RESPA_COUNSELING_CONSENT_FIELD)))
    values = [v for _, v in parts]
    lacked = [p for p, v in parts if v is None]
    if False in values:
        return False, lacked
    return (True if True in values else None), lacked


def _esign_respa_check(f: _Findings, cases: dict[str, Any]) -> None:
    """AUD-ESIGN-RESPA. It runs only when the RESPA case records an electronic disclosure."""
    if not (_flag(cases, RESPA_ELECTRONIC_FIELD) is True or _get(cases, "respa_case", "counseling_list", "delivery_method") == "electronic"):
        return
    used, (respa, respa_lacked) = _flag(cases, ESIGN_USED_FIELD), _respa_consent(cases)
    given = [_consent_given(c) for c in _consumers(cases)]
    esign = True if True in given else (False if given and all(g is False for g in given) else None)
    if used is False:
        reason = "the E-Sign case records no electronic record"
    elif respa is not None and esign is not None and respa is not esign:
        reason = f"the RESPA case records the consent as {'given' if respa else 'not given'} and the E-Sign case as {'given' if esign else 'not given'}"
    elif used is True and respa is not None and esign is not None:
        reason = ""
    else:
        missing = [] if used is not None else [ESIGN_USED_FIELD]
        missing += respa_lacked if respa is None else []
        missing += ["esign_case." + CONSENT_GIVEN] if esign is None else []
        f.not_run.append({"check": "AUD-ESIGN-RESPA", "values_lacked": missing or [RESPA_ELECTRONIC_CONSENT_FIELD]})
        return
    ok = not reason
    f.check("AUD-ESIGN-RESPA", ok, ("The RESPA case and the E-Sign case record the same consent to electronic delivery." if ok
                                    else f"The RESPA case records an electronic disclosure, and {reason}."),
            agents=["esign", "respa"], severity="Moderate", root_cause="The consent to electronic delivery is recorded differently in different regimes' inputs",
            action="Confirm the electronic delivery and the consent, and correct the inputs that differ.")


@lru_cache(maxsize=None)
def _pack_of(key: str) -> tuple[frozenset[str], dict[str, Any]]:
    """(the source hashes that the rule pack of a domain record lists, its authority table). Empty for no regime."""
    if key not in regimes.keys():                      # the key comes from the case; never make a path from other text
        return frozenset(), {}
    manifest = load_yaml(REPO_ROOT / "compliance_mcp" / key / "pack" / "manifest.yaml")
    return frozenset(source["sha256"] for source in manifest["sources"]), authority.table(key)


def _authority_conditions(key: str, result: dict[str, Any]) -> list[str]:
    """The conditions of AUD-AUTHORITY that are true for one domain record. The text has no citation, so that the
    narrative of the auditor can repeat it."""
    found: list[str] = []
    authorities = result.get("authorities") or []
    held = {a.get("id") for a in authorities}
    # The assembled result of an agent does not link a rule result to its authority IDs. Code derives the IDs with the
    # table of the pack and requires one of them in the record. The rules of a subject are in the same list.
    regulatory = [{"rule_id": str(x["rule_id"])} for x in result.get("rules", []) if x.get("basis") != "institution_policy"]
    listed, table = _pack_of(key)
    authority.attach({"rule_results": regulatory}, table)
    without = sorted({x["rule_id"] for x in regulatory if not held.intersection(x["authority"])})
    if without:
        found.append(f"{len(without)} regulatory rule results have no authority in the record ({', '.join(without[:3])}{' and more' if len(without) > 3 else ''})")
    hashes = result.get("source_hashes") or []              # each different source hash of the authorities, one time
    if (authorities and not hashes) or any(h not in listed for h in hashes):
        found.append("an authority names a source hash that the rule pack does not list")
    known = {entry["id"] for entries in table.values() for entry in entries["authority"]}
    unknown = sorted({str(a.get("id")) for a in authorities if a.get("id") not in known})      # the ID is compared, not the cite
    if unknown:
        found.append(f"an authority has an ID that the authority table of the pack does not have ({', '.join(unknown)})")
    summary = result.get("narrative") or {}
    parts = [summary.get(k) for k in ("reasoning", "examiner_narrative", "status_change_narrative")]
    parts += summary.get("data_gaps_followups") or []
    wording = {"rule_results": result.get("rules", []), "missing_facts": result.get("missing_facts", []),
               "validation_errors": [{"reason": reason} for reason in result.get("validation_reasons", [])]}
    # The same test that the runner uses: verbatim copies of code wording are not judged.
    own = narrative._without_code_wording("\n".join(str(p) for p in parts if p), wording)
    # An authority with no `cite` names no paragraph, so a citation of its paragraph is flagged.
    if narrative.citation_violations(own, narrative.record_citations([a for a in authorities if a.get("cite")])):
        found.append("the narrative cites a paragraph that the record lacks")
    return found


def _authority_check(f: _Findings, results: dict[str, Any]) -> None:
    domains = {key: r for key, r in sorted(results.items()) if key not in ("auditor", "narrative")}
    if not domains:
        return
    bad = {key: found for key, r in domains.items() if (found := _authority_conditions(key, r))}
    if bad:
        first = next(iter(bad))
        more = f" {len(bad) - 1} more records are outside their authorities." if len(bad) > 1 else ""
        message = f"Record outside its authorities, {first}: {'; '.join(bad[first])}.{more}"
    else:
        message = "Each domain record stays inside its authorities."
    f.check("AUD-AUTHORITY", not bad, message, agents=list(bad), severity="High",
            root_cause="A domain record or its narrative relies on text that is not an authority of the record",
            action="Run the named agent again with the current rule pack and correct its record or narrative.")


def _missing_paths(key: str, field: Any) -> list[str]:
    """The full field paths of one missing fact of an agent result. `apr/apor` gives each field. A field has the prefix of the case of its agent."""
    prefix = f"{key}_case."
    paths = []
    for part in str(field or "").split("/"):
        part = part.strip()
        if part:
            paths.append(part if part.startswith(prefix) else prefix + part)
    return paths


def _shared_gaps(results: dict[str, Any]) -> dict[str, set[str]]:
    """The shared facts of the table that two or more agent results miss, each with the agents. The last part of a field name does not decide."""
    fact_of = {path: fact for table in (SHARED_FACTS, COVERAGE_FACTS) for fact, paths in table.items() for path in paths if not path.endswith("_result.classification")}
    seen: dict[str, set[str]] = {}
    for key, r in results.items():
        for m in r.get("missing_facts", []):
            for path in _missing_paths(key, m.get("field") if isinstance(m, dict) else None):
                if path in fact_of:
                    seen.setdefault(fact_of[path], set()).add(key)
    return {fact: agents for fact, agents in seen.items() if len(agents) >= 2}


def _cross_checks(results: dict[str, Any], cases: dict[str, Any], t: dict[str, Any], loan_case_id: Any = None) -> _Findings:
    f = _Findings()
    hmda_rs = _get(cases, "hmda_case", "reported_rate_spread")
    hpml_spread = (results.get("hpml", {}).get("evaluation") or {}).get("spread")
    if hmda_rs is not None and hpml_spread is not None:
        ok = _equal(Decimal(str(hmda_rs)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP), Decimal(str(hpml_spread)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
        f.check("AUD-RATE-SPREAD", ok, f"The HMDA rate spread {'agrees' if ok else 'differs'}: HMDA reports {hmda_rs}, and HPML computes {hpml_spread} from the APR and the APOR.",
                agents=["hmda", "hpml"], severity="High", root_cause="The rate spread is recorded differently in different regimes' inputs",
                action="Correct the reported rate spread or the APR or APOR input that differs.")
    for fact, rule_id, label, severity, action in SHARED_COMPARISONS:
        _compare_fields(f, cases, rule_id, label, SHARED_FACTS[fact], severity, action)
    _compare_coverage(f, cases, results, "AUD-HPML-FLAG", "ATR flag for a higher-priced mortgage loan and the HPML classification", "higher_priced_mortgage_loan", "High",
                      "Confirm the higher-priced mortgage loan status and correct the input or the HPML result that differs.")
    for rule_id, label, severity, action, fact in COVERAGE_COMPARISONS:
        _compare_coverage(f, cases, results, rule_id, label, fact, severity, action)
    for rule_id, label, fact in (("AUD-COVERAGE-FLAGS-TRID", "HMDA flag subject_to_1026_19f and the TRID classification", "coverage_flags_trid"),
                                 ("AUD-COVERAGE-FLAGS-ATR", "HMDA flag subject_to_1026_43c and the ATR classification", "coverage_flags_atr")):
        _compare_coverage(f, cases, results, rule_id, label, fact, "High", "Confirm the coverage of the regime and correct the flag or the input that differs.")
    _farmer_checks(f, cases)
    _regz_check(f, cases, results)
    _esign_trid_check(f, cases)
    _esign_respa_check(f, cases)
    _marital_check(f, cases)
    _escrow_check(f, cases)
    _compare_fields(f, cases, "AUD-NATURAL-PERSON", "Natural-person status", NATURAL_PERSON_FIELDS, "Moderate",
                    "Confirm whether the borrower is a natural person and correct the inputs that differ.")
    _open_days_check(f, cases)
    _lender_check(f, cases)
    ids = {name: _get(cases, name, "case_id") for name in cases}
    ids["loan_file"] = loan_case_id          # the case ID of the loan file is one of the compared values; it names no agent
    _compare(f, "AUD-CASE-ID", "Case id", ids, {n: n.removesuffix("_case") for n in cases}, "Low", "Confirm all inputs describe the same loan.")
    # VMI says it asked / got the monitoring data; HMDA's LAR must then carry it
    vmi_items = (_get(cases, "vmi_case", "monitoring", "items") or {})
    lar = _get(cases, "hmda_case", "lar")
    if vmi_items and lar is not None and results.get("hmda", {}).get("classification") in ("Covered", "Potentially Covered"):
        have = [i for i in DEMOGRAPHIC_ITEMS if (vmi_items.get(i) or {}).get("provided") or (vmi_items.get(i) or {}).get("declined")]
        absent = [i for i in have if not _lar_has(lar, i)]
        f.check("AUD-DEMOGRAPHICS", not absent if have else None,      # no recorded item: nothing to compare, no result
                (f"VMI records {', '.join(have)} as provided or declined, but the HMDA register lacks {', '.join(absent)}." if absent else "The HMDA register has each item that the VMI case records as provided or declined."),
                agents=["vmi", "hmda"], severity="High", root_cause="The monitoring data and the HMDA register are recorded differently in different regimes' inputs",
                action="Carry the monitoring record into the HMDA register, or explain the difference.")
    occ = {"vmi_case": _get(cases, "vmi_case", "principal_residence"), "hpml_case": _get(cases, "hpml_case", "secured_by_principal_dwelling")}
    lar_occ = (lar or {}).get("occupancy_type") if isinstance(lar, dict) else None
    if lar_occ is not None:
        occ["hmda_case"] = str(lar_occ).lower().replace(" ", "_") in ("principal_residence", "principal", "1")
    _compare(f, "AUD-OCCUPANCY", "Principal-residence status", occ, {"vmi_case": "vmi", "hpml_case": "hpml", "hmda_case": "hmda"}, "Moderate", "Correct the occupancy fact that differs between the cases.",
             shown={"hmda_case": f"{_say(lar_occ)} occupancy"} if lar_occ is not None else None)
    vmi_reportable, hmda_class = _get(cases, "vmi_case", "hmda_reportable"), results.get("hmda", {}).get("classification")
    if vmi_reportable is not None and hmda_class in ("Covered", "Not Covered"):
        ok = vmi_reportable == (hmda_class == "Covered")
        f.check("AUD-SCOPE", ok, f"The HMDA scope {'agrees' if ok else 'differs'}: VMI records the loan as {'HMDA-reportable' if vmi_reportable else 'not HMDA-reportable'}, and HMDA classifies it {hmda_class}.",
                agents=["vmi", "hmda"], severity="Moderate", root_cause="Whether the loan is HMDA-reportable is recorded differently in different regimes' inputs",
                action="Correct the reportability flag or the HMDA coverage input.")
    # same missing fact reported by two or more agents
    for fact, agents in sorted(_shared_gaps(results).items()):
        f.check("AUD-SHARED-GAP-" + fact.upper().replace("_", "-"), False, f"The fact '{fact}' is missing in {', '.join(sorted(agents))}.", agents=sorted(agents),
                severity="Moderate", root_cause=f"A single missing fact ('{fact}') blocks more than one regime", action=f"Obtain '{fact}' once and supply it to every regime.")
    _authority_check(f, results)
    return f


def _scoped_cross_checks(results: dict[str, Any], cases: dict[str, Any], evidence: list[dict[str, Any]], active: bool) -> _Findings:
    """Run only review checks whose identity requirements can be established."""
    f = _Findings()
    reported = _get(cases, "hmda_case", "reported_rate_spread")
    spread = (results.get("hpml", {}).get("evaluation") or {}).get("spread")
    # The three-place rounding rule is a historical snapshot. Close unequal
    # values need an adopted rounding policy before the check can run.
    if (isinstance(reported, (int, float)) and not isinstance(reported, bool)
            and isinstance(spread, (int, float)) and not isinstance(spread, bool)
            and Decimal("0") < abs(Decimal(str(reported)) - Decimal(str(spread))) < Decimal("0.001")):
        spread = None
    rate_cases = {"hmda_case": {"reported_rate_spread": reported}, "hpml_case": {"spread": spread}}
    _compare_scoped(f, rate_cases, evidence, active, "AUD-RATE-SPREAD", "Rate spread",
                    ("hmda_case.reported_rate_spread", "hpml_case.spread"), "High", "Reconcile the rate spread evidence.")
    for fact, rule_id, label, severity, _action in SHARED_COMPARISONS:
        if fact in ("loan_amount", "application_date", "consummation_date", "decision_date"):
            _compare_scoped(f, cases, evidence, active, rule_id, label, SHARED_FACTS[fact], severity, "Reconcile the scoped evidence.")
    _authority_check(f, results)
    historical_checks = load_yaml(PACK_DIR / "audit-policy.yaml")["checks"]
    unavailable = set(historical_checks) - {"AUD-AGENTS", "AUD-AMOUNT", "AUD-" + "DATES", "AUD-RATE-SPREAD", "AUD-AUTHORITY"}
    f.not_run.extend({"check": rid, "values_lacked": ["scoped comparison is not implemented"]} for rid in sorted(unavailable))
    f.not_run.append({"check": "current auditor policy", "values_lacked": [
        "current severity, rounding and exclusion policy is not established by the historical snapshot"]})
    for finding in f.cross:
        finding["severity"] = "Unassessed"
    return f


def evaluate_auditor(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical audit case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("auditor input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical auditor input")
    t = pack.files["thresholds"]
    results, cases = case["results"], case.get("cases") or {}
    review_date = case.get("review_date")
    evaluation_date = _evaluation_date(review_date)
    base = base_record("auditor", EVALUATOR_VERSION, pack, case, evaluation_date or date.min)
    base["evaluation_date"] = evaluation_date.isoformat() if evaluation_date else None      # a bad or absent review date gives no date
    rules, missing = base["rule_results"], base["missing_facts"]
    evidence = case.get("comparison_evidence")
    directory_unavailable = False
    expected_base = t["expected_agents"]
    if evidence is not None:
        from .review_policy import directory_agents
        directory = directory_agents()
        if directory is None:
            directory_unavailable = True
        else:
            expected_base = directory
    expected = list(dict.fromkeys([*expected_base, *case.get("expected_agents", [])]))      # a case can add, never remove
    failed = case.get("failed_agents") or []
    # A failed agent that the pack does not list is also a missing result (AUD-AGENTS).
    absent = [k for k in dict.fromkeys([*expected, *failed]) if k not in results]
    for k in absent:
        missing.append({"field": f"agent:{k}", "reason": "no result from this agent" + (" (the agent call failed)" if k in failed else "") + "; it is never assumed to pass or fail"})
    rules.append(rule("AUD-AGENTS", "unable_to_determine" if absent else "satisfied", "institution_policy",
                      f"Missing agent result(s): {', '.join(absent)}." if absent else f"All {len(expected)} expected agents reported."))
    ev: dict[str, Any] = {"agents_reviewed": sorted(results), "agents_missing": absent, "checks_not_run": []}
    if directory_unavailable:
        ev["checks_not_run"].append({"check": "domain directory", "values_lacked": ["verified current directory"]})
    if evaluation_date is None:         # the record names the value and gives no evaluation date
        ev["checks_not_run"].append({"check": "evaluation date", "values_lacked": ["case_information.review_date"],
                                     "value": None if review_date is None else str(review_date)[:40]})

    def done(classification: str, status: str, result: str) -> dict[str, Any]:
        base["auditor_evaluation"] = ev
        finalize(base, classification, status, result)
        validate_instance(base, pack.decision_schema, "auditor decision record")
        return base

    if not results:
        ev.update(cross_regime_findings=[], isolated_findings=[], remediation_priorities=[])
        return done("Unable To Determine", "Unable To Determine", "Unable To Determine")
    if evidence is not None:
        from .review_policy import comparison_policy_active
        policy_active = comparison_policy_active(review_date)
    else:
        policy_active = False
    if evidence is not None:
        checks = _scoped_cross_checks(results, cases, evidence, policy_active)
    else:
        checks = _cross_checks(results, cases, t, case.get("case_id"))
    rules.extend(checks.rules)
    ev["checks_not_run"].extend(checks.not_run)
    explained = {rid for c in checks.cross for rid in EXPLAINS.get(c["id"], set())}
    isolated = []
    for key in sorted(results):
        r = results[key]
        finding_rules = [x for x in r.get("rules", []) if x.get("outcome") in BAD]
        bad = [x for x in finding_rules if x.get("rule_id") not in explained]
        if bad:
            isolated.append({"agent": key, "compliance_result": r.get("compliance_result"), "classification": r.get("classification"),
                             "summary": "; ".join(f"{x['rule_id']} {x['outcome']}" for x in bad[:6]) + (f" (+{len(bad) - 6} more)" if len(bad) > 6 else "")})
        elif not finding_rules and r.get("compliance_result") not in CLEAN_RESULTS:
            # A result that is not clean, with no rule result that is a finding (a null or unknown value counts the same).
            facts = ", ".join(str(m.get("field", "")) for m in r.get("missing_facts", []) if isinstance(m, dict) and m.get("field"))
            isolated.append({"agent": key, "compliance_result": r.get("compliance_result"), "classification": r.get("classification"),
                             "summary": f"compliance result {r.get('compliance_result')} with no rule result that is a finding; missing facts: {facts or 'none'}"})
    cross = sorted(checks.cross, key=lambda c: c["id"]) if evidence is not None else checks.cross
    priorities = []
    if evidence is None:
        ordered = sorted(cross, key=lambda c: {"High": 0, "Moderate": 1, "Low": 2}[c["severity"]])
        for rank, c in enumerate(ordered, 1):
            priorities.append({"priority": rank, "issue": c["impact_summary"], "recommended_action": c["recommended_action"]})
        for item in isolated:
            priorities.append({"priority": len(priorities) + 1, "issue": f"{item['agent']}: {item['summary']}", "recommended_action": f"Resolve the {item['agent']} findings listed in its decision record."})
    ev.update(cross_regime_findings=cross, isolated_findings=isolated, remediation_priorities=priorities,
              agent_outcomes={k: {"classification": r.get("classification"), "compliance_result": r.get("compliance_result")} for k, r in sorted(results.items())})
    problems = bool(cross or isolated)
    worst = any(r.get("compliance_result") == "Non-Compliant" for r in results.values())
    if len(cross) >= 2:
        classification = "Multiple Cross-Regime Deficiencies"
    elif cross:
        classification = "Cross-Regime Deficiency"
    elif isolated:
        classification = "Isolated Findings"
    else:
        classification = "Pass"
    incomplete = evidence is not None and bool(ev["checks_not_run"])
    result = "Non-Compliant" if worst else ("Potential Issue" if problems or absent or incomplete else "Compliant")
    if (absent or incomplete) and classification == "Pass":
        return done("Unable To Determine", "Unable To Determine", result)
    return done(classification, "Determined", result)
