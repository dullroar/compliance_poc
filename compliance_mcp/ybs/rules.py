"""Deterministic YBS eligibility evaluator (12 CFR 614.4165 program).

The pack is explicit about what is regulatory authority and what is institution
policy. The evaluator never fills in missing facts or legal policy with model
reasoning. The pack is a reviewable pilot pack, not a claim that its attribution
policy is universally required by FCA regulation.
"""
from __future__ import annotations

from pathlib import Path
from decimal import Decimal
from typing import Any

from compliance_common.decision import base_record, comparison, fact, finalize, rule
from compliance_common.pack import (
    EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance,
)

EVALUATOR_VERSION = "0.5.1"
PACK_DIR = Path(__file__).resolve().parent / "pack"
YBSValidationError = EvaluatorValidationError


def _age_on(dob, on_date) -> int:
    return on_date.year - dob.year - ((on_date.month, on_date.day) < (dob.month, dob.day))


def _pack() -> Pack:
    return load_pack("ybs", PACK_DIR, ("thresholds", "entity_policy", "authorities"))


def validate_ybs_rule_pack() -> None:
    """Validate source provenance and both schemas for the YBS rule pack."""
    _pack()


def validate_ybs_decision_record(record: dict[str, Any]) -> None:
    """Validate an evaluator output against the pack's decision-record contract."""
    validate_instance(record, _pack().decision_schema, "YBS decision record")


def _person_categories(
    subject: dict[str, Any], threshold: dict[str, Any], origination_date: date | None,
    facts_used: list[dict[str, Any]], missing: list[dict[str, Any]],
) -> tuple[dict[str, str], list[dict[str, Any]]]:
    rules: list[dict[str, Any]] = []
    categories: dict[str, str] = {}
    producer = fact(subject, "is_agricultural_producer", facts_used, missing)
    if producer is not True:
        outcome = "not_eligible" if producer is False else "unable_to_determine"
        for category in ("young", "beginning", "small"):
            categories[category] = outcome
            message = ("The person is recorded as not a farmer, rancher, or producer or harvester of aquatic products."
                       if producer is False else
                       "Whether the person is a farmer, rancher, or producer or harvester of aquatic products is not recorded.")
            rules.append(rule(f"YBS-PERSON-{category.upper()}-PRODUCER", outcome, "regulatory", message))
        return categories, rules

    if origination_date is None:
        missing.append({"subject_id": subject["id"], "field": "loan_origination_date", "reason": "required fact is absent"})
        categories.update(young="unable_to_determine", beginning="unable_to_determine", small="unable_to_determine")
        rules.append(rule("YBS-PERSON-YOUNG-DOB", "unable_to_determine", "institution_policy", "The loan origination date is not recorded, so no age is calculated."))
        rules.append(rule("YBS-PERSON-BEGINNING-EXPERIENCE", "unable_to_determine", "institution_policy", "The loan origination date is not recorded, so the years of farming are not measured."))
        rules.append(rule("YBS-PERSON-SMALL-INCOME", "unable_to_determine", "institution_policy", "The loan origination date is not recorded, so no income limit is chosen."))
        return categories, rules

    dob_value = fact(subject, "date_of_birth", facts_used, missing)
    dob = None if dob_value is None else as_date(dob_value, "date_of_birth")
    if dob is not None and dob > origination_date:
        missing.append({"subject_id": subject["id"], "field": "date_of_birth", "reason": "date of birth is after the loan origination date"})
        # A date of birth that gives no age is not a fact that the evaluator used.
        facts_used[:] = [item for item in facts_used
                         if not (item.get("subject_id") == subject["id"] and item.get("field") == "date_of_birth")]
        dob = None
    if dob is None:
        categories["young"] = "unable_to_determine"
        rules.append(rule("YBS-PERSON-YOUNG-DOB", "unable_to_determine", "institution_policy", "The date of birth is not recorded, or it is after the loan origination date."))
    else:
        age = _age_on(dob, origination_date)
        facts_used.append({"subject_id": subject["id"], "field": "calculated_age", "value": age})
        passes = comparison(age, float(threshold["young_age_limit"]), threshold["young_operator"])
        categories["young"] = "eligible" if passes else "not_eligible"
        verdict = "meets" if passes else "does not meet"
        rules.append(rule("YBS-PERSON-YOUNG-AGE", categories["young"], "institution_policy",
                          f"The age on {origination_date} is {age}, which {verdict} the limit {threshold['young_age_limit']} of record {threshold['id']}.", value=age, threshold=threshold["young_age_limit"], operator=threshold["young_operator"]))

    experience = fact(subject, "years_farming", facts_used, missing)
    if experience is None:
        categories["beginning"] = "unable_to_determine"
        rules.append(rule("YBS-PERSON-BEGINNING-EXPERIENCE", "unable_to_determine", "institution_policy", "The years farming are not recorded."))
    else:
        passes = comparison(float(experience), float(threshold["beginning_years_limit"]), threshold["beginning_operator"])
        categories["beginning"] = "eligible" if passes else "not_eligible"
        verdict = "meets" if passes else "does not meet"
        rules.append(rule("YBS-PERSON-BEGINNING-EXPERIENCE", categories["beginning"], "institution_policy",
                          f"The years farming are {experience}, which {verdict} the limit {threshold['beginning_years_limit']} of record {threshold['id']}.", value=experience, threshold=threshold["beginning_years_limit"], operator=threshold["beginning_operator"]))

    income = fact(subject, "annual_gross_cash_farm_income", facts_used, missing)
    if income is None:
        categories["small"] = "unable_to_determine"
        rules.append(rule("YBS-PERSON-SMALL-INCOME", "unable_to_determine", "institution_policy", "The annual gross cash farm income is not recorded."))
    else:
        passes = comparison(Decimal(str(income)), Decimal(str(threshold["small_farmer_income_limit"])), threshold["small_operator"])
        categories["small"] = "eligible" if passes else "not_eligible"
        verdict = "meets" if passes else "does not meet"
        rules.append(rule("YBS-PERSON-SMALL-INCOME", categories["small"], "institution_policy",
                          f"The gross cash farm income is {income}, which {verdict} the limit {threshold['small_farmer_income_limit']} of record {threshold['id']}.", value=income, threshold=threshold["small_farmer_income_limit"], operator=threshold["small_operator"]))
    return categories, rules


