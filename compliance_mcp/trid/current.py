"""Separate verified legal holidays, actual office facts and D19 policy."""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from compliance_common.calendar import released_specific_business_day
from compliance_common.pack import as_date, validate_instance
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]
DAY = {"type": "string", "format": "date"}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["day", "review_date"], "properties": {
    "day": DAY, "review_date": DAY, "office_open": {"type": "boolean"},
    "substantially_all_functions": {"type": "boolean"}, "office_fact_verified": {"type": "boolean"},
    "observed_holiday": {"type": "boolean"}, "dated_closure": {"type": "boolean"},
    "exception_approved": {"type": "boolean"}, "exception_approval_date": DAY}}


def release_settings():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in data["settings"]}


def _row(settings, key, event):
    rows = [row for row in settings.get(key, {}).get("rows", []) if row.get("status") == "known"
            and row["start"] <= event and (row["end"] == "ongoing" or event < row["end"])]
    if len(rows) == 1:
        return rows[0]
    if not rows and key in {'trid.loan_estimate_timing', 'trid.presumed_receipt.after_mailing',
                            'trid.estimated_charges.aggregate_tolerance', 'trid.revision.aggregate_changed_circumstance',
                            'trid.revision.construction_delay'}:
        selected = select_setting_with_continuity(ROOT, key, event)
        if selected and selected['source'] == 'continuity':
            return {**selected['row'], 'id': selected['row']['row_id'], 'provenance': selected['row']}
    return None


def evaluate_calendar_day(evidence):
    """Classify one actual office day without assuming an office schedule."""
    validate_instance(evidence, SCHEMA, "TRID calendar evidence")
    day, review = as_date(evidence["day"], "day"), as_date(evidence["review_date"], "review_date")
    lock, settings = release_settings()
    rows = settings.get("trid.precise.legal_holidays", {}).get("rows", [])
    precise = released_specific_business_day(day, rows)
    legal_row = _row(settings, "trid.precise.legal_holidays", day.isoformat())
    actual = None
    if day <= review and evidence.get("office_fact_verified") is True and evidence.get("office_open") is not None:
        if evidence["office_open"] is False:
            actual = False
        elif evidence.get("substantially_all_functions") is not None:
            actual = evidence["substantially_all_functions"]
    expected = {"creditor_open_days": "Monday through Friday",
                "holidays_closures": "exclude observed holidays and dated office closures",
                "precise_calendar_separate": "precise business days and calendar days separate"}
    policy_rows = {name: _row(settings, "lender.d19." + name, day.isoformat()) for name in expected}
    enabled = all(policy_rows[name] and policy_rows[name]["value"] == value for name, value in expected.items())
    policy = "review"
    if (enabled and actual is not None and evidence.get("observed_holiday") is not None
            and evidence.get("dated_closure") is not None):
        scheduled = day.weekday() < 5 and not evidence["observed_holiday"] and not evidence["dated_closure"]
        if actual == scheduled:
            policy = "met"
    exception = bool(evidence.get("exception_approved") is True and evidence.get("exception_approval_date")
        and as_date(evidence["exception_approval_date"], "exception_approval_date") <= day <= review)
    return {"bundle_id": lock["bundle_id"], "precise_business_day": precise,
            "precise_row": legal_row["id"] if legal_row else None, "actual_creditor_business_day": actual,
            "d19_policy": policy, "exception_approval_recorded": exception,
            "policy_rows": {name: row["id"] if row else None for name, row in policy_rows.items()}}


