"""Maps the orchestrator's auditor payload ({loan_data, agent_results}) to the auditor tool's canonical case."""
from __future__ import annotations

from typing import Any

from compliance_common.decision import unavailable_record

from .rules import EVALUATOR_VERSION, SHARED_FACTS

TOOL = "auditor_evaluate"
# The only values of a domain evaluation that a check reads (AUD-RATE-SPREAD). The full evaluations would make the audit request much larger.
EVALUATION_KEYS = ("rate_spread_computed", "spread")

# The only fields of each case that a rule reads (compliance_mcp/auditor/rules.py, `_cross_checks`), and each field of the table of
# shared facts. The regime plan of the auditor adds fields here when it adds a rule that reads them.
CASE_FIELDS = {
    "hmda_case": ("reported_rate_spread", "apr", "apor", "amount", "application_date", "action_taken", "action_taken_date",
                  "business_commercial_purpose", "secured_by_dwelling", "credit_structure", "subject_to_reg_z"),
    "hpml_case": ("apr", "apor", "principal_obligation", "secured_by_principal_dwelling", "application_date", "consumer_purpose",
                  "lien_position", "units", "closed_end", "escrow_established_before_consummation"),
    "fzd_case": ("loan_balance", "credit_purpose", "lien_position", "term_months"),
    "hvcre_case": ("credit_facility_amount",),
    "ybs_case": ("primary_obligor_ids",),
    "vmi_case": ("principal_residence", "hmda_reportable", "secured_by_dwelling", "dwelling_units", "community_property", "individual_unsecured"),
    "atr_case": ("loan_amount", "apr", "apor", "higher_priced_mortgage_loan", "primary_purpose", "lien_position", "secured_by_dwelling",
                 "loan_term_months", "borrower_is_natural_person"),
    "brr_case": ("requested_amount", "approved_amount", "decision", "application_date", "closing_date", "borrower_count", "lender_kind"),
    "cev_case": ("transaction_value", "lender_is_system_institution"),
    "llim_case": ("new_amount", "lender_kind"),
    "terr_case": ("lender_kind",),
    "respa_case": ("application_date", "settlement_date", "primary_purpose"),
    "mla_case": ("application_date", "obligation_date", "primary_purpose", "secured_by_dwelling", "credit_type",
                 "regulation_z_exempt_or_not_subject", "borrower_is_natural_person"),
    "elig_case": ("closing_date", "borrower_type", "lender_kind","owns_agricultural_land", "produces_agricultural_products", "produces_or_harvests_aquatic_products",
                  "aquatic_for_economic_gain", "aquatic_in_open_waters_uncontrolled"),
    "trid_case": ("consumer_purpose", "closed_end", "consumer_natural_person"),
    "fcra_case": ("primary_purpose", "credit_type", "action"),
    "esign_case": ("primary_purpose", "electronic_record_used"),
    "ecoa_case": ("joint_application", "decision_type"),
}
# The fields of a case that hold a list of text values (AUD-OPEN-DAYS): a list of text goes on, any other value does not.
_TEXT_LIST_FIELDS = {"trid_case": ("creditor_open_days", "creditor_closed_dates"), "hpml_case": ("creditor_open_days", "creditor_closed_dates")}
_APOR_FIELDS = ("table_date", "product")
_LAR_FIELDS = ("age", "occupancy_type", "lien_status", "total_units", "loan_term_months")
_LAR_CONTEXT_FIELDS = ("co_applicant_present", "subject_to_1026_19f", "subject_to_1026_43c")


def _pick(value: Any, keys: tuple[str, ...]) -> dict[str, Any]:
    """The listed keys of an object, with a value that is a string, a number or a boolean."""
    return {k: value[k] for k in keys if isinstance(value, dict) and isinstance(value.get(k), (str, int, float, bool))}


def _trid_deliveries(case: dict[str, Any]) -> dict[str, Any]:
    """The delivery method and date of each disclosure (AUD-ESIGN-TRID)."""
    keys = ("delivery_date", "delivery_method")
    out: dict[str, Any] = {k: _pick(case[k], keys) for k in ("loan_estimate", "closing_disclosure", "revised_closing_disclosure") if isinstance(case.get(k), dict)}
    if isinstance(case.get("corrected_closing_disclosures"), list):
        out["corrected_closing_disclosures"] = [_pick(d, keys) for d in case["corrected_closing_disclosures"]]
    return out


