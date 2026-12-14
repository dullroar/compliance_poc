"""Use the released General QM amounts in the native pricing rules."""

from datetime import date
import json

from compliance_common.pack import REPO_ROOT, validate_instance
from compliance_common.suite_data import verify_release

from .rules import _Case, _pack, _qm_points, _qm_price


def released_thresholds(day):
    """Select and validate the three released schedules for this consummation."""
    expected = {
        "atr.qm.annual_amounts": ("qm", "object"),
        "atr.qm.points_fees_tiers": ("qm", "table"),
        "atr.qm.rate_spread_tiers": ("general_qm", "table"),
    }
    try:
        lock = verify_release(REPO_ROOT)
        registry = json.loads((REPO_ROOT / "suite_data/config/lending.json").read_bytes())["settings"]
        projection = json.loads((REPO_ROOT / "suite_data/projections/compliance.json").read_bytes())["settings"]
        rows = {}
        for key, (scope, value_type) in expected.items():
            matches = [setting for setting in registry if setting["key"] == key]
            projected = [setting for setting in projection if setting["key"] == key]
            if len(matches) != 1 or len(projected) != 1:
                return None
            item = matches[0]
            if (item["reference"] != "atr-qm-2027" or "compliance" not in item["consumers"]
                    or any(item[field] != projected[0][field] for field in
                           ("kind", "scope", "selector", "type", "unit", "rows"))
                    or (item["kind"], item["scope"], item["selector"], item["type"], item["unit"]) !=
                    ("interpretation", scope, "consummation_date", value_type, "none")):
                return None
            active = [row for row in item["rows"] if date.fromisoformat(row["start"]) <= day
                      and (row["end"] == "ongoing" or day < date.fromisoformat(row["end"]))]
            if (len(active) != 1 or active[0]["status"] != "known" or not active[0]["id"]
                    or active[0].get("reference", item["reference"]) != item["reference"]):
                return None
            rows[key] = active[0]
        # The native rules support these tier categories and operators. An updated
        # dollar amount follows the release. A new tier rule needs implementation.
        fees = [
            ("high", "none", "percent", "3"),
            ("middle", "high", "USD", "middle_fee"),
            ("five_percent", "middle", "percent", "5"),
            ("low", "five_percent", "USD", "low_fee"),
            ("zero", "low", "percent", "8"),
        ]
        spreads = [
            ("first", "other", "high", "none", "2.25"),
            ("first", "other", "middle", "high", "3.5"),
            ("first", "other", "zero", "middle", "6.5"),
            ("first", "manufactured_home", "zero", "high", "6.5"),
            ("first", "manufactured_home", "high", "none", "2.25"),
            ("subordinate", "any", "middle", "none", "3.5"),
            ("subordinate", "any", "zero", "middle", "6.5"),
        ]
        fee_fields = ("minimum", "maximum", "limit_kind", "limit")
        spread_fields = ("lien", "property", "minimum", "maximum", "threshold_percentage_points")
        if rows["atr.qm.points_fees_tiers"]["value"] != [dict(zip(fee_fields, tier)) for tier in fees]:
            return None
        if rows["atr.qm.rate_spread_tiers"]["value"] != [dict(zip(spread_fields, tier)) for tier in spreads]:
            return None
        amounts = rows["atr.qm.annual_amounts"]["value"]
        if set(amounts) != {"high", "middle", "five_percent", "low", "middle_fee", "low_fee"} or any(
            not isinstance(value, str) or not value.isascii() or not value.isdecimal() for value in amounts.values()
        ):
            return None
        numbers = {key: int(value) for key, value in amounts.items()}
        if not (0 < numbers["low"] < numbers["five_percent"] < numbers["middle"] < numbers["high"]
                and 0 < numbers["low_fee"] < numbers["middle_fee"]):
            return None
    except (KeyError, TypeError, ValueError, OSError):
        return None
    points = {
        "three_percent_minimum_loan_amount": numbers["high"],
        "middle_dollar_limit_minimum_loan_amount": numbers["middle"],
        "middle_dollar_limit": numbers["middle_fee"],
        "five_percent_minimum_loan_amount": numbers["five_percent"],
        "low_dollar_limit_minimum_loan_amount": numbers["low"],
        "low_dollar_limit": numbers["low_fee"],
    }
    return {
        "bundle_id": lock["bundle_id"],
        "rows": {key: row["id"] for key, row in rows.items()},
        "points_and_fees": points,
        "rate_spread": {"high_tier_loan_amount": numbers["high"], "low_tier_loan_amount": numbers["middle"]},
    }


def evaluate_released_pricing(case):
    """Return the two native numeric results for recorded General QM inputs."""
    validate_instance(case, _pack().input_schema, "canonical ATR input")
    consummation = case.get("consummation_date")
    if not consummation or consummation > case["review_date"] or case.get("qm_designation") != "general":
        return None
    threshold = released_thresholds(date.fromisoformat(consummation))
    if threshold is None:
        return None
    context = _Case(case, [], [], threshold)
    rules = [_qm_points(context), _qm_price(context)]
    return {
        "bundle_id": threshold["bundle_id"], "rows": threshold["rows"],
        "rule_results": rules, "missing_facts": context.missing,
    }
