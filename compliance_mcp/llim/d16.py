"""Evidence-only D16 reconciliation; no inferred warning or legal limit."""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path

from compliance_common.pack import as_date, validate_instance
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity
import hashlib

ROOT = Path(__file__).resolve().parents[2]
MONEY = {"type": "string", "pattern": r"^(0|[1-9][0-9]*)(\.[0-9]{1,2})?$"}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["event_date"], "properties": {
    "event_date": {"type": "string", "format": "date"}, "portfolio_complete": {"type": "boolean"},
    "extract_id": {"type": "string", "minLength": 1}, "independent_total_verified": {"type": "boolean"},
    "independent_total": MONEY, "finance_signed": {"type": "boolean"}, "finance_as_of": {"type": "string", "format": "date"},
    "base": MONEY, "finance_capital": MONEY,
    "finance_adjustment": {"type": "string", "pattern": r"^-?(0|[1-9][0-9]*)(\.[0-9]{1,2})?$"},
    "finance_independently_verified": {"type": "boolean"}, "portfolio_as_of": {"type": "string", "format": "date"},
    "obligations": {"type": "array", "items": {"type": "object", "additionalProperties": False,
        "required": ["id", "amount", "included", "guarantors", "prior_inclusion_documented", "exclusions_documented"],
        "properties": {"id": {"type": "string", "minLength": 1}, "amount": MONEY, "included": {"type": "boolean"},
                       "prior_inclusion_documented": {"type": "boolean"}, "exclusions_documented": {"type": "boolean"},
                       "analysis_documented": {"type": "boolean"}, "independent_approval": {"type": "boolean"},
                       "analyst_id": {"type": "string", "minLength": 1}, "approver_id": {"type": "string", "minLength": 1},
                       "analysis_date": {"type": "string", "format": "date"}, "approval_date": {"type": "string", "format": "date"},
                       "guarantors": {"type": "array", "uniqueItems": True, "items": {"type": "string", "minLength": 1}}}}}}}


def release_settings():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in data["settings"]}


def _row(settings, key, event):
    rows = [r for r in settings.get(key, {}).get("rows", []) if r.get("status") == "known"
            and r["start"] <= event < r["end"]]
    return rows[0] if len(rows) == 1 else None


def evaluate_d16_evidence(evidence):
    """Check evidence completeness and report unsupported dated comparisons."""
    validate_instance(evidence, SCHEMA, "D16 evidence")
    event = as_date(evidence["event_date"], "event_date")
    lock, settings = release_settings()
    policy = _row(settings, "lender.d16.unique_portfolio", event.isoformat())
    finance_policy = _row(settings, "lender.d16.signed_finance_reconciliation", event.isoformat())
    policies = {"lender.d16.separate_legal_limit": "15 percent legal limit separate",
                "lender.d16.exclusion_review": "documented separately approved abundance-of-caution analysis and standards"}
    selected_policies = {key: select_setting_with_continuity(ROOT, key, event.isoformat()) for key in policies}
    policies_supported = all(selected_policies[key] and selected_policies[key]["value"] == value
                             for key, value in policies.items())
    legal = select_setting_with_continuity(ROOT, "llim.borrower.maximum_fraction", event.isoformat())
    base_setting = select_setting_with_continuity(ROOT, "policy.native.lending_limit_base", event.isoformat())
    warning = select_setting_with_continuity(ROOT, "policy.native.internal_hold_limit_pct", event.isoformat())
    obligations = evidence.get("obligations")
    ids = [item["id"] for item in obligations] if obligations is not None else []
    guarantors = [person for item in obligations or [] for person in item["guarantors"]]
    unique = len(ids) == len(set(ids)) and len(guarantors) == len(set(guarantors))
    total = sum((Decimal(item["amount"]) for item in obligations or [] if item["included"]), Decimal("0"))
    authority_index = json.loads((ROOT / "suite_data/authorities/index.json").read_text())
    authority_digest = authority_index["aliases"]["llim-614-4150"]
    authority = ROOT / "suite_data/authorities/objects" / authority_digest
    if hashlib.sha256(authority.read_bytes()).hexdigest() != authority_digest:
        raise ValueError("underwriting authority digest mismatch")
    reconciled = bool(policy and policy["value"] == "unique obligations and guarantors; document exclusions and prior inclusion"
        and evidence.get("portfolio_complete") is True and evidence.get("extract_id")
        and evidence.get("independent_total_verified") is True and obligations and unique and "independent_total" in evidence
        and evidence.get("portfolio_as_of") and as_date(evidence["portfolio_as_of"], "portfolio_as_of") <= event
        and total == Decimal(evidence["independent_total"])
        and all(item["prior_inclusion_documented"] and item["exclusions_documented"]
                and (item["included"] or (item.get("analysis_documented") is True
                     and item.get("independent_approval") is True and item.get("analyst_id")
                     and item.get("approver_id") and item["analyst_id"] != item["approver_id"]
                     and item.get("analysis_date") and item.get("approval_date")
                     and item["analysis_date"] <= item["approval_date"] <= event.isoformat())) for item in obligations))
    prior_month_end = date(event.year, event.month, 1) - timedelta(days=1)
    finance = bool(finance_policy and finance_policy["value"] == "signed finance reconciliation with independent total and as-of date"
        and evidence.get("finance_signed") is True and evidence.get("finance_independently_verified") is True
        and all(key in evidence for key in ("base", "finance_capital", "finance_adjustment"))
        and Decimal(evidence["finance_capital"]) + Decimal(evidence["finance_adjustment"]) == Decimal(evidence["base"])
        and evidence.get("finance_as_of") == prior_month_end.isoformat())
    finance = finance and base_setting is not None and Decimal(str(base_setting["value"])) == Decimal(evidence["base"])
    ready = reconciled and finance
    return {"bundle_id": lock["bundle_id"], "recorded_portfolio_arithmetic": "met" if reconciled else "review",
            "finance_reconciliation": "met" if finance else "review", "policy_warning": ("exceeded" if total * 100 > Decimal(evidence["base"]) * Decimal(str(warning["value"])) else "within") if ready and policies_supported and warning is not None else "review",
            "legal_result": ("exceeded" if total * 100 > Decimal(evidence["base"]) * Decimal(str(legal["value"])) else "within") if ready and legal is not None else "review",
            "legal_setting_row": legal["row"].get("row_id", legal["row"].get("id")) if legal else None}
