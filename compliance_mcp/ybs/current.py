"""Internal, offline YBS review with dated synthetic-lender evidence.

This entry point is not the contract 1.0 transport. Its caller must provide
lawfully available local facts. A source ID identifies the same income once;
it is not itself proof that the source or amount is correct.
"""
from __future__ import annotations

import copy
import hashlib
import json
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
from typing import Any

from compliance_common.pack import REPO_ROOT, EvaluatorValidationError, as_date, validate_instance
from compliance_common.decision import finalize, rule
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity
from .rules import (_classification, _compliance_result, _evaluate_ybs, _pack,
                    _obligor_categories, validate_ybs_decision_record)


def _number(value: Any, field: str, maximum: Decimal | None = None) -> Decimal:
    if not isinstance(value, str):
        raise EvaluatorValidationError(f"{field} must be a decimal string")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise EvaluatorValidationError(f"invalid {field}") from exc
    if not number.is_finite() or number < 0 or (maximum is not None and number > maximum):
        raise EvaluatorValidationError(f"invalid {field}")
    return number


def _json_number(value: Decimal) -> int | float:
    if value == value.to_integral_value():
        return int(value)
    result = float(value)
    if Decimal(str(result)) != value:
        raise EvaluatorValidationError("amount cannot be represented in the decision record without loss")
    return result