def _instant(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("event time needs a timezone")
    return result


def evaluate_loan_estimate_timing(evidence):
    """Check the snapshot three-day clock from six actual item events.

    Office records are actual daily observations, not a default schedule.
    Scope and the separate seven-day clock are not decided here.
    """
    stamp = {"type": "string", "format": "date-time"}
    schema = {"type": "object", "additionalProperties": False,
              "required": ["items", "sent_at", "reviewed_at", "office_days"], "properties": {
                  "items": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                      "required": ["kind", "received_at"], "properties": {
                          "kind": {"enum": ["name", "income", "identifier", "property_address", "property_value", "loan_amount"]},
                          "received_at": stamp, "verified": {"type": "boolean"}}}},
                  "sent_at": stamp, "reviewed_at": stamp, "sent_verified": {"type": "boolean"},
                  "sent_method": {"enum": ["delivered", "placed_in_mail"]},
                  "office_days": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                      "required": ["day", "verified", "open"], "properties": {"day": DAY,
                          "verified": {"type": "boolean"}, "open": {"type": "boolean"},
                          "substantially_all_functions": {"type": "boolean"}}}}}}
    validate_instance(evidence, schema, "loan estimate timing evidence")
    items = evidence["items"]
    kinds = [item["kind"] for item in items]
    if len(kinds) != len(set(kinds)):
        raise ValueError("duplicate application item")
    offices = evidence["office_days"]
    keys = [item["day"] for item in offices]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate office day")
    sent, reviewed = _instant(evidence["sent_at"]), _instant(evidence["reviewed_at"])
    moments = [_instant(item["received_at"]) for item in items]
    lock, settings = release_settings()
    result, row = "unable_to_determine", None
    if len(kinds) == 6 and moments:
        received = max(moments)
        row = _row(settings, "trid.loan_estimate_timing", received.date().isoformat())
        value = row.get("value", {}) if row else {}
        same_offset = all(point.utcoffset() == received.utcoffset() for point in moments + [sent, reviewed])
        count = value.get("application_notice_business_days")
        supported = (value.get("application_calendar") == "creditor_open_for_substantially_all_business"
                     and value.get("act") == "deliver_or_place_in_mail" and str(count).isdigit() and int(count) > 0)
        if (same_offset and supported and all(item.get("verified") is True for item in items)
                and evidence.get("sent_verified") is True
                and evidence.get("sent_method") in ("delivered", "placed_in_mail") and received <= sent <= reviewed
                and (sent.date() - received.date()).days <= 366):
            index = {entry["day"]: entry for entry in offices}
            cursor, used, unknown, due = received.date(), 0, False, None
            while cursor < sent.date():
                cursor += timedelta(days=1)
                entry = index.get(cursor.isoformat())
                if not entry or entry["verified"] is not True:
                    unknown = True
                elif entry["open"] is True:
                    if entry.get("substantially_all_functions") is None:
                        unknown = True
                    elif entry["substantially_all_functions"] is True:
                        used += 1
                        if used == int(count):
                            due = cursor
            if not unknown:
                result = "satisfied" if due is None or sent.date() <= due else "not_satisfied"
    return {"bundle_id": lock["bundle_id"], "timing_row": row["id"] if row else None,
            "three_day_timing": result, "scope": "not_evaluated", "seven_day_timing": "not_evaluated"}