def _entity_categories(
    subject: dict[str, Any], subject_results: dict[str, dict[str, Any]], policy: dict[str, Any],
    threshold: dict[str, Any], origination_date: date | None, facts_used: list[dict[str, Any]],
    missing: list[dict[str, Any]],
) -> tuple[dict[str, str], list[dict[str, Any]]]:
    rules: list[dict[str, Any]] = []
    entity_kind = subject.get("entity_kind")
    if policy["attribution"]["entity_category_rule"] != "one_owner_with_material_interest_qualifies":
        raise EvaluatorValidationError("Unsupported entity attribution policy")

    def closely_held_rule(outcome: str, message: str) -> tuple[dict[str, str], list[dict[str, Any]]]:
        categories = {category: outcome for category in ("young", "beginning", "small")}
        return categories, [
            rule(f"YBS-ENTITY-{category.upper()}-CLOSELY-HELD", outcome, "institution_policy", message)
            for category in categories
        ]

    def attribution_review(reason: str, rule_suffix: str = "ATTRIBUTION") -> tuple[dict[str, str], list[dict[str, Any]]]:
        categories = {category: "review_required" for category in ("young", "beginning", "small")}
        missing.append({"subject_id": subject["id"], "field": "attribution", "reason": reason})
        return categories, [
            rule(f"YBS-ENTITY-{category.upper()}-{rule_suffix}", "review_required", "institution_policy", reason)
            for category in categories
        ]

    closely_held = subject.get("closely_held")
    if "closely_held" in set(subject.get("conflicting_fields", [])):
        closely_held = None
    if closely_held is False:
        facts_used.append({"subject_id": subject["id"], "field": "closely_held", "value": False})
        return closely_held_rule("not_eligible", "The entity is recorded as not closely held.")
    if subject.get("attribution_conflict"):
        return attribution_review("The ownership, control, or operating-responsibility evidence of the entity conflicts.", "CONFLICT")
    if subject.get("attribution_documented") is False:
        return attribution_review("The attribution documentation of the entity is recorded as absent or insufficient.")
    related = subject.get("attribution", [])
    relevant_roles = set(policy["attribution"]["required_roles"])
    attributable = [r for r in related if r.get("role") in relevant_roles]
    if not attributable:
        return attribution_review("No ownership, control, or operator relationship is recorded for the entity.")
    if entity_kind is None:
        missing.append({"subject_id": subject["id"], "field": "entity_kind", "reason": "required fact is absent"})
        return attribution_review("The entity kind is not recorded.")
    roles = {relation.get("role") for relation in attributable}
    if entity_kind == "trust" and not {"trustee", "controlling_person"}.issubset(roles):
        return attribution_review("The trust has no recorded trustee or no recorded controlling person.", "TRUST")
    if entity_kind in {"successor", "reorganization"} and subject.get("attribution_documented") is not True:
        return attribution_review("The successor or reorganization has no documented attribution.", "SUCCESSION")
    if subject.get("attribution_documented") is not True:
        return attribution_review("The attribution documentation of the entity is not recorded.")

    if closely_held is None:
        missing.append({"subject_id": subject["id"], "field": "closely_held", "reason": "required fact is absent"})
        return closely_held_rule("unable_to_determine", "The closely held fact is not recorded.")
    facts_used.append({"subject_id": subject["id"], "field": "closely_held", "value": True})

    # Each attributed subject is read once. A subject that is not a known person needs review.
    owners: list[tuple[dict[str, Any] | None, Any]] = []
    reported_unknown: set[str] = set()
    for relation in attributable:
        person = subject_results.get(str(relation.get("subject_id")))
        if person is None or person["subject_type"] != "person":
            person = None
            if str(relation.get("subject_id")) not in reported_unknown:
                reported_unknown.add(str(relation.get("subject_id")))
                missing.append({"subject_id": subject["id"], "field": "attribution.subject_id", "reason": f"attributed subject {relation.get('subject_id')!r} is not a known person"})
        interest = relation.get("material_ownership_interest")
        if person is not None and interest is None:
            missing.append({"subject_id": subject["id"], "field": "material_ownership_interest", "reason": f"ownership interest of {relation.get('subject_id')!r} is not recorded"})
        owners.append((person, interest))

    owner_ids = [str(relation.get("subject_id")) for relation in attributable]
    unknown_ids = ", ".join(sorted({oid for oid, (person, _) in zip(owner_ids, owners) if person is None}))
    categories: dict[str, str] = {}
    for category in ("young", "beginning", "small"):
        if any(person is None for person, _ in owners):
            categories[category] = "review_required"
            rules.append(rule(f"YBS-ENTITY-{category.upper()}-ATTRIBUTION", "review_required", "institution_policy", f"Attributed subject {unknown_ids} is not a person of the case."))
            continue
        if category == "small":
            income = fact(subject, "annual_gross_cash_farm_income", facts_used, missing)
            if origination_date is None:
                missing.append({"subject_id": subject["id"], "field": "loan_origination_date", "reason": "required fact is absent"})
                categories[category] = "unable_to_determine"
                rules.append(rule("YBS-ENTITY-SMALL-ATTRIBUTION", "unable_to_determine", "institution_policy", "The loan origination date is not recorded, so no income limit is chosen."))
            elif income is None:
                categories[category] = "unable_to_determine"
                rules.append(rule("YBS-ENTITY-SMALL-ATTRIBUTION", "unable_to_determine", "institution_policy", "The annual gross cash farm income of the entity is not recorded."))
            else:
                passes = comparison(Decimal(str(income)), Decimal(str(threshold["small_farmer_income_limit"])), threshold["small_operator"])
                categories[category] = "eligible" if passes else "not_eligible"
                verdict = "meets" if passes else "does not meet"
                rules.append(rule("YBS-ENTITY-SMALL-ATTRIBUTION", categories[category], "institution_policy",
                                  f"The gross cash farm income of the entity is {income}, which {verdict} the limit {threshold['small_farmer_income_limit']} of record {threshold['id']}.", value=income, threshold=threshold["small_farmer_income_limit"], operator=threshold["small_operator"]))
            continue
        outcomes = [person["categories"][category] for person, _ in owners]
        qualifying = [oid for oid, result, (_, interest) in zip(owner_ids, outcomes, owners) if interest is True and result == "eligible"]
        open_ids = [oid for oid, result, (_, interest) in zip(owner_ids, outcomes, owners)
                    if (interest is not False and result in {"unable_to_determine", "review_required"})
                    or (interest is None and result == "eligible")]
        if qualifying:
            outcome = "eligible"
            message = f"Owner {qualifying[0]} has a material ownership interest and is {category}."
        elif open_ids:
            outcome = "unable_to_determine"
            message = f"The {category} result or the material ownership interest of {', '.join(dict.fromkeys(open_ids))} is not determined."
        else:
            outcome = "not_eligible"
            message = f"No owner with a material ownership interest is {category}."
        categories[category] = outcome
        rules.append(rule(f"YBS-ENTITY-{category.upper()}-ATTRIBUTION", outcome, "institution_policy", message, attributable_outcomes=outcomes, material_ownership_interests=[interest for _, interest in owners]))
    return categories, rules


