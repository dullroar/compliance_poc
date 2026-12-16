"""Conditional MLA MAPR comparison against an authenticated dated source.

This reader does not decide covered-person status, credit coverage, exemptions,
charges, safe harbor or whether the supplied MAPR was calculated correctly.
"""
from datetime import date, timedelta
import hashlib
from compliance_common.pack import EvaluatorValidationError, as_date
from .rules import _pack
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[2]


def release_mapr_settings():
    """Verify the released projection against its registry source."""
    lock = verify_release(ROOT)
    projected = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
    registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
    result = {}
    for item in projected:
        if item.get('key') != 'mla.mapr.maximum':
            continue
        key = item['key']
        sources = [source for source in registry if source.get('key') == key]
        if key in result or len(sources) != 1:
            raise ValueError('MAPR setting source unavailable')
        source = sources[0]
        if (any(source.get(field) != item.get(field) for field in
                ('key', 'kind', 'scope', 'selector', 'type', 'unit', 'rows'))
                or source.get('operator') != 'le' or source.get('reference') != 'ecfr-32-cfr-232-4-2026-12-07'
                or 'compliance' not in source.get('consumers', [])):
            raise ValueError('MAPR projection differs from source')
        result[key] = dict(item, reference=source['reference'], operator=source['operator'])
    return lock, result


def evaluate_mapr_current(evidence):
    """Return only a closed-end MAPR comparison, or None when unsupported."""
    required = {'obligation_date', 'review_date', 'credit_type', 'mapr', 'mapr_basis', 'mapr_ref', 'mapr_version'}
    if not isinstance(evidence, dict) or set(evidence) != required or evidence['credit_type'] != 'closed_end' \
            or evidence['mapr_basis'] != 'documented_computed_mapr':
        return None
    try:
        event_text, review_text = evidence['obligation_date'], evidence['review_date']
        if not isinstance(event_text, str) or not isinstance(review_text, str):
            return None
        event, review = date.fromisoformat(event_text), date.fromisoformat(review_text)
        if event.isoformat() != event_text or review.isoformat() != review_text or review < event:
            return None
    except ValueError:
        return None
    for field in ('mapr_ref', 'mapr_version'):
        if not isinstance(evidence[field], str) or not re.fullmatch(r'ref-[a-z0-9][a-z0-9-]{0,59}', evidence[field]):
            return None
    value = evidence['mapr']
    if not isinstance(value, str) or not re.fullmatch(r'(0|[1-9][0-9]{0,5})(\.[0-9]{1,9})?', value):
        return None
    try:
        mapr = Decimal(value)
    except InvalidOperation:
        return None
    lock, settings = release_mapr_settings()
    setting = settings.get('mla.mapr.maximum')
    if (not isinstance(setting, dict) or setting.get('kind') != 'law' or setting.get('scope') != 'mla_covered_credit'
            or setting.get('selector') != 'event_date' or setting.get('type') != 'decimal'
            or setting.get('unit') != 'percent' or setting.get('operator') != 'le'
            or setting.get('reference') != 'ecfr-32-cfr-232-4-2026-12-07'):
        return None
    rows = [row for row in setting.get('rows', []) if row.get('status') == 'known'
            and isinstance(row.get('start'), str) and isinstance(row.get('end'), str)
            and row['start'] <= event_text < row['end']]
    if len(rows) != 1 or not rows[0].get('id'):
        return None
    try:
        ceiling = Decimal(rows[0]['value'])
        if not ceiling.is_finite() or ceiling <= 0 or ceiling > 100:
            return None
    except (InvalidOperation, TypeError, ValueError):
        return None
    from .rules import _Case, _rate_cap
    rule = _rate_cap(_Case({'credit_type': 'closed_end', 'mapr': mapr}, [], [], {'mapr_cap_percent': ceiling}))
    return {
        'basis': 'conditional_source_date_mapr_comparison', 'bundle_id': lock['bundle_id'],
        'source_row': rows[0]['id'], 'source_reference': rows[0].get('reference', setting['reference']),
        'rule': rule, 'coverage': 'not_evaluated', 'safe_harbor': 'not_evaluated',
        'mapr_calculation': 'attested_not_independently_verified', 'scope': 'closed_end_mapr_only',
    }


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


