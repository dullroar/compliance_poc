"""D04 evidence by person and document class, separate from legal E-SIGN."""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path

from compliance_common.pack import validate_instance
from compliance_common.suite_data import verify_release

ROOT = Path(__file__).resolve().parents[2]
STAMP = {"type": "string", "format": "date-time"}
ID = {"type": "string", "minLength": 1}
CONSENT = {"type": "object", "additionalProperties": False, "required": ["id", "at"], "properties": {
    "id": ID, "at": STAMP, "verified": {"type": "boolean"}, "affirmative": {"type": "boolean"},
    "method": {"enum": ["electronic", "paper", "oral"]}, "access_demonstrated": {"type": "boolean"},
    "electronic_confirmation_at": STAMP, "confirmation_verified": {"type": "boolean"}}}
WITHDRAWAL = {"type": "object", "additionalProperties": False, "required": ["received_at"], "properties": {
    "received_at": STAMP, "receipt_verified": {"type": "boolean"}, "effect_at": STAMP,
    "effect_verified": {"type": "boolean"}, "atomic_effect_recorded": {"type": "boolean"}}}
DELIVERY = {"type": "object", "additionalProperties": False, "required": ["event_id", "id", "version", "method", "sent_at"],
    "properties": {"event_id": ID, "id": ID, "version": ID, "method": {"enum": ["electronic", "paper"]}, "sent_at": STAMP,
                   "sent_verified": {"type": "boolean"}, "delivered_at": STAMP, "delivery_verified": {"type": "boolean"},
                   "received_at": STAMP, "receipt_verified": {"type": "boolean"}}}
QUEUE = {"type": "object", "additionalProperties": False, "required": ["id", "document_id", "version", "created_at"], "properties": {
    "id": ID, "document_id": ID, "version": ID, "created_at": STAMP,
    "status": {"enum": ["cancelled", "sent", "pending"]}, "status_at": STAMP,
    "status_verified": {"type": "boolean"}, "no_send_confirmed": {"type": "boolean"}}}
AUTH = {"type": "object", "additionalProperties": False, "required": ["mode", "at"], "properties": {
    "mode": {"enum": ["paper", "electronic"]}, "at": STAMP, "verified": {"type": "boolean"}}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["consumer_id", "document_class", "review_at"],
          "properties": {"consumer_id": ID, "document_class": ID, "review_at": STAMP,
            "consent_history_complete": {"type": "boolean"}, "withdrawal_history_complete": {"type": "boolean"},
            "delivery_history_complete": {"type": "boolean"}, "queue_inventory_complete": {"type": "boolean"},
            "authorization_history_complete": {"type": "boolean"},
            "consents": {"type": "array", "items": CONSENT}, "withdrawals": {"type": "array", "items": WITHDRAWAL},
            "deliveries": {"type": "array", "items": DELIVERY}, "queues": {"type": "array", "items": QUEUE},
            "authorizations": {"type": "array", "items": AUTH}}}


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
    rows = [r for r in settings.get(key, {}).get("rows", []) if r.get("status") == "known" and r["start"] <= day < r["end"]]
    return rows[0] if len(rows) == 1 else None


