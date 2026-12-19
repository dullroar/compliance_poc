"""Dated HMDA review evidence without mutating or filing a register."""
from __future__ import annotations

from datetime import date, datetime, timedelta
import hashlib
import json
from pathlib import Path
import re

from compliance_common.rdd_continuity import select_setting_with_continuity, load_hmda_demo_profile
from compliance_common.pack import validate_instance
from compliance_common.suite_data import verify_release
from .rules import _pack

ROOT = Path(__file__).resolve().parents[2]
ID = {"type": "string", "minLength": 1}
STAMP = {"type": "string", "format": "date-time"}
YEAR = {"type": "integer", "minimum": 1900, "maximum": 9998}
HASH = {"type": "string", "pattern": "^[0-9a-f]{64}$"}


def release_settings():
    lock = verify_release(ROOT)
    data = json.loads((ROOT / "suite_data/projections/compliance.json").read_bytes())
    return lock, {item["key"]: item for item in data["settings"]}


def _row(settings, key, when):
    day = when.isoformat()
    rows = [r for r in settings.get(key, {}).get("rows", []) if r.get("status") == "known" and r["start"] <= day < r["end"]]
    return rows[0] if len(rows) == 1 else None


def _time(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("event time needs a timezone")
    return result


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def review_fig(evidence):
    """Verify the acquired guide for a reporting year, not filing readiness."""
    schema = {"type": "object", "additionalProperties": False, "required": ["reporting_year"],
              "properties": {"reporting_year": YEAR, "denial_reasons_count": {"type": "integer", "minimum": 0}}}
    validate_instance(evidence, schema, "HMDA filing guide evidence")
    year = evidence["reporting_year"]
    lock, settings = release_settings()
    when = date(year, 1, 1)
    guide = _row(settings, "hmda.fig.overview_by_reporting_year", when)
    maximum = _row(settings, "hmda.fig.maximum_denial_reasons", when)
    source = None
    if (guide and str(guide["value"].get("reporting_year")) == str(year)
            and guide["value"].get("content") == "captured_guide" and guide["value"].get("format") == "html"):
        digest = guide["value"].get("sha256", "")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("invalid guide digest")
        index = json.loads((ROOT / "suite_data/authorities/index.json").read_bytes())
        matches = [x for x in index.get("requests", []) if x.get("request_id") == f"hmda-fig-{year}"
                   and x.get("status") == "acquired" and x.get("format") == "html" and x.get("sha256") == digest]
        path = ROOT / "suite_data/authorities/objects" / digest
        if len(matches) != 1 or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("guide object or acquisition mismatch")
        source = digest
    count = evidence.get("denial_reasons_count")
    limit_result = "review"
    if source and maximum and str(maximum["value"]).isdigit() and count is not None:
        limit_result = "within_limit" if count <= int(maximum["value"]) else "over_limit"
    return {"bundle_id": lock["bundle_id"], "reporting_year": year, "guide_sha256": source,
            "guide_row": guide["id"] if source else None, "denial_count": limit_result,
            "code_list_parity": "not_evaluated", "filing_readiness": "not_evaluated"}


ASSIGNMENT = {"type": "object", "additionalProperties": False,
              "required": ["id", "person_id", "institution_id", "reporting_year", "application_id", "request_id"],
              "properties": {"id": ID, "person_id": ID, "institution_id": ID, "reporting_year": YEAR,
                  "application_id": ID, "request_id": ID, "source_record_id": ID, "independently_verified": {"type": "boolean"},
                  "primary_from": STAMP, "primary_until": STAMP, "ongoing": {"type": "boolean"}, "recorded_at": STAMP,
                  "nmlsr_id": ID, "registry_verified": {"type": "boolean"}, "registry_evidence_id": ID,
                  "registry_person_id": ID, "not_required": {"type": "boolean"},
                  "not_required_verified": {"type": "boolean"}, "not_required_evidence_id": ID}}
CORRECTION = {"type": "object", "additionalProperties": False, "properties": {
    "supersedes_assignment_id": ID, "person_id": ID, "source_record_id": ID, "reason": ID, "submitted_by": ID,
    "requested_at": STAMP, "approved_by": ID, "approver_is_independent_specialist": {"type": "boolean"},
    "approval_verified": {"type": "boolean"}, "approved_at": STAMP, "recorded_at": STAMP}}
REGISTER = {"type": "object", "additionalProperties": False, "required": ["id", "state", "institution_id", "reporting_year", "application_id", "request_id"],
            "properties": {"id": ID, "state": {"enum": ["draft", "locked"]}, "state_verified": {"type": "boolean"},
                "institution_id": ID, "reporting_year": YEAR, "application_id": ID, "request_id": ID,
                "pricing_version": ID, "original_assignment_id": ID, "original_person_id": ID,
                "original_assignment_source_id": ID, "original_assignment_verified": {"type": "boolean"},
                "locked_digest": HASH, "locked_digest_verified": {"type": "boolean"}, "original_lar": {"type": "object"},
                "retained_lar": {"type": "object"}}}
ORIGINATOR_SCHEMA = {"type": "object", "additionalProperties": False,
    "required": ["institution_id", "reporting_year", "application_id", "request_id", "review_at", "register"],
    "properties": {"institution_id": ID, "reporting_year": YEAR, "application_id": ID, "request_id": ID,
        "pricing_version": ID, "action_kind": {"enum": ["originated", "denied", "withdrawn", "purchased"]}, "action_at": STAMP,
        "action_verified": {"type": "boolean"}, "action_recorded_at": STAMP, "review_at": STAMP,
        "purchase_source_id": ID, "purchase_source_verified": {"type": "boolean"}, "register": REGISTER,
        "assignments_complete": {"type": "boolean"}, "assignments": {"type": "array", "items": ASSIGNMENT},
        "correction": CORRECTION}}


def review_originator(evidence):
    """Review action-time assignment and return a proposal without editing the LAR."""
    validate_instance(evidence, ORIGINATOR_SCHEMA, "HMDA originator evidence")
    lock, settings = release_settings()
    reviewed, register = _time(evidence["review_at"]), evidence["register"]
    scope = ("institution_id", "reporting_year", "application_id", "request_id")
    comparable = all(register[key] == evidence[key] for key in scope)
    version_match = bool(register.get("pricing_version") and evidence.get("pricing_version")
                         and register["pricing_version"] == evidence["pricing_version"])
    original, retained = register.get("original_lar"), register.get("retained_lar")
    if original is not None:
        validate_instance(original, _pack().input_schema["properties"]["lar"], "original native LAR")
    if retained is not None:
        validate_instance(retained, _pack().input_schema["properties"]["lar"], "retained native LAR")
    digest = hashlib.sha256(_canonical(original)).hexdigest() if original is not None else None
    integrity = "review"
    if register.get("state_verified") is True and register["state"] == "locked" and digest and retained is not None:
        if register.get("locked_digest_verified") is True and register.get("locked_digest") == digest:
            integrity = "retained" if _canonical(original) == _canonical(retained) else "mismatch"
    elif register.get("state_verified") is True and register["state"] == "draft" and digest:
        integrity = "draft"
    action = _time(evidence["action_at"]) if evidence.get("action_at") else None
    recorded = _time(evidence["action_recorded_at"]) if evidence.get("action_recorded_at") else None
    actual = bool(action and recorded and evidence.get("action_verified") is True and action <= recorded <= reviewed
                  and action.year == evidence["reporting_year"] and evidence.get("action_kind"))
    if evidence.get("action_kind") == "purchased":
        actual = bool(actual and evidence.get("purchase_source_id") and evidence.get("purchase_source_verified") is True)
    policy = _row(settings, "lender.d14.action_date_originator", action.date()) if action else None
    candidates = []
    assignments = evidence.get("assignments")
    complete = bool(assignments is not None and evidence.get("assignments_complete") is True)
    mismatched, uncertain = False, False
    for assignment in assignments or []:
        if any(assignment[key] != evidence[key] for key in scope):
            mismatched = True
            continue
        if not actual or assignment.get("independently_verified") is not True or not assignment.get("source_record_id"):
            uncertain = True
            continue
        if not assignment.get("primary_from") or not assignment.get("recorded_at"):
            uncertain = True
            continue
        start, observed = _time(assignment["primary_from"]), _time(assignment["recorded_at"])
        end = _time(assignment["primary_until"]) if assignment.get("primary_until") else None
        if observed > reviewed or (end is None and assignment.get("ongoing") is not True) or (end and end <= start):
            uncertain = True
            continue
        if (start <= action and observed <= reviewed and ((end and action < end) or (end is None and assignment.get("ongoing") is True))):
            candidates.append(assignment)
    if len({item["id"] for item in assignments or []}) != len(assignments or []):
        raise ValueError("duplicate assignment id")
    unique = len(candidates) == 1 and complete and not mismatched and not uncertain
    candidate = candidates[0] if unique else None
    has_identifier = bool(candidate and candidate.get("nmlsr_id") and candidate["nmlsr_id"] != "not_applicable"
                          and candidate.get("registry_verified") is True
                          and candidate.get("registry_evidence_id") and candidate.get("registry_person_id") == candidate["person_id"]
                          and candidate.get("not_required") is not True)
    no_identifier = bool(candidate and candidate.get("not_required") is True and candidate.get("not_required_verified") is True
                         and candidate.get("not_required_evidence_id") and not candidate.get("nmlsr_id"))
    supported = bool(comparable and version_match and register.get("original_assignment_source_id")
                     and register.get("original_assignment_verified") is True and actual
                     and policy and policy["value"] == "primary responsibility at action date"
                     and integrity in ("retained", "draft") and candidate and (has_identifier or no_identifier))
    proposed = None
    if supported and register.get("original_assignment_id") and register.get("original_person_id"):
        recorded_nmls = original.get("nmls_identifier")
        desired_nmls = candidate.get("nmlsr_id") if has_identifier else "not_applicable"
        if register["original_person_id"] == candidate["person_id"] and recorded_nmls == desired_nmls:
            outcome = "unchanged"
        else:
            outcome = "review"
            c = evidence.get("correction") or {}
            approval = _time(c["approved_at"]) if c.get("approved_at") else None
            policies = {key: _row(settings, "lender.d14." + key, approval.date()) if approval else None for key in
                        ("independent_correction", "locked_amendment", "source_reason_lineage")}
            expected = {"independent_correction": "compliance specialist independently approves correction",
                        "locked_amendment": "retain locked original and linked amendment proposal",
                        "source_reason_lineage": "source reason and superseded assignment required"}
            approved = bool(all(policies[k] and policies[k]["value"] == v for k, v in expected.items())
                and c.get("supersedes_assignment_id") == register["original_assignment_id"]
                and c.get("person_id") == candidate["person_id"] and c.get("source_record_id") == candidate["source_record_id"]
                and c.get("reason") and c.get("submitted_by") and c.get("approved_by")
                and c["submitted_by"] != c["approved_by"] and c.get("approver_is_independent_specialist") is True
                and c.get("approval_verified") is True and c.get("requested_at") and c.get("recorded_at")
                and action <= _time(c["requested_at"]) <= approval <= _time(c["recorded_at"]) <= reviewed)
            if approved:
                outcome = "proposal"
                proposed = {"kind": "linked_amendment" if register["state"] == "locked" else "draft_successor",
                            "register_id": register["id"], "supersedes_assignment_id": c["supersedes_assignment_id"],
                            "assignment_id": candidate["id"], "person_id": candidate["person_id"],
                            "nmlsr_identifier": desired_nmls, "source_record_id": c["source_record_id"], "reason": c["reason"]}
    else:
        outcome = "review"
    return {"bundle_id": lock["bundle_id"], "scope_match": comparable, "pricing_version_match": version_match, "action_event_verified": actual,
            "record_integrity": integrity, "original_sha256": digest, "matching_assignment_count": len(candidates),
            "originator_review": outcome, "proposal": proposed, "legal_hmda": "not_evaluated"}


RUN = {"type": "object", "additionalProperties": False, "required": ["id", "institution_id", "reporting_year", "at", "recorded_at"],
       "properties": {"id": ID, "institution_id": ID, "reporting_year": YEAR, "at": STAMP, "recorded_at": STAMP,
                      "verified": {"type": "boolean"}}}
JOB = {"type": "object", "additionalProperties": False, "required": ["id", "institution_id", "reporting_year", "run_id", "created_at", "recorded_at", "effective_date"],
       "properties": {"id": ID, "institution_id": ID, "reporting_year": YEAR, "run_id": ID, "created_at": STAMP,
                      "recorded_at": STAMP, "effective_date": {"type": "string", "format": "date"}, "verified": {"type": "boolean"}}}
REVIEW = {"type": "object", "additionalProperties": False, "required": ["period", "institution_id", "reporting_year", "register_id"],
          "properties": {"period": {"enum": ["q1", "q2", "q3", "q4", "annual"]}, "institution_id": ID,
              "reporting_year": YEAR, "register_id": ID, "performed_at": STAMP, "recorded_at": STAMP,
              "specialist_id": ID, "independent": {"type": "boolean"}, "verified": {"type": "boolean"}}}
YEAR_SCHEMA = {"type": "object", "additionalProperties": False,
    "required": ["institution_id", "reporting_year", "review_at", "register_id"], "properties": {
        "institution_id": ID, "reporting_year": YEAR, "review_at": STAMP, "register_id": ID,
        "institution_verified": {"type": "boolean"}, "scope_record_id": ID, "scope_verified_at": STAMP,
        "supported_synthetic_scope_verified": {"type": "boolean"},
        "credit_structure": {"enum": ["closed_end", "open_end"]}, "partial_exemption_claimed": {"type": "boolean"},
        "voluntary_low_volume": {"type": "boolean"}, "register_state": {"enum": ["draft", "locked"]},
        "register_state_verified": {"type": "boolean"}, "synthetic_identifier_marked": {"type": "boolean"},
        "synthetic_identifier_verified": {"type": "boolean"},
        "run_history_complete": {"type": "boolean"}, "job_history_complete": {"type": "boolean"},
        "runs": {"type": "array", "items": RUN}, "jobs": {"type": "array", "items": JOB},
        "reviews": {"type": "array", "items": REVIEW}}}


def review_institution_year(evidence):
    """Review actual job and specialist evidence without asserting reporter coverage."""
    validate_instance(evidence, YEAR_SCHEMA, "HMDA institution-year evidence")
    reviewed = _time(evidence["review_at"])
    year, institution, register = evidence["reporting_year"], evidence["institution_id"], evidence["register_id"]
    lock, settings = release_settings()
    scope = lambda item: item["institution_id"] == institution and item["reporting_year"] == year
    runs, jobs = evidence.get("runs"), evidence.get("jobs")
    for entries in (runs or [], jobs or []):
        if len({item["id"] for item in entries}) != len(entries):
            raise ValueError("duplicate event id")
    scoped_runs = [item for item in runs or [] if scope(item) and _time(item["at"]).date() > date(year, 12, 31)]
    scoped_jobs = [item for item in jobs or [] if scope(item)]
    valid_runs = [item for item in scoped_runs if item.get("verified") is True
                  and _time(item["at"]).date() > date(year, 12, 31)
                  and _time(item["at"]) <= _time(item["recorded_at"]) <= reviewed]
    valid_jobs = [item for item in scoped_jobs if item.get("verified") is True
                  and _time(item["created_at"]) <= _time(item["recorded_at"]) <= reviewed]
    policy = "review"
    if (evidence.get("run_history_complete") is True and evidence.get("job_history_complete") is True
            and runs is not None and jobs is not None and valid_runs
            and len(scoped_runs) == len(valid_runs) and len(scoped_jobs) == len(valid_jobs)):
        first = min(valid_runs, key=lambda item: _time(item["at"]))
        row = _row(settings, "lender.d13.institution_year_job", _time(first["at"]).date())
        first_count = sum(_time(item["at"]) == _time(first["at"]) for item in valid_runs)
        if row and row["value"] == "first daily run after year end once per institution-year, effective year end" and first_count == 1:
            if len(valid_jobs) > 1:
                policy = "exception"
            elif len(valid_jobs) == 1:
                job = valid_jobs[0]
                if (job["run_id"] == first["id"] and _time(job["created_at"]) == _time(first["at"]
                        ) and job["effective_date"] == date(year, 12, 31).isoformat()):
                    policy = "met"
    scope_when = _time(evidence["scope_verified_at"]) if evidence.get("scope_verified_at") else None
    scope_row = _row(settings, "lender.d13.reporter_scope", scope_when.date()) if scope_when else None
    exemption_row = _row(settings, "lender.d13.no_partial_exemption", scope_when.date()) if scope_when else None
    evidence_scope = bool(scope_when and scope_when <= reviewed and scope_row
                          and scope_row["value"] == "fictional closed-end supported year and entity; no voluntary low-volume reporting"
                          and exemption_row and exemption_row["value"] == "no partial exemption claimed"
                          and evidence.get("institution_verified") is True and evidence.get("scope_record_id")
                          and evidence.get("supported_synthetic_scope_verified") is True
                          and evidence.get("credit_structure") == "closed_end"
                          and evidence.get("partial_exemption_claimed") is False
                          and evidence.get("voluntary_low_volume") is False)
    draft_row = _row(settings, "lender.d13.draft_only", reviewed.date())
    draft = ("recorded" if draft_row and draft_row["value"] == "draft and synthetic identifier"
             and evidence.get("register_state") == "draft" and evidence.get("register_state_verified") is True
             and evidence.get("synthetic_identifier_marked") is True and evidence.get("synthetic_identifier_verified") is True else "review")
    review_row = _row(settings, "lender.d13.quarterly_annual_review", reviewed.date())
    valid_periods = set()
    period_end = {"q1": date(year, 3, 31), "q2": date(year, 6, 30), "q3": date(year, 9, 30),
                  "q4": date(year, 12, 31), "annual": date(year, 12, 31)}
    for item in evidence.get("reviews") or []:
        policy_on_review = (_row(settings, "lender.d13.quarterly_annual_review", _time(item["performed_at"]).date())
                            if item.get("performed_at") else None)
        if (scope(item) and item["register_id"] == register and item.get("verified") is True and item.get("independent") is True
                and item.get("specialist_id") and item.get("performed_at") and item.get("recorded_at")
                and policy_on_review and policy_on_review["value"] == "compliance specialist each quarter and annual draft"
                and _time(item["performed_at"]).date() >= period_end[item["period"]]
                and _time(item["performed_at"]) <= _time(item["recorded_at"]) <= reviewed):
            valid_periods.add(item["period"])
    specialists = ("recorded" if review_row and review_row["value"] == "compliance specialist each quarter and annual draft"
                   and valid_periods == {"q1", "q2", "q3", "q4", "annual"} else "review")
    return {"bundle_id": lock["bundle_id"], "institution_id": institution, "reporting_year": year,
            "job_policy": policy, "synthetic_scope_evidence": "recorded" if evidence_scope else "review",
            "draft_evidence": draft, "specialist_reviews": specialists, "real_reporter_eligibility": "not_evaluated",
            "filing": "not_evaluated", "identity_evidence": "evidence_gap",
            "identity_fields": ["hmda_contact_name", "hmda_contact_phone", "hmda_contact_email",
                                "hmda_contact_street", "hmda_contact_city", "hmda_contact_postal_abbreviation",
                                "hmda_contact_zip", "hmda_federal_agency", "hmda_tax_id"]}


def review_escrow_claim(evidence):
    """Check D09 evidence only; legal escrow and QM findings stay separate."""
    schema = {"type": "object", "additionalProperties": False, "required": ["event_at", "review_at"], "properties": {
        "event_at": STAMP, "review_at": STAMP, "claim": {"type": "boolean"}, "claim_verified": {"type": "boolean"},
        "exception_id": ID, "support_id": ID, "support_at": STAMP, "reviewer_id": ID,
        "reviewer_independent": {"type": "boolean"}, "support_verified": {"type": "boolean"}, "reviewed_by_at": STAMP}}
    validate_instance(evidence, schema, "D09 evidence")
    event, reviewed = _time(evidence["event_at"]), _time(evidence["review_at"])
    lock, settings = release_settings()
    expected = {"default_exemption": "no default claim", "independent_exception_support": "dated independently reviewed evidence for selected exception",
                "qm_separate": "separate QM determination"}
    rows = {name: _row(settings, "lender.d09." + name, event.date()) for name in expected}
    enabled = event <= reviewed and all(rows[name] and rows[name]["value"] == val for name, val in expected.items())
    status = "review"
    if (enabled and evidence.get("claim_verified") is True and evidence.get("claim") is False
            and not evidence.get("exception_id") and not evidence.get("support_id")):
        status = "recorded_no_claim"
    elif (enabled and evidence.get("claim_verified") is True and evidence.get("claim") is True
          and evidence.get("exception_id") and evidence.get("support_id") and evidence.get("reviewer_id")
          and evidence.get("reviewer_independent") is True and evidence.get("support_verified") is True
          and evidence.get("support_at") and evidence.get("reviewed_by_at")
          and _time(evidence["support_at"]) <= _time(evidence["reviewed_by_at"]) <= event):
        status = "documented_claim"
    return {"bundle_id": lock["bundle_id"], "escrow_policy_evidence": status,
            "legal_escrow": "not_evaluated", "legal_qm": "not_evaluated"}


def review_deadline_arithmetic(evidence):
    """Exercise a captured weekend rule without extending its legal window."""
    schema = {"type": "object", "additionalProperties": False, "required": ["reporting_year", "source_observation_date"],
              "properties": {"reporting_year": YEAR, "source_observation_date": {"type": "string", "format": "date"}}}
    validate_instance(evidence, schema, "HMDA deadline arithmetic evidence")
    observed = date.fromisoformat(evidence["source_observation_date"])
    lock, settings = release_settings()
    row = _row(settings, "hmda.annual_reporting", observed)
    candidate = None
    if row:
        value = row["value"]
        if (value.get("scope") == "annual_register" and value.get("month_day") == "03-01"
                and value.get("year") == "following_reporting_year" and value.get("weekend") == "next_monday"):
            candidate = date(evidence["reporting_year"] + 1, 3, 1)
            if candidate.weekday() == 5:
                candidate += timedelta(days=2)
            elif candidate.weekday() == 6:
                candidate += timedelta(days=1)
    return {"bundle_id": lock["bundle_id"], "snapshot_row": row["id"] if row else None,
            "candidate_date": candidate.isoformat() if candidate else None, "legal_deadline": "not_evaluated"}


def demo_identity_view(as_of_date):
    """Explicitly select synthetic display values; never supply filing evidence."""
    selected = load_hmda_demo_profile(ROOT, as_of_date)
    return selected


def continuity_reference(as_of_date):
    """Expose dated HMDA settings with their provenance for native review."""
    keys = ("hmda.institution.origination_thresholds", "hmda.transaction.origination_exclusions",
            "hmda.partial_exemption.origination_threshold", "hmda.tract.county_population",
            "hmda.excluded.small_amount", "hmda.business_purpose.nonexcluded_purposes",
            "hmda.annual_reporting", "hmda.appendix_b.native_categories", "hmda.lar.native_item_table",
            "hmda.lar.native_validation_limits", "hmda.depository.asset_threshold")
    settings = {key: select_setting_with_continuity(ROOT, key, as_of_date) for key in keys}
    if str(as_of_date).startswith('2026-'):
        settings['hmda.depository.asset_threshold'] = {'value': '59000000', 'source': 'owner_register_historical_reference',
            'citation': '91 FR 445', 'source_bytes_verified': False}
    return {"settings": settings,
            "depository_threshold_scope": "Reference only. FCS associations use the non-depository test"}


def evaluate_continuity_case(case, register_evidence=None):
    """Evaluate dated legal coverage and partial exemption separately from legacy replay.

    Register acts are optional on wire 1.1 and cannot be inferred from a LAR.
    """
    from decimal import Decimal
    from .rules import _coverage
    from .lar import partial_exemption_status

    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical HMDA input")
    when = case['action_taken_date']
    keys = ('hmda.excluded.small_amount', 'hmda.transaction.origination_exclusions',
            'hmda.business_purpose.nonexcluded_purposes', 'hmda.partial_exemption.origination_threshold')
    selected = {key: select_setting_with_continuity(ROOT, key, when) for key in keys}
    if any(value is None for value in selected.values()):
        return {'coverage': 'review', 'partial_exemption': 'review', 'evidence_gap': [
            {'field': key, 'reason': 'dated legal setting unavailable'} for key, value in selected.items() if value is None]}
    volume = selected[keys[1]]['value']
    purposes = selected[keys[2]]['value']['purposes']
    mapping = {'home_purchase': 'home_purchase', 'home_improvement': 'home_improvement', 'refinancing': 'refinance'}
    covered = [mapping[purpose] for purpose in purposes]
    if 'refinance' in covered:
        covered.append('cash_out_refinance')
    thresholds = dict(pack.files['thresholds'], minimum_amount=Decimal(str(selected[keys[0]]['value'])),
                      closed_end_minimum_originations=int(volume['closed_end_count']),
                      open_end_minimum_originations=int(volume['open_end_count']),
                      business_purpose_covered_purposes=covered)
    rules, facts, missing = [], [], []
    coverage = _coverage(case, thresholds, rules, facts, missing)
    items = dict(pack.files['lar_items'], partial_exemption_origination_limit=int(selected[keys[3]]['value']))
    partial, reason, partial_missing = partial_exemption_status(case, items)
    gaps = [{'field': field, 'reason': 'register or event evidence is absent from wire 1.1'}
            for field in ('register', 'action_event', 'amendment') if not (register_evidence or {}).get(field)]
    return {'coverage': coverage, 'coverage_rules': rules, 'missing_facts': missing,
            'partial_exemption': partial, 'partial_exemption_reason': reason,
            'partial_exemption_missing': partial_missing, 'settings': selected,
            'register_disposition': 'review' if gaps else 'not_evaluated', 'evidence_gap': gaps}


def review_fig_parity(year, layout_path, edits_path, codes_path=None):
    """Operator/test-only local artifact comparison; never pass request paths here.

    This does not implement complete FIG edits or establish filing readiness.
    """
    import csv
    import io
    expected = {
        'layout': '534b0924d259c222de4819261ed13b4b8eb1fd25a1ba7522b0fccc37ab7c0ce2',
        'edits': 'cbac2a862a7fbfcd05ee4d8648ad2394ba7086de735d18fc913398178b64bb00',
        'codes': '0e2d061a80973ce7b6013eba1a56cf82b5c5bb7bafc076526ea0dd2e30f2f812',
    }
    if year not in (2026, 2027):
        raise ValueError('unsupported FIG year')
    paths = {'layout': Path(layout_path), 'edits': Path(edits_path),
             'codes': Path(codes_path) if codes_path else ROOT / 'suite_data/native/los/data/reference/hmda_fig_codes.csv'}
    data = {name: path.read_bytes() for name, path in paths.items()}
    if any(hashlib.sha256(raw).hexdigest() != expected[name] for name, raw in data.items()):
        raise ValueError('FIG artifact digest differs')
    guide = review_fig({'reporting_year': year})
    if not guide['guide_sha256']:
        raise ValueError('official FIG guide unavailable')
    official = (ROOT / 'suite_data/authorities/objects' / guide['guide_sha256']).read_text(encoding='utf-8')
    proven = {('2', '15'): ('State 2', 'State', 'State <sup><a href="#2">2</a></sup>'),
              ('2', '19'): ('Ethnicity of Applicant or Borrower: 13', 'Ethnicity of Applicant or Borrower: 1', 'Ethnicity of Applicant or Borrower: 1<sup><a href="#3">3</a></sup>'),
              ('2', '33'): ('Race of Applicant or Borrower: 13', 'Race of Applicant or Borrower: 1', 'Race of Applicant or Borrower: 1<sup><a href="#3">3</a></sup>')}
    if any(html not in official for _, _, html in proven.values()):
        raise ValueError('official FIG footnote evidence differs')
    records = json.loads(data['layout'])['records']
    edits = json.loads(data['edits'])
    if str(year) not in edits or not edits[str(year)]:
        raise ValueError('FIG year edits unavailable')
    table = list(csv.DictReader(io.StringIO(data['codes'].decode('utf-8'))))
    return _compare_fig_rows(year, records, table, expected, proven)


def _compare_fig_rows(year, records, table, expected, proven):
    """Compare decoded rows after the caller authenticates their source bytes."""
    fields = {}
    for record, rows in records.items():
        for row in rows:
            key = (record, str(row['number']))
            if key in fields:
                raise ValueError('duplicate FIG field')
            fields[key] = row
    discrepancies, compared_codes = [], 0
    for row in table:
        key = (row['record'], row['field_number'])
        field = fields.get(key)
        if field is None:
            discrepancies.append({'record': key[0], 'field': key[1], 'kind': 'missing_field'})
            continue
        name = field['name'].replace('’', "'").split(' – Value is ')[0]
        if key in proven and name == proven[key][0]:
            name = proven[key][1]
        if row['field_name'] != name:
            discrepancies.append({'record': key[0], 'field': key[1], 'kind': 'field_name',
                                  'codes_name': row['field_name'], 'layout_name': name})
        if row['fig_code'] and field['values']:
            compared_codes += 1
            if row['fig_code'] not in field['values']:
                discrepancies.append({'record': key[0], 'field': key[1], 'kind': 'code', 'code': row['fig_code']})
    return {'year': year, 'digests': expected, 'code_rows': len(table), 'compared_codes': compared_codes,
            'discrepancies': discrepancies, 'parity': 'review' if discrepancies else 'matched_supported_rows',
            'limitations': ['code rows with no enumerated layout values are not code-validated',
                            'published edit identifiers are not edit implementations',
                            'complete FIG validation and filing readiness are not evaluated']}


def review_continuity_deadline(reporting_year, as_of_date):
    """Apply the dated annual rule; no filing or submission is inferred."""
    if not isinstance(reporting_year, int) or isinstance(reporting_year, bool) or not 1900 <= reporting_year <= 9998:
        return {'deadline': None, 'disposition': 'review', 'filing': 'not_evaluated'}
    selected = select_setting_with_continuity(ROOT, 'hmda.annual_reporting', as_of_date)
    value = selected['value'] if selected else {}
    if (value.get('scope') != 'annual_register' or value.get('month_day') != '03-01'
            or value.get('year') != 'following_reporting_year' or value.get('weekend') != 'next_monday'):
        return {'deadline': None, 'disposition': 'review', 'filing': 'not_evaluated'}
    deadline = date(reporting_year + 1, 3, 1)
    if deadline.weekday() >= 5:
        deadline += timedelta(days=7 - deadline.weekday())
    return {'deadline': deadline.isoformat(), 'disposition': 'calculated', 'setting': selected, 'filing': 'not_evaluated'}
