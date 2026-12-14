"""Bound a narrow ECOA completed-application clock to the verified release."""
from datetime import date
import json
from pathlib import Path

from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
KEY = "ecoa.action_notice_timing"


def release_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {setting["key"]: setting for setting in projection["settings"]}


def evaluate_ecoa_current(case):
    """Return a native result only for the proven completed-approval clock.

    The selected date is the recorded completed-application event, not the
    evaluation date. Missing, unsupported, ambiguous or out-of-window input
    returns None. Other ECOA paths continue to need their own source binding.
    """
    if (not isinstance(case, dict) or case.get("decision_type") != "approved_as_requested"
            or case.get("business_credit") is not False
            or (case.get("status_inquiry") or {}).get("contemplated") is not False):
        return None
    try:
        event = date.fromisoformat(case["application_complete_date"])
        received = date.fromisoformat(case["application_received_date"])
        decision = date.fromisoformat(case["decision_date"])
        notice = case["notice"]
        if not isinstance(notice, dict) or notice.get("sent") is not True:
            return None
        notified = date.fromisoformat(notice["date"])
        review = date.fromisoformat(case["review_date"]) if case.get("review_date") is not None else None
    except (ValueError, TypeError, KeyError):
        return None
    if not received <= event <= decision <= notified or (review is not None and review < notified):
        return None
    lock, settings = release_settings()
    setting = settings.get(KEY)
    if not isinstance(setting, dict) or setting.get("selector") != "event_date" or setting.get("scope") != "ecoa_action_notice":
        return None
    selected = [row for row in setting.get("rows", [])
                if row.get("status") == "known" and row.get("start", "") <= event.isoformat() < row.get("end", "")]
    if len(selected) != 1:
        return None
    row = selected[0]
    value = row.get("value")
    if (not isinstance(value, dict) or value.get("completed_application_trigger") != "receipt_of_completed_application"
            or value.get("unit") != "calendar_day"):
        return None
    days = value.get("completed_application_days")
    if not isinstance(days, str) or not days.isascii() or not days.isdecimal() or not 0 <= int(days) <= 365:
        return None
    from .rules import _evaluate_ecoa
    record = _evaluate_ecoa(case, release={"bundle_id": lock["bundle_id"], "row_id": row["id"], "days": int(days)})
    rules = [rule for rule in record["rule_results"] if rule["rule_id"] == "ECOA-NOTICE-TIMING"]
    if len(rules) != 1:
        return None
    return {"bundle_id": lock["bundle_id"], "setting": KEY, "row_id": row["id"],
            "event_date": event.isoformat(), "days": int(days), "rule": rules[0],
            "native_decision_id": record["decision_id"],
            "scope": "completed_approval_notice_timing_only"}