def evaluate_d04_scope(evidence):
    """Check actual scoped events. The output is policy evidence, not legal consent."""
    validate_instance(evidence, SCHEMA, "D04 evidence")
    reviewed = _time(evidence["review_at"])
    lock, settings = release_settings()
    expected = {"withdrawal_suppression": "immediate on receipt", "cancel_queued_sends": "cancel each scoped queued electronic send",
                "fresh_person_class_consent": "affirmative consent per person and document class", "paper_route": "paper until fresh consent",
                "uncertain_order_review": "review uncertain event order",
                "affirmative_before_first_act": "Require recorded affirmative consent before the first covered electronic act.",
                "separate_receipt_effect": "Record withdrawal receipt and effect separately for each person and document class."}
    withdrawals = evidence.get("withdrawals")
    deliveries, queues, modes, consents = (evidence.get(name) for name in ("deliveries", "queues", "authorizations", "consents"))
    instants = ([_time(x["received_at"]) for x in withdrawals or []] + [_time(x["sent_at"]) for x in deliveries or []])
    rows = {name: [_row(settings, "lender.d04." + name, when) for when in instants] for name in expected}
    enabled = bool(instants) and all(all(row and row["value"] == expected[name] for row in candidates)
                                     for name, candidates in rows.items())
    known = all(evidence.get(name) is True for name in ("consent_history_complete", "withdrawal_history_complete",
        "delivery_history_complete", "queue_inventory_complete", "authorization_history_complete"))
    known = bool(known and all(value is not None for value in (withdrawals, deliveries, queues, modes, consents)))
    if len({x["id"] for x in consents or []}) != len(consents or []) or len({x["id"] for x in queues or []}) != len(queues or []):
        raise ValueError("duplicate consent or queue id")
    if len({x["event_id"] for x in deliveries or []}) != len(deliveries or []):
        raise ValueError("duplicate delivery event id")
    status = {"consent": "met", "suppression": "met", "queue_cancellation": "met", "authorization": "met", "receipt": "met"}
    if not enabled or not known:
        status = {key: "review" for key in status}
    def mark(name, outcome):
        if {"met": 0, "review": 1, "exception": 2}[outcome] > {"met": 0, "review": 1, "exception": 2}[status[name]]:
            status[name] = outcome
    valid_consents, uncertain_consents = [], []
    for item in consents or []:
        start = _time(item["at"])
        if item.get("verified") is not True or item.get("affirmative") is None:
            uncertain_consents.append(start)
            continue
        if item.get("affirmative") is False:
            continue
        if item.get("access_demonstrated") is not True:
            uncertain_consents.append(start)
            continue
        if item.get("method") in ("paper", "oral"):
            if not item.get("electronic_confirmation_at") or item.get("confirmation_verified") is not True:
                uncertain_consents.append(start)
                continue
            confirm = _time(item["electronic_confirmation_at"])
            if confirm <= start:
                uncertain_consents.append(start)
                continue
            start = confirm
        elif item.get("method") != "electronic":
            uncertain_consents.append(start)
            continue
        if start <= reviewed:
            valid_consents.append(start)
    received, uncertain_withdrawals = [], []
    for item in withdrawals or []:
        at = _time(item["received_at"])
        if item.get("receipt_verified") is not True or at > reviewed:
            if at <= reviewed:
                uncertain_withdrawals.append(at)
            mark("suppression", "review")
            continue
        received.append(at)
        if not item.get("effect_at") or item.get("effect_verified") is not True:
            mark("suppression", "review")
        else:
            effect = _time(item["effect_at"])
            if effect > at and effect <= reviewed:
                mark("suppression", "exception" if known and enabled else "review")
            elif effect != at or item.get("atomic_effect_recorded") is not True:
                mark("suppression", "review")
    def active(at):
        if any(x == at for x in valid_consents + received + uncertain_consents + uncertain_withdrawals):
            return None
        prior = [x for x in valid_consents if x < at]
        revoked = [x for x in received if x < at]
        if prior and revoked and max(prior) == max(revoked):
            return None
        if any(x < at and (not revoked or x > max(revoked)) for x in uncertain_consents) or any(x < at for x in uncertain_withdrawals):
            return None
        if not prior:
            return False
        return not revoked or max(prior) > max(revoked)

    delivery_evidence = []
    for item in deliveries or []:
        at = _time(item["sent_at"])
        sent = item.get("sent_verified") is True and at <= reviewed
        delivered = bool(sent and item.get("delivered_at") and item.get("delivery_verified") is True
                         and at <= _time(item["delivered_at"]) <= reviewed)
        received_by_person = bool(delivered and item.get("received_at") and item.get("receipt_verified") is True
                                  and _time(item["delivered_at"]) <= _time(item["received_at"]) <= reviewed)
        delivery_evidence.append({"event_id": item["event_id"], "document_id": item["id"], "version": item["version"],
                                  "sent": True if sent else None, "delivered": True if delivered else None,
                                  "received": True if received_by_person else None})
        if item.get("sent_verified") is not True or at > reviewed:
            mark("consent", "review")
            mark("receipt", "review")
            continue
        if item["method"] == "electronic":
            active_now = active(at)
            if active_now is False and known and enabled:
                mark("consent", "exception")
            elif active_now is not True:
                mark("consent", "review")
        past = [a for a in modes or [] if a.get("verified") is True and _time(a["at"]) < at]
        if not past or any(_time(a["at"]) == at for a in modes or []):
            mark("authorization", "review")
        elif max(past, key=lambda a: _time(a["at"]))["mode"] != item["method"]:
            mark("authorization", "exception" if known and enabled else "review")
        if not item.get("delivered_at") or item.get("delivery_verified") is not True or not item.get("received_at") or item.get("receipt_verified") is not True:
            mark("receipt", "review")
        elif not (at <= _time(item["delivered_at"]) <= _time(item["received_at"]) <= reviewed):
            mark("receipt", "review")
    verified_auth_times = [_time(entry["at"]) for entry in modes or [] if entry.get("verified") is True]
    if len(verified_auth_times) != len(set(verified_auth_times)):
        mark("authorization", "review")
    for entry in modes or []:
        at = _time(entry["at"])
        if entry.get("verified") is not True or at > reviewed:
            mark("authorization", "review")
        elif any(x == at for x in received):
            mark("authorization", "review")
        elif entry["mode"] == "electronic" and any(x < at for x in received):
            if active(at) is False and known and enabled:
                mark("authorization", "exception")
            elif active(at) is not True:
                mark("authorization", "review")
    for at in received:
        fresh = [x for x in valid_consents if x > at]
        until = min(fresh) if fresh else reviewed
        paper = [a for a in modes or [] if a.get("verified") is True and a["mode"] == "paper" and at < _time(a["at"]) < until]
        prior_modes = [a for a in modes or [] if a.get("verified") is True and _time(a["at"]) < at]
        already_paper = bool(prior_modes and max(prior_modes, key=lambda a: _time(a["at"]))["mode"] == "paper")
        if not paper and not already_paper:
            mark("authorization", "review")
        for queue in queues or []:
            created = _time(queue["created_at"])
            if created > at and any(at < c < created for c in valid_consents):
                continue
            if queue.get("status_verified") is not True or not queue.get("status_at"):
                mark("queue_cancellation", "review")
                continue
            changed = _time(queue["status_at"])
            if (queue.get("status") == "cancelled" and changed < at and changed >= created
                    and queue.get("no_send_confirmed") is True):
                continue
            if changed <= at or changed < created or changed > reviewed:
                mark("queue_cancellation", "review")
            elif queue.get("status") in ("sent", "pending") and known and enabled:
                mark("queue_cancellation", "exception")
            elif queue.get("status") != "cancelled" or queue.get("no_send_confirmed") is not True:
                mark("queue_cancellation", "review")
    return {"bundle_id": lock["bundle_id"], "consumer_id": evidence["consumer_id"], "document_class": evidence["document_class"],
            "policy_rows": {name: [r["id"] for r in values if r] for name, values in rows.items()},
            "policy": status, "delivery_evidence": delivery_evidence, "legal_esign": "not_evaluated"}