def _obligor_categories(
    obligors: list[tuple[dict[str, Any], dict[str, Any]]], threshold: dict[str, Any], origination_date: date | None,
) -> tuple[dict[str, str], list[dict[str, Any]]]:
    """The categories of the loan from its primary obligors (YBS-CASE-*-OBLIGORS)."""
    names = ("young", "beginning", "small")

    def uniform(outcome: str, message: str) -> tuple[dict[str, str], list[dict[str, Any]]]:
        return {name: outcome for name in names}, [
            rule(f"YBS-CASE-{name.upper()}-OBLIGORS", outcome, "institution_policy", message) for name in names]

    if not obligors:
        return uniform("unable_to_determine", "No primary obligor is recorded.")
    if any(subject["type"] == "entity" and subject.get("closely_held") is False
           and "closely_held" not in set(subject.get("conflicting_fields", [])) for subject, _ in obligors):
        return uniform("not_eligible", "A primary obligor is an entity that is recorded as not closely held.")

    categories: dict[str, str] = {}
    rules: list[dict[str, Any]] = []
    obligor_ids = [subject["id"] for subject, _ in obligors]
    for name in ("young", "beginning"):
        outcomes = [result["categories"][name] for _, result in obligors]
        def ids_with(value: str) -> str:
            return ", ".join(oid for oid, result in zip(obligor_ids, outcomes) if result == value)
        if "eligible" in outcomes:
            outcome = "eligible"
            message = f"Primary obligor {ids_with('eligible').split(', ')[0]} is {name}."
        elif "review_required" in outcomes:
            outcome = "review_required"
            message = f"The {name} result of primary obligor {ids_with('review_required')} needs review."
        elif "unable_to_determine" in outcomes:
            outcome = "unable_to_determine"
            message = f"The {name} result of primary obligor {ids_with('unable_to_determine')} is not determined."
        else:
            outcome = "not_eligible"
            message = f"No primary obligor is {name}."
        categories[name] = outcome
        rules.append(rule(f"YBS-CASE-{name.upper()}-OBLIGORS", outcome, "institution_policy",
                          message,
                          primary_obligor_ids=obligor_ids, obligor_outcomes=outcomes))

    limit = Decimal(str(threshold["small_farmer_income_limit"]))
    incomes: list[Decimal | None] = []
    for subject, _ in obligors:
        value = None if "annual_gross_cash_farm_income" in set(subject.get("conflicting_fields", [])) \
            else subject.get("annual_gross_cash_farm_income")
        incomes.append(None if value in (None, "") else Decimal(str(value)))
    total = sum((value for value in incomes if value is not None), Decimal(0))
    no_farmer = all(subject["type"] == "person" and subject.get("is_agricultural_producer") is False
                    for subject, _ in obligors)
    outcomes = [result["categories"]["small"] for _, result in obligors]
    extra = {"primary_obligor_ids": obligor_ids, "recorded_income_sum": float(total), "threshold": threshold["small_farmer_income_limit"],
             "operator": threshold["small_operator"]}
    relation = "below" if total < limit else "equal to" if total == limit else "above"
    def money(value: Decimal) -> str:
        places = max(2, -value.as_tuple().exponent)
        return f"${value:,.{places}f}"
    amounts = f"{money(total)} is {relation} {money(limit)}"
    if no_farmer:
        outcome, message = "not_eligible", "Each primary obligor is recorded as not a farmer."
    elif origination_date is not None and not comparison(total, limit, threshold["small_operator"]):
        outcome, message = "not_eligible", f"The recorded combined income of the primary obligors, {amounts}, does not meet the limit of record {threshold['id']}."
    elif "review_required" in outcomes:
        outcome, message = "review_required", "The small result of a primary obligor needs review."
    elif origination_date is None or any(value is None for value in incomes) or "unable_to_determine" in outcomes:
        outcome, message = "unable_to_determine", "The income of a primary obligor is not recorded, or its small result is not determined."
    else:
        outcome, message = "eligible", f"The combined income of the primary obligors, {amounts}, meets the limit of record {threshold['id']}."
    categories["small"] = outcome
    rules.append(rule("YBS-CASE-SMALL-OBLIGORS", outcome, "institution_policy", message, **extra))
    return categories, rules


