"""Separate current-release borrower-rights review evidence from legacy replay."""
from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path

from compliance_common.pack import as_date, validate_instance
from compliance_common.suite_data import _file, verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity
from .rules import evaluate_brr

ROOT = Path(__file__).resolve().parents[2]
DESIGNATION_KEY = "brr.secondary_market.designation_period"
DESIGNATION_SOURCE = "ecfr-12-cfr-617-7015-2026-12-10"
EVIDENCE_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "crc_requests": {"type": "array", "items": {"type": "object", "additionalProperties": False,
            "required": ["borrower", "notice_received", "request_date"],
            "properties": {"borrower": {"type": "string", "minLength": 1},
                           "notice_received": {"type": "string", "format": "date"},
                           "request_date": {"type": "string", "format": "date"}}}},
        "complete_date": {"type": "string", "format": "date"},
        "borrowers": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string", "minLength": 1}},
        "formal_receipts": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["borrower", "date"],
            "properties": {"borrower": {"type": "string", "minLength": 1},
                           "date": {"type": "string", "format": "date"}}}},
        "courtesy_receipts": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["borrower", "date", "in_writing"],
            "properties": {"borrower": {"type": "string", "minLength": 1},
                           "date": {"type": "string", "format": "date"}, "in_writing": {"type": "boolean"}}}},
    },
}


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate release key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def _release_file(lock, name):
    manifest_raw = _file(ROOT / "suite_data/manifest.json")
    if sha256(manifest_raw).hexdigest() != lock["manifest_sha256"]:
        raise ValueError("release manifest changed")
    manifest = _json(manifest_raw)
    entries = [item for item in manifest["core"]["files"] if item["path"] == name]
    if len(entries) != 1:
        raise ValueError("release entry is missing or duplicated")
    raw = _file(ROOT / "suite_data" / name)
    if len(raw) != entries[0]["bytes"] or sha256(raw).hexdigest() != entries[0]["sha256"]:
        raise ValueError("release entry changed")
    return _json(raw)


def _unique_settings(items):
    result = {}
    for item in items:
        if item["key"] in result:
            raise ValueError("duplicate release setting")
        result[item["key"]] = item
    return result


def release_settings():
    lock = verify_release(ROOT)
    projection = _unique_settings(_release_file(lock, "projections/compliance.json")["settings"])
    registry = _unique_settings(_release_file(lock, "config/lending.json")["settings"])
    projected, original = projection.get(DESIGNATION_KEY), registry.get(DESIGNATION_KEY)
    if projected is not None or original is not None:
        fields = ("key", "kind", "type", "unit", "selector", "scope", "rows")
        if (not projected or not original or any(projected.get(k) != original.get(k) for k in fields)
                or original.get("reference") != DESIGNATION_SOURCE):
            raise ValueError("designation projection differs from registry")
    return lock, projection


def _setting(settings, key, when):
    item = settings.get(key, {})
    rows = [row for row in item.get("rows", []) if row.get("status") == "known"
            and row["start"] <= when < row["end"]]
    return rows[0] if len(rows) == 1 else None


def _d(mapping, key):
    value = mapping.get(key)
    return as_date(value, key) if value is not None else None


def _designation_effect(case, settings, coverage):
    """Review the designation effect without using the legacy day count."""
    result = {"effect": "unable_to_determine", "reason": "missing_or_conflicting_evidence"}
    item = settings.get(DESIGNATION_KEY, {})
    expected = {"kind": "law", "type": "integer", "unit": "day", "selector": "review_date",
                "scope": "fca_secondary_market_designation"}
    if any(item.get(key) != value for key, value in expected.items()):
        return {"effect": "unable_to_determine", "reason": "setting_unavailable"}
    review = _d(case, "review_date")
    selected = select_setting_with_continuity(ROOT, DESIGNATION_KEY, review.isoformat()) if review else None
    row = selected['row'] if selected else None
    if row and selected['source'] == 'continuity':
        row = {**row, 'id': row['row_id']}
    if not row or not isinstance(row.get("value"), str) or not row["value"].isdigit() or int(row["value"]) < 2:
        return {"effect": "unable_to_determine", "reason": "setting_unavailable"}
    result.update(row=row["id"], source=DESIGNATION_SOURCE, provenance=selected["row"])
    if coverage != "applies":
        result["reason"] = "coverage_not_established"
        return result
    market = case.get("secondary_market") or {}
    closing, designated, sale = _d(case, "closing_date"), _d(market, "designation_date"), _d(market, "sale_date")
    if case.get("loan_closed") is False and case.get("decision") == "denied" and closing is None:
        return {**result, "effect": "not_excluded", "reason": "no_loan_made"}
    if case.get("loan_closed") is not True or not closing or closing > review:
        return result
    if market.get("designated_when_made") is False and designated is None and sale is None and market.get("sold") is not True:
        return {**result, "effect": "not_excluded", "reason": "not_designated_when_made"}
    if (market.get("designated_when_made") is not True or not designated or designated != closing
            or closing.isoformat() < "1996-02-10" or designated > review):
        return result
    sold = market.get("sold")
    if sale is not None:
        if sold is not True or not designated <= sale <= review:
            return result
        return {**result, "effect": "excluded", "reason": "actual_sale"}
    if sold is not False:
        return result
    elapsed, duration = (review - designated).days, int(row["value"])
    if elapsed < duration:
        return {**result, "effect": "excluded", "reason": "within_designation_period"}
    return {**result, "effect": "not_excluded", "reason": "after_designation_period"}