def _decimal(value, label):
    if not isinstance(value, str):
        raise EvaluatorValidationError(f"{label} must be a decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise EvaluatorValidationError(f"invalid {label}") from exc
    if not result.is_finite() or result < 0:
        raise EvaluatorValidationError(f"invalid {label}")
    return result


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


def _base(lock, evidence, scope):
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    return {"outcome": "unable_to_determine", "bundle_id": lock["bundle_id"], "evidence_sha256": digest,
            "scope": scope, "issues": []}


def _snapshot(pack, source_id, event, review):
    if event > review:
        return False
    rows = [s for s in pack.manifest["sources"] if s["id"] == source_id]
    if len(rows) != 1:
        raise EvaluatorValidationError("missing or ambiguous source")
    keys = {"ecfr-32-cfr-232-3-2026-12-07": "mla.active_duty.order_period",
            "ecfr-32-cfr-232-5-2026-12-07": "mla.covered_borrower.safe_harbor_timing",
            "ecfr-32-cfr-232-4-2026-12-07": "mla.mapr.maximum"}
    key = keys.get(source_id)
    if key is None:
        return False
    return all(select_setting_with_continuity(ROOT, key, day.isoformat()) is not None for day in (event, review))


def review_status(evidence):
    """Assess a person-matched status record and any claimed safe harbor."""
    _keys(evidence, {"event_date", "review_date", "application_date", "obligation_date", "subject_ref", "record_subject_ref",
                     "method", "result", "check_date", "status_as_of_date", "record_id", "source_verified", "record_retained",
                     "scope_confirmed", "offer_kind"}, "status evidence")
    lock, pack, settings = _release()
    result = _base(lock, evidence, "Person-specific status evidence; no live lookup or restricted report data.")
    result["sources"] = ["ecfr-32-cfr-232-3-2026-12-07", "ecfr-32-cfr-232-5-2026-12-07", "fr-82-58739"]
    result["safe_harbor"] = "not_established"
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or event > review:
        result["issues"].append("Status event or review date is missing or inconsistent.")
        return result
    policy = {}
    expected = {"lender.d24.permitted_source": "documented timely permitted source",
                "lender.d24.covered_person_scope": "exact covered person",
                "lender.d24.simulator_not_safe_harbor": "own fictional simulator is not a safe harbor",
                "lender.d24.stale_or_unclear_review": "specialist review",
                "lender.d24.own_method_not_relied_on": "Do not rely on the institution own method for the demonstration."}
    # Before the adopted policy starts, preserve the historical legal review.
    policy_started = any(row.get("start", "9999") <= event.isoformat()
                         for key in expected for row in settings[key].get("rows", []))
    for key, value in expected.items():
        first = select_setting_with_continuity(ROOT, key, event.isoformat())
        last = select_setting_with_continuity(ROOT, key, review.isoformat())
        if first is None or last is None or first["value"] != value or last["value"] != value:
            if policy_started:
                result["issues"].append("D24 policy is unavailable or unsupported.")
            continue
        row = first["row"]
        policy[key.rsplit(".", 1)[1]] = row.get("id", row.get("row_id"))
    result["policy_rows"] = policy
    if result["issues"]:
        return result
    if evidence.get("method") == "institution_simulator":
        result.update(outcome="review_required", safe_harbor="not_established")
        result["issues"].append("The institution simulator is not a safe-harbor source.")
        return result
    row = _row(settings, "mla.covered_borrower.safe_harbor_timing", event, review)
    if row is None or not _snapshot(pack, "ecfr-32-cfr-232-5-2026-12-07", event, review) or not _snapshot(pack, "ecfr-32-cfr-232-3-2026-12-07", event, review):
        result["issues"].append("The status and safe-harbor source window is unavailable.")
        return result
    value = row["value"]
    if str(value.get("before_initiation_or_application_days")) != "30" or str(value.get("firm_offer_response_days")) != "60":
        raise EvaluatorValidationError("safe-harbor timing conflicts with the pinned rule")
    result["source_row"] = row["id"]
    if evidence.get("offer_kind") != "application":
        result["issues"].append("Firm-offer or initiation timing needs separate evidence and review.")
        return result
    app = _day(evidence.get("application_date"), "application_date")
    obligation = _day(evidence.get("obligation_date"), "obligation_date")
    checked = _day(evidence.get("check_date"), "check_date")
    asof = _day(evidence.get("status_as_of_date"), "status_as_of_date")
    if app is None or obligation is None or checked is None or asof is None:
        result["issues"].append("Application, obligation or status dates are missing.")
        return result
    if app > obligation or obligation > review or checked < app - timedelta(days=30) or checked > obligation or asof != checked or checked > review:
        result.update(outcome="review_required")
        result["issues"].append("The person-specific status evidence is stale or has inconsistent dates.")
        return result
    if checked != event:
        result.update(outcome="review_required")
        result["issues"].append("The status-check event is outside the verified source window.")
        return result
    if (not isinstance(evidence.get("subject_ref"), str) or not evidence.get("subject_ref") or
            evidence.get("subject_ref") != evidence.get("record_subject_ref") or evidence.get("scope_confirmed") is not True or
            evidence.get("method") not in ("dod_database", "consumer_report_indicator") or
            evidence.get("source_verified") is not True or evidence.get("record_retained") is not True or
            not isinstance(evidence.get("record_id"), str) or not evidence.get("record_id")):
        result["issues"].append("Permitted source, person identity, scope or retained record is not established.")
        return result
    if evidence.get("result") not in ("covered", "not_covered"):
        result["issues"].append("The status source did not supply a conclusive result.")
        return result
    result["outcome"] = evidence["result"]
    result["safe_harbor"] = "supported" if evidence["result"] == "not_covered" else "not_invoked"
    return result


def review_mapr(evidence, status_evidence=None):
    """Compare a separately verified MAPR; do not calculate APR or invent fee exemptions."""
    _keys(evidence, {"event_date", "review_date", "subject_ref", "covered_status", "covered_status_evidence_id",
                     "transaction_ref", "term_version", "calculation_transaction_ref", "calculation_term_version",
                     "mapr_percent", "calculation_document_id", "calculation_verified", "fee_inventory_complete",
                     "finance_charge_present", "fees", "covered_credit", "coverage_evidence_id", "coverage_transaction_ref", "coverage_term_version", "credit_type", "billing_cycle_id",
                     "term_effective_date", "calculation_date", "term_version_verified"}, "MAPR evidence")
    lock, pack, settings = _release()
    result = _base(lock, evidence, "Comparison of a verified calculation and recorded charge inclusion; not an MAPR calculator.")
    result["source"] = "ecfr-32-cfr-232-4-2026-12-07"
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or not _snapshot(pack, "ecfr-32-cfr-232-4-2026-12-07", event, review):
        result["issues"].append("The MAPR source window is unavailable.")
        return result
    row = _row(settings, "mla.mapr.maximum", event, review)
    if row is None:
        result["issues"].append("The MAPR cap row is unavailable.")
        return result
    setting = settings["mla.mapr.maximum"]
    if setting.get("operator") != "le" or str(row["value"]) != "36":
        raise EvaluatorValidationError("MAPR cap conflicts with the pinned rule")
    result["source_row"] = row["id"]
    if status_evidence is None:
        result["issues"].append("Independent person-specific status evidence is missing.")
        return result
    status = review_status(status_evidence)
    result["status_review"] = status
    if (status.get("outcome") != "covered" or status_evidence.get("subject_ref") != evidence.get("subject_ref") or
            status_evidence.get("event_date") != evidence.get("event_date") or
            status_evidence.get("obligation_date") != evidence.get("event_date") or
            status_evidence.get("record_id") != evidence.get("covered_status_evidence_id")):
        result["issues"].append("Covered status is not verified for this person and event.")
        return result
    if (evidence.get("covered_credit") is not True or not evidence.get("coverage_evidence_id") or
            evidence.get("coverage_transaction_ref") != evidence.get("transaction_ref") or evidence.get("coverage_term_version") != evidence.get("term_version") or
            evidence.get("credit_type") not in ("closed_end", "open_end") or
            evidence.get("credit_type") == "open_end" and not evidence.get("billing_cycle_id")):
        result["issues"].append("Covered-credit scope, credit type or billing-cycle evidence is missing.")
        return result
    if evidence.get("covered_status") == "not_covered":
        result["issues"].append("A not-covered result needs the independent person-specific status review.")
        return result
    if (evidence.get("covered_status") != "covered" or not evidence.get("subject_ref") or not evidence.get("covered_status_evidence_id") or
            not evidence.get("transaction_ref") or not evidence.get("term_version") or
            evidence.get("calculation_transaction_ref") != evidence.get("transaction_ref") or
            evidence.get("calculation_term_version") != evidence.get("term_version") or
            evidence.get("calculation_verified") is not True or evidence.get("term_version_verified") is not True or not evidence.get("calculation_document_id")):
        result["issues"].append("Covered status or matching verified calculation and term version is missing.")
        return result
    term_date = _day(evidence.get("term_effective_date"), "term_effective_date")
    calc_date = _day(evidence.get("calculation_date"), "calculation_date")
    if term_date is None or calc_date is None or term_date > event or calc_date < term_date or calc_date > review:
        result["issues"].append("Term-version or calculation date is missing or inconsistent.")
        return result
    if evidence.get("mapr_percent") is None:
        result["issues"].append("The verified MAPR is missing.")
        return result
    rate = _decimal(evidence["mapr_percent"], "MAPR")
    if rate > Decimal("36"):
        result.update(outcome="not_satisfied", issues=["The verified MAPR exceeds 36 percent."])
        return result
    fees = evidence.get("fees")
    if evidence.get("fee_inventory_complete") is not True or not isinstance(fees, list) or type(evidence.get("finance_charge_present")) is not bool:
        result["issues"].append("A complete charge inventory and finance-charge status are required.")
        return result
    seen, finance = set(), False
    mandatory = {"finance_charge", "credit_insurance", "debt_cancellation", "debt_suspension", "credit_related_ancillary"}
    for fee in fees:
        _keys(fee, {"fee_id", "kind", "amount", "included_in_mapr", "classification_evidence_id", "claimed_exemption"}, "fee")
        fid, kind = fee.get("fee_id"), fee.get("kind")
        if not isinstance(fid, str) or not fid or fid in seen or kind not in mandatory | {"application_fee", "participation_fee", "other"}:
            raise EvaluatorValidationError("invalid or duplicate fee")
        seen.add(fid)
        amount = _decimal(fee.get("amount"), "fee amount")
        if kind == "finance_charge" and amount > 0:
            finance = True
        if amount == 0:
            continue
        included = fee.get("included_in_mapr")
        if included is not None and type(included) is not bool:
            raise EvaluatorValidationError("fee inclusion must be boolean")
        if kind in mandatory and included is False:
            result.update(outcome="not_satisfied", issues=["A required charge is recorded as excluded from MAPR."])
            return result
        if included is None:
            result["issues"].append("A charge inclusion fact is missing.")
        elif included is False:
            # The credit-card bona fide and small-loan fee exceptions need their own proof.
            result["issues"].append("The claimed fee exclusion requires independent legal and factual review.")
    if evidence["finance_charge_present"] and not finance:
        result["issues"].append("Finance-charge status conflicts with the recorded fee inventory.")
    if not evidence["finance_charge_present"] and finance:
        result["issues"].append("A recorded finance charge conflicts with the no-charge status.")
    if not result["issues"]:
        result.update(outcome="satisfied", rate=str(rate), cap=str(row["value"]))
    else:
        result["outcome"] = "review_required"
    return result


def review_purchase_exception(evidence):
    """Assess a narrow acquisition-only record; uncertain ancillary financing is held."""
    _keys(evidence, {"event_date", "review_date", "transaction_ref", "term_version", "record_transaction_ref", "record_term_version",
                     "property_type", "express_purchase", "secured_by_purchased_property", "purchase_price", "financed_principal",
                     "use_inventory_complete", "financed_uses"}, "purchase evidence")
    lock, pack, _ = _release()
    result = _base(lock, evidence, "Purchase exception only; this is not a covered-person or MAPR decision.")
    result["sources"] = ["ecfr-32-cfr-232-3-2026-12-07", "fr-81-58840", "fr-85-11842"]
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or not _snapshot(pack, "ecfr-32-cfr-232-3-2026-12-07", event, review):
        result["issues"].append("The purchase-exception source window is unavailable.")
        return result
    if (not evidence.get("transaction_ref") or not evidence.get("term_version") or
            evidence.get("transaction_ref") != evidence.get("record_transaction_ref") or
            evidence.get("term_version") != evidence.get("record_term_version")):
        result["issues"].append("Purchase transaction and term version are not matched.")
        return result
    kind = evidence.get("property_type")
    if kind not in ("vehicle", "personal_property") or type(evidence.get("express_purchase")) is not bool or type(evidence.get("secured_by_purchased_property")) is not bool:
        result["issues"].append("Purchase purpose or purchased-property lien is not established.")
        return result
    if evidence["express_purchase"] is False or evidence["secured_by_purchased_property"] is False:
        result.update(outcome="does_not_apply", issues=[])
        return result
    if evidence.get("purchase_price") is None or evidence.get("financed_principal") is None or evidence.get("use_inventory_complete") is not True or not isinstance(evidence.get("financed_uses"), list):
        result["issues"].append("Purchase price, financed principal or complete use inventory is missing.")
        return result
    price = _decimal(evidence["purchase_price"], "purchase price")
    principal = _decimal(evidence["financed_principal"], "financed principal")
    if price <= 0 or principal <= 0:
        raise EvaluatorValidationError("purchase price and principal must be positive")
    kinds, used_ids, allocated, acquisition = [], set(), Decimal(0), Decimal(0)
    for item in evidence["financed_uses"]:
        _keys(item, {"use_id", "kind", "amount"}, "financed use")
        if not isinstance(item.get("use_id"), str) or not item["use_id"] or item["use_id"] in used_ids or item.get("kind") not in ("cash_out", "ancillary", "acquisition", "unknown"):
            raise EvaluatorValidationError("invalid financed use")
        used_ids.add(item["use_id"])
        amount = _decimal(item.get("amount"), "financed use amount")
        allocated += amount
        if item["kind"] == "acquisition":
            acquisition += amount
        if amount > 0:
            kinds.append(item["kind"])
    if not kinds or allocated != principal or acquisition <= 0 or acquisition > price:
        result["issues"].append("The financed-use inventory does not reconcile to principal.")
        return result
    if "cash_out" in kinds and kind == "personal_property":
        result.update(outcome="does_not_apply", issues=["The acquisition exception does not apply to personal-property purchase plus cash out."])
    elif any(k != "acquisition" for k in kinds) or principal > price:
        result.update(outcome="review_required", issues=["Ancillary or additional financing needs specialist review; the withdrawn interpretation is not assumed."])
    else:
        result.update(outcome="applies", issues=[])
    return result


def review_mla_current(native_case, status_evidence, mapr_evidence, purchase_evidence):
    """Keep historical findings and local checks distinct while source windows differ."""
    from .rules import evaluate_mla
    native = evaluate_mla(native_case)
    gap = {"outcome": "unable_to_determine", "stage": "evidence_gap", "issues": ["Required evidence is not recorded."]}
    status = review_status(status_evidence) if isinstance(status_evidence, dict) else dict(gap)
    mapr = review_mapr(mapr_evidence, status_evidence) if isinstance(mapr_evidence, dict) else dict(gap)
    purchase = review_purchase_exception(purchase_evidence) if isinstance(purchase_evidence, dict) else dict(gap)
    return {"outcome": "review_required", "historical_native_decision": native,
            "current_native_decision": evaluate_mla_continuity(native_case),
            "status_review": status, "mapr_review": mapr, "purchase_review": purchase,
            "evidence_linkage": "matched" if (isinstance(mapr_evidence, dict) and isinstance(purchase_evidence, dict) and isinstance(status_evidence, dict) and mapr_evidence.get("transaction_ref") and
                mapr_evidence.get("transaction_ref") == purchase_evidence.get("transaction_ref") and
                mapr_evidence.get("term_version") == purchase_evidence.get("term_version") and
                mapr_evidence.get("event_date") == purchase_evidence.get("event_date") == status_evidence.get("event_date")) else "unresolved",
            "limitations": ["Native case linkage, complete charges, exemptions and off-file facts require review."]}


def evaluate_mla_continuity(case):
    """Evaluate native recorded facts using simultaneously selected legal values."""
    from .rules import _evaluate_mla
    if not isinstance(case, dict) or not case.get("obligation_date"):
        return None
    day = as_date(case["obligation_date"], "obligation_date").isoformat()
    keys = ("mla.active_duty.order_period", "mla.consumer_credit.installments", "mla.compliance_dates",
            "mla.mapr.maximum", "mla.covered_borrower.safe_harbor_timing")
    selected = {key: select_setting_with_continuity(ROOT, key, day) for key in keys}
    if any(value is None for value in selected.values()):
        return None
    try:
        duty, credit, compliance, maximum, safe = (selected[key]["value"] for key in keys)
        if (str(duty) != "30" or credit["installments_operator"] != "gt"
                or day < compliance["general_date"] or
                day < compliance["credit_card_exemption_until"] and case.get("credit_card_account") is not False):
            return None
        thresholds = {"mapr_cap_percent": int(maximum),
                      "installments_without_finance_charge_maximum": int(credit["installments"]),
                      "safe_harbor_days_before": int(safe["before_initiation_or_application_days"]),
                      "firm_offer_response_days": int(safe["firm_offer_response_days"])}
        if any(value <= 0 for value in thresholds.values()):
            return None
    except (KeyError, ValueError, TypeError):
        return None
    return _evaluate_mla(case, current_thresholds=thresholds)


def review_rollover(evidence, status_evidence, original_status_evidence=None):
    """Review a recorded same-lender refinancing without inferring status or exemption."""
    _keys(evidence, {"event_date", "review_date", "subject_ref", "covered_status_evidence_id",
                     "transaction_ref", "coverage_transaction_ref", "coverage_evidence_id", "covered_credit",
                     "same_lender_refinance", "covered_at_original", "original_status_evidence_id", "payday_lender",
                     "chartered_bank_savings_or_credit_union"}, "rollover evidence")
    lock, pack, _ = _release()
    result = _base(lock, evidence, "Recorded refinance facts; no account or state-law search.")
    if not any(source.get("id") == "ecfr-32-cfr-232-8-2026-12-07" for source in pack.manifest["sources"]):
        raise EvaluatorValidationError("missing rollover authority")
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or event > review or not _snapshot(pack, "ecfr-32-cfr-232-3-2026-12-07", event, review):
        result["issues"].append("Dated consumer-credit source is unavailable.")
        return result
    status = review_status(status_evidence) if isinstance(status_evidence, dict) else None
    if (not status or status.get("outcome") != "covered"
            or status_evidence.get("subject_ref") != evidence.get("subject_ref")
            or status_evidence.get("record_id") != evidence.get("covered_status_evidence_id")
            or status_evidence.get("obligation_date") != evidence.get("event_date")
            or evidence.get("covered_credit") is not True or not evidence.get("coverage_evidence_id")
            or not evidence.get("transaction_ref") or evidence.get("coverage_transaction_ref") != evidence.get("transaction_ref")):
        result["issues"].append("Person-matched covered status and non-exempt credit evidence are missing.")
        return result
    same, payday, charter = (evidence.get(key) for key in
                             ("same_lender_refinance", "payday_lender", "chartered_bank_savings_or_credit_union"))
    if same is False:
        result.update(outcome="does_not_apply", issues=[])
    elif (same is True and payday is True and charter is False
          and evidence.get("covered_at_original") is True
          and isinstance(original_status_evidence, dict)
          and original_status_evidence.get("record_id") == evidence.get("original_status_evidence_id")
          and original_status_evidence.get("subject_ref") == evidence.get("subject_ref")
          and original_status_evidence.get("obligation_date", "") < evidence.get("event_date", "")
          and review_status(original_status_evidence).get("outcome") == "covered"):
        result.update(outcome="not_satisfied", issues=["The covered credit is refinanced by the same payday-type creditor."])
    else:
        result.update(outcome="review_required", issues=["Original covered status and creditor scope need review; the statutory rollover issue remains open."])
    return result


def review_preemption(evidence):
    """Keep unresolved state-law comparisons separate from the federal rule."""
    _keys(evidence, {"event_date", "review_date", "state_law_reference", "state_law_evidence_id",
                     "comparison_evidence_id", "comparison_reviewed"}, "preemption evidence")
    lock, pack, _ = _release()
    result = _base(lock, evidence, "Federal preemption screen; no state-law database or legal conclusion.")
    if not any(source.get("id") == "ecfr-32-cfr-232-7-2026-12-07" for source in pack.manifest["sources"]):
        raise EvaluatorValidationError("missing preemption authority")
    event, review = _day(evidence.get("event_date"), "event_date"), _day(evidence.get("review_date"), "review_date")
    if event is None or review is None or event > review or not _snapshot(pack, "ecfr-32-cfr-232-3-2026-12-07", event, review):
        result["issues"].append("Dated federal applicability is missing.")
        return result
    result.update(outcome="review_required", federal_source="32 CFR 232.7; 10 USC 987(d)",
                  issues=["Compare the applicable state law; greater state protection is not displaced."])
    if not all(evidence.get(key) for key in ("state_law_reference", "state_law_evidence_id", "comparison_evidence_id")) or evidence.get("comparison_reviewed") is not True:
        result["issues"].append("State-law source and reviewed comparison are missing.")
    return result