def _classification(categories: dict[str, str]) -> str:
    if any(value == "review_required" for value in categories.values()):
        return "Review Required"
    if any(value == "unable_to_determine" for value in categories.values()):
        return "Unable To Determine"
    eligible = [name.title() for name, value in categories.items() if value == "eligible"]
    return " + ".join(eligible) if eligible else "Not Eligible"


def _compliance_result(classification: str) -> str:
    """YBS is a program-eligibility classification, not a pass/fail test."""
    if classification == "Unable To Determine":
        return "Unable To Determine"
    if classification == "Review Required":
        return "Potential Issue"
    return "Not Applicable" if classification == "Not Eligible" else "Compliant"


def evaluate_ybs(case: dict[str, Any]) -> dict[str, Any]:
    return _evaluate_ybs(case)


def _evaluate_ybs(case: dict[str, Any], threshold_override: dict[str, Any] | None = None) -> dict[str, Any]:
    """Evaluate a canonical YBS case without making network or model calls.

    Required canonical fields are ``evaluation_date`` and ``subjects``. A subject
    is a person or entity. Entities carry ``attribution`` relationships to the
    relevant people. ``primary_obligor_ids`` lists the subjects who signed the
    note as primary obligors. It has no default: the classification of the
    record comes from them (FCA YBS FAQ questions 1, 3 and 7).
    """
    if not isinstance(case, dict):
        raise EvaluatorValidationError("YBS input must be an object")
    evaluation_date = as_date(case.get("evaluation_date"), "evaluation_date")
    subjects = case.get("subjects")
    if not isinstance(subjects, list) or not subjects:
        raise EvaluatorValidationError("subjects must be a non-empty list")

    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical YBS input")
    origination_value = case.get("loan_origination_date")
    origination_date = None if origination_value in (None, "") else as_date(origination_value, "loan_origination_date")
    # The threshold record is the one effective on the loan origination date.
    # When that date is not recorded, the person rules give unable_to_determine,
    # and the record of the evaluation date only fills the report.
    measurement_date = origination_date or evaluation_date
    threshold = threshold_record(pack.files["thresholds"], measurement_date)
    if threshold is not None and threshold_override is not None:
        threshold = threshold_override
    policy = pack.files["entity_policy"]
    base = base_record("ybs", EVALUATOR_VERSION, pack, case, evaluation_date)
    if threshold is None:
        field = "loan_origination_date" if origination_date else "evaluation_date"
        base.update({"threshold_record": None, "validation_errors": [{"field": field, "reason": "no effective threshold record"}]})
        finalize(base, "Unable To Determine", "Unable To Determine", "Unable To Determine", timestamp=False)
        validate_instance(base, pack.decision_schema, "YBS decision record")
        return base

    subject_results: dict[str, dict[str, Any]] = {}
    subject_by_id: dict[str, dict[str, Any]] = {}
    pending_entities: list[dict[str, Any]] = []
    for subject in subjects:
        if not isinstance(subject, dict) or not subject.get("id") or subject.get("type") not in {"person", "entity"}:
            raise EvaluatorValidationError("Every subject requires id and type of person or entity")
        if subject["id"] in subject_by_id:
            raise EvaluatorValidationError(f"Duplicate subject id {subject['id']!r}")
        subject_by_id[subject["id"]] = subject
        if subject["type"] == "entity":
            pending_entities.append(subject)
            continue
        categories, rules = _person_categories(subject, threshold, origination_date, base["facts_used"], base["missing_facts"])
        subject_results[subject["id"]] = {"subject_id": subject["id"], "subject_type": "person", "categories": categories, "classification": _classification(categories), "rule_results": rules}

    for subject in pending_entities:
        categories, rules = _entity_categories(subject, subject_results, policy, threshold, origination_date, base["facts_used"], base["missing_facts"])
        subject_results[subject["id"]] = {"subject_id": subject["id"], "subject_type": "entity", "categories": categories, "classification": _classification(categories), "rule_results": rules}

    obligor_ids = case.get("primary_obligor_ids")
    if obligor_ids and any(subject_id not in subject_results for subject_id in obligor_ids):
        raise EvaluatorValidationError("primary_obligor_ids contains an unknown subject")
    if not obligor_ids:
        base["missing_facts"].append({"subject_id": None, "field": "primary_obligor_ids", "reason": "required fact is absent"})
    obligors = [subject_by_id[subject_id] for subject_id in obligor_ids or []]
    case_categories, case_rules = _obligor_categories(
        [(subject, subject_results[subject["id"]]) for subject in obligors], threshold, origination_date)
    final = _classification(case_categories)
    base["subject_results"] = list(subject_results.values())
    base["rule_results"] = [r for result in base["subject_results"] for r in result["rule_results"]] + case_rules
    base["threshold_record"] = threshold
    status = "Determined" if final not in {"Unable To Determine", "Review Required"} else final
    finalize(base, final, status, _compliance_result(final))
    validate_instance(base, pack.decision_schema, "YBS decision record")
    return base
