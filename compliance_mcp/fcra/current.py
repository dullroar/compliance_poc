"""Per-consumer D18 evidence, separate from FCRA legal coverage and purpose."""
from __future__ import annotations

from datetime import datetime
import json
import re
from pathlib import Path

from compliance_common.pack import validate_instance
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
STAMP = {"type": "string", "format": "date-time"}
ID = {"type": "string", "minLength": 1}
REPORT = {"type": "object", "additionalProperties": False, "properties": {
    "used": {"type": "boolean"}, "use_verified": {"type": "boolean"}, "access_at": STAMP,
    "purpose": ID, "purpose_record_id": ID, "purpose_verified": {"type": "boolean"}, "purpose_verified_at": STAMP}}
SCORE = {"type": "object", "additionalProperties": False, "properties": {
    "used": {"type": "boolean"}, "use_verified": {"type": "boolean"}, "score_record_id": ID,
    "available_score_record_id": ID}}
NOTICE = {"type": "object", "additionalProperties": False, "properties": {
    "kind": {"enum": ["adverse", "ordinary_risk", "score_exception"]}, "document_id": ID, "version": ID,
    "recipient_id": ID, "written": {"type": "boolean"}, "sent_at": STAMP, "sent_verified": {"type": "boolean"},
    "received_at": STAMP, "receipt_verified": {"type": "boolean"}, "score_included": {"type": "boolean"},
    "score_person_id": ID, "score_record_id": ID}}
PERSON = {"type": "object", "additionalProperties": False, "required": ["id"], "properties": {
    "id": ID, "report": REPORT, "score": SCORE, "notice": NOTICE,
    "score_route_qualified": {"type": "boolean"}, "score_route_qualification_verified": {"type": "boolean"}}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["decision_at", "review_at", "consumers"],
          "properties": {"decision_at": STAMP, "review_at": STAMP, "action": {"enum": ["approved", "denied", "inquiry", "counteroffer"]},
              "action_verified": {"type": "boolean"}, "residential": {"type": "boolean"},
              "adverse_action_report_used": {"type": "boolean"}, "risk_pricing_trigger": {"type": "boolean"},
              "risk_trigger_verified": {"type": "boolean"}, "notice_route": {"enum": ["ordinary", "score_exception"]},
              "consumers_complete": {"type": "boolean"}, "consumers": {"type": "array", "minItems": 1, "items": PERSON}}}


def release_settings():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in data["settings"]}


