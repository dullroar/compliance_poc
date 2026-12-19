"""Dated local RESPA checks; historical evaluator behavior stays separate."""
from datetime import timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError, as_date
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity
from .rules import _pack

ROOT = Path(__file__).resolve().parents[2]


def _release():
    lock = verify_release(ROOT)
    pack = _pack()
    data = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    settings = {x["key"]: x for x in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate setting")
    return lock, pack, settings


def _keys(value, allowed, label):
    if not isinstance(value, dict) or value.keys() - allowed:
        raise EvaluatorValidationError(f"invalid {label} fields")


def _day(value, label):
    return as_date(value, label) if value is not None else None


def _row(settings, key, event, review):
    setting = settings[key]
    if setting.get("selector") != "event_date":
        raise EvaluatorValidationError(f"invalid selector for {key}")
    rows = [r for r in setting["rows"] if r["start"] <= event.isoformat() < r["end"] and
            r["start"] <= review.isoformat() < r["end"]]
    if len(rows) > 1:
        raise EvaluatorValidationError(f"ambiguous row for {key}")
    if rows:
        return rows[0] if rows[0]["status"] == "known" else None
    if setting.get("kind") != "law":
        return None
    first = select_setting_with_continuity(ROOT, key, event.isoformat())
    last = select_setting_with_continuity(ROOT, key, review.isoformat())
    if first is None or last is None or first["value"] != last["value"]:
        return None
    item = first["row"]
    return {"id": item.get("id", item.get("row_id")), "value": first["value"], "status": "known"}


def _bound(pack, source_id, event, review):
    if event > review:
        return False
    sources = [s for s in pack.manifest["sources"] if s["id"] == source_id]
    if len(sources) != 1:
        raise EvaluatorValidationError("missing or ambiguous source")
    keys = {"ecfr-12-cfr-1024-20-2026-12-07": "respa.counseling_list.maximum_age",
            "ecfr-12-cfr-1024-14-2026-12-07": "respa.referral_records.retention"}
    key = keys.get(source_id)
    return bool(key and all(select_setting_with_continuity(ROOT, key, day.isoformat()) is not None
                            for day in (event, review)))


def _record(lock, evidence, source):
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    return {"outcome": "unable_to_determine", "bundle_id": lock["bundle_id"], "source": source,
            "evidence_sha256": digest, "issues": [], "scope": "This check is not a complete RESPA decision."}


def _calendar_deadline(start, days, calendar):
    day, left = start, days
    for _ in range(60):
        day += timedelta(days=1)
        value = calendar.get(day.isoformat())
        if type(value) is not bool:
            return None
        left -= value
        if left == 0:
            return day
    return None


def review_counseling_list(evidence):
    """Review the list duty on the supported event; referral facts are not a prerequisite."""
    _keys(evidence, {"event_date", "review_date", "covered_loan", "application_date", "reverse_1026_33", "timeshare",
                     "provided", "provided_date", "method", "provider_kind", "provider_evidence_id", "primary_liable_recipient", "recipient_evidence_id",
                     "transaction_ref", "coverage_transaction_ref", "coverage_evidence_id", "exemption_evidence_id", "delivery_evidence_id",
                     "list_source", "list_obtained_date", "list_document_id", "clear_and_conspicuous", "serves_location",
                     "electronic_consent_applicability", "electronic_consent", "consent_evidence_id", "calendar",
                     "calendar_evidence_id", "calendar_basis_reviewed", "denial_or_withdrawal_date"}, "counseling")
    lock, pack, settings = _release()
    result = _record(lock, evidence, "ecfr-12-cfr-1024-20-2026-12-07")
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or event > review or not _bound(pack, result["source"], event, review):
        result["issues"].append("The counseling event is outside the verified source snapshot.")
        return result
    row = _row(settings, "respa.counseling_list.maximum_age", event, review)
    if row is None:
        result["issues"].append("The list-age source row is unavailable.")
        return result
    if settings["respa.counseling_list.maximum_age"].get("operator") != "le" or str(row["value"]) != "30":
        raise EvaluatorValidationError("list age conflicts with the pinned rule")
    result["row"] = row["id"]
    covered, reverse, timeshare = evidence.get("covered_loan"), evidence.get("reverse_1026_33"), evidence.get("timeshare")
    for name, value in (("covered_loan", covered), ("reverse_1026_33", reverse), ("timeshare", timeshare), ("provided", evidence.get("provided"))):
        if value is not None and type(value) is not bool:
            raise EvaluatorValidationError(f"{name} must be boolean")
    if (not isinstance(evidence.get("transaction_ref"), str) or not evidence.get("transaction_ref") or
            evidence.get("coverage_transaction_ref") != evidence.get("transaction_ref") or not evidence.get("coverage_evidence_id")):
        result["issues"].append("Transaction-matched coverage evidence is missing.")
        return result
    if (reverse is True or timeshare is True) and not evidence.get("exemption_evidence_id"):
        result["issues"].append("The claimed exemption lacks its own evidence.")
        return result
    if covered is False or reverse is True or timeshare is True:
        result.update(outcome="does_not_apply", issues=[])
        return result
    if covered is not True or reverse is None or timeshare is None:
        result["issues"].append("Loan coverage or an exemption is not established.")
        return result
    app = _day(evidence.get("application_date"), "application_date")
    if app is None or app != event:
        result["issues"].append("Application date or its event linkage is missing.")
        return result
    calendar = evidence.get("calendar")
    if not isinstance(calendar, dict) or not evidence.get("calendar_evidence_id") or evidence.get("calendar_basis_reviewed") is not True:
        result["issues"].append("Applicable business-day calendar evidence is missing.")
        return result
    for key, value in calendar.items():
        as_date(key, "calendar day")
        if type(value) is not bool:
            raise EvaluatorValidationError("calendar values must be boolean")
    deadline = _calendar_deadline(app, 3, calendar)
    if deadline is None:
        result["issues"].append("The business-day calendar is incomplete.")
        return result
    result["deadline"] = deadline.isoformat()
    stop = _day(evidence.get("denial_or_withdrawal_date"), "denial_or_withdrawal_date")
    if stop and stop < app or stop and stop > review:
        result["issues"].append("Denial or withdrawal date is inconsistent.")
        return result
    if stop and stop < deadline:
        result.update(outcome="does_not_apply", issues=[])
        return result
    if stop and stop == deadline:
        result["issues"].append("Same-day denial or withdrawal needs event-order review.")
        return result
    provided = evidence.get("provided")
    sent = _day(evidence.get("provided_date"), "provided_date")
    if provided is False and sent is not None or sent and (sent < app or sent > review):
        result["issues"].append("List provision dates or status conflict.")
        return result
    if provided is False:
        result.update(outcome="not_satisfied" if review > deadline else "unable_to_determine",
                      stage="late" if review > deadline else "not_due")
        return result
    if provided is not True or sent is None:
        result["issues"].append("List provision evidence is missing.")
        return result
    if sent != event:
        result["issues"].append("List provision is outside the verified source snapshot.")
        return result
    obtained = _day(evidence.get("list_obtained_date"), "list_obtained_date")
    if (obtained is None or obtained > sent or not evidence.get("list_document_id") or not evidence.get("recipient_evidence_id") or not evidence.get("delivery_evidence_id")
            or evidence.get("provider_kind") not in ("lender", "mortgage_broker", "dealer") or not evidence.get("provider_evidence_id")):
        result["issues"].append("List source date, document or recipient evidence is missing or inconsistent.")
        return result
    if evidence.get("list_source") not in ("bureau_website", "bureau_or_hud_data_with_instructions"):
        result["issues"].append("An accepted list source is not established.")
        return result
    if evidence.get("primary_liable_recipient") is False or evidence.get("clear_and_conspicuous") is False or evidence.get("serves_location") is False or (sent - obtained).days > 30 or sent > deadline:
        result.update(outcome="not_satisfied", issues=["The recorded list, recipient or timing does not meet a tested condition."])
        return result
    if any(evidence.get(k) is not True for k in ("primary_liable_recipient", "clear_and_conspicuous", "serves_location")):
        result["issues"].append("Recipient or list content evidence is missing.")
        return result
    method = evidence.get("method")
    if method not in ("in_person", "mailed", "electronic"):
        result["issues"].append("Provision method is missing.")
        return result
    if method == "electronic":
        scope = evidence.get("electronic_consent_applicability")
        if scope == "required" and evidence.get("electronic_consent") is False:
            result.update(outcome="not_satisfied", issues=["Required electronic consent is absent."])
            return result
        if scope not in ("required", "not_required") or not evidence.get("consent_evidence_id") or scope == "required" and evidence.get("electronic_consent") is not True:
            result["issues"].append("Electronic-consent applicability or proof is missing.")
            return result
    result.update(outcome="satisfied", issues=[])
    return result


def review_referral_activity(evidence):
    """Review only documented section 8 activity; do not infer unrecorded payments."""
    _keys(evidence, {"event_date", "review_date", "covered_loan", "transaction_ref", "coverage_transaction_ref", "coverage_evidence_id", "inventory_complete", "inventory_evidence_id", "activity_id", "service_id",
                     "recipient_id", "payment_recipient_id", "service_performed", "referral", "thing_of_value",
                     "agreement_for_referral", "payment_basis", "market_value_document_id", "referral_conditioned",
                     "service_evidence_id", "payment_amount", "market_value_amount", "market_value_date", "market_value_reviewed",
                     "agreement_evidence_id", "referral_evidence_id", "value_evidence_id"}, "referral")
    lock, pack, _ = _release()
    result = _record(lock, evidence, "ecfr-12-cfr-1024-14-2026-12-07")
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or not _bound(pack, result["source"], event, review):
        result["issues"].append("The referral event is outside the verified source snapshot.")
        return result
    if (not isinstance(evidence.get("transaction_ref"), str) or not evidence.get("transaction_ref") or
            evidence.get("coverage_transaction_ref") != evidence.get("transaction_ref") or not evidence.get("coverage_evidence_id")):
        result["issues"].append("Transaction-matched coverage evidence is missing.")
        return result
    if evidence.get("covered_loan") is False:
        result.update(outcome="does_not_apply", issues=[])
        return result
    if evidence.get("covered_loan") is not True:
        result["issues"].append("Loan coverage is not established.")
        return result
    if evidence.get("inventory_complete") is not True or any(not evidence.get(k) for k in ("inventory_evidence_id", "activity_id", "recipient_id", "agreement_evidence_id", "referral_evidence_id", "value_evidence_id")):
        result["issues"].append("Activity inventory or recipient identity is incomplete.")
        return result
    for key in ("referral", "thing_of_value", "agreement_for_referral"):
        if type(evidence.get(key)) is not bool:
            result["issues"].append(f"{key} is not established.")
    if result["issues"]:
        return result
    if evidence["referral"] and evidence["thing_of_value"] and evidence["agreement_for_referral"]:
        result.update(outcome="not_satisfied", issues=["A thing of value is recorded under an agreement for referral."])
        return result
    if evidence["thing_of_value"]:
        if (evidence.get("payment_basis") != "services" or evidence.get("service_performed") is not True or
                evidence.get("referral_conditioned") is not False or not evidence.get("service_id") or
                not evidence.get("service_evidence_id") or not evidence.get("market_value_document_id") or
                evidence.get("market_value_reviewed") is not True or evidence.get("payment_recipient_id") != evidence.get("recipient_id") or
                not isinstance(evidence.get("payment_amount"), str) or not isinstance(evidence.get("market_value_amount"), str) or
                not evidence.get("market_value_date")):
            result["issues"].append("Independent service, recipient and fair-value evidence needs review.")
            result["outcome"] = "review_required"
            return result
        try:
            amount = Decimal(evidence["payment_amount"])
            value = Decimal(evidence["market_value_amount"])
        except InvalidOperation as exc:
            raise EvaluatorValidationError("invalid payment or market value") from exc
        if not amount.is_finite() or not value.is_finite() or amount <= 0 or value <= 0:
            raise EvaluatorValidationError("invalid payment or market value")
        if as_date(evidence["market_value_date"], "market_value_date") > event or amount > value:
            result.update(outcome="review_required", issues=["Payment valuation is later than the event or exceeds documented reasonable value."])
            return result
    result.update(outcome="supported_recorded_facts", issues=[])
    return result


def review_respa_current(native_case, counseling_evidence, referral_evidence):
    """Preserve historical findings while reporting distinct current checks."""
    from .rules import evaluate_respa
    gap = {"outcome": "unable_to_determine", "stage": "evidence_gap", "issues": ["Required evidence is not recorded."]}
    return {"outcome": "review_required", "historical_native_decision": evaluate_respa(native_case),
            "current_native_decision": evaluate_respa_continuity(native_case),
            "counseling_review": review_counseling_list(counseling_evidence) if isinstance(counseling_evidence, dict) else dict(gap),
            "referral_review": review_referral_activity(referral_evidence) if isinstance(referral_evidence, dict) else dict(gap),
            "limitations": ["Native case linkage, full current RESPA source scope, exclusions, escrow and actual delivery require separate review."]}


def evaluate_respa_continuity(case):
    """Evaluate recorded native facts with dated source thresholds."""
    from .rules import _evaluate_respa
    if not isinstance(case, dict) or not case.get("review_date"):
        return None
    day = as_date(case["review_date"], "review_date").isoformat()
    keys = ("respa.lender.annual_volume", "respa.temporary_and_vacant.coverage",
            "respa.referral_records.retention", "respa.escrow.calculation_fractions",
            "respa.initial_escrow_statement.timing", "respa.counseling_list.maximum_age")
    selected = {key: select_setting_with_continuity(ROOT, key, day) for key in keys}
    if any(value is None for value in selected.values()):
        return None
    try:
        volume, temporary, retention, escrow, initial, counseling = (selected[key]["value"] for key in keys)
        if (temporary["construction_operator"] != "ge" or temporary["vacant_land_operator"] != "le"
                or initial["unit"] != "calendar_day"):
            return None
        thresholds = {"lender_annual_loans_above": int(volume),
                      "temporary_term_years": int(temporary["construction_term_years"]),
                      "vacant_land_years": int(temporary["vacant_land_years"]),
                      "record_retention_years": int(retention),
                      "cushion_divisor": int(escrow["maximum_cushion_denominator"]),
                      "monthly_payment_divisor": int(escrow["monthly_annual_payment_denominator"]),
                      "initial_statement_days": int(initial["days"]),
                      "counseling_list_age_days": int(counseling)}
        if any(value <= 0 for value in thresholds.values()):
            return None
    except (KeyError, ValueError, TypeError):
        return None
    return _evaluate_respa(case, current_thresholds=thresholds)
