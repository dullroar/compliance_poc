"""Bounded, independently reconstructible NFIP amount comparison.

The result is arithmetic evidence, not an insurance, designation or compliance
finding. It does not change the legacy evaluator or infer policy facts.
"""
from datetime import date
from decimal import Decimal, InvalidOperation

from compliance_common.pack import threshold_record, validate_instance

from .rules import _pack


def reconstruct_amount(case):
    """Compare separately supplied building and pledged-contents amounts for one dated NFIP case."""
    validate_instance(case, _pack().input_schema, "canonical FZD input")
    missing = []
    collateral, det, sfha, ins = (case.get(name) or {} for name in ("collateral", "determination", "sfha", "insurance"))
    required = {
        "collateral.structure": collateral.get("structure") in ("building", "mobile_home"),
        "collateral.personal_property": collateral.get("personal_property") is True,
        "determination.completed": det.get("completed") is True,
        "determination.standard_form_used": det.get("standard_form_used") is True,
        "sfha.in_sfha": sfha.get("in_sfha") is True,
        "sfha.flood_insurance_available": sfha.get("flood_insurance_available") is True,
        "insurance.type": ins.get("type") == "nfip",
        "insurance.in_force": ins.get("in_force") is True,
    }
    missing.extend(name for name, ok in required.items() if not ok)
    fields = {"loan_balance": case.get("loan_balance"),
              "insurance.max_available_coverage": ins.get("max_available_coverage"),
              "insurance.coverage_amount": ins.get("coverage_amount"),
              "insurance.personal_property_max_available_coverage": ins.get("personal_property_max_available_coverage"),
              "insurance.personal_property_coverage_amount": ins.get("personal_property_coverage_amount")}
    numbers = {}
    for name, value in fields.items():
        try:
            if value is None or isinstance(value, bool):
                raise ValueError
            number = Decimal(str(value))
            if not number.is_finite() or number < 0 or number != number.quantize(Decimal("0.01")):
                raise ValueError
            numbers[name] = number
        except (InvalidOperation, ValueError, TypeError):
            missing.append(name)
    try:
        transaction = date.fromisoformat(case["transaction_date"])
        if threshold_record(_pack().files["thresholds"], transaction) is None:
            missing.append("transaction_date.outside_pack_window")
        start = date.fromisoformat(ins["effective_date"])
        end = date.fromisoformat(ins["expiration_date"])
        determined = date.fromisoformat(det["date"])
        if not start <= transaction <= end:
            missing.append("insurance.policy_period")
        if determined > transaction:
            missing.append("determination.date")
    except (ValueError, TypeError, KeyError):
        missing.append("insurance_or_determination_date")
    if missing:
        return {"state": "held", "unproved": sorted(set(missing))}
    balance = numbers["loan_balance"]
    building_max = numbers["insurance.max_available_coverage"]
    contents_max = numbers["insurance.personal_property_max_available_coverage"]
    building = numbers["insurance.coverage_amount"]
    contents = numbers["insurance.personal_property_coverage_amount"]
    if balance <= 0 or building_max <= 0 or contents_max <= 0 or building <= 0 or contents <= 0:
        return {"state": "held", "unproved": ["positive_separate_amounts"]}
    if building > building_max or contents > contents_max:
        return {"state": "held", "unproved": ["coverage_exceeds_recorded_category_maximum"]}
    threshold = min(balance, building_max + contents_max)
    return {"state": "amount_met" if building + contents >= threshold else "amount_shortfall",
            "building_coverage": str(building), "contents_coverage": str(contents),
            "required_combined": str(threshold), "recorded_combined": str(building + contents),
            "limitation": "amount comparison only; policy validity and legal applicability remain separate"}
