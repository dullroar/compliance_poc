"""Deterministic collateral evaluation evaluator (12 CFR part 614 subpart F).

It follows the regime specification `specs/regimes/cev.md`. Each rule ID is a requirement ID of that file.

Each rule reads recorded facts. A fact that is not recorded is never compliance. With more than one
collateral item, one recorded failure fails the rule; else one unrecorded fact makes it unknown.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.9"
PACK_DIR = Path(__file__).resolve().parent / "pack"

PASS, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
# A verdict is (outcome, details). For unable_to_determine a detail is (collateral item ID or None, name of the
# unrecorded fact). For not_satisfied it is (item ID or None, name of the condition that the record shows as not met).
Verdict = tuple[str, list[tuple[Any, str]]]

_APPRAISER = ("state_certified", "state_licensed")
_OWN_ENGAGEMENT = ("institution", "institution_agent")
# These parties can engage the appraiser only for a real estate appraisal (12 CFR 614.4255(d)).
_OTHER_ENGAGEMENT = ("other_system_institution", "us_government_agency", "government_sponsored_enterprise",
                     "title_xi_financial_institution")
_ANALYSIS = ("income_producing_capacity", "marketing_period", "market_conditions_and_trends",
             "deductions_and_discounts", "potential_liabilities_environmental")
_DESCRIPTION = ("purpose_and_highest_best_use", "supports_estimate_and_rationale",
                "property_identified_and_described", "depth_of_analysis", "value_date_stated")
_WHERE_APPLICABLE = ("quantity", "species_or_variety", "measure_or_weight", "value_per_unit_and_total", "identification_type")
_PERSONAL = ("comparison_source", "property_description", "property_location", "quality", "condition", "date_stated")


def _pack() -> Pack:
    return load_pack("cev", PACK_DIR, ("thresholds", "authorities"))


def validate_cev_rule_pack() -> None:
    _pack()


def validate_cev_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "CEV decision record")


# --- Verdicts -------------------------------------------------------------------------------------------------------

def _check(item_id: Any, *conditions: tuple[str, bool | None]) -> Verdict:
    """Test named conditions: True is met, False is recorded as not met, None is not recorded."""
    failed = [(item_id, name) for name, value in conditions if value is False]
    if failed:
        return FAIL, failed
    gaps = [(item_id, name) for name, value in conditions if value is None]
    return (UNKNOWN, gaps) if gaps else (PASS, [])


def _unknown(item_id: Any, *names: str) -> Verdict:
    return UNKNOWN, [(item_id, name) for name in names]


def _combine(verdicts: list[Verdict]) -> Verdict:
    outcomes = [outcome for outcome, _ in verdicts]
    if FAIL in outcomes:
        return FAIL, [detail for outcome, details in verdicts if outcome == FAIL for detail in details]
    if UNKNOWN in outcomes:
        return UNKNOWN, [gap for _, gaps in verdicts for gap in gaps]
    return (PASS if PASS in outcomes else NA), []


def _yes(value: Any, *allowed: str) -> bool | None:
    return None if value is None else value in allowed


def _no(value: bool | None) -> bool | None:
    """Turn a fact that must be false into a condition."""
    return None if value is None else not value


def _evaluation(item: dict[str, Any]) -> dict[str, Any]:
    return item.get("evaluation") or {}


def _evaluator(item: dict[str, Any]) -> dict[str, Any]:
    return _evaluation(item).get("evaluator") or {}


def _absent(item: dict[str, Any]) -> bool:
    """True when the case records that the item has no evaluation."""
    return item.get("evaluation_in_file") is False


def _each(items: list[dict[str, Any]], test: Callable[[dict[str, Any]], Verdict]) -> Verdict:
    """A rule about all collateral."""
    return _combine([test(item) for item in items]) if items else _unknown(None, "collateral")


def _of_kind(items: list[dict[str, Any]], kinds: tuple[str, ...], test: Callable[[dict[str, Any]], Verdict]) -> Verdict:
    """A rule about one kind of property. An item with no recorded kind can be of that kind."""
    if not items:
        return _unknown(None, "collateral")
    verdicts = [test(item) for item in items if item.get("kind") in kinds]
    for item in items:
        if item.get("kind") is None:
            outcome, gaps = test(item)
            verdicts.append((NA, []) if outcome == NA else
                            (UNKNOWN, [(item["id"], "collateral.kind"), *(gaps if outcome == UNKNOWN else [])]))
    return _combine(verdicts) if verdicts else (NA, [])


# --- Applicability --------------------------------------------------------------------------------------------------

def _coverage(case: dict[str, Any]) -> Verdict:
    lender, taken = case.get("lender_is_system_institution"), case.get("property_taken_as_security_or_leased")
    items = case.get("collateral")
    if items and taken is None:
        taken = True
    elif items and taken is False:
        taken = None  # The record is in conflict.
    if lender is False or taken is False:
        return NA, []
    if lender and taken:
        return "applies", []
    gaps = [(None, name) for name, value in (("lender_is_system_institution", lender),
                                              ("property_taken_as_security_or_leased", taken)) if value is None]
    return UNKNOWN, gaps


def _abundance(case: dict[str, Any], item: dict[str, Any]) -> bool:
    """Exception 3 for one real property item. A fact that is not recorded does not meet it."""
    return (case.get("five_credit_factors_support_without_real_estate") is True
            and item.get("lien_taken_in_abundance_of_caution") is True and item.get("lien_statutorily_required") is False)


def _other_purpose(item: dict[str, Any]) -> bool:
    """Exception 4 for one real property item."""
    return item.get("lien_statutorily_required") is False and item.get("lien_taken_for_other_purpose") is True


def _exempt(case: dict[str, Any], item: dict[str, Any]) -> bool:
    """A real property item that meets exception 3 or exception 4 (614.4260(c))."""
    return item.get("kind") == "real" and (_abundance(case, item) or _other_purpose(item))


def _not_exempt(case: dict[str, Any], items: list, required: Verdict) -> list:
    """The items that the appraiser rules read. When an appraisal is required, an exempt item needs only a valuation."""
    return [i for i in items if not _exempt(case, i)] if required[0] == "applies" else items


def _exceptions(case: dict[str, Any], items: list, value: Decimal | None, limits: dict | None) -> list[str]:
    """The exceptions of 12 CFR 614.4260(c) of which the case records each condition as met."""
    met = []
    real = [i for i in items if i.get("kind") == "real"]
    kind = case.get("transaction_type")
    # The exceptions are for a real estate-related financial transaction. With no real property, none applies.
    if not real and items and all(i.get("kind") for i in items):
        return met
    if value is not None and limits:
        if value <= limits["appraisal_threshold"]:
            met.append("transaction_value")
        if (case.get("business_loan") is True and value <= limits["business_loan_threshold"]
                and case.get("repayment_depends_on_real_estate_income") is False):
            met.append("business_loan")
    # 614.4240(a): a lien that statute requires is not taken in an abundance of caution. Each real property item
    # must record both facts. A fact that is not recorded does not meet the exception.
    if real and all(i.get("kind") for i in items) and all(_abundance(case, i) for i in real):
        met.append("abundance_of_caution")
    if real and all(i.get("kind") for i in items) and all(_other_purpose(i) for i in real):
        met.append("lien_not_for_value")
    if kind == "subsequent_transaction" and (case.get("new_funds_beyond_closing_costs") is False
                                             or case.get("material_change_threatens_collateral_protection") is False):
        met.append("subsequent_transaction")
    if (kind == "loan_purchase" and case.get("purchased_appraisal_met_standards") is True
            and case.get("material_change_threatens_collateral_position") is False):
        met.append("loan_purchase")
    if real and case.get("us_agency_guaranteed") is True and case.get("appraisal_conforms_to_guaranteeing_agency") is True:
        met.append("us_government_guarantee")
    return met


def _appraisal_required(items: list, value: Decimal | None, limits: dict | None, met: list[str]) -> Verdict:
    real = any(i.get("kind") == "real" for i in items)
    unkinded = [(i["id"], "collateral.kind") for i in items if i.get("kind") is None]
    if items and not real and not unkinded:
        return NA, []
    if met:
        return NA, []
    gaps = []
    if value is None:
        gaps.append((None, "transaction_value"))
    elif not limits:
        gaps.append((None, "transaction_date"))
    if not real:
        gaps += unkinded or [(None, "collateral")]
    return (UNKNOWN, gaps) if gaps else ("applies", [])


# --- Exception documentation and appraiser rules --------------------------------------------------------------------

def _has_appraisal(item: dict[str, Any]) -> bool:
    return not _absent(item) and _evaluation(item).get("kind") == "appraisal" and _evaluator(item).get("credential") in _APPRAISER


def _exception_documented(case: dict[str, Any], items: list, required: Verdict, met: list[str]) -> Verdict:
    real = [i for i in items if i.get("kind") == "real"]
    if not real:
        if not items or any(i.get("kind") is None for i in items):
            return _of_kind(items, ("real",), lambda item: _unknown(item["id"]))
        return NA, []
    # An item with no recorded kind can be real property with no appraisal (CEV-F14 item 3).
    unkinded = [(i["id"], "collateral.kind") for i in items if i.get("kind") is None]
    if required[0] == "applies":
        # An exempt item needs only a valuation; another item can make the appraisal necessary.
        if all(_has_appraisal(i) or not _exempt(case, i) for i in real):
            return (UNKNOWN, unkinded) if unkinded else (NA, [])
        return _check(None, ("exception_justification_in_file", case.get("exception_justification_in_file")))
    if all(_has_appraisal(i) for i in real):
        return (UNKNOWN, unkinded) if unkinded else (NA, [])
    if required[0] == UNKNOWN:
        return UNKNOWN, required[1]
    named = case.get("appraisal_exception_relied_on")
    relied = [named] if named in met else met
    conditions = [("exception_justification_in_file", case.get("exception_justification_in_file"))]
    if "business_loan" in relied:
        conditions.append(("business_loan_repayment_documented", case.get("business_loan_repayment_documented")))
    return _check(None, *conditions)


def _appraiser(items: list, required: Verdict, credentials: tuple[str, ...]) -> Verdict:
    if required[0] == NA:
        return NA, []
    if required[0] == UNKNOWN:
        return UNKNOWN, required[1]

    def test(item: dict[str, Any]) -> Verdict:
        if _absent(item):
            return FAIL, [(item["id"], "evaluation_in_file")]
        return _check(item["id"], ("evaluation.kind", _yes(_evaluation(item).get("kind"), "appraisal")),
                      ("evaluator.credential", _yes(_evaluator(item).get("credential"), *credentials)))

    return _of_kind(items, ("real",), test)


def _certified(items: list, required: Verdict, value: Decimal | None, limits: dict | None) -> Verdict:
    if required[0] == NA or (value is not None and limits and value <= limits["certified_appraiser_threshold"]):
        return NA, []
    if value is None or not limits:
        return _unknown(None, "transaction_value" if value is None else "transaction_date")
    return _appraiser(items, required, ("state_certified",))


def _interstate(case: dict[str, Any], items: list, required: Verdict) -> Verdict:
    if required[0] == NA:
        return NA, []

    def test(item: dict[str, Any]) -> Verdict:
        evaluator = _evaluator(item)
        credential = evaluator.get("credential")
        if _absent(item) or _evaluation(item).get("kind") in ("valuation", "not_identified") or credential == "none":
            return NA, []
        here, there = item.get("property_state"), evaluator.get("credential_state")
        if here and there and here.strip().upper() == there.strip().upper():
            return NA, []
        if not here or not there:
            return _unknown(item["id"], *(name for name, state in (("collateral.property_state", here),
                                                                   ("evaluator.credential_state", there)) if not state))
        conditions = [("evaluator.qualified_for_property_type", evaluator.get("qualified_for_property_type")),
                      ("interstate_appraisal_policy", case.get("interstate_appraisal_policy")),
                      ("evaluator.state_agency_recognizes_credential", evaluator.get("state_agency_recognizes_credential"))]
        if credential is None:
            conditions.append(("evaluator.credential", None))
        return _check(item["id"], *conditions)

    verdict = _of_kind(items, ("real",), test)
    if required[0] == UNKNOWN and verdict[0] != NA:
        return UNKNOWN, required[1] + (verdict[1] if verdict[0] == UNKNOWN else [])
    return verdict


# --- Rules for each evaluation --------------------------------------------------------------------------------------

def _report(item: dict[str, Any], *conditions: tuple[str, bool | None]) -> Verdict:
    """A rule about the content of a report. An evaluation that is not written is not a report."""
    if _absent(item):
        return FAIL, [(item["id"], "evaluation_in_file")]
    return _check(item["id"], ("evaluation.written", _evaluation(item).get("written")), *conditions)


def _written(item: dict[str, Any]) -> Verdict:
    return _report(item, ("evaluation.kind", _yes(_evaluation(item).get("kind"), "valuation", "appraisal")))


def _flags(item: dict[str, Any], names: tuple[str, ...]) -> list[tuple[str, bool | None]]:
    return [(f"evaluation.{name}", _evaluation(item).get(name)) for name in names]


def _description(item: dict[str, Any]) -> Verdict:
    return _report(item, *_flags(item, _DESCRIPTION))


def _analysis(item: dict[str, Any]) -> Verdict:
    return _report(item, *((f"evaluation.{name}", _yes(_evaluation(item).get(name), "present", "not_appropriate", "not_appropriate_with_reason"))
                           for name in _ANALYSIS))


def _certification(item: dict[str, Any]) -> Verdict:
    return _report(item, *_flags(item, ("certification_no_requested_value",)))


def _qualified(item: dict[str, Any]) -> Verdict:
    if _absent(item):
        return _unknown(item["id"], "evaluator.qualified_for_property_type")
    return _check(item["id"], ("evaluator.qualified_for_property_type", _evaluator(item).get("qualified_for_property_type")))


def _market_value(item: dict[str, Any]) -> Verdict:
    if _absent(item):
        return _unknown(item["id"], "evaluation.basis_of_value")
    return _check(item["id"], ("evaluation.basis_of_value", _yes(_evaluation(item).get("basis_of_value"), "market_value")))


def _content(names: tuple[str, ...]) -> Callable[[dict[str, Any]], Verdict]:
    """A content rule for one kind of property: no evaluation fails it."""
    def test(item: dict[str, Any]) -> Verdict:
        return (FAIL, [(item["id"], "evaluation_in_file")]) if _absent(item) else _check(item["id"], *_flags(item, names))
    return test


def _approaches(item: dict[str, Any]) -> Verdict:
    """Real property approaches: one applicable approach needs no reconciliation (614.4265(b)(3))."""
    if _absent(item):
        return FAIL, [(item["id"], "evaluation_in_file")]
    reconciled = _evaluation(item).get("values_reconciled")
    if _evaluation(item).get("one_approach_applicable") is True:
        reconciled = True
    flags = [(name, reconciled if name == "evaluation.values_reconciled" else value)
             for name, value in _flags(item, ("approaches_considered", "unused_approaches_explained", "values_reconciled"))]
    return _check(item["id"], *flags)


def _personal_content(item: dict[str, Any]) -> Verdict:
    if _absent(item):
        return FAIL, [(item["id"], "evaluation_in_file")]
    where_applicable = [(f"evaluation.{name}", _yes(_evaluation(item).get(name), "present", "not_applicable"))
                        for name in _WHERE_APPLICABLE]
    return _check(item["id"], *_flags(item, _PERSONAL), *where_applicable)


def _personal_appraisal(item: dict[str, Any]) -> Verdict:
    needed = item.get("appraisal_deemed_necessary")
    if needed is False:
        return NA, []
    if needed is None:
        return _unknown(item["id"], "collateral.appraisal_deemed_necessary")
    if _absent(item):
        return FAIL, [(item["id"], "evaluation_in_file")]
    return _check(item["id"], ("evaluation.kind", _yes(_evaluation(item).get("kind"), "appraisal")),
                  ("evaluation.under_institution_procedures", _evaluation(item).get("under_institution_procedures")),
                  ("evaluator.deemed_qualified_uspap", _evaluator(item).get("deemed_qualified_uspap")))


def _income_capacity(item: dict[str, Any], value: Decimal | None, limits: dict | None) -> Verdict:
    if value is not None and limits and value <= limits["income_capacity_threshold"]:
        return NA, []
    supports = item.get("supports_principal_repayment")
    others = [item.get(k) for k in ("rental_market_appeal", "lien_statutorily_required", "agricultural_or_aquatic_operation")]
    # The duty exists when the property supports repayment, or when all three other facts are true.
    duty = True if supports or all(others) else False if supports is False and False in others else None
    if duty is False:
        return NA, []
    gaps = []
    if value is None or not limits:
        gaps.append((None, "transaction_value" if value is None else "transaction_date"))
    if duty is None:
        names = ("supports_principal_repayment", "rental_market_appeal", "lien_statutorily_required",
                 "agricultural_or_aquatic_operation")
        gaps += [(item["id"], f"collateral.{n}") for n in names if item.get(n) is None]
    if gaps:
        return UNKNOWN, gaps
    return _check(item["id"], ("collateral.income_capacity_developed", item.get("income_capacity_developed")),
                  ("collateral.income_capacity_in_credit_analysis", item.get("income_capacity_in_credit_analysis")))


# --- Independence and roles -----------------------------------------------------------------------------------------

def _classes(case: dict[str, Any], item: dict[str, Any], required: Verdict) -> tuple[set[int], list]:
    """The property classes that an item can have, and the facts that would settle the class.

    Class 1: personal property, intangible property and exempt real property (614.4255(a) and (b)).
    Class 2: real property that is the primary security and is not exempt (614.4255(c)).
    Class 3: other real property that is not exempt.
    """
    kind, primary = item.get("kind"), item.get("primary_security")
    if kind in ("personal", "intangible") or required[0] == NA or (kind == "real" and _exempt(case, item)):
        return {1}, []
    real_classes = {2} if primary is True else {3} if primary is False else {2, 3}
    classes = set(real_classes)
    gaps: list = []
    if required[0] == UNKNOWN:
        classes.add(1)
        gaps += required[1]
    if kind is None:
        classes.add(1)
        gaps.append((item["id"], "collateral.kind"))
    if primary is None and len(real_classes) > 1:
        gaps.append((item["id"], "collateral.primary_security"))
    return classes, gaps


def _by_class(case: dict[str, Any], items: list, required: Verdict, reads: set[int],
              test: Callable[[dict[str, Any]], Verdict]) -> Verdict:
    """A rule that reads the items of some property classes. An item of another class does not count."""
    if not items:
        return _unknown(None, "collateral")
    verdicts: list[Verdict] = []
    for item in items:
        classes, gaps = _classes(case, item, required)
        if not classes & reads:
            verdicts.append((NA, []))
            continue
        verdict = test(item)
        # A recorded failure stays a failure when the class is not known. Else the class is a missing fact.
        if classes <= reads or verdict[0] == FAIL:
            verdicts.append(verdict)
        else:
            verdicts.append((UNKNOWN, gaps + (verdict[1] if verdict[0] == UNKNOWN else [])))
    return _combine(verdicts)


def _interest(case: dict[str, Any], items: list, required: Verdict) -> Verdict:
    """Class 1 (614.4255(a)(1)) and class 2 (614.4255(c)). Class 3 has no interest ban."""
    def test(item: dict[str, Any]) -> Verdict:
        if _absent(item):
            return _unknown(item["id"], "evaluator.interest_in_loan_or_property")
        return _check(item["id"], ("evaluator.interest_in_loan_or_property",
                                   _no(_evaluator(item).get("interest_in_loan_or_property"))))

    return _by_class(case, items, required, {1, 2}, test)


def _director(case: dict[str, Any], items: list, required: Verdict) -> Verdict:
    """Class 1 only (614.4255(a)(2)-(3)). For class 2, CEV-APPRAISER-INDEPENDENCE decides."""
    def test(item: dict[str, Any]) -> Verdict:
        director, part = _evaluator(item).get("is_director"), _evaluator(item).get("part_in_credit_decision")
        if _absent(item):
            return _unknown(item["id"], "evaluator.is_director")
        if director is False or part is False:
            return PASS, []
        if director and part:
            return FAIL, [(item["id"], "evaluator.is_director"), (item["id"], "evaluator.part_in_credit_decision")]
        return _unknown(item["id"], *(f"evaluator.{n}" for n, v in (("is_director", director), ("part_in_credit_decision", part))
                                      if v is None))

    return _by_class(case, items, required, {1}, test)


def _officer(case: dict[str, Any], items: list, required: Verdict) -> Verdict:
    """Class 1 only (614.4255(a) and (b)). 614.4255(b) is no exception to 614.4255(c)."""
    if not items:
        return _unknown(None, "collateral")
    both, gaps, class_gaps = False, [], []
    for item in items:
        classes, unsettled = _classes(case, item, required)
        if 1 not in classes:
            continue
        officer, part = _evaluator(item).get("is_officer_or_employee"), _evaluator(item).get("part_in_credit_decision")
        if not _absent(item) and (officer is False or part is False):
            continue
        if not _absent(item) and officer and part:
            both = True
            if classes != {1}:
                class_gaps += unsettled
            continue
        gaps += [(item["id"], f"evaluator.{n}") for n, v in (("is_officer_or_employee", officer), ("part_in_credit_decision", part))
                 if v is None or _absent(item)]
        if classes != {1}:
            gaps += unsettled
    if both:
        permitted = case.get("internal_controls_require_prior_approval_or_post_review")
        verdict = _check(None, ("internal_controls_require_prior_approval_or_post_review", permitted))
        if verdict[0] == PASS and class_gaps:
            verdict = UNKNOWN, class_gaps
        return _combine([verdict, (UNKNOWN, gaps)]) if gaps else verdict
    return (UNKNOWN, gaps) if gaps else (NA, [])


def _independence(items: list, required: Verdict) -> Verdict:
    if required[0] == NA:
        return NA, []

    def test(item: dict[str, Any]) -> Verdict:
        primary = item.get("primary_security")
        if primary is False:
            return NA, []
        # The rule is known to apply only when the appraisal is needed and the item is the primary security.
        known = required[0] != UNKNOWN and primary is True
        evaluator = _evaluator(item)
        interest = _no(evaluator.get("interest_in_loan_or_property"))
        if _absent(item):
            verdict: Verdict = FAIL, [(item["id"], "evaluation_in_file")]
        else:
            # A recorded part in the credit decision is engagement in the credit decision process (614.4255(c)).
            verdict = _check(item["id"], ("collateral.primary_security", primary),
                             ("evaluator.qualified_real_estate_appraiser", evaluator.get("qualified_real_estate_appraiser")),
                             ("evaluator.interest_in_loan_or_property", interest),
                             ("evaluator.in_marketing_lending_collection_or_credit",
                              _no(evaluator.get("in_marketing_lending_collection_or_credit"))),
                             ("evaluator.part_in_credit_decision", _no(evaluator.get("part_in_credit_decision"))))
        # A recorded interest is barred by 614.4255(a)(1) or (c) for the primary security.
        if verdict[0] != FAIL or known or (interest is False and primary is True):
            return verdict
        gaps = [(item["id"], "collateral.primary_security")] if primary is None else []
        return UNKNOWN, gaps + (required[1] if required[0] == UNKNOWN else [])

    return _of_kind(items, ("real",), test)


def _fee_appraiser(item: dict[str, Any]) -> Verdict:
    if _absent(item):
        return _unknown(item["id"], "evaluator.fee_appraiser")
    evaluator = _evaluator(item)
    fee, party = evaluator.get("fee_appraiser"), evaluator.get("engaged_by")
    if fee is False:
        return NA, []
    if party in _OWN_ENGAGEMENT:
        permitted: bool | None = True
    elif party in _OTHER_ENGAGEMENT:
        kind, form = item.get("kind"), _evaluation(item).get("kind")
        permitted = False if kind not in (None, "real") or form not in (None, "appraisal") else True if kind and form else None
    else:
        permitted = None if party is None else False
    conditions = [("evaluator.engaged_by", permitted),
                  ("evaluator.interest_in_loan_or_property", _no(evaluator.get("interest_in_loan_or_property")))]
    if fee is None:
        conditions.append(("evaluator.fee_appraiser", None))
    return _check(item["id"], *conditions)


def _purchase_role(case: dict[str, Any], items: list) -> Verdict:
    kind = case.get("transaction_type")
    if kind is None:
        return _unknown(None, "transaction_type")
    if kind != "loan_purchase":
        return NA, []

    def test(item: dict[str, Any]) -> Verdict:
        evaluator, form = _evaluator(item), _evaluation(item).get("kind")
        employee, took_part = evaluator.get("is_officer_or_employee"), evaluator.get("participated_in_purchase_decision")
        credential = evaluator.get("credential")
        if (_absent(item) or item.get("kind") in ("personal", "intangible") or took_part is False or employee is False
                or form in ("valuation", "not_identified") or credential == "none"):
            return PASS, []
        if took_part and employee and form == "appraisal" and credential and item.get("kind") == "real":
            return FAIL, [(item["id"], "evaluator.participated_in_purchase_decision")]
        return _unknown(item["id"], *(name for name, value in (
            ("collateral.kind", item.get("kind")), ("evaluation.kind", form), ("evaluator.credential", credential),
            ("evaluator.is_officer_or_employee", employee),
            ("evaluator.participated_in_purchase_decision", took_part)) if value is None))

    return _each(items, test)


# --- Record ---------------------------------------------------------------------------------------------------------

# For each rule: what the record holds that the rule reads, and what the record lacks when the rule does not apply.
_WHAT = {
    "CEV-COVERAGE": ("lender and property facts", "the lender or the property is outside the rule"),
    "CEV-APPRAISAL-REQUIRED": ("transaction value", "no real property in the collateral"),
    "CEV-EXCEPTION-DOCUMENTED": ("exception justification", "no real property item needs a documented exception"),
    "CEV-APPRAISER-LICENSED": ("appraiser credential", "no appraisal is required"),
    "CEV-APPRAISER-CERTIFIED": ("appraiser credential", "no appraisal is required"),
    "CEV-APPRAISER-INTERSTATE": ("appraiser credential state", "each appraiser holds a credential of the property State"),
    "CEV-EVALUATION-WRITTEN": ("evaluation", "no collateral item"),
    "CEV-EVALUATOR-QUALIFIED": ("evaluator qualification", "no collateral item"),
    "CEV-MARKET-VALUE": ("basis of value", "no collateral item"),
    "CEV-REPORT-DESCRIPTION": ("report description", "no collateral item"),
    "CEV-REPORT-ANALYSIS": ("report analysis", "no collateral item"),
    "CEV-CERTIFICATION": ("report certification", "no collateral item"),
    "CEV-REAL-APPROACHES": ("approaches to value", "no real property item"),
    "CEV-REAL-INCOME-CAPACITY": ("income capacity analysis", "no real property item needs one"),
    "CEV-REAL-INFLUENCES": ("influences and highest and best use", "no real property item"),
    "CEV-PERSONAL-CONTENT": ("personal property content", "no personal property item"),
    "CEV-INTANGIBLE-CONTENT": ("intangible property content", "no intangible property item"),
    "CEV-PERSONAL-APPRAISAL": ("personal or intangible appraisal", "no such appraisal is necessary"),
    "CEV-EVALUATOR-INTEREST": ("evaluator interest facts", "no item of a class that the rule reads"),
    "CEV-DIRECTOR-ROLE": ("director role facts", "no item of a class that the rule reads"),
    "CEV-OFFICER-ROLE": ("officer role facts", "no officer or employee has both roles"),
    "CEV-APPRAISER-INDEPENDENCE": ("appraiser independence facts", "no primary security needs an appraisal"),
    "CEV-FEE-APPRAISER-ENGAGEMENT": ("fee appraiser engagement", "no fee appraiser"),
    "CEV-PURCHASE-APPRAISER-ROLE": ("purchase decision role", "the transaction is not a loan purchase"),
}
# A message for a failed rule that names the item. {items} is the list of item IDs.
_FAILED = {
    "CEV-EVALUATOR-INTEREST": "The record shows an interest in the loan or the property for the evaluator of {items}.",
    "CEV-DIRECTOR-ROLE": "The evaluator of {items} is a director who took part in the credit decision.",
    "CEV-OFFICER-ROLE": "An officer or employee evaluated and took part in the credit decision; no prior approval or post-review is recorded.",
    "CEV-PURCHASE-APPRAISER-ROLE": "An employee who appraised {items} took part in the loan purchase decision.",
}


def _amount(value: Any) -> str:
    return f"{Decimal(str(value)):,}"


def _clip(lead: str, details: list[tuple[Any, str]], tail: str = "") -> str:
    """The lead, then as many conditions as fit in 25 words. A condition names its item."""
    entries = list(dict.fromkeys(f"{name} (item {item_id})" if item_id is not None else name for item_id, name in details))
    shown = len(entries)
    while shown:
        text = f"{lead} {', '.join(entries[:shown])}{' and %d more' % (len(entries) - shown) if shown < len(entries) else ''}.{tail}"
        if len(text.split()) <= 25:
            return text
        shown -= 1
    return f"{lead} {len(entries)} conditions.{tail}"


def _say(rule_id: str, outcome: str, details: list[tuple[Any, str]], value: Decimal | None, limits: dict | None,
         met: list[str]) -> str:
    """The message of a rule result: what the record shows, with the item, the failed condition and the amounts."""
    what, none = _WHAT[rule_id]
    if outcome == UNKNOWN:
        return _clip("Not recorded:", details or [(None, what)])
    items = ", ".join(dict.fromkeys(str(i) for i, _ in details if i is not None))
    if outcome == FAIL:
        if rule_id == "CEV-APPRAISER-CERTIFIED" and value is not None and limits:
            return _clip(f"Transaction value {_amount(value)} is above {_amount(limits['certified_appraiser_threshold'])}; not met:", details)
        if rule_id in _FAILED and items:
            return _FAILED[rule_id].format(items=items)
        return _clip("Condition not met:", details)
    if rule_id == "CEV-COVERAGE":
        return ("The lender is a System institution and takes the property as security or leases it."
                if outcome == "applies" else "The lender is not a System institution, or no property is taken as security or leased.")
    if rule_id == "CEV-APPRAISAL-REQUIRED":
        amounts = ""
        if value is not None and limits:
            amounts = f"transaction value {_amount(value)}, threshold {_amount(limits['appraisal_threshold'])}"
        if outcome == "applies":
            return f"The real estate-related financial transaction has {amounts} and meets no exception."
        if met:
            return f"Exception met: {', '.join(met)}; {amounts}." if amounts else f"Exception met: {', '.join(met)}."
        return "The collateral has no real property, so the transaction is not real estate-related."
    if rule_id == "CEV-APPRAISER-CERTIFIED" and value is not None and limits:
        limit = _amount(limits["certified_appraiser_threshold"])
        if outcome == NA and value <= limits["certified_appraiser_threshold"]:
            return f"Transaction value {_amount(value)} is not above {limit}."
        if outcome == PASS:
            return f"Transaction value {_amount(value)} is above {limit}; each appraiser read is State certified."
    if rule_id == "CEV-REAL-INCOME-CAPACITY" and outcome == NA and value is not None and limits \
            and value <= limits["income_capacity_threshold"]:
        return f"Transaction value {_amount(value)} is not above {_amount(limits['income_capacity_threshold'])}."
    if outcome == PASS:
        return f"The recorded {what} meets the condition for each item read."
    return f"The rule reads nothing in this record: {none}."



def evaluate_cev(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical collateral evaluation case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("CEV input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical CEV input")
    items = case.get("collateral") or []
    if len({i["id"] for i in items}) != len(items):
        raise EvaluatorValidationError("Each collateral item needs a different id")
    when = as_date(case["transaction_date"], "transaction_date")
    base = base_record("cev", EVALUATOR_VERSION, pack, case, when)
    limits = threshold_record(pack.files["thresholds"], when)
    base["threshold_record"] = limits
    base["facts_used"] += [{"field": k, "value": v} for k, v in case.items() if k not in ("case_id", "evidence")]
    value = Decimal(str(case["transaction_value"])) if "transaction_value" in case else None
    if case.get("transaction_type") == "lease":
        # 614.4240(u)(2): the value of a lease is the market value of the property interest, which the case does not
        # carry. The recorded amount is never tested against a threshold.
        value = None
    missing, rules = base["missing_facts"], base["rule_results"]
    met: list[str] = []

    def add(rule_id: str, verdict: Verdict) -> None:
        outcome, details = verdict
        rules.append(rule(rule_id, outcome, "regulatory", _say(rule_id, outcome, details, value, limits, met)))
        if outcome == UNKNOWN:
            for item_id, name in details:
                entry = {"field": name, "reason": f"needed for {rule_id}"}
                if item_id is not None:
                    entry["subject_id"] = item_id
                # One entry for each unrecorded fact. Its reason names each rule that needs it.
                found = next((m for m in missing if m["field"] == name and m.get("subject_id") == item_id), None)
                if found is None:
                    missing.append(entry)
                elif rule_id not in found["reason"]:
                    found["reason"] += f", {rule_id}"

    def done(classification: str, compliance: str, exceptions: list[str], required: str | None) -> dict[str, Any]:
        base["cev_evaluation"] = {"appraisal_required": required, "exceptions_met": exceptions}
        status = "Unable To Determine" if classification == "Unable To Determine" else "Determined"
        finalize(base, classification, status, compliance)
        validate_instance(base, pack.decision_schema, "CEV decision record")
        return base

    coverage = _coverage(case)
    add("CEV-COVERAGE", coverage)
    if coverage[0] == NA:
        return done("Not Covered", "Not Applicable", [], None)

    met = _exceptions(case, items, value, limits)  # The closure of `add` reads this name.
    required = _appraisal_required(items, value, limits, met)
    add("CEV-APPRAISAL-REQUIRED", required)
    add("CEV-EXCEPTION-DOCUMENTED", _exception_documented(case, items, required, met))
    needed = _not_exempt(case, items, required)
    add("CEV-APPRAISER-LICENSED", _appraiser(needed, required, _APPRAISER))
    add("CEV-APPRAISER-CERTIFIED", _certified(needed, required, value, limits))
    add("CEV-APPRAISER-INTERSTATE", _interstate(case, needed, required))
    add("CEV-EVALUATION-WRITTEN", _each(items, _written))
    add("CEV-EVALUATOR-QUALIFIED", _each(items, _qualified))
    add("CEV-MARKET-VALUE", _each(items, _market_value))
    add("CEV-REPORT-DESCRIPTION", _each(items, _description))
    add("CEV-REPORT-ANALYSIS", _each(items, _analysis))
    add("CEV-CERTIFICATION", _each(items, _certification))
    add("CEV-REAL-APPROACHES", _of_kind(items, ("real",), _approaches))
    add("CEV-REAL-INCOME-CAPACITY", _of_kind(items, ("real",), lambda item: _income_capacity(item, value, limits)))
    add("CEV-REAL-INFLUENCES", _of_kind(items, ("real",), _content(
        ("nonagricultural_influences_identified", "highest_best_use_reasoning"))))
    add("CEV-PERSONAL-CONTENT", _of_kind(items, ("personal",), _personal_content))
    add("CEV-INTANGIBLE-CONTENT", _of_kind(items, ("intangible",), _content(
        ("documents_reviewed_and_described", "marketability_with_terms"))))
    add("CEV-PERSONAL-APPRAISAL", _of_kind(items, ("personal", "intangible"), _personal_appraisal))
    add("CEV-EVALUATOR-INTEREST", _interest(case, items, required))
    add("CEV-DIRECTOR-ROLE", _director(case, items, required))
    add("CEV-OFFICER-ROLE", _officer(case, items, required))
    add("CEV-APPRAISER-INDEPENDENCE", _independence(needed, required))
    add("CEV-FEE-APPRAISER-ENGAGEMENT", _each(items, _fee_appraiser))
    add("CEV-PURCHASE-APPRAISER-ROLE", _purchase_role(case, items))

    outcomes = {r["outcome"] for r in rules}
    if coverage[0] == UNKNOWN:
        # Suite convention S-1: a recorded failure with coverage not determined is a Potential Issue.
        return done("Unable To Determine", "Potential Issue" if FAIL in outcomes else "Unable To Determine", met, required[0])
    compliance = "Non-Compliant" if FAIL in outcomes else "Potential Issue" if UNKNOWN in outcomes else "Compliant"
    return done("Covered", compliance, met, required[0])