def _time(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("event time needs a timezone")
    return result


def _row(settings, key, when):
    day = when.date().isoformat()
    rows = [row for row in settings.get(key, {}).get("rows", []) if row.get("status") == "known" and row["start"] <= day < row["end"]]
    return rows[0] if len(rows) == 1 else None


def evaluate_d18_case(evidence):
    """Review recorded purpose and route evidence without deciding legal applicability."""
    validate_instance(evidence, SCHEMA, "D18 evidence")
    decision, review = _time(evidence["decision_at"]), _time(evidence["review_at"])
    lock, settings = release_settings()
    expected = {"residential_score_route": "document qualification per consumer",
                "other_notice_route": "ordinary risk-based pricing notice for other supported transactions",
                "report_score_use_separate": "record report and score use separately",
                "no_assumed_proxy": "no assumed cutoff proxy or prescreen",
                "each_consumer_delivery": "evidence of delivery to each consumer"}
    rows = {name: _row(settings, "lender.d18." + name, decision) for name in expected}
    enabled = all(rows[name] and rows[name]["value"] == value for name, value in expected.items())
    people = evidence["consumers"]
    ids = [person["id"] for person in people]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate consumer id")
    score_documents = [(p["notice"].get("document_id"), p["notice"].get("version")) for p in people
                       if p.get("notice") and p["notice"].get("score_included") is True
                       and p["notice"].get("document_id") and p["notice"].get("version")]
    duplicated_score_documents = {key for key in score_documents if score_documents.count(key) > 1}
    known = bool(enabled and decision <= review and evidence.get("action_verified") is True
                 and evidence.get("action") is not None and evidence.get("consumers_complete") is True)
    legal_row = _row(settings, "fcra.multiple_consumers.notice", decision)
    results = []
    for person in people:
        report, score, notice = person.get("report") or {}, person.get("score") or {}, person.get("notice") or {}
        purpose = "review"
        if report.get("used") is False and report.get("use_verified") is True:
            purpose = "not_applicable"
        elif (report.get("used") is True and report.get("use_verified") is True and report.get("purpose")
              and report.get("purpose_record_id") and report.get("purpose_verified") is True
              and report.get("purpose_verified_at") and report.get("access_at")
              and _time(report["purpose_verified_at"]) < _time(report["access_at"]) <= decision):
            purpose = "recorded"
        score_recorded = bool(score.get("use_verified") is True and score.get("used") is not None
                              and (score["used"] is False or score.get("score_record_id")))
        has_notice = bool(notice.get("document_id") and notice.get("version") and notice.get("recipient_id") == person["id"]
            and (notice.get("document_id"), notice.get("version")) not in duplicated_score_documents
            and notice.get("written") is True and notice.get("sent_verified") is True and notice.get("receipt_verified") is True
            and notice.get("sent_at") and notice.get("received_at")
            and decision <= _time(notice["sent_at"]) <= _time(notice["received_at"]) <= review)
        score_content = bool(score.get("used") is False or (score.get("used") is True and notice.get("score_included") is True
            and notice.get("score_person_id") == person["id"] and notice.get("score_record_id") == score.get("score_record_id")))
        adverse = "review"
        if known and evidence.get("adverse_action_report_used") is False:
            adverse = "not_applicable"
        elif (known and evidence.get("action") in ("denied", "counteroffer")
              and evidence.get("adverse_action_report_used") is True and purpose == "recorded" and score_recorded
              and has_notice and notice.get("kind") == "adverse" and score_content):
            adverse = "recorded"
        risk = "review"
        if (known and evidence.get("action") in ("approved", "counteroffer") and purpose == "recorded"
                and score_recorded and has_notice and evidence.get("notice_route") == "score_exception"
                and evidence.get("residential") is True and person.get("score_route_qualified") is True
                and person.get("score_route_qualification_verified") is True
                and notice.get("kind") == "score_exception" and notice.get("score_included") is True
                and notice.get("score_person_id") == person["id"] and score.get("available_score_record_id")
                and notice.get("score_record_id") == score["available_score_record_id"]):
            risk = "recorded"
        elif (known and evidence.get("risk_trigger_verified") is True and evidence.get("risk_pricing_trigger") is False
              and evidence.get("notice_route") != "score_exception"):
            risk = "not_applicable"
        elif (known and evidence.get("action") in ("approved", "counteroffer") and evidence.get("risk_trigger_verified") is True
              and evidence.get("risk_pricing_trigger") is True and purpose == "recorded" and score_recorded and has_notice):
            if evidence.get("notice_route") == "ordinary" and notice.get("kind") == "ordinary_risk" and score_content:
                risk = "recorded"
        snapshot_notice = "review"
        if (legal_row and legal_row["value"].get("score_exception_notice") == "separate_notice_each_consumer"
                and evidence.get("consumers_complete") is True and evidence.get("action_verified") is True
                and evidence.get("action") in ("approved", "counteroffer") and evidence.get("risk_trigger_verified") is True
                and evidence.get("risk_pricing_trigger") is True and evidence.get("notice_route") == "score_exception"
                and evidence.get("residential") is True and person.get("score_route_qualified") is True
                and person.get("score_route_qualification_verified") is True and has_notice
                and notice.get("kind") == "score_exception" and notice.get("score_included") is True
                and notice.get("score_person_id") == person["id"] and score.get("available_score_record_id")
                and notice.get("score_record_id") == score["available_score_record_id"]):
            snapshot_notice = "recorded"
        results.append({"id": person["id"], "purpose_evidence": purpose, "score_use_recorded": score_recorded,
                        "adverse_notice": adverse, "risk_pricing_route": risk, "snapshot_score_notice_evidence": snapshot_notice})
    return {"bundle_id": lock["bundle_id"], "policy_rows": {k: v["id"] if v else None for k, v in rows.items()},
            "consumers": results, "consumer_inventory": "complete" if evidence.get("consumers_complete") is True else "review",
            "legal_notice_snapshot": legal_row["id"] if legal_row else None,
            "legal_purpose": "not_evaluated", "legal_notice": "not_evaluated"}


def evaluate_current_consumers(evidence):
    """Screen per-person report purpose and residential score notice evidence."""
    from compliance_common.rdd_continuity import select_setting_with_continuity
    when = _time(evidence['review_at'])
    selected = {key: select_setting_with_continuity(ROOT, key, when.date().isoformat()) for key in
                ('fcra.multiple_consumers.notice', 'fcra.risk_pricing.notice_timing')}
    gaps = []
    if not all(selected.values()):
        gaps.append({'field': 'legal_settings', 'reason': 'dated FCRA settings unavailable'})
    if evidence.get('consumers_complete') is not True or not isinstance(evidence.get('consumers'), list):
        gaps.append({'field': 'consumers', 'reason': 'complete per-person inventory unavailable'})
    results = []
    ids = set()
    for person in evidence.get('consumers') or []:
        identity = person.get('id')
        if not identity or identity in ids:
            raise ValueError('missing or duplicate person id')
        ids.add(identity)
        kind, report = person.get('subject_type'), person.get('report_type')
        if report == 'commercial' and kind == 'entity':
            scope = 'outside_consumer_report_scope'
        elif report == 'consumer' and kind in ('natural_person', 'sole_proprietor', 'individual_guarantor'):
            scope = 'consumer_report'
        else:
            scope = 'review'
        purpose = 'review'
        if scope == 'outside_consumer_report_scope':
            purpose = 'not_applicable'
        elif scope == 'consumer_report' and person.get('purpose') == 'credit_transaction' and person.get('purpose_verified') is True:
            purpose = 'supported_credit_transaction'
        notice = 'review'
        if (scope == 'consumer_report' and evidence.get('residential_units') in (1, 2, 3, 4)
                and all(selected.values()) and person.get('notice_recipient_id') == identity
                and person.get('score_person_id') == identity and person.get('notice_verified') is True
                and person.get('notice_at') and evidence.get('consummation_at')
                and _time(person['notice_at']) < _time(evidence['consummation_at']) <= when):
            notice = 'recorded_before_consummation'
        if scope == 'review' or purpose == 'review' or (scope == 'consumer_report' and notice == 'review'):
            gaps.append({'field': f'consumers.{identity}', 'reason': 'scope, purpose or score notice evidence incomplete'})
        results.append({'id': identity, 'scope': scope, 'purpose': purpose, 'score_notice': notice})
    return {'consumers': results, 'settings': selected, 'disposition': 'review' if gaps else 'evidence_recorded',
            'evidence_gap': gaps, 'legal_conclusion': 'not_evaluated'}


def review_authenticated_use(evidence):
    """Join D18 per-person evidence with verified pre-access purpose records."""
    from .current_person_notice import review_person_notice_evidence, _ref
    notice = review_person_notice_evidence(evidence.get('notice_evidence'))
    if notice is None:
        return {'people': [], 'notice_evidence': None, 'settings': {},
                'evidence_gap': [{'field': 'notice_evidence', 'reason': 'complete scoped person and notice provenance unavailable'}],
                'disposition': 'review', 'legal_conclusion': 'not_evaluated'}
    notice_input = evidence['notice_evidence']
    people = notice_input['consumers']
    from compliance_common.rdd_continuity import select_setting_with_continuity
    day = _time(notice_input['decision_at']).date().isoformat()
    settings = {key: select_setting_with_continuity(ROOT, key, day) for key in
                ('fcra.multiple_consumers.notice', 'fcra.risk_pricing.notice_timing')}
    purposes = evidence.get('purpose_records')
    gaps = []
    if not all(settings.values()):
        gaps.append({'field': 'legal_settings', 'reason': 'dated FCRA settings unavailable'})
    if notice['receipt_counts']['not_recorded']:
        gaps.append({'field': 'notice_evidence', 'reason': 'complete scoped person and notice provenance unavailable'})
    if not isinstance(purposes, list):
        purposes = []
        gaps.append({'field': 'purpose_records', 'reason': 'per-person purpose history unavailable'})
    by_person = {}
    for row in purposes:
        person = row.get('person_ref')
        if not _ref(person) or person in by_person:
            raise ValueError('missing or duplicate purpose person')
        by_person[person] = row
    results = []
    for person in people:
        identity = person['id']
        if not person['report_used']:
            results.append({'person_ref': identity, 'purpose': 'not_applicable', 'route': person['route']})
            continue
        item = by_person.get(identity) or {}
        valid = False
        try:
            valid = (item.get('purpose') == 'credit_transaction' and item.get('verified') is True
                     and all(_ref(item.get(k)) for k in ('source_ref', 'source_version', 'report_ref', 'report_version'))
                     and item.get('request_ref') == notice_input['request_ref']
                     and item['report_ref'] == person['report_ref'] and item['report_version'] == person['report_version']
                     and _time(item['verified_at']) <= _time(item['access_at']) <= _time(person['use_recorded_at']))
        except (KeyError, TypeError, ValueError):
            valid = False
        if not valid:
            gaps.append({'field': f'purpose_records.{identity}', 'reason': 'verified purpose and report lineage before access unavailable'})
        results.append({'person_ref': identity, 'purpose': 'supported_credit_transaction' if valid else 'review', 'route': person['route']})
    return {'people': results, 'notice_evidence': notice, 'settings': settings, 'evidence_gap': gaps,
            'disposition': 'review' if gaps else 'evidence_recorded', 'legal_conclusion': 'not_evaluated'}


def review_score_factors_current(case):
    """Review the risk notice score rule against its dated notice policy."""
    from compliance_common.pack import as_date, threshold_record
    from compliance_common.rdd_continuity import select_setting_with_continuity
    from . import rules as native

    native.validate_instance(case, native._pack().input_schema, 'canonical FCRA input')
    notice = case.get('risk_based_pricing_notice') or {}
    event = notice.get('date')
    review = as_date(case['review_date'], 'review_date')
    if not event or as_date(event, 'notice date') > review:
        return None
    selected = select_setting_with_continuity(ROOT, 'fcra.credit_score.maximum_key_factors', event)
    if selected is None or not isinstance(selected['value'], dict):
        return None
    value = selected['value']
    try:
        if not all(isinstance(value.get(k), str) and re.fullmatch(r'[1-9][0-9]*', value[k])
                   for k in ('ordinary_maximum', 'maximum_with_enquiries')):
            return None
        ordinary = int(value['ordinary_maximum'])
        enquiries = int(value['maximum_with_enquiries'])
        if ordinary < 1 or enquiries < ordinary:
            return None
    except (KeyError, TypeError, ValueError):
        return None
    pack = native._pack()
    base = threshold_record(pack.files['thresholds'], review)
    if base is None:
        return None
    values = dict(base, key_factors_maximum=ordinary, key_factors_maximum_with_enquiries=enquiries)
    context = native._Case(case, [], [], values)
    results = []
    native._evaluate_rules(context, results, review)
    result = next((item for item in results if item['rule_id'] == 'FCRA-RBP-NOTICE-SCORE'), None)
    return {'setting': selected, 'rule': result}


def _review_dated_native_rule(case, key, event, mapping, rule_id, *, required_text=None):
    """Evaluate one native rule with selected dated values; missing sources hold."""
    from compliance_common.pack import as_date, threshold_record
    from compliance_common.rdd_continuity import select_setting_with_continuity
    from . import rules as native

    pack = native._pack()
    native.validate_instance(case, pack.input_schema, 'canonical FCRA input')
    review = as_date(case['review_date'], 'review_date')
    if not event or as_date(event, 'event date') > review:
        return None
    selected = select_setting_with_continuity(ROOT, key, event)
    if selected is None or not isinstance(selected['value'], dict):
        return None
    value = selected['value']
    if required_text and any(value.get(k) != v for k, v in required_text.items()):
        return None
    try:
        if not all(isinstance(value.get(source), str) and re.fullmatch(r'[1-9][0-9]*', value[source])
                   for source in mapping):
            return None
        converted = {target: int(value[source]) for source, target in mapping.items()}
        if any(number < 1 for number in converted.values()):
            return None
    except (KeyError, TypeError, ValueError):
        return None
    if key == 'fcra.tiered_pricing.thresholds' and not (
        1 <= converted['top_group_minimum_percent'] <= converted['top_group_maximum_percent'] <= 100
        and converted['top_group_minimum_tiers'] <= converted['tiers_with_one_top_tier_maximum']):
        return None
    base = threshold_record(pack.files['thresholds'], review)
    if base is None:
        return None
    context = native._Case(case, [], [], dict(base, **converted))
    results = []
    native._evaluate_rules(context, results, review)
    result = next((item for item in results if item['rule_id'] == rule_id), None)
    return {'setting': selected, 'rule': result} if result else None


def review_proxy_timing_current(case):
    return _review_dated_native_rule(case, 'fcra.proxy.recalculation_timing', case.get('decision_date'),
        {'external_cutoff_first_use_years': 'external_cutoff_years', 'recalculation_years': 'cutoff_recalculation_years'},
        'FCRA-RBP-CUTOFF-RECALCULATION', required_text={'extension': 'separate conditions for insufficient new-consumer data'})


def review_tiered_pricing_current(case):
    return _review_dated_native_rule(case, 'fcra.tiered_pricing.thresholds', case.get('decision_date'),
        {'minimum_top_tiers_for_five_or_more': 'top_group_minimum_tiers', 'one_top_tier_maximum_tiers': 'tiers_with_one_top_tier_maximum',
         'top_group_max_percent': 'top_group_maximum_percent', 'top_group_min_percent': 'top_group_minimum_percent'}, 'FCRA-RBP-REQUIRED')


def review_information_request_current(case, route):
    if route == 'third_party':
        event = (case.get('third_party') or {}).get('consumer_learned_date')
        rule = 'FCRA-THIRD-PARTY-DISCLOSURE'
    elif route == 'affiliate':
        event = (case.get('affiliate_information') or {}).get('notice_date')
        rule = 'FCRA-AFFILIATE-DISCLOSURE'
    else:
        raise ValueError('unsupported information request route')
    return _review_dated_native_rule(case, 'fcra.information_request.timing', event,
        {'third_party_request_days': 'third_party_request_days', 'affiliate_request_days': 'affiliate_request_days',
         'affiliate_disclosure_days': 'affiliate_disclosure_days'}, rule,
        required_text={'third_party_start': 'consumer_learns_of_action', 'third_party_disclosure': 'reasonable_period',
                       'affiliate_start': 'notice_transmission', 'affiliate_disclosure_start': 'request_receipt'})