def evaluate_receipt_evidence(evidence):
    """Keep the observed receipt and any dated legal presumption distinct."""
    stamp = {"type": "string", "format": "date-time"}
    schema = {"type": "object", "additionalProperties": False, "required": ["delivery_at", "reviewed_at"],
              "properties": {"delivery_at": stamp, "reviewed_at": stamp, "delivery_verified": {"type": "boolean"},
                  "method": {"enum": ["in_person", "mail", "electronic"]}, "consumer_id": {"type": "string", "minLength": 1},
                  "document_id": {"type": "string", "minLength": 1}, "document_version": {"type": "string", "minLength": 1},
                  "electronic_consent_verified": {"type": "boolean"}, "receipt_at": stamp,
                  "receipt_verified": {"type": "boolean"}}}
    validate_instance(evidence, schema, "receipt evidence")
    delivered, reviewed = _instant(evidence["delivery_at"]), _instant(evidence["reviewed_at"])
    lock, settings = release_settings()
    row = _row(settings, "trid.presumed_receipt.after_mailing", delivered.date().isoformat())
    actual, presumed, state = None, None, "unable_to_determine"
    identity = all(evidence.get(key) for key in ("consumer_id", "document_id", "document_version"))
    delivery_ok = bool(identity and evidence.get("delivery_verified") is True and delivered <= reviewed
                       and delivered.utcoffset() == reviewed.utcoffset()
                       and evidence.get("method") in ("in_person", "mail", "electronic")
                       and (evidence.get("method") != "electronic" or evidence.get("electronic_consent_verified") is True))
    conflict = False
    if delivery_ok and evidence.get("receipt_at") and evidence.get("receipt_verified") is True:
        received = _instant(evidence["receipt_at"])
        if received.utcoffset() == delivered.utcoffset() and delivered <= received <= reviewed:
            actual = received.isoformat()
        else:
            conflict = True
    if delivery_ok and evidence.get("method") == "in_person" and actual:
        state = "actual_recorded"
    elif delivery_ok and not conflict and evidence.get("method") in ("mail", "electronic") and row and str(row["value"]).isdigit():
        count = int(row["value"])
        cursor, remaining, checked = delivered.date(), count, 0
        rows = settings.get("trid.precise.legal_holidays", {}).get("rows", [])
        while remaining > 0 and checked <= 366:
            cursor += timedelta(days=1)
            checked += 1
            business = released_specific_business_day(cursor, rows)
            if business is None:
                break
            if business:
                remaining -= 1
        if count > 0 and remaining == 0:
            presumed = cursor.isoformat()
            state = "presumption_due" if cursor <= reviewed.date() else "presumption_pending"
    effective = actual[:10] if actual else presumed if state == 'presumption_due' else None
    return {"bundle_id": lock["bundle_id"], "actual_receipt_at": actual, "presumed_receipt_date": presumed,
            "effective_receipt_date": effective, "receipt_basis": 'actual' if actual else 'presumed' if effective else 'unresolved',
            "presumption_row": row["id"] if row else None, "presumption_provenance": row.get("provenance", row) if row else None,
            "status": state, "legal_receipt": "not_evaluated"}


def evaluate_revision_policy(evidence):
    """Review recorded revision facts without deciding that any clock resets."""
    hold = {'status': 'review', 'reason': 'evidence_gap'}
    try:
        event = _instant(evidence['event_at'])
        selected_time = select_setting_with_continuity(ROOT, 'lender.d19.event_time_revision', event.date().isoformat())
        selected_reset = select_setting_with_continuity(ROOT, 'lender.d19.no_automatic_reset', event.date().isoformat())
        if (not selected_time or not selected_reset
                or selected_time['value'] != 'retain actual event time and original revision terms'
                or selected_reset['value'] != 'no restart from rounded aggregate alone'
                or evidence.get('event_verified') is not True
                or not isinstance(evidence.get('original_terms_ref'), str)
                or not evidence['original_terms_ref'].strip()
                or evidence.get('rounded_aggregate_only') is not False):
            return hold
        return {'status': 'recorded_not_independently_verified', 'clock_reset': 'not_evaluated',
                'policy_rows': [selected_time['row'], selected_reset['row']]}
    except (KeyError, TypeError, ValueError):
        return hold


def evaluate_native_weekday(evidence):
    """Classify an event weekday using a separately recorded native snapshot."""
    hold = {'status': 'review', 'reason': 'evidence_gap'}
    try:
        day = as_date(evidence['event_date'], 'event_date')
        recorded = as_date(evidence['recorded_date'], 'recorded_date')
        selected = select_setting_with_continuity(ROOT, 'reference.trid.native_creditor_open_weekdays', recorded.isoformat())
        if not selected or not isinstance(selected['value'], list):
            return hold
        weekdays = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
        values = selected['value']
        if (any(not isinstance(item, dict) or set(item) != {'day'} or item['day'] not in weekdays for item in values)
                or len({item['day'] for item in values}) != len(values)):
            return hold
        return {'status': 'recorded', 'native_weekday_open': weekdays[day.weekday()] in {item['day'] for item in values},
                'provenance': selected['row'], 'institution_adoption': 'not_evaluated'}
    except (KeyError, TypeError, ValueError):
        return hold


