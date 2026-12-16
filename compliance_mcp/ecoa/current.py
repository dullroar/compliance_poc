"""Bound a narrow ECOA completed-application clock to the verified release."""
from datetime import date, timedelta
import hashlib
from decimal import Decimal, InvalidOperation
from compliance_common.decision import rule, seal
from compliance_common.pack import EvaluatorValidationError, as_date
from .rules import _pack
import json
import re
from pathlib import Path

from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity
from .prompt_evidence import _ref

ROOT = Path(__file__).resolve().parents[2]
KEY = "ecoa.action_notice_timing"


def release_settings():
    lock = verify_release(ROOT)
    projection = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    settings = {setting["key"]: setting for setting in projection["settings"]}
    registry = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    sources = [setting for setting in registry["settings"] if setting["key"] == KEY]
    if len(sources) != 1 or KEY not in settings:
        raise ValueError("setting source unavailable")
    source, projected = sources[0], settings[KEY]
    if any(source.get(key) != projected.get(key) for key in ("key", "kind", "scope", "selector", "type", "unit", "rows")):
        raise ValueError("setting projection differs from source")
    settings[KEY] = dict(projected, reference=source.get("reference"))
    return lock, settings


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
    if (not isinstance(setting, dict) or setting.get("selector") != "event_date"
            or setting.get("scope") != "ecoa_action_notice" or setting.get("type") != "object"
            or setting.get("reference") != "ecfr-12-cfr-1002-9-2026-10-07"):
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
    # The general rule pack can attach authorities for other branches and
    # dates. The selected setting's reference is the scoped source here.
    scoped_rule = {key: value for key, value in rules[0].items() if key != "authority"}
    return {"bundle_id": lock["bundle_id"], "setting": KEY, "row_id": row["id"],
            "source_reference": setting["reference"],
            "event_date": event.isoformat(), "days": int(days), "rule": scoped_rule,
            "native_decision_id": record["decision_id"],
            "scope": "completed_approval_notice_timing_only"}