def _respa_electronic(case: dict[str, Any]) -> dict[str, Any]:
    """The delivery and consent facts of the RESPA case (AUD-ESIGN-RESPA)."""
    out: dict[str, Any] = {}
    disclosure = (case.get("affiliated_business") or {}).get("disclosure") if isinstance(case.get("affiliated_business"), dict) else None
    if isinstance(disclosure, dict):
        out["affiliated_business"] = {"disclosure": _pick(disclosure, ("electronic", "electronic_consent_recorded"))}
    if isinstance(case.get("counseling_list"), dict):
        out["counseling_list"] = _pick(case["counseling_list"], ("delivery_method", "electronic_consent_recorded"))
    return out


def _consumer(value: dict[str, Any]) -> dict[str, Any]:
    out = {k: _pick(value[k], keys) for k, keys in (("consent", ("given", "date")), ("withdrawal", ("withdrew", "effective_date", "received_date")))
           if isinstance(value.get(k), dict)}
    return out


def _esign_consent(case: dict[str, Any]) -> dict[str, Any]:
    """The consent and the withdrawal of each E-Sign consumer, as the single objects or as the list `consumers`."""
    out = _consumer(case)
    if isinstance(case.get("consumers"), list):
        out["consumers"] = [_consumer(c) for c in case["consumers"] if isinstance(c, dict)]
    return out


def _audit_case(name: str, case: dict[str, Any]) -> dict[str, Any]:
    """The part of one case that a rule of the auditor reads."""
    shared = [path.partition(".")[2] for paths in SHARED_FACTS.values() for path in paths if path.startswith(f"{name}.") and "." not in path.partition(".")[2]]
    keep = {k: case[k] for k in ("case_id", *CASE_FIELDS.get(name, ()), *shared) if k in case}
    if name in ("hmda_case", "hpml_case") and isinstance(case.get("apor_reference"), dict):
        keep["apor_reference"] = {k: v for k, v in case["apor_reference"].items() if k in _APOR_FIELDS}
    if name == "hmda_case" and isinstance(case.get("lar"), dict):
        lar = case["lar"]
        keep["lar"] = {**{k: lar[k] for k in _LAR_FIELDS if k in lar},
                       **({"applicant": {k: v for k, v in lar["applicant"].items() if k in ("ethnicity", "race", "sex")}} if isinstance(lar.get("applicant"), dict) else {})}
    if name == "hmda_case" and isinstance(case.get("lar_context"), dict):
        keep["lar_context"] = {k: v for k, v in case["lar_context"].items() if k in _LAR_CONTEXT_FIELDS}
    if name == "respa_case" and isinstance((case.get("security") or {}).get("lien_position"), str):
        keep["security"] = {"lien_position": case["security"]["lien_position"]}
    if name == "hvcre_case" and isinstance((case.get("property") or {}).get("bona_fide_farmer"), bool):
        keep["property"] = {"bona_fide_farmer": case["property"]["bona_fide_farmer"]}
    if name == "ybs_case" and isinstance(case.get("subjects"), list):
        keep["subjects"] = [{k: v[k] for k in ("id", "type", "is_agricultural_producer") if k in v} for v in case["subjects"] if isinstance(v, dict)]
    for field in _TEXT_LIST_FIELDS.get(name, ()):
        if isinstance(case.get(field), list) and all(isinstance(v, str) for v in case[field]):      # a list with other values is not recorded
            keep[field] = list(case[field])
    if name == "ecoa_case" and isinstance(case.get("marital_status_inquiry"), dict):
        keep["marital_status_inquiry"] = _pick(case["marital_status_inquiry"], ("community_property", "credit_type"))
    for escrow_name, field in (("respa_case", "account_established"), ("fzd_case", "escrowed")):
        if name == escrow_name and isinstance((case.get("escrow") or {}).get(field), bool):
            keep["escrow"] = {field: case["escrow"][field]}
    if name == "trid_case":
        keep.update(_trid_deliveries(case))
    if name == "respa_case":
        keep.update(_respa_electronic(case))
    if name == "esign_case":
        keep.update(_esign_consent(case))
    if name == "fcra_case" and isinstance(case.get("consumers"), list):
        keep["consumers"] = [{} for _ in case["consumers"]]       # AUD-BORROWERS reads the count only
    if name == "vmi_case" and isinstance((case.get("monitoring") or {}).get("items"), dict):
        keep["monitoring"] = {"items": {k: {f: v[f] for f in ("provided", "declined") if f in v} if isinstance(v, dict) else v
                                        for k, v in case["monitoring"]["items"].items()}}
    return keep