def _trusted_aggregate_selection(selected):
    """Bind a trusted selector result to the aggregate-tolerance authority."""
    key = 'trid.estimated_charges.aggregate_tolerance'
    if not isinstance(selected, dict):
        return False
    row, value = selected.get('row'), selected.get('value')
    if (not isinstance(row, dict) or not isinstance(value, str)
            or not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', value) or not 0 <= Decimal(value) <= 100
            or row.get('value') != value):
        return False
    if selected.get('source') == 'foundation':
        setting = selected.get('setting')
        return (isinstance(setting, dict) and setting.get('key') == key
                and setting.get('kind') == 'law' and setting.get('scope') == 'trid_aggregate_charges'
                and setting.get('selector') == 'event_date' and setting.get('type') == 'decimal'
                and setting.get('unit') == 'percent' and setting.get('operator') == 'le'
                and setting.get('reference') == 'ecfr-12-cfr-1026-19-2026-10-07')
    if selected.get('source') == 'continuity':
        return (row.get('key') == key and row.get('authority_class') == 'regulatory_continuity'
                and row.get('citation') == '12 CFR 1026.19')
    return False


def review_trid_current(case, *, revision_evidence=None, weekday_evidence=None):
    """Keep current source windows, native findings and evidence gaps separate."""
    from .rules import evaluate_trid
    native = evaluate_trid(case)
    day = case.get('application_received_date')
    keys = ('trid.loan_estimate_timing', 'trid.presumed_receipt.after_mailing',
            'trid.estimated_charges.aggregate_tolerance', 'trid.revision.aggregate_changed_circumstance',
            'trid.revision.construction_delay')
    selections = {}
    for key in keys:
        try:
            selections[key] = select_setting_with_continuity(ROOT, key, day) if day else None
        except (ValueError, TypeError, KeyError):
            if key != 'trid.estimated_charges.aggregate_tolerance':
                raise
            selections[key] = None
    missing = [field for field in ('application_received_date', 'charges', 'tolerance_refund') if field not in case]
    charges = case.get('charges')
    if isinstance(charges, list):
        for item in charges:
            if isinstance(item, dict) and item.get('revised_amount') is not None and (
                    item.get('revision_documented') is None or item.get('revision_reason') is None):
                missing.append('revision_documentation')
    selected = selections['trid.estimated_charges.aggregate_tolerance']
    current_tolerance = {'state': 'hold', 'reason': 'unsupported_or_missing_source'}
    if _trusted_aggregate_selection(selected):
        from .rules import _evaluate_trid
        scoped = _evaluate_trid(case, current_tolerance=Decimal(selected['value']) / Decimal(100))
        findings = [rule for rule in scoped['rule_results'] if rule['rule_id'] == 'TRID-TOLERANCE']
        if len(findings) == 1 and 'tolerance' in scoped['trid_evaluation']:
            current_tolerance = {'state': 'evaluated', 'source': selected,
                                 'calculation': scoped['trid_evaluation']['tolerance'], 'finding': findings[0]}
        else:
            current_tolerance = {'state': 'hold', 'reason': 'no_applicable_tolerance_evidence', 'source': selected}
    return {'historical_native_decision': native, 'settings': selections,
            'current_aggregate_tolerance': current_tolerance,
            'revision_policy': evaluate_revision_policy(revision_evidence),
            'native_weekday': evaluate_native_weekday(weekday_evidence),
            'revision_and_cure_evidence': {'status': 'review', 'reason': 'evidence_gap', 'missing': missing} if missing else {'status': 'recorded_not_independently_verified'},
            'legal_result': 'see_native_rule_results'}