def _json_compatible(value: Any) -> Any:
    if isinstance(value, Decimal):
        return _json_number(value)
    if isinstance(value, dict):
        return {key: _json_compatible(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_compatible(item) for item in value]
    return value


def _exact_sum(values) -> Decimal:
    values = list(values)
    precision = sum(len(value.as_tuple().digits) + abs(value.as_tuple().exponent) for value in values) + 10
    with localcontext() as context:
        context.prec = max(precision, 28)
        return sum(values, Decimal(0))


def _selected(settings: dict, key: str, day: date) -> tuple[dict, dict] | None:
    setting = settings[key]
    if setting.get("selector") != "origination_date":
        raise EvaluatorValidationError(f"invalid selector for {key}")
    rows = [r for r in setting["rows"] if as_date(r["start"], key) <= day
            and (r["end"] == "ongoing" or day < as_date(r["end"], key))]
    if len(rows) > 1:
        raise EvaluatorValidationError(f"ambiguous setting {key}")
    if not rows:
        return None
    if rows[0].get("status") != "known":
        raise EvaluatorValidationError(f"unknown setting {key}")
    return setting, rows[0]


def _release(day: date, *, root=None) -> tuple[dict, dict, dict | None]:
    root = REPO_ROOT if root is None else root
    lock = verify_release(root)
    payload = root / "suite_data"
    manifest_raw = (payload / "manifest.json").read_bytes()
    if hashlib.sha256(manifest_raw).hexdigest() != lock["manifest_sha256"]:
        raise EvaluatorValidationError("release manifest changed")
    manifest = json.loads(manifest_raw)
    entries = [entry for entry in manifest["core"]["files"] if entry["path"] == "config/lending.json"]
    raw = (payload / "config/lending.json").read_bytes()
    if len(entries) != 1 or len(raw) != entries[0]["bytes"] or hashlib.sha256(raw).hexdigest() != entries[0]["sha256"]:
        raise EvaluatorValidationError("release registry changed")
    data = json.loads(raw)
    settings = {s["key"]: s for s in data["settings"]}
    if len(settings) != len(data["settings"]):
        raise EvaluatorValidationError("duplicate registry setting")
    fields = (("young_age_limit", "policy.native.ybs_young_max_age", "young_operator", "le"),
              ("beginning_years_limit", "policy.native.ybs_beginning_max_years", "beginning_operator", "le"),
              ("small_farmer_income_limit", "policy.native.ybs_small_max_income", "small_operator", "lt"))
    threshold = {"id": "ybs-fca-2024", "effective_start": "2024-01-01", "effective_end": None,
                 "authority_reference": "FCA Bookletter BL-040 (revised 2023-12-29), adopted as institution policy"}
    for field, key, operator_field, expected in fields:
        selected = _selected(settings, key, day)
        if selected is None:
            return lock, settings, None
        setting, row = selected
        if setting.get("reference") != "P-5" or setting.get("operator") != expected:
            raise EvaluatorValidationError(f"unsupported P-5 setting {key}")
        value = _number(row["value"], key)
        if field != "small_farmer_income_limit" and value != value.to_integral_value():
            raise EvaluatorValidationError(f"non-integral P-5 setting {key}")
        threshold[field] = _json_number(value)
        threshold[operator_field] = {"le": "lte", "lt": "lt"}[expected]
    return lock, settings, threshold


def _required_keys(value: Any, required: set[str], optional: set[str], label: str) -> None:
    if not isinstance(value, dict) or not required <= value.keys() or value.keys() - required - optional:
        raise EvaluatorValidationError(f"invalid {label} fields")


def _flag(value: Any, label: str) -> bool:
    if type(value) is not bool:
        raise EvaluatorValidationError(f"{label} must be boolean")
    return value


def _anniversary(start: date, years: int) -> date:
    try:
        return start.replace(year=start.year + years)
    except ValueError:  # A 29 February anniversary falls on 1 March.
        return date(start.year + years, 3, 1)


def _guidance_review(day, evidence, subject_ids, root):
    hold = {"outcome": "review", "reason": "guidance or income evidence unavailable"}
    try:
        selected = select_setting_with_continuity(root, "ybs.fca.small_income_guidance", day.isoformat())
        if not selected or not subject_ids:
            return hold
        terms = selected["value"]
        limit = _number(terms["amount_usd"], "guidance amount")
        if terms["measure"] != "gross_cash_farm_income" or terms["operator"] != "lt" or terms["accrual_fallback"] != "when cash basis information is unavailable":
            return hold
        incomes = evidence.get("income", {})
        seen = {}
        for sid in subject_ids:
            item = incomes[sid]
            if item.get("signed") is not True or item.get("records_available") is not True or item.get("operation") != "normal":
                return hold
            if as_date(item["assessment_date"], "assessment date") > day or as_date(item["records_through"], "records through") > date(day.year - 1, 12, 31):
                return hold
            if not item.get("sources"):
                return hold
            for source in item["sources"]:
                sid_key = source["id"]
                amount = _number(source["amount"], "income amount")
                if not sid_key or (sid_key in seen and seen[sid_key] != amount):
                    return hold
                seen[sid_key] = amount
        total = _exact_sum(seen.values())
        return {"outcome": "below" if total < limit else "at_or_above", "limit": str(limit), "provenance": selected["row"]}
    except (KeyError, TypeError, ValueError, EvaluatorValidationError):
        return hold


def evaluate_ybs_current(case: dict, evidence: dict, *, release_root=None) -> dict:
    """Return a legacy-shaped decision and the verified release identity.

    Evidence is a local object with ``income``, ``experience`` and ``entities``
    maps keyed by subject ID. Dates and decimal amounts are strings. The
    historical path before the D06/D07 adoption keeps its original behavior.
    """
    _required_keys(evidence, set(), {"income", "experience", "entities"}, "evidence")
    if not isinstance(case, dict):
        raise EvaluatorValidationError("case must be an object")
    validate_instance(case, _pack().input_schema, "canonical YBS input")
    day = as_date(case.get("loan_origination_date") or case.get("evaluation_date"), "origination date")
    lock, settings, threshold = _release(day) if release_root is None else _release(day, root=release_root)
    if threshold is None:
        if day >= date(2024, 1, 1):
            raise EvaluatorValidationError("no effective P-5 adoption")
        return {"decision": _evaluate_ybs(case), "bundle_id": lock["bundle_id"], "limitations": ["No effective P-5 row"]}
    keys = ("lender.d06.unique_normal_income", "lender.d06.normal_year_assessment",
            "lender.d06.new_operation_projection", "lender.d06.experience_range_review",
            "lender.d07.natural_person_limit", "lender.d07.control_votes", "lender.d07.material_owner",
            "lender.d07.complete_owners", "lender.d07.active_producer", "lender.d07.complex_structure_review",
            "lender.d07.one_owner_method", "lender.d07.entity_income", "lender.d07.no_credit_denial",
            "lender.d06.exception_review", "lender.d06.origination_measurement")
    selected = {key: _selected(settings, key, day) for key in keys}
    active = [v is not None for v in selected.values()]
    if any(active) and not all(active):
        raise EvaluatorValidationError("incomplete D06/D07 policy schedule")
    p5_keys = ("policy.native.ybs_young_max_age", "policy.native.ybs_beginning_max_years", "policy.native.ybs_small_max_income")
    if not any(active) or case.get("loan_origination_date") is None:
        recorded = {key: _selected(settings, key, day)[1]["id"] for key in p5_keys} if case.get("loan_origination_date") else {}
        limitations = [] if case.get("loan_origination_date") else ["Origination date is absent"]
        return {"decision": _evaluate_ybs(case, threshold), "bundle_id": lock["bundle_id"],
                "guidance_review": _guidance_review(day, evidence, case.get("primary_obligor_ids", []), REPO_ROOT if release_root is None else release_root),
                "policy_rows": recorded, "limitations": limitations}
    for key, operator in (("lender.d07.natural_person_limit", "le"),
                          ("lender.d07.control_votes", "gt"), ("lender.d07.material_owner", "ge")):
        if selected[key][0].get("operator") != operator:
            raise EvaluatorValidationError(f"unsupported operator for {key}")
    text_policies = {
        "lender.d06.unique_normal_income": "deduplicate normal annual gross cash farm income",
        "lender.d06.exception_review": "review exceptional year and missing evidence",
        "lender.d06.origination_measurement": "Use the actual origination date and retain booked classification.",
        "lender.d06.normal_year_assessment": "Require signed normal-year assessment using completed-year records available at origination.",
        "lender.d06.new_operation_projection": "Require a documented projection and independent approval for new or abnormal operations.",
        "lender.d06.experience_range_review": "Review an experience date range that crosses the eligibility boundary.",
        "lender.d07.one_owner_method": "one material owner for Young and Beginning",
        "lender.d07.entity_income": "sole entity income",
        "lender.d07.complete_owners": "complete inventory and beneficial ownership evidence",
        "lender.d07.active_producer": "The qualifying material owner is an active producer.",
        "lender.d07.complex_structure_review": "Refer trusts successors ambiguous control overlap and mixed structures for specialist review.",
        "lender.d07.no_credit_denial": "This routing screen does not deny credit or decide Part 613 eligibility.",
    }
    for key, supported in text_policies.items():
        if selected[key][1]["value"] != supported:
            raise EvaluatorValidationError(f"unsupported policy for {key}")
    projected = copy.deepcopy(case)
    subjects = {s["id"]: s for s in projected["subjects"]}
    if len(subjects) != len(projected["subjects"]):
        raise EvaluatorValidationError("duplicate subject ID")
    if any(sid not in subjects for sid in projected.get("primary_obligor_ids", [])):
        raise EvaluatorValidationError("primary_obligor_ids contains an unknown subject")
    maps = {}
    for name in ("income", "experience", "entities"):
        maps[name] = evidence.get(name, {})
        if not isinstance(maps[name], dict) or set(maps[name]) - set(subjects):
            raise EvaluatorValidationError(f"invalid {name} subjects")
    limitations = []
    seen: dict[str, Decimal] = {}
    source_conflict = False
    income_hold = False
    for sid in projected.get("primary_obligor_ids", []):
        subject = subjects[sid]
        item = maps["income"].get(sid)
        subject["annual_gross_cash_farm_income"] = None
        if item is None:
            income_hold = True
            limitations.append(f"{sid}: missing normal-year income evidence")
            continue
        _required_keys(item, {"signed", "records_available", "assessment_date", "records_through", "operation", "projection_documented", "independent_approval", "sources"}, set(), "income")
        for flag in ("signed", "records_available", "projection_documented", "independent_approval"):
            _flag(item[flag], flag)
        if item["operation"] not in ("normal", "new", "abnormal") or not isinstance(item["sources"], list) or not item["sources"]:
            raise EvaluatorValidationError("invalid income operation or sources")
        assessment = as_date(item["assessment_date"], "assessment date")
        records_through = as_date(item["records_through"], "records through")
        good = (item["signed"] and item["records_available"] and assessment <= day
                and records_through <= date(day.year - 1, 12, 31) and records_through <= assessment)
        if item["operation"] != "normal":
            good = good and item["projection_documented"] and item["independent_approval"]
        amounts = []
        subject_sources = set()
        for source in item["sources"]:
            _required_keys(source, {"id", "amount"}, set(), "income source")
            if not isinstance(source["id"], str) or not source["id"]:
                raise EvaluatorValidationError("invalid income source ID")
            amount = _number(source["amount"], "income amount")
            if source["id"] in seen and seen[source["id"]] != amount:
                good = False
                source_conflict = True
                limitations.append(f"{sid}: conflicting income source")
            elif source["id"] not in seen:
                seen[source["id"]] = amount
            if source["id"] not in subject_sources:
                amounts.append(amount)
                subject_sources.add(source["id"])
        if good:
            subject["annual_gross_cash_farm_income"] = _exact_sum(amounts)
        else:
            income_hold = True
            limitations.append(f"{sid}: normal-year evidence needs review")
    if source_conflict:
        income_hold = True
        for sid in projected.get("primary_obligor_ids", []):
            subjects[sid]["annual_gross_cash_farm_income"] = None
    crossing = set()
    entity_hold = False
    for sid, subject in subjects.items():
        if subject["type"] != "person":
            continue
        item = maps["experience"].get(sid)
        subject["years_farming"] = None
        if item is None:
            limitations.append(f"{sid}: missing experience date range")
            continue
        _required_keys(item, {"earliest_start", "latest_start"}, set(), "experience")
        early = as_date(item["earliest_start"], "earliest start")
        late = as_date(item["latest_start"], "latest start")
        if early > late or late > day:
            raise EvaluatorValidationError("invalid experience date range")
        years = int(threshold["beginning_years_limit"])
        low = day <= _anniversary(late, years)
        high = day <= _anniversary(early, years)
        if low != high:
            crossing.add(sid)
            limitations.append(f"{sid}: experience range crosses the boundary")
        else:
            subject["years_farming"] = years if low else years + 1
    for sid, subject in subjects.items():
        if subject["type"] != "entity":
            continue
        subject.pop("closely_held", None)
        item = maps["entities"].get(sid)
        if item is None:
            subject["attribution_conflict"] = True
            entity_hold = entity_hold or sid in projected.get("primary_obligor_ids", [])
            limitations.append(f"{sid}: missing complete owner inventory")
            continue
        _required_keys(item, {"complete", "owners", "ambiguous_control", "overlap", "mixed_structure"}, set(), "entity")
        for flag in ("complete", "ambiguous_control", "overlap", "mixed_structure"):
            _flag(item[flag], flag)
        owners = item["owners"]
        if not isinstance(owners, list):
            raise EvaluatorValidationError("owners must be a list")
        votes = []
        relationships = []
        ids = set()
        for owner in owners:
            _required_keys(owner, {"subject_id", "votes", "beneficial_ownership", "active_producer"}, set(), "owner")
            oid = owner["subject_id"]
            if oid in ids or oid not in subjects or subjects[oid]["type"] != "person":
                raise EvaluatorValidationError("owner must be a unique known person")
            ids.add(oid)
            votes.append(_number(owner["votes"], "votes", Decimal(100)))
            ownership = _number(owner["beneficial_ownership"], "beneficial ownership", Decimal(100))
            active_producer = _flag(owner["active_producer"], "active producer")
            material = _number(selected["lender.d07.material_owner"][1]["value"], "material owner", Decimal(100))
            relationships.append({"subject_id": oid, "role": "owner", "material_ownership_interest": active_producer and ownership >= material})
        ownership_total = _exact_sum(_number(o["beneficial_ownership"], "beneficial ownership", Decimal(100)) for o in owners)
        if _exact_sum(votes) > 100 or ownership_total > 100:
            raise EvaluatorValidationError("owner percentages exceed 100")
        if (not item["complete"] or not owners or _exact_sum(votes) != 100 or ownership_total != 100
                or any(item[k] for k in ("ambiguous_control", "overlap", "mixed_structure"))
                or subject.get("entity_kind") != "organization"
                or (sid in projected.get("primary_obligor_ids", []) and len(projected["primary_obligor_ids"]) > 1)):
            subject["attribution_conflict"] = True
            entity_hold = entity_hold or sid in projected.get("primary_obligor_ids", [])
            limitations.append(f"{sid}: specialist review required")
            continue
        raw_limit = _number(selected["lender.d07.natural_person_limit"][1]["value"], "person limit")
        if raw_limit != raw_limit.to_integral_value() or raw_limit == 0:
            raise EvaluatorValidationError("invalid person limit")
        limit = int(raw_limit)
        vote_limit = _number(selected["lender.d07.control_votes"][1]["value"], "vote limit", Decimal(100))
        subject["closely_held"] = _exact_sum(sorted(votes, reverse=True)[:limit]) > vote_limit
        subject["attribution_documented"] = True
        subject["attribution"] = relationships
    decision = _evaluate_ybs(projected, threshold)
    # The legacy evaluator receives a category proxy for a date range. Do not
    # present that proxy as an observed number of years.
    for subject_result in decision["subject_results"]:
        sid = subject_result["subject_id"]
        if sid in maps["experience"] and subject_result["subject_type"] == "person":
            decision["facts_used"] = [f for f in decision["facts_used"] if not (f.get("subject_id") == sid and f.get("field") == "years_farming")]
            for entry in subject_result["rule_results"]:
                if entry["rule_id"] == "YBS-PERSON-BEGINNING-EXPERIENCE" and sid not in crossing:
                    entry.pop("value", None)
                    entry["message"] = "The documented experience date range is compared with the origination-date boundary."
    if crossing:
        results = {s["subject_id"]: s for s in decision["subject_results"]}
        for sid in crossing:
            result = results[sid]
            if "YBS-PERSON-BEGINNING-EXPERIENCE" not in {r["rule_id"] for r in result["rule_results"]}:
                continue
            result["categories"]["beginning"] = "review_required"
            result["classification"] = _classification(result["categories"])
            result["rule_results"] = [rule("YBS-PERSON-BEGINNING-EXPERIENCE", "review_required", "institution_policy", "The experience date range crosses the boundary.")
                                      if r["rule_id"] == "YBS-PERSON-BEGINNING-EXPERIENCE" else r
                                      for r in result["rule_results"]]
        # An entity relying on a crossing owner must be re-evaluated, not promoted.
        for subject in projected["subjects"]:
            if subject["type"] == "entity" and any(r.get("subject_id") in crossing for r in subject.get("attribution", [])):
                subject["attribution_conflict"] = True
        if any(s["type"] == "entity" and s.get("attribution_conflict") for s in projected["subjects"]):
            # The entity path receives the same conservative specialist hold.
            held = _evaluate_ybs(projected, threshold)
            for s in held["subject_results"]:
                if s["subject_type"] == "entity":
                    results[s["subject_id"]] = s
        obligors = [(subjects[sid], results[sid]) for sid in projected.get("primary_obligor_ids", [])]
        categories, case_rules = _obligor_categories(obligors, threshold, day)
        decision["subject_results"] = list(results.values())
        decision["rule_results"] = [r for s in decision["subject_results"] for r in s["rule_results"]] + case_rules
        final = _classification(categories)
        finalize(decision, final, "Determined" if final not in {"Review Required", "Unable To Determine"} else final, _compliance_result(final))
        validate_ybs_decision_record(decision)
    case_rules = [r for r in decision["rule_results"] if r["rule_id"].startswith("YBS-CASE-")]
    case_small = next(r for r in case_rules if r["rule_id"] == "YBS-CASE-SMALL-OBLIGORS")
    obligor_ids = projected.get("primary_obligor_ids", [])
    no_farmer = bool(obligor_ids) and all(subjects[sid]["type"] == "person" and subjects[sid].get("is_agricultural_producer") is False for sid in obligor_ids)
    nonclosely_held = any(subjects[sid]["type"] == "entity" and subjects[sid].get("closely_held") is False for sid in obligor_ids)
    if not income_hold and not entity_hold:
        total = _exact_sum(seen.values())
        case_small["recorded_income_sum"] = _json_number(total)
        if case_small["outcome"] in {"eligible", "not_eligible"}:
            limit = Decimal(str(threshold["small_farmer_income_limit"]))
            if not no_farmer and not nonclosely_held:
                case_small["outcome"] = "eligible" if total < limit else "not_eligible"
                relation = "below" if total < limit else "equal to" if total == limit else "above"
                places = max(2, -total.as_tuple().exponent)
                case_small["message"] = f"The unique combined income ${total:,.{places}f} is {relation} ${limit:,.2f}."
    for entry in case_rules:
        if entity_hold or (income_hold and not no_farmer and not nonclosely_held and entry["rule_id"] == "YBS-CASE-SMALL-OBLIGORS"):
            entry["outcome"] = "review_required" if entity_hold else "unable_to_determine"
            entry["message"] = ("A primary entity requires specialist review." if entity_hold
                                else "Normal-year income evidence is missing or conflicting.")
    categories = {entry["rule_id"].split("-")[2].lower(): entry["outcome"] for entry in case_rules}
    final = _classification(categories)
    decision = _json_compatible(decision)
    policy_rows = {key: value[1]["id"] for key, value in selected.items()}
    policy_rows.update({key: _selected(settings, key, day)[1]["id"] for key in p5_keys})
    evidence_bytes = json.dumps(evidence, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    decision["current_policy"] = {"bundle_id": lock["bundle_id"], "policy_rows": policy_rows,
                                  "evidence_sha256": hashlib.sha256(evidence_bytes).hexdigest()}
    finalize(decision, final, "Determined" if final not in {"Review Required", "Unable To Determine"} else final, _compliance_result(final))
    validate_ybs_decision_record(decision)
    guidance_review = _guidance_review(day, evidence, projected.get("primary_obligor_ids", []), REPO_ROOT if release_root is None else release_root)
    return {"decision": decision, "bundle_id": lock["bundle_id"], "limitations": limitations,
            "guidance_review": guidance_review, "policy_rows": policy_rows,
            "evidence": copy.deepcopy(evidence)}