def evaluate_brr_current(case, evidence):
    """Return separate legal and policy readings; do not alter legacy replay."""
    validate_instance(evidence, EVIDENCE_SCHEMA, "current BRR evidence")
    legacy = evaluate_brr(case)
    lock, settings = release_settings()
    policy_date = _d(case, 'closing_date')
    policy_rows_d02 = {name: _setting(settings, 'lender.d02.' + name, policy_date.isoformat()) if policy_date else None
                       for name in ('each_borrower_courtesy', 'formal_notice_separate')}
    courtesy_row = policy_rows_d02['each_borrower_courtesy']
    formal_row = policy_rows_d02['formal_notice_separate']
    d02 = {'courtesy_rate_review_on_tila': True if courtesy_row and courtesy_row.get('value') == 'each borrower by closing including TILA courtesy' else None,
           'formal_notice_on_non_tila': True if formal_row and formal_row.get('value') == 'separate legal recipient and formal disclosure' else None}
    legacy_results = {row["rule_id"]: row["outcome"] for row in legacy["rule_results"]}
    formal = legacy_results.get("BRR-RATE-REVIEW-NOTICE", "unable_to_determine")
    coverage = legacy_results.get("BRR-COVERAGE")
    borrowers, receipts = evidence.get("borrowers"), evidence.get("formal_receipts")
    received = [item["borrower"] for item in receipts] if receipts is not None else None
    notice = case.get("rate_review_notice") or {}
    if coverage == "does_not_apply":
        formal = "does_not_apply"
    elif formal != "does_not_apply":
        if case.get("subject_to_tila") is None or coverage != "applies":
            formal = "unable_to_determine"
        elif (notice.get("provided") is False and (notice.get("date") or received)) or (
                notice.get("date") and _d(notice, "date") > _d(case, "review_date")):
            formal = "unable_to_determine"
        elif borrowers is None or received is None or case.get("borrower_count") != len(borrowers):
            formal = "unable_to_determine"
        elif (len(received) != len(set(received)) or not set(received).issubset(borrowers)
              or set(received) != set(notice.get("recipients") or [])):
            formal = "unable_to_determine"
        elif any(_d(item, "date") > _d(case, "review_date") or
                 (notice.get("date") and _d(item, "date") < _d(notice, "date")) for item in receipts):
            formal = "unable_to_determine"
        elif len(borrowers) == 1 and borrowers[0] not in received:
            formal = "not_satisfied"
        elif len(borrowers) > 1:
            designation = case.get("recipient_designation") or {}
            if designation.get("in_writing_by_all_borrowers") is True:
                allowed = [designation.get("person")]
            elif designation.get("in_writing_by_all_borrowers") is False:
                allowed = case.get("primarily_liable_borrowers")
            else:
                allowed = None
            if not allowed or not set(allowed).issubset(borrowers):
                formal = "unable_to_determine"
            elif not set(allowed).intersection(received):
                formal = "not_satisfied"
        if formal == "satisfied":
            closing = _d(case, "closing_date")
            if closing is None:
                formal = "unable_to_determine"
            elif len(borrowers) == 1:
                if all(_d(item, "date") > closing for item in receipts):
                    formal = "not_satisfied"
            elif all(_d(item, "date") > closing for item in receipts if item["borrower"] in allowed):
                formal = "not_satisfied"

    decision, complete = _d(case, "decision_date"), _d(evidence, "complete_date")
    closing = _d(case, "closing_date")
    review = _d(case, "review_date")
    policy = {"decision_target": "unable_to_determine", "outer_control": "unable_to_determine",
              "decision_dispatch": "unable_to_determine", "committee_dispatch": "unable_to_determine",
              "rate_review_courtesy": "unable_to_determine"}
    policy_rows = {}
    rows = {}
    if decision and case.get("decision") in ("approved", "denied") and coverage == "applies":
        for name in ("decision_target_days", "outer_control_days", "decision_day_dispatch"):
            rows[name] = _setting(settings, "lender.d01." + name, decision.isoformat())
            if rows[name]:
                policy_rows[name] = rows[name]["id"]
        if complete and complete <= decision <= review:
            elapsed = (decision - complete).days
            for name, key in (("decision_target", "decision_target_days"), ("outer_control", "outer_control_days")):
                row = rows[key]
                if row and str(row["value"]).isdigit():
                    policy[name] = "met" if elapsed <= int(row["value"]) else "exception"
        dispatch = _d(case.get("decision_notice") or {}, "date")
        notice = case.get("decision_notice") or {}
        if (rows["decision_day_dispatch"] and rows["decision_day_dispatch"]["value"] == "same decision day"
                and notice.get("sent") is True and notice.get("in_writing") is True
                and dispatch and decision <= dispatch <= review):
            policy["decision_dispatch"] = "met" if dispatch == decision else "exception"
    crc = case.get("crc") or {}
    meeting = _d(crc, "meeting_date")
    committee_decision, committee_dispatch = _d(crc, "decision_date"), _d(crc, "notice_date")
    if (coverage == "applies" and case.get("review_requested") is True and meeting and committee_decision
            and meeting <= committee_decision <= review):
        row = _setting(settings, "lender.d01.decision_day_dispatch", committee_decision.isoformat())
        if row:
            policy_rows["committee_dispatch"] = row["id"]
        if (row and row["value"] == "same decision day" and crc.get("notice_sent") is True
                and crc.get("notice_in_writing") is True and committee_dispatch
                and committee_decision <= committee_dispatch <= review):
            policy["committee_dispatch"] = "met" if committee_dispatch == committee_decision else "exception"
    if case.get("more_than_one_rate_offered") is False or coverage == "does_not_apply":
        policy["rate_review_courtesy"] = "does_not_apply"
    elif closing and coverage == "applies" and case.get("more_than_one_rate_offered") is True and d02["courtesy_rate_review_on_tila"] is True:
        row = _setting(settings, "lender.d02.each_borrower_courtesy", closing.isoformat())
        if row:
            policy_rows["rate_review_courtesy"] = row["id"]
        receipts = evidence.get("courtesy_receipts")
        if (row and row["value"] == "each borrower by closing including TILA courtesy" and borrowers is not None
                and receipts is not None and closing <= review and case.get("loan_closed") is True
                and case.get("borrower_count") == len(borrowers)):
            names = [item["borrower"] for item in receipts]
            if (len(names) == len(set(names)) and set(names).issubset(borrowers)
                    and all(_d(item, "date") <= review for item in receipts)):
                policy["rate_review_courtesy"] = ("met" if all(
                    any(item["borrower"] == borrower and item["in_writing"] and _d(item, "date") <= closing
                        for item in receipts) for borrower in borrowers) else "exception")
    designation = _designation_effect(case, settings, coverage)
    request_reviews = []
    limit = (legacy.get('threshold_record') or {}).get('review_request_days')
    requests = evidence.get('crc_requests')
    if requests is not None:
        for request in requests:
            received, requested = _d(request, 'notice_received'), _d(request, 'request_date')
            if (coverage != 'applies' or legacy_results.get('BRR-ADVERSE-DECISION') != 'applies'
                    or designation['effect'] != 'not_excluded'
                    or borrowers is None or case.get('borrower_count') != len(borrowers) or request['borrower'] not in borrowers or not review
                    or received > requested or requested > review or type(limit) is not int):
                disposition = 'review'
            else:
                disposition = 'mandatory' if (requested - received).days <= limit else 'discretionary'
            request_reviews.append({'borrower': request['borrower'], 'disposition': disposition})
    evaluator_minimum = select_setting_with_continuity(ROOT, 'brr.independent_evaluators.minimum_count', review.isoformat()) if review else None
    evaluator_review = {'outcome': 'review', 'reason': 'evidence_gap'}
    if evaluator_minimum and type(crc.get('evaluator_count')) is int:
        minimum = int(evaluator_minimum['value'])
        evaluator_review = {'outcome': 'met' if crc['evaluator_count'] >= minimum else 'below_minimum',
                            'minimum': minimum, 'provenance': evaluator_minimum['row']}
    party_missing = (borrowers is None or case.get('borrower_count') != len(borrowers)
                     or evidence.get('courtesy_receipts') is None
                     or (case.get('subject_to_tila') is False and receipts is None)
                     or formal == 'unable_to_determine'
                     or policy['rate_review_courtesy'] == 'unable_to_determine')
    party_evidence = {'status': 'review', 'reason': 'evidence_gap'} if party_missing else {'status': 'evaluated'}
    return {"bundle_id": lock["bundle_id"], "formal_rate_review": formal,
            "d02": d02, "party_evidence": party_evidence, "crc_requests": request_reviews,
            "evaluator_minimum": evaluator_review,
            "designation": designation,
            "formal_authority": "brr-617-7100-7200", "policy": policy, "policy_rows": policy_rows}


def evaluate_brr_wire_case(case, supplement=None):
    """Evaluate a BRR case from a validated 1.1 request; missing party detail stays held.

    Wire 1.1 admits a domain case and optional supplement but does not require the
    party-level receipt, completeness and CRC event fields used by this reader.
    The caller must validate the request and provide only BRR evidence here.
    """
    return evaluate_brr_current(case, supplement if supplement is not None else {})
