"""Separate dated D15 lender screens from Part 613 legal results."""
from __future__ import annotations

from decimal import Decimal
import json
from pathlib import Path
import re

from compliance_common.pack import as_date, validate_instance
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
MONEY = {"type": "string", "pattern": r"^(0|[1-9][0-9]*)(\.[0-9]{1,2})?$"}
MEASURE = {"type": "object", "additionalProperties": False,
           "properties": {"agricultural": MONEY, "total": MONEY,
                          "as_of": {"type": "string", "format": "date"},
                          "independently_reviewed": {"type": "boolean"}}}
DAY = {"type": "string", "format": "date"}
PART_TIME = {"type": "object", "additionalProperties": False,
             "properties": {"applies": {"type": "boolean"}, "second_approval": {"type": "boolean"},
                            "second_approval_date": DAY, "stressed_cash_flow": {"type": "boolean"},
                            "stressed_cash_flow_date": DAY}}
OTHER_NEEDS = {"type": "object", "additionalProperties": False,
               "properties": {"applies": {"type": "boolean"}, "repayment_source_verified": {"type": "boolean"},
                              "repayment_source_date": DAY, "verified_need": MONEY, "verified_need_date": DAY,
                              "repayment_capacity": MONEY, "repayment_capacity_date": DAY, "proposed_amount": MONEY}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["event_date", "borrowers"],
          "properties": {"event_date": {"type": "string", "format": "date"},
                         "borrowers_complete": {"type": "boolean"},
                         "borrowers": {"type": "array", "minItems": 1, "items": {
                             "type": "object", "additionalProperties": False, "required": ["id"],
                             "properties": {"id": {"type": "string", "minLength": 1},
                                            "request": MEASURE, "aggregate": MEASURE,
                                            "part_time": PART_TIME, "other_needs": OTHER_NEEDS}}}}}


def release_settings():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in data["settings"]}


def _row(settings, key, event):
    rows = [r for r in settings.get(key, {}).get("rows", []) if r.get("status") == "known"
            and r["start"] <= event < r["end"]]
    return rows[0] if len(rows) == 1 else None


def _screen(measure, threshold, event):
    if not measure or threshold is None or measure.get("independently_reviewed") is not True:
        return "review"
    if any(key not in measure for key in ("agricultural", "total", "as_of")):
        return "review"
    if as_date(measure["as_of"], "as_of") > event:
        return "review"
    amount, total = Decimal(measure["agricultural"]), Decimal(measure["total"])
    if total == 0 or amount > total:
        return "review"
    return "meets_screen" if amount * 100 > total * threshold else "review"


def _on_or_before(facts, key, event):
    return key in facts and as_date(facts[key], key) <= event


def _part_time(facts, enabled, event):
    if not enabled or not facts or facts.get("applies") is None:
        return "review"
    if facts["applies"] is False:
        return "does_not_apply"
    met = (facts.get("second_approval") is True and facts.get("stressed_cash_flow") is True
           and _on_or_before(facts, "second_approval_date", event)
           and _on_or_before(facts, "stressed_cash_flow_date", event))
    return "met" if met else "review"


def _other_needs(facts, enabled, event):
    if not enabled or not facts or facts.get("applies") is None:
        return "review"
    if facts["applies"] is False:
        return "does_not_apply"
    dates = ("repayment_source_date", "verified_need_date", "repayment_capacity_date")
    amounts = ("verified_need", "repayment_capacity", "proposed_amount")
    if (facts.get("repayment_source_verified") is not True or any(key not in facts for key in amounts)
            or not all(_on_or_before(facts, key, event) for key in dates)):
        return "review"
    cap = min(Decimal(facts["verified_need"]), Decimal(facts["repayment_capacity"]))
    return "met" if Decimal(facts["proposed_amount"]) <= cap else "review"


