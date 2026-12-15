"""Select dated collateral-evaluation thresholds from the offline release."""
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError, as_date
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]


def _release():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    settings = {item["key"]: item for item in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate setting")
    return lock, settings


def _row(settings, key, day):
    setting = settings[key]
    if setting.get("selector") != "event_date":
        raise EvaluatorValidationError(f"invalid selector for {key}")
    rows = [r for r in setting["rows"] if r["start"] <= day.isoformat() and
            (r["end"] == "ongoing" or day.isoformat() < r["end"])]
    if len(rows) > 1:
        raise EvaluatorValidationError(f"ambiguous setting {key}")
    if rows and rows[0]["status"] == "known":
        return rows[0]
    selected = select_setting_with_continuity(ROOT, key, day.isoformat())
    if selected and selected['source'] == 'continuity':
        return {**selected['row'], 'id': selected['row']['row_id'], 'provenance': selected['row']}
    return None


def select_valuation_limits(event_date, transaction_value):
    """Compare amounts only; coverage, exceptions and stricter duties are separate."""
    lock, settings = _release()
    result = {"outcome": "unable_to_determine", "bundle_id": lock["bundle_id"], "rows": [], "reason": ""}
    if event_date is None or transaction_value is None:
        result["reason"] = "Credit decision date or transaction value is not recorded."
        return result
    day = as_date(event_date, "event_date")
    if not isinstance(transaction_value, str):
        raise EvaluatorValidationError("transaction value must be a decimal string")
    try:
        amount = Decimal(transaction_value)
    except InvalidOperation as exc:
        raise EvaluatorValidationError("invalid transaction value") from exc
    if not amount.is_finite() or amount <= 0:
        raise EvaluatorValidationError("invalid transaction value")
    appraisal = _row(settings, "cev.fca.appraisal_thresholds", day)
    income = _row(settings, "cev.fca.income_capacity_threshold", day)
    if appraisal is None or income is None:
        result["reason"] = "No verified valuation threshold rows apply on this event date."
        return result
    values = appraisal["value"]
    if values.get("operator_for_appraiser_requirement") != "gt" or values.get("business_loan_operator") != "le" or settings["cev.fca.income_capacity_threshold"].get("operator") != "gt":
        raise EvaluatorValidationError("unsupported threshold operator")
    try:
        minimum = Decimal(values["licensed_above_usd"])
        certified = Decimal(values["certified_above_usd"])
        business = Decimal(values["business_loan_max_usd"])
        capacity = Decimal(income["value"])
    except (InvalidOperation, KeyError) as exc:
        raise EvaluatorValidationError("invalid valuation threshold") from exc
    if any(not n.is_finite() or n < 0 for n in (minimum, certified, business, capacity)):
        raise EvaluatorValidationError("invalid valuation threshold")
    result.update(outcome="selected", rows=[appraisal["id"], income["id"]],
                  provenance=[appraisal.get("provenance", appraisal), income.get("provenance", income)],
                  source=[settings["cev.fca.appraisal_thresholds"]["reference"], settings["cev.fca.income_capacity_threshold"]["reference"]],
                  above_licensed_threshold=amount > minimum, above_certified_threshold=amount > certified,
                  within_business_limit=amount <= business, above_income_capacity_threshold=amount > capacity,
                  reason="Only numerical thresholds are compared; coverage and repayment evidence remain separate.")
    return result


def evaluate_revision(event_date, evidence):
    """Review D08 successor evidence; this does not change or approve a valuation."""
    lock, settings = _release()
    result = {"outcome": "review_required", "bundle_id": lock["bundle_id"], "policy_rows": {},
              "issues": [], "material_change": None}
    if event_date is None:
        result["issues"].append("Revision event date is missing.")
        return result
    day = as_date(event_date, "event_date")
    policies = {
        "assigned_independent_evaluator": "assigned independent evaluator only",
        "successor_lineage": "retain original reason evidence document effective date and prior version",
        "material_review": "Value calculation or method change reopens affected underwriting and delivery reviews.",
        "independent_clerical_review": "independent classification before narrow clerical timing",
        "escalate_appraisal": "Qualified independent USPAP appraisal for material market disruption, unusual property without reliable local comparisons, or a documented material collateral dispute.",
        "minimum_information_program": "not offered",
        "valuation_date_independence": "Every evaluation has an effective value date and independence from origination approval and financial interest.",
        "secured_real_estate_evaluation": "Require at least the prescribed evaluation for new secured real estate.",
        "stricter_legal_trigger": "Preserve any stricter legal trigger.",
        "board_bank_approvals": "Board adoption and required bank approvals remain unverified unless proved.",
    }
    dated_keys = {
        "independent_clerical_review": "lender.d08.independent_clerical_review",
        "escalate_appraisal": "lender.d08.escalate_appraisal",
        "minimum_information_program": "lender.d08.minimum_information_program",
        "secured_real_estate_evaluation": "lender.d08.secured_real_estate_evaluation",
        "stricter_legal_trigger": "lender.d08.stricter_legal_trigger",
        "board_bank_approvals": "lender.d08.board_bank_approvals",
    }
    for name, expected in policies.items():
        key = dated_keys.get(name, "lender.d08." + name)
        if name in dated_keys:
            selected = select_setting_with_continuity(ROOT, key, day.isoformat())
            row = ({"id": selected["row"].get("id", selected["row"].get("row_id")),
                    "value": selected["value"]} if selected else None)
        else:
            row = _row(settings, key, day)
        if row is None:
            result["issues"].append(f"No effective policy row for {name}.")
        elif row["value"] != expected:
            if name not in dated_keys:
                raise EvaluatorValidationError(f"unsupported D08 policy {name}")
            result["issues"].append(f"Unsupported D08 policy {name}.")
        else:
            result["policy_rows"][key] = row["id"]
    if result["issues"]:
        return result
    if not isinstance(evidence, dict):
        raise EvaluatorValidationError("revision evidence must be an object")
    for field in ("prior_version", "successor_version", "reason_id", "evidence_id", "document_id", "assigned_evaluator", "issuing_evaluator", "value_date", "evidence_date", "document_date"):
        if not isinstance(evidence.get(field), str) or not evidence[field]:
            result["issues"].append(f"Missing {field}.")
    if evidence.get("prior_version") and evidence.get("prior_version") == evidence.get("successor_version"):
        result["issues"].append("Successor must retain a distinct prior version.")
    for field in ("value_date", "evidence_date", "document_date"):
        if evidence.get(field) and as_date(evidence[field], field) > day:
            result["issues"].append(f"{field} is after the revision event.")
    if evidence.get("assigned_evaluator") and evidence.get("issuing_evaluator") != evidence["assigned_evaluator"]:
        result["issues"].append("The issuer is not the assigned evaluator.")
    for field in ("independent_of_origination", "independent_of_approval", "no_financial_interest", "original_retained"):
        if evidence.get(field) is not True:
            result["issues"].append(f"{field} is not established.")
    before, after = evidence.get("prior_value"), evidence.get("successor_value")
    try:
        if not isinstance(before, str) or not isinstance(after, str):
            raise InvalidOperation
        old, new = Decimal(before), Decimal(after)
        if not old.is_finite() or not new.is_finite() or old < 0 or new < 0:
            raise InvalidOperation
    except InvalidOperation:
        result["issues"].append("Comparable prior and successor values are missing or invalid.")
    else:
        calc, method = evidence.get("calculation_changed"), evidence.get("method_changed")
        if type(calc) is not bool or type(method) is not bool:
            result["issues"].append("Calculation and method change facts are required.")
        else:
            material = old != new or calc or method
            result["material_change"] = material
            if material:
                for field in ("underwriting_reopened", "delivery_reopened"):
                    if evidence.get(field) is not True:
                        result["issues"].append(f"{field} is not established.")
            elif (evidence.get("clerical_classified") is not True or not evidence.get("clerical_reviewer")
                  or evidence.get("clerical_reviewer") == evidence.get("issuing_evaluator")):
                result["issues"].append("Independent clerical classification is not established.")
    for field in ("market_disruption", "unusual_without_comparables", "material_collateral_dispute"):
        if type(evidence.get(field)) is not bool:
            result["issues"].append(f"{field} is not established.")
    if any(evidence.get(field) is True for field in ("market_disruption", "unusual_without_comparables", "material_collateral_dispute")) and evidence.get("qualified_independent_uspap_appraisal") is not True:
        result["issues"].append("The escalation appraisal is not established.")
    for field in ("prescribed_evaluation", "stricter_legal_trigger_reviewed"):
        if evidence.get(field) is not True:
            result["issues"].append(f"{field} is not established.")
    result["board_bank_approvals"] = "unverified"
    result["demo_board_adoption"] = ({"record_id": "BRD-2026-CEV-01", "effective_start": "2026-01-01",
                                      "authority_class": "synthetic_demo_profile", "citation": "12 CFR 614.4260; lender D08",
                                      "source_url": "https://www.ecfr.gov/current/title-12/section-614.4260",
                                      "counsel_review_required_before_production": True}
                                     if day.isoformat() >= "2026-01-01" else None)
    result["uspap_review"] = "met" if evidence.get("qualified_independent_uspap_appraisal") is True else "review"
    if not result["issues"]:
        result["outcome"] = "supported"
    return result


def review_cev_current(case, revision_evidence=None, revision_event_date=None):
    """Review a native case with current checks; unresolved scope stays visible."""
    from .rules import evaluate_cev
    native = evaluate_cev(case)
    value = case.get("transaction_value")
    limits = select_valuation_limits(case.get("transaction_date"), str(value) if value is not None else None)
    revision = evaluate_revision(revision_event_date, revision_evidence or {})
    # D08 needs an actual revision workflow and the pinned current legal scope
    # remains narrower than the historical pack. Neither can be inferred here.
    return {"outcome": "review_required", "historical_native_decision": native,
            "threshold_review": limits, "revision_review": revision,
            "limitations": ["Current review requires supported legal scope and revision evidence; historical findings remain visible."]}