def evaluate_current_trigger(evidence):
    """Screen recorded delivery and withdrawal facts without inferring missing history."""
    from compliance_common.rdd_continuity import select_setting_with_continuity
    review = _time(evidence['review_at'])
    setting = select_setting_with_continuity(ROOT, 'esign.prior_consent.exception', review.date().isoformat())
    gaps = []
    kind, method = evidence.get('document_kind'), evidence.get('delivery_method')
    if not setting:
        gaps.append({'field': 'legal_setting', 'reason': 'dated consent setting unavailable'})
    if kind in ('primary_residence_default', 'primary_residence_foreclosure', 'primary_residence_eviction', 'primary_residence_acceleration'):
        delivery = 'paper_recorded' if method == 'paper' and evidence.get('delivery_verified') is True else 'review'
    elif kind and method == 'electronic':
        delivery = 'review'
        if (setting and evidence.get('consent_verified') is True and evidence.get('consent_at') and evidence.get('delivery_at')
                and _time(evidence['consent_at']) <= _time(evidence['delivery_at']) <= review
                and evidence.get('withdrawal_history_complete') is True and evidence.get('delivery_verified') is True):
            withdrawal = evidence.get('withdrawal_received_at')
            if withdrawal is None or _time(withdrawal) > _time(evidence['delivery_at']):
                delivery = 'consent_and_delivery_recorded'
    else:
        delivery = 'review'
    if delivery == 'review':
        gaps.append({'field': 'delivery_history', 'reason': 'trigger, consent, paper delivery or withdrawal evidence incomplete'})
    return {'delivery': delivery, 'setting': setting, 'disposition': 'review' if gaps else 'evidence_recorded',
            'evidence_gap': gaps, 'legal_conclusion': 'not_evaluated',
            'part_609': 'FCA Cyber Risk Management; E-SIGN remains separately applicable'}


def review_authenticated_transition(evidence):
    """Join scoped transition events to consent disclosure receipt lineage.

    Agreement receipt precedes consent and is distinct from protected-record
    delivery and receipt, which the transition evidence tracks separately.
    """
    from .current_transition import review_withdrawal_transition, _ref
    transition = review_withdrawal_transition(evidence.get('transition'))
    agreement = evidence.get('agreement') or {}
    event = evidence.get('transition') or {}
    consent = event.get('initial_consent') or {}
    gaps = []
    if transition is None:
        gaps.append({'field': 'transition', 'reason': 'scoped withdrawal and event history unavailable'})
    try:
        valid = (all(_ref(agreement.get(k)) for k in ('request_ref', 'person_ref', 'document_class_ref', 'consent_ref',
                                                      'agreement_ref', 'agreement_version', 'demonstration_ref', 'receipt_ref'))
                 and all(agreement[k] == event.get(k) for k in ('request_ref', 'person_ref', 'document_class_ref'))
                 and agreement['consent_ref'] == consent.get('id') and agreement.get('affirmative') is True
                 and agreement.get('reasonable_demonstration_verified') is True and agreement.get('receipt_verified') is True
                 and _time(agreement['agreement_at']) <= _time(agreement['demonstration_at']) <= _time(agreement['receipt_at'])
                 and _time(agreement['receipt_at']) <= _time(consent['at']) <= _time(event['review_at']))
    except (KeyError, TypeError, ValueError):
        valid = False
    if not valid:
        gaps.append({'field': 'agreement', 'reason': 'person and document scope, agreement, access demonstration or receipt lineage unavailable'})
    return {'transition': transition, 'agreement': 'recorded' if valid else 'review', 'evidence_gap': gaps,
            'disposition': 'review' if gaps else 'evidence_recorded', 'legal_conclusion': 'not_evaluated'}