def evaluate_d15_screen(evidence):
    """Review each documented measure without asserting a legal eligibility result."""
    validate_instance(evidence, SCHEMA, "D15 evidence")
    event = as_date(evidence["event_date"], "event_date")
    lock, settings = release_settings()
    legal_keys = ("elig.processing_marketing.ownership", "elig.processing_marketing.direct_extension",
                  "elig.rural_area.population", "elig.rural_home.direct_lender_portfolio_cap",
                  "elig.farm_related_service.income_share")
    legal_settings = {key: select_setting_with_continuity(ROOT, key, event.isoformat()) for key in legal_keys}
    choices = {}
    threshold_keys = {"request": "lender.d15.request_proceeds_screen", "aggregate": "lender.d15.aggregate_credit_screen"}
    def dated(key):
        selected = select_setting_with_continuity(ROOT, key, event.isoformat())
        if selected is None:
            return None
        if selected["source"] == "foundation":
            projected = _row(settings, key, event.isoformat())
            if not projected or projected["value"] != selected["value"]:
                return None
        return {"value": selected["value"], "id": selected["row"].get("id", selected["row"].get("row_id"))}
    for name, suffix in (("request", "request allocated proceeds"), ("aggregate", "documented aggregate credit")):
        row = dated(threshold_keys[name])
        match = re.fullmatch(r"more than ([0-9]+) percent agricultural " + suffix, str(row["value"])) if row else None
        choices[name] = (Decimal(match.group(1)), row["id"]) if match and int(match.group(1)) <= 100 else (None, None)
    expected = {"lender.d15.part_time_approval": "second credit approval and stressed cash flow for less than full time",
                "lender.d15.other_needs_cap": "lesser of verified need and demonstrated repayment capacity",
                "lender.d15.repayment_source_verification": "Verify the repayment source for other needs separately.",
                "lender.d15.borderline_review": "review exact 50 percent conflicting or missing evidence",
                "lender.d15.measure_evidence": "Record amounts denominators date and independent judgment for both measures.",
                "lender.d15.coverage_separation": "Do not reuse this screen for Regulation Z or HMDA coverage."}
    selected = {}
    for key, value in expected.items():
        row = dated(key)
        selected[key.rsplit(".", 1)[1]] = row["id"] if row and row["value"] == value else None
    identifiers = [borrower["id"] for borrower in evidence["borrowers"]]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("duplicate borrower id")
    screens = []
    for borrower in evidence["borrowers"]:
        ready = all(selected[k] for k in ("borderline_review", "measure_evidence", "coverage_separation"))
        request = _screen(borrower.get("request"), choices["request"][0], event) if ready else "review"
        aggregate = _screen(borrower.get("aggregate"), choices["aggregate"][0], event) if ready else "review"
        part_time = _part_time(borrower.get("part_time"), bool(selected["part_time_approval"]), event)
        other_needs = _other_needs(borrower.get("other_needs"),
                                   bool(selected["other_needs_cap"] and selected["repayment_source_verification"]), event)
        screens.append({"id": borrower["id"], "request": request, "aggregate": aggregate,
                        "result": "meets_screen" if request == aggregate == "meets_screen" else "review",
                        "part_time": part_time, "other_needs": other_needs})
    all_met = evidence.get("borrowers_complete") is True and all(
        item["result"] == "meets_screen" and item["part_time"] in ("met", "does_not_apply")
        and item["other_needs"] in ("met", "does_not_apply") for item in screens)
    return {"bundle_id": lock["bundle_id"], "legal_settings": legal_settings, "policy_rows": {**{k: v[1] for k, v in choices.items()}, **selected},
            "borrowers": screens, "borrower_inventory": "complete" if evidence.get("borrowers_complete") is True else "review",
            "overall_policy": "met" if all_met else "review", "legal_result": "not_evaluated"}


def evaluate_elig_current(case):
    """Evaluate a case using verified dated eligibility settings.

    This does not establish missing portfolio facts or a lender policy outcome.
    """
    from .rules import _evaluate_elig
    event = as_date(case["transaction_date"], "transaction_date").isoformat()
    keys = ("elig.processing_marketing.ownership", "elig.processing_marketing.direct_extension",
            "elig.rural_area.population", "elig.farm_related_service.income_share")
    selected = {key: select_setting_with_continuity(ROOT, key, event) for key in keys}
    if any(value is None for value in selected.values()):
        return None
    owner = selected[keys[0]]["value"]
    extension = selected[keys[1]]["value"]
    def number(value):
        value = Decimal(str(value))
        if not value.is_finite() or value < 0:
            raise ValueError("invalid eligibility threshold")
        return int(value) if value == value.to_integral_value() else float(value)
    limits = {"effective_start": event,
              "owner_majority_percent": number(owner["majority_percent"]),
              "owner_minimum_percent": number(owner["minority_min_percent"]),
              "owner_throughput_percent": number(owner["minority_throughput_percent"]),
              "extension_entity_throughput_percent": number(extension["entity_throughput_percent"]),
              "extension_borrower_output_percent": number(extension["borrower_output_percent"]),
              "rural_town_population": number(selected[keys[2]]["value"]),
              "service_income_majority_percent": number(selected[keys[3]]["value"])}
    return _evaluate_elig(case, current_limits=limits)