def _release():
    lock = verify_release(ROOT)
    pack = _pack()  # Resolves the acquired regulation and interpretation bytes.
    data = json.loads((ROOT / "suite_data/config/lending.json").read_bytes())
    settings = {item["key"]: item for item in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate setting")
    return lock, pack, settings


def _keys(value, allowed, name):
    if not isinstance(value, dict) or value.keys() - allowed:
        raise EvaluatorValidationError(f"invalid {name} fields")


def _day(value, name):
    return as_date(value, name) if value is not None else None


def _optional_bool(value, name):
    if value is not None and type(value) is not bool:
        raise EvaluatorValidationError(f"{name} must be boolean or null")


def _count(start, end, calendar):
    if start > end:
        return None
    total = 0
    day = start
    while day < end:
        day += timedelta(days=1)
        value = calendar.get(day.isoformat())
        if type(value) is not bool:
            return None
        total += value
    return total


def _deadline(start, count, calendar):
    day, remaining = start, count
    for _ in range(60):
        day += timedelta(days=1)
        value = calendar.get(day.isoformat())
        if type(value) is not bool:
            return None
        remaining -= value
        if remaining == 0:
            return day
    return None


def evaluate_valuation_copies(evidence):
    """Return the local §1002.14 rules, including open and unresolved stages.

    Calendar entries are explicit date-to-boolean evidence for the applicable
    clock. The caller must prove the calendar basis; no HPML clock is reused.
    """
    _keys(evidence, {"event_date", "review_date", "first_lien", "dwelling_units", "application_date",
                     "initial_first_lien", "first_lien_determination_date", "notice_calendar", "notice_calendar_evidence_id",
                     "notice_calendar_basis_reviewed", "copy_calendar", "copy_calendar_evidence_id", "copy_calendar_basis_reviewed",
                     "notice", "versions", "inventory_complete", "closing_status", "closing_date",
                     "not_closing_determination_date", "waiver"}, "valuation evidence")
    lock, pack, settings = _release()
    event = _day(evidence.get("event_date"), "event_date")
    review = _day(evidence.get("review_date"), "review_date")
    record = {"evaluator": {"name": "ecoa", "version": "valuation-local-1", "network_accessed": False},
              "rule_pack": {"id": "ecoa", "version": pack.manifest["version"], "status": pack.manifest["status"],
                            "file_sha256": pack.file_hashes(), "source_sha256": pack.source_hashes()},
              "bundle_id": lock["bundle_id"], "rule_results": [], "limitations": [], "policy_row": None}
    results = record["rule_results"]

    def add(rid, outcome, message, **extra):
        results.append(rule(rid, outcome, "regulatory", message, **extra))

    def finish():
        raw = json.dumps(evidence, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        record["evidence_sha256"] = hashlib.sha256(raw).hexdigest()
        seal(record, timestamp=False)
        return record

    setting = settings["ecoa.valuation_copy_requirements"]
    if setting.get("selector") != "event_date":
        raise EvaluatorValidationError("unsupported valuation selector")
    rows = [r for r in setting["rows"] if event is not None and review is not None and
            r["start"] <= event.isoformat() < r["end"] and r["start"] <= review.isoformat() < r["end"]]
    if len(rows) > 1:
        raise EvaluatorValidationError("ambiguous valuation source window")
    continuity = select_setting_with_continuity(ROOT, "ecoa.valuation_copy_requirements", review.isoformat()) if event and review else None
    if (not rows and continuity and continuity["source"] == "continuity"
            and continuity["row"]["effective_start"] <= event.isoformat()):
        source = continuity["row"]
        rows = [{"id": source["row_id"], "start": source["effective_start"],
                 "end": source["effective_end"], "status": "known", "value": continuity["value"]}]
    if not rows or rows[0]["status"] != "known":
        for rid in ("ECOA-VALUATION-SCOPE", "ECOA-VALUATION-NOTICE", "ECOA-VALUATION-COPY"):
            add(rid, "unable_to_determine", "The legal source window or dated review is not established.", stage="source_unavailable")
        return finish()
    row = rows[0]
    record["policy_row"] = row["id"]
    record["limitations"].append("Supplied calendar, delivery and review evidence require independent verification; HPML is separate.")
    def in_source(day):
        return day is None or row["start"] <= day.isoformat() and (row["end"] == "ongoing" or day.isoformat() < row["end"])
    values = row["value"]
    if (values.get("delivery") != "promptly on completion or three business days before consummation or account opening whichever is earlier"
            or values.get("waiver") != "timing waiver subject to paragraph (a)(1), including clerical revision exception"
            or values.get("waived_no_closing_trigger") != "creditor determines consummation or account opening will not occur"):
        raise EvaluatorValidationError("unsupported valuation timing policy")
    try:
        notice_days = int(values["notice_business_days"])
        nonclosing_days = int(values["waived_no_closing_days"])
    except (KeyError, TypeError, ValueError) as exc:
        raise EvaluatorValidationError("invalid valuation timing values") from exc
    if notice_days != 3 or nonclosing_days != 30:
        raise EvaluatorValidationError("valuation timing values conflict with the pinned rule")
    # The selected legal delivery clause states the separate three-day clock.
    copy_days = 3
    lien, units = evidence.get("first_lien"), evidence.get("dwelling_units")
    if lien is not None and type(lien) is not bool:
        raise EvaluatorValidationError("first_lien must be boolean")
    if units is not None and (type(units) is not int or units < 0):
        raise EvaluatorValidationError("invalid dwelling units")
    if lien is False or units is not None and not 1 <= units <= 4:
        add("ECOA-VALUATION-SCOPE", "does_not_apply", "The recorded lien or dwelling is outside this duty.")
        for rid in ("ECOA-VALUATION-NOTICE", "ECOA-VALUATION-COPY"):
            add(rid, "does_not_apply", "The first-lien dwelling duty does not apply.")
        return finish()
    if lien is None or units is None:
        for rid in ("ECOA-VALUATION-SCOPE", "ECOA-VALUATION-NOTICE", "ECOA-VALUATION-COPY"):
            add(rid, "unable_to_determine", "First-lien or dwelling evidence is missing.")
        return finish()
    add("ECOA-VALUATION-SCOPE", "applies", "The recorded application is secured by a first lien on a dwelling.")
    def calendar_for(prefix):
        calendar = evidence.get(prefix + "_calendar")
        if (not isinstance(calendar, dict) or not evidence.get(prefix + "_calendar_evidence_id")
                or evidence.get(prefix + "_calendar_basis_reviewed") is not True):
            return {}
        for key, value in calendar.items():
            as_date(key, "calendar day")
            if type(value) is not bool:
                raise EvaluatorValidationError("calendar values must be boolean")
        return calendar
    notice_evidence = calendar_for("notice")
    if event and event.isoformat() >= "2027-03-03":
        policies = {name: select_setting_with_continuity(ROOT, "lender.d19." + name, event.isoformat())
                    for name in ("creditor_open_days", "holidays_closures", "precise_calendar_separate")}
        expected = {"creditor_open_days": "Monday through Friday",
                    "holidays_closures": "exclude observed holidays and dated office closures",
                    "precise_calendar_separate": "precise business days and calendar days separate"}
        reg_b_calendar = select_setting_with_continuity(ROOT, "policy.native.business_day_rule_reg_b_appraisal", event.isoformat())
        if (not reg_b_calendar or reg_b_calendar["value"] != "BD-G"
                or any(not policies[name] or policies[name]["value"] != expected[name] for name in expected)):
            notice_evidence = {}
        class CreditorCalendar(dict):
            def get(self, key, default=None):
                recorded = super().get(key, default)
                if type(recorded) is not bool or not recorded:
                    return recorded
                day = as_date(key, "notice calendar day")
                if day.weekday() >= 5:
                    return None
                observed = set()
                years = {day.year}
                if day.month == 12 and day.day == 31:
                    years.add(day.year + 1)
                for year in years:
                    setting = select_setting_with_continuity(ROOT, "trid.precise.legal_holidays", f"{year}-01-01")
                    if setting is None:
                        return None
                    for raw in setting["value"]:
                        holiday = as_date(raw, "holiday")
                        observed.add(holiday)
                        if holiday.weekday() == 5:
                            observed.add(holiday - timedelta(days=1))
                        elif holiday.weekday() == 6:
                            observed.add(holiday + timedelta(days=1))
                return None if day in observed else True
        notice_evidence = CreditorCalendar(notice_evidence)
    notice_calendar = notice_evidence
    copy_evidence = calendar_for("copy")
    from compliance_mcp.trid.precise_calendar import released_calendar
    specific_day, _ = released_calendar(lock["bundle_id"])

    class SpecificCalendar(dict):
        def get(self, key, default=None):
            recorded = super().get(key, default)
            if type(recorded) is not bool:
                return None
            try:
                return recorded if recorded == specific_day(as_date(key, "copy calendar day")) else None
            except (ValueError, EvaluatorValidationError):
                return None

    copy_calendar = SpecificCalendar(copy_evidence)
    application = _day(evidence.get("application_date"), "application_date")
    discovery = _day(evidence.get("first_lien_determination_date"), "first_lien_determination_date")
    initial = evidence.get("initial_first_lien")
    if initial is not None and type(initial) is not bool:
        raise EvaluatorValidationError("initial_first_lien must be boolean")
    trigger = (application if initial is True else discovery if initial is False else None) if application else None
    if trigger and (trigger > review or application and trigger < application):
        trigger = None
    notice = evidence.get("notice") or {}
    _keys(notice, {"sent", "date", "written", "primary_or_sole"}, "notice")
    for field in ("sent", "written", "primary_or_sole"):
        _optional_bool(notice.get(field), "notice." + field)
    notice_date = _day(notice.get("date"), "notice.date")
    deadline = _deadline(trigger, notice_days, notice_calendar) if trigger else None
    if trigger and (trigger != event or not in_source(trigger) or not in_source(notice_date)):
        add("ECOA-VALUATION-NOTICE", "unable_to_determine", "The notice event or its source window is not established.", stage="source_unavailable")
    elif notice.get("sent") is False and notice_date is not None or notice_date and notice_date > review:
        add("ECOA-VALUATION-NOTICE", "unable_to_determine", "Notice evidence conflicts with the review date or sent status.")
    elif trigger is None or deadline is None or notice.get("sent") is None:
        add("ECOA-VALUATION-NOTICE", "unable_to_determine", "Notice trigger, calendar or delivery evidence is missing.")
    elif notice.get("sent") is False:
        due = review > deadline
        add("ECOA-VALUATION-NOTICE", "not_satisfied" if due else "unable_to_determine",
            "Notice not sent after the deadline." if due else "Notice is not yet due.", stage="late" if due else "not_due", deadline=deadline.isoformat())
    elif notice.get("sent") is not True or notice_date is None or notice.get("written") is None or notice.get("primary_or_sole") is None:
        add("ECOA-VALUATION-NOTICE", "unable_to_determine", "Written notice date or recipient evidence is missing.")
    elif notice.get("written") is not True or notice.get("primary_or_sole") is not True or notice_date > deadline:
        add("ECOA-VALUATION-NOTICE", "not_satisfied", "The written notice, recipient or deadline is not satisfied.", deadline=deadline.isoformat())
    else:
        add("ECOA-VALUATION-NOTICE", "satisfied", "Written notice was sent to the supported recipient by the deadline.", deadline=deadline.isoformat())

    versions = evidence.get("versions")
    if evidence.get("inventory_complete") is not True or not isinstance(versions, list):
        add("ECOA-VALUATION-COPY", "unable_to_determine", "A complete valuation version inventory is missing.")
        return finish()
    closing_status = evidence.get("closing_status")
    if closing_status not in ("scheduled", "occurred", "not_closing", "unknown"):
        raise EvaluatorValidationError("invalid closing status")
    closing = _day(evidence.get("closing_date"), "closing_date")
    nonclosing = _day(evidence.get("not_closing_determination_date"), "not_closing_determination_date")
    waiver = evidence.get("waiver") or {}
    _keys(waiver, {"given", "date", "primary_or_sole", "clerical_only", "independent_review_id",
                   "value_unchanged", "calculation_unchanged", "method_unchanged", "prior_delivery_date",
                   "valuation_id", "version_id", "prior_version_id"}, "waiver")
    for field in ("given", "primary_or_sole", "clerical_only", "value_unchanged", "calculation_unchanged", "method_unchanged"):
        _optional_bool(waiver.get(field), "waiver." + field)
    waiver_date = _day(waiver.get("date"), "waiver.date")
    waiver_valid = False
    waiver_scope = None
    waiver_uncertain = waiver.get("given") is None
    if waiver.get("given") is True:
        waiver_uncertain = True
        if waiver_date and waiver_date <= review and closing and waiver_date <= closing and waiver.get("primary_or_sole") is True:
            span = _count(waiver_date, closing, copy_calendar)
            if span is not None and span >= copy_days:
                waiver_valid, waiver_uncertain = True, False
            elif span is not None and span < copy_days:
                prior = _day(waiver.get("prior_delivery_date"), "prior_delivery_date")
                prior_span = _count(prior, closing, copy_calendar) if prior else None
                conditions = (waiver.get("clerical_only") is True and waiver.get("independent_review_id") and
                              waiver.get("value_unchanged") is True and waiver.get("calculation_unchanged") is True and
                              waiver.get("method_unchanged") is True and prior_span is not None and prior_span >= copy_days and
                              all(isinstance(waiver.get(k), str) and waiver[k] for k in ("valuation_id", "version_id", "prior_version_id")))
                if conditions and prior <= waiver_date:
                    waiver_valid, waiver_uncertain = True, False
                    waiver_scope = (waiver["valuation_id"], waiver["version_id"])
    latest = {}
    sequences = set()
    version_ids = set()
    for version in versions:
        _keys(version, {"valuation_id", "version_id", "sequence", "developed_date", "completion_date", "delivered",
                        "delivery_date", "method", "electronic_consent", "consent_applicability", "consent_evidence_id",
                        "primary_or_sole", "prompt_review", "prompt_review_evidence_id", "same_final_version_review_id",
                        "mailed_date", "mail_evidence_id", "withdrawal_recorded", "withdrawal_review_evidence_id",
                        "withdrawal_transition"}, "version")
        key, vid, sequence = version.get("valuation_id"), version.get("version_id"), version.get("sequence")
        if not isinstance(key, str) or not key or not isinstance(vid, str) or not vid or type(sequence) is not int or sequence <= 0:
            raise EvaluatorValidationError("invalid valuation version identity")
        if (key, sequence) in sequences or vid in version_ids:
            raise EvaluatorValidationError("duplicate valuation sequence")
        sequences.add((key, sequence))
        version_ids.add(vid)
        for field in ("delivered", "electronic_consent", "primary_or_sole"):
            _optional_bool(version.get(field), "version." + field)
        if key not in latest or sequence > latest[key]["sequence"]:
            latest[key] = version
    if not latest:
        add("ECOA-VALUATION-COPY", "does_not_apply", "No written valuation is recorded as developed.")
        return finish()
    for item in latest.values():
        developed = _day(item.get("developed_date"), "developed_date")
        completion = _day(item.get("completion_date"), "completion_date")
        delivered = item.get("delivered")
        delivered_date = _day(item.get("delivery_date"), "delivery_date")
        mailed = _day(item.get("mailed_date"), "mailed_date")
        ref = {"valuation_id": item["valuation_id"], "version_id": item["version_id"]}
        actual_dates = (developed, completion, delivered_date, mailed, waiver_date if waiver.get("given") is True else None,
                        nonclosing if closing_status == "not_closing" else None,
                        closing if closing_status == "occurred" else None,
                        _day(waiver.get("prior_delivery_date"), "prior_delivery_date") if waiver.get("given") is True else None)
        if any(not in_source(day) for day in actual_dates):
            add("ECOA-VALUATION-COPY", "unable_to_determine", "A valuation, delivery, waiver or closing event is outside the verified source window.", stage="source_unavailable", **ref)
            continue
        item_waiver = waiver_valid and (waiver_scope is None or waiver_scope == (item["valuation_id"], item["version_id"]))
        item_uncertain = waiver_uncertain
        if item_waiver and waiver_scope is not None:
            matching = [v for v in versions if v["valuation_id"] == item["valuation_id"] and
                        v["version_id"] == waiver["prior_version_id"] and v["sequence"] < item["sequence"] and
                        v.get("delivered") is True and v.get("primary_or_sole") is True and
                        (v.get("method") in ("paper", "mailed") or (v.get("method") == "electronic" and v.get("consent_evidence_id") and
                         (v.get("consent_applicability") == "not_required" or
                          v.get("consent_applicability") == "required" and v.get("electronic_consent") is True)
                         and v.get("withdrawal_recorded") is False and v.get("withdrawal_review_evidence_id"))) and
                        v.get("delivery_date") == waiver.get("prior_delivery_date")]
            if len(matching) != 1:
                item_waiver, item_uncertain = False, True
        if developed is None or developed > review or completion and (completion < developed or completion > review) or delivered is False and delivered_date:
            add("ECOA-VALUATION-COPY", "unable_to_determine", "Valuation dates or delivery evidence are missing or inconsistent.", **ref)
            continue
        if item.get("method") == "mailed" and delivered is None:
            if mailed is None or mailed < developed or mailed > review or not item.get("mail_evidence_id"):
                add("ECOA-VALUATION-COPY", "unable_to_determine", "Mailing date or evidence is missing or inconsistent.", **ref)
                continue
            presumed = _deadline(mailed, copy_days, copy_calendar)
            if presumed is None:
                add("ECOA-VALUATION-COPY", "unable_to_determine", "The mailing-presumption calendar is incomplete.", **ref)
                continue
            if presumed <= review:
                delivered_date = presumed
                ref["delivery_basis"] = "presumed"
                delivered = True
            else:
                add("ECOA-VALUATION-COPY", "unable_to_determine", "The mailing-presumption period has not ended.", stage="presumption_pending", **ref)
                continue
        elif delivered is True:
            ref["delivery_basis"] = "actual"
        if delivered is True and (delivered_date is None or delivered_date > review or delivered_date < developed or mailed and delivered_date < mailed):
            add("ECOA-VALUATION-COPY", "unable_to_determine", "Actual delivery date is missing or inconsistent.", **ref)
            continue
        if delivered is True:
            ref["delivery_date"] = delivered_date.isoformat()
        if delivered is None:
            add("ECOA-VALUATION-COPY", "unable_to_determine", "Delivery evidence is missing.", **ref)
            continue
        if delivered is True and completion and (delivered_date < completion or mailed and mailed < completion) and not item.get("same_final_version_review_id"):
            add("ECOA-VALUATION-COPY", "review_required", "Delivery before completion needs proof that the final version was supplied.", **ref)
            continue
        if delivered is True and (item.get("primary_or_sole") is False or item.get("method") == "electronic" and item.get("consent_applicability") == "required" and item.get("electronic_consent") is False):
            add("ECOA-VALUATION-COPY", "not_satisfied", "Recipient or electronic consent is recorded as not satisfied.", **ref)
            continue
        if delivered is True and (item.get("primary_or_sole") is not True or item.get("method") not in ("paper", "electronic", "mailed") or
                                  item.get("method") == "electronic" and (item.get("consent_applicability") not in ("required", "not_required") or
                                  not item.get("consent_evidence_id") or item.get("consent_applicability") == "required" and item.get("electronic_consent") is not True)):
            add("ECOA-VALUATION-COPY", "unable_to_determine", "Recipient, delivery method or electronic consent evidence is missing.", **ref)
            continue
        if delivered is True and item.get("method") == "electronic":
            if type(item.get("withdrawal_recorded")) is not bool or not item.get("withdrawal_review_evidence_id"):
                add("ECOA-VALUATION-COPY", "unable_to_determine", "Withdrawal review evidence is missing.", **ref)
                continue
            if item["withdrawal_recorded"]:
                from compliance_mcp.esign.current_transition import review_withdrawal_transition
                transition = item.get("withdrawal_transition")
                checked = review_withdrawal_transition(transition)
                if not checked or checked["suppression_period_sends"] or checked["queue"] != "no_pending_recorded":
                    add("ECOA-VALUATION-COPY", "review_required", "Withdrawal transition needs review.", **ref)
                    continue
                sends = transition.get("sends", [])
                matched = [send for send in sends if send.get("document_ref") == item["valuation_id"]
                           and send.get("document_version") == item["version_id"]
                           and send.get("at", "")[:10] == item.get("delivery_date")]
                if len(matched) != 1:
                    add("ECOA-VALUATION-COPY", "unable_to_determine", "Matching electronic delivery is missing.", **ref)
                    continue
        if (closing_status in ("scheduled", "occurred") and closing is None or closing_status == "not_closing" and nonclosing is None
                or closing_status == "occurred" and closing > review or closing_status == "scheduled" and closing < review
                or closing_status == "not_closing" and nonclosing > review or closing_status == "unknown"):
            add("ECOA-VALUATION-COPY", "unable_to_determine", "Closing or non-closing determination date is missing.", **ref)
            continue
        if closing_status == "scheduled" and closing and not in_source(closing) and delivered is True:
            add("ECOA-VALUATION-COPY", "unable_to_determine", "The scheduled closing is outside the verified source window.", stage="source_unavailable", **ref)
            continue
        if closing_status == "occurred" and delivered_date and delivered_date > closing:
            add("ECOA-VALUATION-COPY", "not_satisfied", "The copy was delivered after closing.", **ref)
            continue
        outer = None
        if closing_status in ("scheduled", "occurred"):
            if item_waiver:
                outer = closing
            elif closing:
                # Count directly rather than inferring a business-day calendar.
                if delivered_date:
                    span = _count(delivered_date, closing, copy_calendar)
                    if span is None:
                        add("ECOA-VALUATION-COPY", "unable_to_determine", "The pre-closing calendar is incomplete.", **ref)
                        continue
                    if span < copy_days:
                        add("ECOA-VALUATION-COPY", "review_required" if item_uncertain else "not_satisfied", "The copy was delivered too close to closing; any timing waiver needs review." if item_uncertain else "The copy was delivered too close to closing.", **ref)
                        continue
                else:
                    span = _count(review, closing, copy_calendar) if review <= closing else 0
                    if span is None:
                        add("ECOA-VALUATION-COPY", "unable_to_determine", "The pre-closing calendar is incomplete.", **ref)
                        continue
                    if span < copy_days:
                        add("ECOA-VALUATION-COPY", "review_required" if item_uncertain else "not_satisfied", "The pre-closing deadline has passed; any timing waiver needs review." if item_uncertain else "The pre-closing copy deadline has passed.", **ref)
                        continue
        elif closing_status == "not_closing" and item_waiver:
            outer = nonclosing + timedelta(days=nonclosing_days)
        if outer and (delivered_date and delivered_date > outer or delivered is False and review > outer):
            add("ECOA-VALUATION-COPY", "not_satisfied", "The copy missed its applicable outer deadline.", **ref)
        elif delivered is False and item_waiver and outer and review <= outer:
            add("ECOA-VALUATION-COPY", "unable_to_determine", "The waived copy deadline has not passed.", stage="not_due", **ref)
        elif delivered is False and completion is None and closing_status == "scheduled":
            add("ECOA-VALUATION-COPY", "unable_to_determine", "The copy is not yet due on the recorded clock.", stage="not_due", **ref)
        elif delivered is not True:
            add("ECOA-VALUATION-COPY", "review_required", "Prompt delivery or copy evidence needs review.", stage="prompt_review", **ref)
        elif item_waiver:
            add("ECOA-VALUATION-COPY", "satisfied", "The copy was delivered within the supported waiver deadline.", stage="provisional" if closing_status == "scheduled" else "complete", **ref)
        elif item.get("prompt_review") == "timely" and item.get("prompt_review_evidence_id") and completion is not None:
            add("ECOA-VALUATION-COPY", "satisfied", "The copy was delivered and promptness was reviewed.", stage="provisional" if closing_status == "scheduled" else "complete", **ref)
        elif item.get("prompt_review") == "late" and item.get("prompt_review_evidence_id") and completion is not None:
            add("ECOA-VALUATION-COPY", "not_satisfied", "The prompt-delivery review recorded a delay.", **ref)
        else:
            add("ECOA-VALUATION-COPY", "review_required", "Prompt delivery requires an evidence-based review.", **ref)
    return finish()


def review_ecoa_current(native_case, valuation_evidence, *, reason_evidence=None, revenue_evidence=None, response_evidence=None):
    """Run the historical ECOA decision and the independent local copy review."""
    from .rules import evaluate_ecoa
    result = {"historical_native_decision": evaluate_ecoa(native_case),
              "valuation_review": evaluate_valuation_copies(valuation_evidence)}
    # Optional records are independent attestations; no person or case join is inferred.
    known_nonbusiness = isinstance(native_case, dict) and native_case.get('business_credit') is False
    if reason_evidence is not None:
        if known_nonbusiness and isinstance(reason_evidence, dict) and reason_evidence.get('branch') == 'large_business_written':
            result['reason_request_review'] = {'window': 'review', 'reason': 'case_scope_conflict',
                                               'legal_applicability': 'not_evaluated', 'legal_response': 'not_evaluated'}
        else:
            result['reason_request_review'] = review_reason_request(reason_evidence)
    if response_evidence is not None:
        scoped_request = reason_evidence if result.get('reason_request_review', {}).get('window') == 'within' else None
        result['reason_response_review'] = review_reason_response(scoped_request, response_evidence)
    if revenue_evidence is not None:
        if known_nonbusiness:
            result['business_revenue_review'] = {'comparison': 'review', 'reason': 'case_scope_conflict',
                                                  'legal_applicability': 'not_evaluated'}
        else:
            result['business_revenue_review'] = review_business_revenue(revenue_evidence)
    return result


def review_counteroffer_policy(evidence):
    """Review the dated D03 written-combined-notice policy, separately from law."""
    _keys(evidence, {"decision_date", "review_date", "requested_amount", "decision_amount", "amount_conflict",
                     "notice_written", "notice_document_id", "specific_reasons", "lawful_reasons_reviewed",
                     "review_rights_documented", "notice_content_reviewed", "sent_date", "delivery_date",
                     "primary_or_sole", "response_status", "expiry_date"}, "counteroffer evidence")
    lock, _, settings = _release()
    result = {"outcome": "review_required", "bundle_id": lock["bundle_id"], "policy_rows": {},
              "legal_clock": "source_unavailable", "issues": []}
    decision = _day(evidence.get("decision_date"), "decision_date")
    review = _day(evidence.get("review_date"), "review_date")
    if decision is None or review is None or decision > review:
        result["issues"].append("Decision or review date is missing or inconsistent.")
        return result
    policies = {"lender.d03.separate_amounts": "requested and approved separately",
                "lender.d03.combined_notice": "counteroffer reasons and review rights at decision",
                "lender.d03.written_all_business_sizes": "written for all business sizes",
                "lender.d03.independent_counteroffer_clock": "track acceptance expiry content and delivery independently"}
    for key, expected in policies.items():
        name = key.rsplit(".", 1)[1]
        setting = settings[key]
        if setting.get("selector") != "event_date":
            raise EvaluatorValidationError(f"invalid selector {key}")
        rows = [r for r in setting["rows"] if r["start"] <= decision.isoformat() and
                (r["end"] == "ongoing" or decision.isoformat() < r["end"])]
        if len(rows) > 1:
            raise EvaluatorValidationError(f"ambiguous policy {key}")
        if rows and rows[0]["status"] == "known" and rows[0]["value"] != expected:
            raise EvaluatorValidationError(f"unsupported policy {name}")
        selected = select_setting_with_continuity(ROOT, key, decision.isoformat())
        if selected is None or selected["value"] != expected:
            result["issues"].append(f"No supported effective policy for {name}.")
        else:
            result["policy_rows"][key] = selected["row"].get("id", selected["row"].get("row_id"))
    if result["issues"]:
        return result
    try:
        if not isinstance(evidence.get("requested_amount"), str) or not isinstance(evidence.get("decision_amount"), str):
            raise InvalidOperation
        requested, approved = Decimal(evidence["requested_amount"]), Decimal(evidence["decision_amount"])
        if not requested.is_finite() or not approved.is_finite() or approved <= 0 or approved >= requested:
            raise InvalidOperation
    except InvalidOperation:
        result["issues"].append("Separate request and reduced decision amounts are not established.")
    if evidence.get("amount_conflict") is not False:
        result["issues"].append("Conflicting decision amounts are not ruled out.")
    for field in ("notice_written", "specific_reasons", "lawful_reasons_reviewed", "review_rights_documented", "notice_content_reviewed", "primary_or_sole"):
        if evidence.get(field) is not True:
            result["issues"].append(f"{field} is not established.")
    if not isinstance(evidence.get("notice_document_id"), str) or not evidence["notice_document_id"]:
        result["issues"].append("Combined notice document is missing.")
    sent = _day(evidence.get("sent_date"), "sent_date")
    delivered = _day(evidence.get("delivery_date"), "delivery_date")
    if sent != decision or delivered is None or sent is None or not sent <= delivered <= review:
        result["issues"].append("Decision-day dispatch and actual delivery are not established.")
    if evidence.get("response_status") not in ("accepted", "declined", "pending", "unknown"):
        result["issues"].append("Counteroffer response status is missing.")
    if evidence.get("response_status") in ("pending", "unknown") and not evidence.get("expiry_date"):
        result["issues"].append("Counteroffer expiry is missing.")
    expiry = _day(evidence.get("expiry_date"), "expiry_date")
    if expiry and expiry < decision:
        result["issues"].append("Counteroffer expiry precedes the decision.")
    legal = settings["ecoa.action_notice_timing"]
    rows = [r for r in legal["rows"] if sent and r["start"] <= sent.isoformat() < r["end"] and
            r["start"] <= review.isoformat() < r["end"] and r["status"] == "known"]
    if len(rows) > 1:
        raise EvaluatorValidationError("ambiguous action-notice source")
    if not rows and sent:
        selected = select_setting_with_continuity(ROOT, "ecoa.action_notice_timing", sent.isoformat())
        if selected:
            item = selected["row"]
            rows = [{"id": item.get("id", item.get("row_id"))}]
    if rows:
        result["legal_clock"] = "requires_independent_review"
        result["legal_row"] = rows[0]["id"]
    if not result["issues"]:
        result["outcome"] = "supported_policy_only"
    return result


def evaluate_ecoa_continuity(case):
    """Apply dated legal clocks to the native case; absent sources hold."""
    from .rules import _evaluate_ecoa
    if not isinstance(case, dict):
        return None
    day = case.get("application_complete_date") or case.get("application_received_date")
    if not day:
        return None
    names = ("ecoa.action_notice_timing", "ecoa.reason_notice.request_window",
             "ecoa.notice.conditional_options", "ecoa.business_notice.revenue_boundary",
             "ecoa.business_notice.reasons_request_days")
    selected = {key: select_setting_with_continuity(ROOT, key, day) for key in names}
    if any(value is None for value in selected.values()):
        return None
    action, reason, conditional, revenue, business_reason = (selected[key]["value"] for key in names)
    try:
        if action["unit"] != "calendar_day" or action["completed_application_trigger"] != "receipt_of_completed_application":
            return None
        if int(reason) != int(business_reason) or int(revenue) != 1000000:
            # The native record only has a boolean above-one-million fact and
            # one common reasons period. Do not invent a numeric input or conflate clocks.
            return None
        values = {"notification_days": int(action["completed_application_days"]),
                  "counteroffer_notice_days": int(action["counteroffer_days"]),
                  "reasons_request_days": int(reason),
                  "status_inquiry_days": int(conditional["no_inquiry_days"]),
                  "small_volume_creditor_max_applications": int(conditional["small_volume_max_applications"])}
        if any(value < 0 for value in values.values()):
            return None
    except (TypeError, ValueError, KeyError):
        return None
    return _evaluate_ecoa(case, current_thresholds=values)


REASON_MONEY = re.compile(r'(?:0|[1-9][0-9]*)(?:\.[0-9]{1,2})?\Z')


def _reason_day(value):
    if not isinstance(value, str):
        raise ValueError('date unavailable')
    day = _day(value, 'evidence date')
    if day.isoformat() != value:
        raise ValueError('noncanonical date')
    return day


def _reason_selection(key, day, scope, unit):
    selected = select_setting_with_continuity(ROOT, key, day)
    if not isinstance(selected, dict) or not isinstance(selected.get('row'), dict):
        return None
    value = selected.get('value')
    if not isinstance(value, str) or selected['row'].get('value') != value:
        return None
    valid_value = REASON_MONEY.fullmatch(value) if unit == 'USD' else re.fullmatch(r'[0-9]+', value)
    if valid_value is None:
        return None
    if selected.get('source') == 'foundation':
        item = selected.get('setting')
        if (not isinstance(item, dict) or item.get('key') != key or item.get('kind') != 'law'
                or item.get('scope') != scope or item.get('selector') != 'event_date'
                or item.get('unit') != unit or item.get('type') != ('decimal' if unit == 'USD' else 'integer')
                or item.get('operator') != 'le' or 'compliance' not in item.get('consumers', [])
                or item.get('reference') != 'ecfr-12-cfr-1002-9-2026-10-07'):
            return None
    elif selected.get('source') == 'continuity':
        if (selected['row'].get('key') != key or selected['row'].get('authority_class') != 'regulatory_continuity'
                or selected['row'].get('citation') != '12 CFR 1002.9'):
            return None
    else:
        return None
    return selected


def review_reason_request(evidence):
    """Compare an attested request with its independently selected branch window."""
    hold = {'window': 'review', 'legal_applicability': 'not_evaluated', 'legal_response': 'not_evaluated'}
    try:
        if not isinstance(evidence, dict):
            return hold
        branch = evidence.get('branch')
        if branch not in ('general_disclosure', 'large_business_written') or evidence.get('branch_verified') is not True:
            return hold
        if not all(_ref(evidence.get(k)) for k in ('notice_ref', 'request_ref', 'request_notice_ref', 'recipient_ref', 'notice_recipient_ref', 'request_recipient_ref')):
            return hold
        if (evidence['request_notice_ref'] != evidence['notice_ref']
                or evidence['recipient_ref'] != evidence['notice_recipient_ref']
                or evidence['recipient_ref'] != evidence['request_recipient_ref']):
            return hold
        if evidence.get('notice_verified') is not True or evidence.get('request_verified') is not True:
            return hold
        if branch == 'large_business_written' and evidence.get('request_written') is not True:
            return hold
        notice, request, review = (_reason_day(evidence[k]) for k in ('notice_date', 'request_date', 'review_date'))
        if not notice <= request <= review:
            return hold
        if notice == request and (evidence.get('sequence_verified') is not True
                or not _ref(evidence.get('sequence_source_ref'))
                or evidence.get('sequence_notice_ref') != evidence['notice_ref']
                or evidence.get('sequence_request_ref') != evidence['request_ref']
                or evidence.get('sequence_recipient_ref') != evidence['recipient_ref']
                or type(evidence.get('notice_sequence')) is not int
                or type(evidence.get('request_sequence')) is not int
                or not 0 <= evidence['notice_sequence'] < evidence['request_sequence']):
            return hold
        key, scope = (('ecoa.reason_notice.request_window', 'ecoa_reason_notice') if branch == 'general_disclosure'
                      else ('ecoa.business_notice.reasons_request_days', 'ecoa_large_business_reason_request'))
        selected = _reason_selection(key, notice.isoformat(), scope, 'day')
        if selected is None:
            return hold
        return {'window': 'within' if (request - notice).days <= int(selected['value']) else 'after',
                'branch': branch, 'setting': selected, 'evidence': 'attested_not_independently_verified',
                'legal_applicability': 'not_evaluated', 'legal_response': 'not_evaluated'}
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return hold


def _reason_response_snapshot(day):
    """Authenticate the pinned response text for the exact release snapshot day."""
    if day.isoformat() != '2026-10-07':
        return False
    snapshot = _reason_selection('ecoa.reason_notice.request_window', day.isoformat(),
                                 'ecoa_reason_notice', 'day')
    source = ROOT / 'compliance_mcp/ecoa/pack/sources/12-cfr-1002-9.xml'
    return bool(snapshot and snapshot.get('source') == 'foundation'
                and hashlib.sha256(source.read_bytes()).hexdigest() ==
                '34cbda7be6c3f3479a6b020be68b823f7a340fb47cc30be800ce78e96d40a5c0')


def review_reason_response(request, evidence):
    """Record linked response evidence without inventing an effective response clock."""
    hold = {'status': 'review', 'timing': 'not_evaluated',
            'confirmation': 'not_evaluated', 'legal_response': 'not_evaluated'}
    try:
        if not isinstance(request, dict) or not isinstance(evidence, dict):
            return hold
        selected = review_reason_request(request)
        if selected.get('window') != 'within':
            return hold
        refs = ('response_ref', 'response_request_ref', 'response_recipient_ref')
        if (not all(_ref(evidence.get(k)) for k in refs)
                or evidence['response_request_ref'] != request.get('request_ref')
                or evidence['response_recipient_ref'] != request.get('recipient_ref')
                or evidence.get('response_verified') is not True
                or evidence.get('response_method') not in ('oral', 'written')):
            return hold
        request_date, response_date, review_date = (_reason_day(x) for x in
            (request['request_date'], evidence['response_date'], request['review_date']))
        # Same-day ordering needs event-level proof and is not inferred from dates.
        if not request_date < response_date <= review_date:
            return hold
        if selected.get('branch') == 'large_business_written' and evidence['response_method'] != 'written':
            return hold
        result = {'status': 'recorded_not_independently_verified', 'timing': 'review',
                  'confirmation': 'not_applicable' if evidence['response_method'] == 'written' else 'review',
                  'legal_response': 'not_evaluated', 'response_method': evidence['response_method'],
                  'reason': 'dated_response_authority_not_selected'}
        # The release authenticates only the source snapshot on this trigger day.
        # Continuity for the separate request window does not establish a response clock.
        if selected.get('branch') == 'general_disclosure' and _reason_response_snapshot(request_date):
            result['timing'] = 'within_30_days' if (response_date - request_date).days <= 30 else 'after_30_days'
            result['reason'] = 'pinned_general_response_snapshot'
        if evidence['response_method'] == 'oral' and evidence.get('confirmation') is not None:
            confirmation = evidence['confirmation']
            if not isinstance(confirmation, dict):
                return hold
            names = ('request_ref', 'request_response_ref', 'request_recipient_ref',
                     'confirmation_ref', 'confirmation_request_ref', 'confirmation_recipient_ref')
            if (not all(_ref(confirmation.get(k)) for k in names)
                    or confirmation['request_response_ref'] != evidence['response_ref']
                    or confirmation['request_recipient_ref'] != request['recipient_ref']
                    or confirmation['confirmation_request_ref'] != confirmation['request_ref']
                    or confirmation['confirmation_recipient_ref'] != request['recipient_ref']
                    or confirmation.get('request_written') is not True
                    or confirmation.get('request_verified') is not True
                    or confirmation.get('confirmation_written') is not True
                    or confirmation.get('confirmation_verified') is not True):
                return hold
            confirmation_request, confirmed = (_reason_day(confirmation[k]) for k in
                                               ('request_date', 'confirmation_date'))
            if not response_date < confirmation_request < confirmed <= review_date:
                return hold
            result['confirmation'] = 'recorded_timing_review'
            if (confirmation.get('receipt_verified') is True and confirmation.get('receipt_date') is not None
                    and _ref(confirmation.get('receipt_ref'))
                    and confirmation.get('receipt_request_ref') == confirmation['request_ref']):
                receipt = _reason_day(confirmation['receipt_date'])
                if not confirmation_request <= receipt < confirmed:
                    return hold
                if selected.get('branch') == 'general_disclosure' and _reason_response_snapshot(receipt):
                    result['confirmation'] = ('within_30_days' if (confirmed - receipt).days <= 30
                                              else 'after_30_days')
        return result
    except (KeyError, TypeError, ValueError, ArithmeticError, OSError):
        return hold


def review_business_revenue(evidence):
    """Compare attested preceding-fiscal-year gross revenue without deciding scope."""
    hold = {'comparison': 'review', 'legal_applicability': 'not_evaluated'}
    try:
        if not isinstance(evidence, dict) or evidence.get('business_scope_verified') is not True:
            return hold
        if (not _ref(evidence.get('business_ref')) or not _ref(evidence.get('revenue_source_ref'))
                or evidence.get('revenue_source_business_ref') != evidence['business_ref']
                or evidence.get('revenue_verified') is not True):
            return hold
        event = _reason_day(evidence['event_date'])
        prior_start = _reason_day(evidence['prior_fiscal_start'])
        prior_end = _reason_day(evidence['prior_fiscal_end_exclusive'])
        current_start = _reason_day(evidence['current_fiscal_start'])
        current_end = _reason_day(evidence['current_fiscal_end_exclusive'])
        if (evidence.get('preceding_fiscal_period_verified') is not True
                or evidence.get('current_fiscal_period_verified') is not True
                or not prior_start < prior_end == current_start <= event < current_end):
            return hold
        raw = evidence.get('gross_revenue')
        if not isinstance(raw, str) or REASON_MONEY.fullmatch(raw) is None:
            return hold
        value = Decimal(raw)
        selected = _reason_selection('ecoa.business_notice.revenue_boundary', event.isoformat(), 'ecoa_business_notice', 'USD')
        if selected is None:
            return hold
        return {'comparison': 'over' if value > Decimal(selected['value']) else 'at_or_below',
                'setting': selected, 'evidence': 'attested_not_independently_verified',
                'legal_applicability': 'not_evaluated'}
    except (KeyError, TypeError, ValueError, InvalidOperation):
        return hold