def _rules(result: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for item in result.get("determination_trace", []) or []:
        outcome, _, message = str(item.get("finding", "")).partition(": ")
        out.append({"rule_id": item.get("step", ""), "outcome": outcome, "message": message, "basis": item.get("basis", "")})
    return out


def tool_arguments(payload: Any) -> tuple[dict[str, Any] | None, str]:
    if not isinstance(payload, dict) or not isinstance(payload.get("agent_results"), dict):
        return None, "The auditor needs {loan_data, agent_results} with the other agents' assembled results."
    loan = payload.get("loan_data") if isinstance(payload.get("loan_data"), dict) else {}
    results, failed = {}, []
    for key, r in payload["agent_results"].items():
        if not isinstance(r, dict) or "domain_determination" not in r:
            failed.append(key)               # a failed or unparsed agent is reported as missing, never assumed to pass
            continue
        evaluation = r.get(f"{key}_evaluation") or r.get("threshold_evaluation") or {}
        results[key] = {
            "classification": r["domain_determination"].get("classification"),
            "compliance_result": (r.get("determination_status") or {}).get("result"),
            "decision_id": (r.get("agent_metadata") or {}).get("decision_id"),
            "agent_version": (r.get("agent_metadata") or {}).get("agent_version"),
            "rules": _rules(r), "missing_facts": r.get("missing_facts", []),
            "evaluation": {k: evaluation[k] for k in EVALUATION_KEYS if k in evaluation},
            # AUD-AUTHORITY reads these. The validation reasons are code wording, written as "field: reason".
            # Only the fields that the check reads. The quotes would make the audit request much larger, and so would one
            # source hash for each authority: each different hash goes one time.
            "authorities": [{k: a[k] for k in ("id", "cite") if k in a} for a in r.get("authorities") or []],
            "source_hashes": list(dict.fromkeys(a.get("source_sha256") for a in r.get("authorities") or [])),
            "narrative": r.get("compliance_determination_summary") or {},
            "validation_reasons": [str(issue).partition(": ")[2] for issue in (r.get("data_quality") or {}).get("issues", [])],
        }
    cases = {k: _audit_case(k, v) for k, v in loan.items() if k.endswith("_case") and isinstance(v, dict)}
    case: dict[str, Any] = {"results": results, "cases": cases, "failed_agents": failed}
    if isinstance(loan.get("evidence"), list):
        keys = ("domain", "field", "subject_ref", "request_ref", "source_type", "source_ref", "source_version", "effective_at", "recorded_at", "event", "purpose", "meaning", "unit")
        case["comparison_evidence"] = [{k: e[k] for k in keys if k in e} for e in loan["evidence"] if isinstance(e, dict)]
        # The joined audit cannot compare protected monitoring answers.
        cases.get("vmi_case", {}).pop("monitoring", None)
        lar = cases.get("hmda_case", {}).get("lar")
        if isinstance(lar, dict):
            lar.pop("applicant", None)
            lar.pop("age", None)
    information = loan.get("case_information") if isinstance(loan.get("case_information"), dict) else {}
    if information.get("case_id"):
        case["case_id"] = information["case_id"]
    if information.get("review_date") is not None:           # the evaluator checks the value; a bad value never stops the audit
        case["review_date"] = information["review_date"]
    return {"case": case}, ""


def unavailable(reason: str, loan_data: Any) -> dict[str, Any]:
    return unavailable_record("auditor", EVALUATOR_VERSION, "agent_results", reason, loan_data)


def extras(decision: dict[str, Any]) -> dict[str, Any]:
    ev = decision.get("auditor_evaluation", {})
    return {"auditor_evaluation": ev, "audit_conclusion": decision.get("final_classification"),
            "audit_summary": {"agents_reviewed": ev.get("agents_reviewed", []), "agents_missing": ev.get("agents_missing", [])},
            "cross_regime_findings": ev.get("cross_regime_findings", []), "isolated_findings": ev.get("isolated_findings", []),
            "remediation_priorities": ev.get("remediation_priorities", [])}

# the auditor is shown no case in its narration prompt (the audit input goes to the tool)
NARRATE_CASE = False
