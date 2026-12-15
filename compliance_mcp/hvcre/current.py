"""Select the dated Appendix A limit from the verified offline release."""
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError, as_date
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
CATEGORIES = {
    "raw_land": "raw_land",
    "land_development": "land_development",
    "construction_commercial": "commercial_multifamily_other_nonresidential_construction",
    "construction_residential": "one_to_four_family_residential_construction",
    "improved_property": "improved_property",
    "owner_occupied_residential": "owner_occupied_one_to_four_family_and_home_equity",
}


def _release():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    settings = {item["key"]: item for item in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate setting")
    return lock, settings


def select_ltv_limit(origination_date, category, ltv_percent):
    """Compare one property LTV with Table A; this is not an HVCRE decision."""
    lock, settings = _release()
    result = {"outcome": "unable_to_determine", "bundle_id": lock["bundle_id"],
              "source": "ecfr-12-cfr-628-appendix-a-2026-12-10", "row": None, "reason": ""}
    if origination_date is None or category is None or ltv_percent is None:
        result["reason"] = "Origination date, property category or LTV is not recorded."
        return result
    when = as_date(origination_date, "origination_date")
    if category not in CATEGORIES or not isinstance(ltv_percent, str):
        raise EvaluatorValidationError("invalid category or LTV")
    try:
        ltv = Decimal(ltv_percent)
    except InvalidOperation as exc:
        raise EvaluatorValidationError("invalid LTV") from exc
    if not ltv.is_finite() or ltv < 0:
        raise EvaluatorValidationError("invalid LTV")
    setting = settings["hvcre.appendix_a.ltv_limits"]
    if setting.get("selector") != "origination_date":
        raise EvaluatorValidationError("invalid LTV selector")
    rows = [r for r in setting["rows"] if r["start"] <= when.isoformat() and
            (r["end"] == "ongoing" or when.isoformat() < r["end"])]
    if len(rows) > 1:
        raise EvaluatorValidationError("ambiguous LTV table")
    if not rows or rows[0]["status"] != "known":
        selected = select_setting_with_continuity(ROOT, 'hvcre.appendix_a.ltv_limits', when.isoformat())
        if not selected:
            result["reason"] = "No verified property LTV table applies on the origination date."
            return result
        row = {**selected['row'], 'id': selected['row'].get('id', selected['row'].get('row_id'))}
        result['provenance'] = selected['row']
    else:
        row = rows[0]
    values = [v for v in row["value"] if v["category"] == CATEGORIES[category]]
    if len(values) != 1:
        raise EvaluatorValidationError("missing or ambiguous LTV category")
    try:
        limit = Decimal(values[0]["percent"])
    except InvalidOperation as exc:
        raise EvaluatorValidationError("invalid LTV table value") from exc
    if not limit.is_finite() or not 0 <= limit <= 100:
        raise EvaluatorValidationError("invalid LTV table value")
    result.update(row=row["id"], row_reference=row.get("reference"), limit=str(limit))
    if category == "owner_occupied_residential" and ltv > limit:
        result.update(outcome="review_required", reason="Above the guideline; the applicable credit enhancement needs separate review.")
    else:
        result.update(outcome="within_limit" if ltv <= limit else "above_limit",
                      reason="LTV compared with the dated property category limit.")
    return result


def review_transition(loan_date, rule_event_date, material_change):
    """Keep the rule boundary, lender adoption and disputed transition separate."""
    lock, settings = _release()
    result = {"outcome": "review_required", "bundle_id": lock["bundle_id"], "legal_boundary": "unknown",
              "adoption": "unknown", "rows": [], "issues": []}
    if loan_date is None or rule_event_date is None:
        result["issues"].append("Loan date or rule event date is missing.")
        return result
    loan = as_date(loan_date, "loan_date")
    event = as_date(rule_event_date, "rule_event_date")
    if loan > event:
        result["issues"].append("The rule event date precedes the loan date.")
        return result
    if material_change is not None and type(material_change) is not bool:
        raise EvaluatorValidationError("invalid material change fact")
    source = settings["hvcre.definition.conditions"]
    if source.get("selector") != "event_date":
        raise EvaluatorValidationError("invalid rule selector")
    rows = [r for r in source["rows"] if r["start"] <= event.isoformat() and
            (r["end"] == "ongoing" or event.isoformat() < r["end"])]
    if len(rows) > 1:
        raise EvaluatorValidationError("ambiguous rule row")
    if not rows or rows[0]["status"] != "known":
        selected = select_setting_with_continuity(ROOT, 'hvcre.definition.conditions', event.isoformat())
        rows = [{**selected['row'], 'id': selected['row'].get('id', selected['row'].get('row_id'))}] if selected else []
        if selected:
            result['definition_provenance'] = selected['row']
    if not rows:
        result["issues"].append("No verified definition row applies on the rule event date.")
    else:
        row = rows[0]
        cutoff = as_date(row["value"]["origination_exclusion_before"], "rule boundary")
        result["rows"].append(row["id"])
        result["legal_boundary"] = "before" if loan < cutoff else "on_or_after"
        if loan == cutoff:
            result["issues"].append("Exact-day legal interpretation requires review.")
    setting = settings["lender.d25.guidance_adoption_date"]
    if setting.get("selector") != "origination_date":
        raise EvaluatorValidationError("invalid adoption selector")
    rows = [r for r in setting["rows"] if r["start"] <= loan.isoformat() and
            (r["end"] == "ongoing" or loan.isoformat() < r["end"])]
    if len(rows) > 1:
        raise EvaluatorValidationError("ambiguous adoption row")
    if not rows or rows[0]["status"] != "known":
        result["issues"].append("No institution adoption row applies on the loan date.")
    else:
        row = rows[0]
        adoption = as_date(row["value"], "adoption date")
        result["rows"].append(row["id"])
        result["adoption"] = "before" if loan < adoption else "on_or_after"
        if loan == adoption:
            result["issues"].append("Exact-day guidance interpretation requires review.")
    if material_change is not False:
        result["issues"].append("Material change and its timing require review.")
    if not result["issues"]:
        result["outcome"] = "supported"
    return result


def review_hvcre_current(case, rule_event_date, *, recorded_date=None):
    """Keep native findings visible while dated transition and LTV scope are checked."""
    from .rules import evaluate_hvcre
    native = evaluate_hvcre(case)
    capital = case.get("capital") or {}
    ratio = capital.get("ltv_ratio")
    ltv = select_ltv_limit(case.get("loan_date"), capital.get("loan_category"), str(ratio) if ratio is not None else None)
    transition = review_transition(case.get("loan_date"), rule_event_date, case.get("material_change_after_closing"))
    classification = native.get('final_classification')
    classified = True if classification == 'HVCRE' else False if classification == 'Not HVCRE' else None
    risk = review_risk_weight(rule_event_date, classified)
    policy_review = {"outcome": "review", "issues": []}
    loan_date = case.get("loan_date")
    policies = {"lender.d25.date_scope_review": "review exact-day interpretation",
                "lender.d25.material_change_review": "review material change and its timing",
                "lender.d25.property_ltv_evidence": "require dated property-specific LTV table"}
    selected_policies = {}
    for key, expected in policies.items():
        selected = select_setting_with_continuity(ROOT, key, loan_date) if loan_date else None
        selected_policies[key] = selected
        if not selected or selected["value"] != expected:
            policy_review["issues"].append(key)
    if not policy_review["issues"]:
        policy_review["outcome"] = "supported"
    transition_keys = ("lender.d25.date_scope_review", "lender.d25.material_change_review")
    transition["policy_evidence"] = {key: selected_policies[key] for key in transition_keys}
    transition["recorded_dates"] = {"loan_date": loan_date, "rule_event_date": rule_event_date,
                                    "material_change_date": case.get("material_change_date")}
    transition["material_change_after_closing"] = case.get("material_change_after_closing")
    for key in transition_keys:
        if key in policy_review["issues"]:
            transition["outcome"] = "review_required"
            transition["issues"].append(f"Policy unavailable or unsupported: {key}.")
    change_date = case.get("material_change_date")
    change = case.get("material_change_after_closing")
    if change is True:
        if not change_date or not loan_date or not rule_event_date:
            transition["issues"].append("Material change date or event dates are missing.")
        else:
            changed = as_date(change_date, "material_change_date")
            loan_day = as_date(loan_date, "loan_date")
            event_day = as_date(rule_event_date, "rule_event_date")
            if changed < loan_day or changed > event_day:
                transition["issues"].append("Material change date conflicts with loan or rule event date.")
            else:
                transition["exposure_date"] = changed.isoformat()
                definition = select_setting_with_continuity(ROOT, "hvcre.definition.conditions", event_day.isoformat())
                if definition:
                    cutoff = as_date(definition["value"]["origination_exclusion_before"], "rule boundary")
                    transition["exposure_legal_boundary"] = "before" if changed < cutoff else "on_or_after"
                    if changed == cutoff:
                        transition["issues"].append("Exact-day material change interpretation requires review.")
        transition["outcome"] = "review_required"
    elif change is False and change_date is not None:
        transition["outcome"] = "review_required"
        transition["issues"].append("Material change date conflicts with the recorded absence of a change.")
    property_key = "lender.d25.property_ltv_evidence"
    ltv["policy_evidence"] = selected_policies[property_key]
    ltv["recorded_property"] = {"loan_date": loan_date, "loan_category": capital.get("loan_category"), "ltv_ratio": ratio}
    if property_key in policy_review["issues"]:
        ltv["outcome"] = "review_required"
        ltv["reason"] = "Property LTV policy is unavailable or unsupported."
    enhancement = select_setting_with_continuity(ROOT, "hvcre.appendix_a.credit_enhancement", loan_date) if loan_date else None
    enhancement_review = {"outcome": "review", "reason": "source or evidence unavailable"}
    if enhancement and isinstance(enhancement["value"], dict):
        try:
            terms = enhancement["value"]
            base = Decimal(terms["base_ltv_percent"])
            government = Decimal(terms["government_guarantee_ltv_percent"])
            if not base.is_finite() or not government.is_finite() or not 0 <= base <= government <= 100 or terms["private_mortgage_insurance"] != "amount above 85 percent must be covered":
                raise ValueError("invalid terms")
            enhancement_review = {"outcome": "review", "base_ltv_percent": str(base), "government_guarantee_ltv_percent": str(government),
                                  "reason": "enhancement evidence requires review", "provenance": enhancement["row"]}
        except (KeyError, ValueError, TypeError, InvalidOperation):
            pass
    reference = select_setting_with_continuity(ROOT, "reference.hvcre.native_implementation_date", recorded_date) if recorded_date else None
    reference_review = {"outcome": "review", "reason": "recorded date or source unavailable"}
    if reference:
        try:
            reference_review = {"outcome": "selected", "implementation_date": as_date(reference["value"], "native implementation date").isoformat(), "provenance": reference["row"]}
        except (TypeError, ValueError):
            pass
    return {"outcome": "review_required", "historical_native_decision": native,
            "lender_policy_review": policy_review, "enhancement_review": enhancement_review, "native_reference_review": reference_review,
            "ltv_review": ltv, "transition_review": transition, "risk_weight_review": risk,
            "limitations": ["Current classification requires independently supported source scope and transition evidence."]}


def review_risk_weight(event_date, hvcre_classified):
    """Report the selected rate only after a separate classification."""
    if event_date is None or type(hvcre_classified) is not bool:
        return {'outcome': 'review', 'reason': 'evidence_gap'}
    day = as_date(event_date, 'event_date').isoformat()
    selected = select_setting_with_continuity(ROOT, 'hvcre.exposure.risk_weight', day)
    if not selected:
        return {'outcome': 'review', 'reason': 'source_unavailable'}
    _, settings = _release()
    guidance = settings['hvcre.fca.implementation_guidance']
    rows = [r for r in guidance['rows'] if r.get('status') == 'known']
    if len(rows) != 1 or not isinstance(rows[0].get('value'), dict):
        return {'outcome': 'review', 'reason': 'guidance_unavailable'}
    cutoff = as_date(rows[0]['value']['implementation_date'], 'implementation_date').isoformat()
    return {'outcome': 'applies' if hvcre_classified else 'does_not_apply',
            'risk_weight_percent': selected['value'] if hvcre_classified else None,
            'rule_effective': True, 'fca_enforcement': day >= cutoff,
            'provenance': selected['row'], 'guidance_row': rows[0]['id'],
            'guidance_reference': guidance['reference']}
