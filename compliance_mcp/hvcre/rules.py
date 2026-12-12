"""Deterministic HVCRE evaluator (FCA capital rule, 12 CFR 628.2, definition of HVCRE exposure).

It follows the regime specification `specs/regimes/hvcre.md`. Each rule ID is a requirement ID of that file.

The rules follow the pinned text of the definition:
  (1) the facility is secured by land or improved real property, primarily finances ADC, has the purpose of
      income-producing real property, and depends on future income, sales proceeds or refinancing;
  (2) exclusions: (i)(A) 1-4 family residential with the dwelling >= 50% of collateral value (not solely land
      improvements), (i)(C) agricultural land or aquatic operations (not farm construction / land development),
      (ii) acquisition or refinance of existing income-producing property with a mortgage and sufficient cash flow,
      (iii) improvements to existing income-producing property with a mortgage and sufficient cash flow,
      (iv) commercial real property projects with LTV <= the Appendix A limit AND borrower capital >= 15% of the
      "as completed" value, contributed before advances and contractually retained,
      (v) loans originated under $500,000;
  (3) loans made before 2025-01-01 are not HVCRE exposures (HVCRE-EFFECTIVE); the institution also adopts the FCA
      implementation date 2026-01-01 as policy (HVCRE-IMPLEMENTATION, `policy.yaml`). A material change after closing
      makes the loan a new exposure with the date of the change; (4)/(6) reclassified credit facilities are not, when the
      development is substantially complete and the cash flow is sufficient.
The Appendix A LTV limit comes from Table A (`thresholds.yaml`) by the loan category of the case. The capital
exclusion is Unable To Determine without a category. The evaluator does not assign capital or judge appraisals.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, validate_instance

EVALUATOR_VERSION = "0.9.0"
LIMIT_SOURCE = "Appendix A to 12 CFR part 628, Table A"
PACK_DIR = Path(__file__).resolve().parent / "pack"
DEFINITION_PARTS = (
    ("secured_by_land_or_improved_real_property", "is secured by land or improved real property (1)"),
    ("primarily_finances_adc", "primarily finances, has financed or refinances the acquisition, development or construction of real property (1)(i)"),
    ("purpose_income_producing", "has the purpose of providing financing to acquire, develop or improve the property into income-producing real property (1)(ii)"),
    ("dependent_on_future_income_or_sales", "is dependent upon future income, sales proceeds or refinancing of the property for repayment (1)(iii)"),
)
RECLASS_FACTS = ("development_substantially_complete", "property.cash_flow_sufficient_for_permanent")
EXCLUSION_FACTS = tuple(f"property.{k}" for k in (
    "one_to_four_family_residential", "dwelling_percent_of_collateral_value", "finances_only_land_improvements",
    "agricultural_or_aquatic_land", "agricultural_or_aquatic_needs", "bona_fide_farmer",
    "farm_property_construction_or_land_development", "existing_income_producing", "improvement_to_existing_income_producing",
    "secured_by_mortgage_on_property", "cash_flow_sufficient_for_permanent", "commercial_real_property_project")) + (
    "credit_facility_amount",) + tuple(f"capital.{k}" for k in (
    "loan_category", "ltv_ratio", "value_basis", "evaluation_permitted_by_614_4260c", "as_completed_value_not_available",
    "as_completed_value", "as_is_value", "contributed_before_advances", "contractually_retained_until_reclassified",
    "contributions.cash", "contributions.marketable_assets", "contributions.paid_development_expenses",
    "contributions.contributed_real_property_appraised"))
CONTRIBUTION_FORMS = ("cash", "marketable_assets", "paid_development_expenses", "contributed_real_property_appraised")


def _pack() -> Pack:
    return load_pack("hvcre", PACK_DIR, ("thresholds", "authorities", "policy"))


def validate_hvcre_rule_pack() -> None:
    _pack()


def validate_hvcre_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "HVCRE decision record")


def _conditions(values: list[tuple[str, Any, bool]], reason: str, missing: list) -> str:
    """Decide a rule from (field, recorded value, needed value). A recorded value that is not the needed one defeats
    the rule. A value that is not recorded is never taken as met."""
    if any(value is not None and bool(value) is not needed for _, value, needed in values):
        return "does_not_apply"
    unrecorded = [field for field, value, _ in values if value is None]
    missing.extend({"field": field, "reason": reason} for field in unrecorded)
    return "unable_to_determine" if unrecorded else "applies"


def _residential(prop: dict[str, Any], t: dict[str, Any], missing: list) -> dict[str, Any]:
    """Exclusion (2)(i)(A), one- to four-family residential property."""
    one4 = prop.get("one_to_four_family_residential")
    land_only = prop.get("finances_only_land_improvements")
    pct = prop.get("dwelling_percent_of_collateral_value")
    minimum = t["dwelling_minimum_percent"]
    extra: dict[str, Any] = {}
    enough = None
    if pct is not None:
        pct = Decimal(str(pct))
        enough = pct >= minimum
        extra = {"value": str(pct), "threshold": str(minimum), "operator": "gte"}
    state = _conditions([("property.one_to_four_family_residential", one4, True),
                         ("property.finances_only_land_improvements", land_only, False),
                         ("property.dwelling_percent_of_collateral_value", enough, True)],
                        "needed for exclusion (2)(i)(A): a one- to four-family residential property, the dwelling at least "
                        f"{minimum}% of total appraised collateral value, and not solely land improvements", missing)
    if state == "unable_to_determine":
        message = "The residential exclusion cannot be tested: a necessary fact is not recorded (2)(i)(A)."
    elif state == "applies":
        message = f"Dwelling is {pct}% of appraised collateral value; the exclusion needs at least {minimum}% (2)(i)(A)."
    elif one4 is False:
        message = "Not a one- to four-family residential property (2)(i)(A)."
    elif land_only:
        message = "The facility solely finances land improvements such as sewers and water pipes, which do not qualify for the residential exclusion (2)(i)(A)."
    else:
        message = f"Dwelling is {pct}% of appraised collateral value; the exclusion needs at least {minimum}% (2)(i)(A)."
    return rule("HVCRE-EXCL-RESIDENTIAL", state, "regulatory", message, **extra)


def _agricultural(prop: dict[str, Any], missing: list) -> dict[str, Any]:
    """Exclusion (2)(i)(C), agricultural land or aquatic operations."""
    land = prop.get("agricultural_or_aquatic_land")
    needs = prop.get("agricultural_or_aquatic_needs")
    farmer = prop.get("bona_fide_farmer")
    construction = prop.get("farm_property_construction_or_land_development")
    state = _conditions([("property.agricultural_or_aquatic_land", land, True),
                         ("property.agricultural_or_aquatic_needs", needs, True),
                         ("property.bona_fide_farmer", farmer, True),
                         ("property.farm_property_construction_or_land_development", construction, False)],
                        "needed for exclusion (2)(i)(C)", missing)
    if state == "unable_to_determine":
        message = "The agricultural exclusion cannot be tested: a necessary fact is not recorded (2)(i)(C)."
    elif state == "applies":
        message = ("Financing for the agricultural or aquatic needs of a bona fide farmer, rancher, or producer or harvester of aquatic "
                   "products, not farm construction or land development (2)(i)(C).")
    elif land is False:
        message = "The property is not agricultural land or real estate used as an integral part of an aquatic operation (2)(i)(C)."
    elif needs is False:
        message = "The financing is not for the agricultural and aquatic needs of the borrower (2)(i)(C)."
    elif farmer is False:
        message = "The borrower is not a bona fide farmer, rancher, or producer or harvester of aquatic products (2)(i)(C)."
    else:
        message = "The agricultural exclusion does not apply to loans for farm property construction and land development (2)(i)(C)."
    return rule("HVCRE-EXCL-AGRICULTURAL", state, "regulatory", message)


def _existing(rid: str, key: str, cite: str, label: str, prop: dict[str, Any], missing: list) -> dict[str, Any]:
    """Exclusions (2)(ii) and (2)(iii), existing income-producing property."""
    mortgage, cash = prop.get("secured_by_mortgage_on_property"), prop.get("cash_flow_sufficient_for_permanent")
    state = _conditions([(f"property.{key}", prop.get(key), True),
                         ("property.secured_by_mortgage_on_property", mortgage, True),
                         ("property.cash_flow_sufficient_for_permanent", cash, True)],
                        f"needed for exclusion {cite}: the purpose, a mortgage on the property, and cash flow sufficient under "
                        "permanent-financing underwriting criteria", missing)
    if state == "applies":
        message = f"{label.capitalize()}, secured by a mortgage on the property; cash flow is sufficient to support debt service under permanent-financing criteria {cite}."
    elif state == "unable_to_determine":
        message = f"The exclusion for {label} cannot be tested: a necessary fact is not recorded {cite}."
    elif prop.get(key) is False:
        message = f"Not {label} {cite}."
    elif mortgage is False:
        message = f"No mortgage on the property secures the facility {cite}."
    else:
        message = f"Cash flow is NOT sufficient to support debt service under permanent-financing criteria {cite}."
    return rule(rid, state, "regulatory", message)


def _capital(prop: dict[str, Any], cap: dict[str, Any], t: dict[str, Any], missing: list, ev: dict) -> dict[str, Any]:
    """Exclusion (2)(iv), commercial real property project: LTV, 15% capital, timing, retention."""
    rid = "HVCRE-EXCL-CAPITAL"
    project = prop.get("commercial_real_property_project")
    if project is False:
        return rule(rid, "does_not_apply", "regulatory", "Project exclusion (2)(iv) not met: the facility does not finance a commercial real property project.")
    unknown, failed, notes = [], [], []

    def need(field: str, reason: str) -> None:
        unknown.append({"field": field, "reason": reason})
        missing.append(unknown[-1])

    if project is None:
        need("property.commercial_real_property_project", "needed for exclusion (2)(iv)")
    ltv, category = cap.get("ltv_ratio"), cap.get("loan_category")
    limits = t["appendix_a_ltv_limits"]
    limit = limits.get(category) if isinstance(category, str) else None
    if category is not None:
        ev["loan_category"] = category
    if limit is not None:
        limit = Decimal(str(limit))
        ev["ltv_limit_used"], ev["ltv_limit_source"] = str(limit), LIMIT_SOURCE
    if category is None or limit is None:
        need("capital.loan_category", "needed to take the loan-to-value limit from Table A of Appendix A (2)(iv)(A)")
    if ltv is None:
        need("capital.ltv_ratio", "needed to test the loan-to-value limit of Appendix A (2)(iv)(A)")
    if ltv is not None and limit is not None:
        if Decimal(str(ltv)) > limit:
            failed.append(f"LTV {ltv}% exceeds the Appendix A limit {limit}% for {category} (2)(iv)(A)")
        else:
            notes.append(f"LTV {ltv}% is within the Appendix A limit {limit}% for {category}")

    value, as_is = cap.get("as_completed_value"), False
    if value is None:
        as_is_value, not_available = cap.get("as_is_value"), cap.get("as_completed_value_not_available")
        if not_available is None:
            need("capital.as_completed_value_not_available", "the as-is value is permitted only when an as-completed value is not available (2)(iv)(B)")
        elif not not_available:
            need("capital.as_completed_value", "the case records that an as-completed value is available (2)(iv)(B)")
        elif as_is_value is None:
            need("capital.as_is_value", "an as-completed value is not available, so the as-is value is needed (2)(iv)(B)")
        else:
            value, as_is = as_is_value, True
    basis, permitted = cap.get("value_basis"), cap.get("evaluation_permitted_by_614_4260c")
    if basis is None:
        need("capital.value_basis", "needed to show that the value comes from an appraisal or a permitted evaluation (2)(iv)(B)")
    elif basis == "evaluation":
        ev["value_basis"] = basis
        if permitted is None:
            need("capital.evaluation_permitted_by_614_4260c", "an evaluation in lieu of an appraisal needs the permission of 12 CFR 614.4260(c) (2)(iv)(B)")
        elif not permitted:
            failed.append("the value is an evaluation that 12 CFR 614.4260(c) does not permit in lieu of an appraisal (2)(iv)(B)")
    else:
        ev["value_basis"] = basis
    contrib = {k: v for k, v in (cap.get("contributions") or {}).items() if v is not None}
    if not contrib:
        need("capital.contributions", "needed to test the 15% borrower capital contribution (2)(iv)(B)")
    if value is not None and contrib:
        required = (Decimal(str(value)) * Decimal(str(t["minimum_capital_fraction"]))).quantize(Decimal("0.01"))
        actual = sum((Decimal(str(contrib[k])) for k in CONTRIBUTION_FORMS if contrib.get(k) is not None), Decimal(0))
        ev["capital_required"], ev["capital_contributed"] = str(required), str(actual)
        if as_is:
            notes.append("as-is value used because an as-completed value is not available")
        if actual < required:
            failed.append(f"contributed capital {actual} is below 15% of value = {required} (2)(iv)(B)")
        else:
            notes.append(f"contributed capital {actual} meets 15% of value = {required}")
    for key, text in (("contributed_before_advances", "capital was contributed before advances other than a nominal sum"),
                      ("contractually_retained_until_reclassified", "the minimum capital is contractually required to remain until reclassification")):
        if cap.get(key) is None:
            need(f"capital.{key}", "needed for exclusion (2)(iv)(C)")
        elif not cap[key]:
            failed.append(f"not true that {text} (2)(iv)(C)")
    if failed:
        return rule(rid, "does_not_apply", "regulatory", "Project exclusion (2)(iv) not met: " + "; ".join(failed) + ".")
    if unknown:
        return rule(rid, "unable_to_determine", "regulatory", "Project exclusion (2)(iv) cannot be tested: necessary facts are not recorded.")
    return rule(rid, "applies", "regulatory", "Project exclusion (2)(iv) met: " + "; ".join(notes) + ".")


def _exclusions(case: dict[str, Any], t: dict[str, Any], missing: list, ev: dict) -> list[dict[str, Any]]:
    prop, cap = case.get("property") or {}, case.get("capital") or {}
    out = [_residential(prop, t, missing), _agricultural(prop, missing)]
    out.append(_existing("HVCRE-EXCL-EXISTING-INCOME", "existing_income_producing", "(2)(ii)",
                         "acquisition or refinance of existing income-producing property", prop, missing))
    out.append(_existing("HVCRE-EXCL-EXISTING-IMPROVEMENTS", "improvement_to_existing_income_producing", "(2)(iii)",
                         "improvements to existing income-producing improved property", prop, missing))
    out.append(_capital(prop, cap, t, missing, ev))
    # (2)(v) small loans
    amount = case.get("credit_facility_amount")
    if amount is None:
        missing.append({"field": "credit_facility_amount", "reason": "needed for exclusion (2)(v)"})
        out.append(rule("HVCRE-EXCL-SMALL-LOAN", "unable_to_determine", "regulatory", "The amount originated is not recorded."))
    else:
        small = Decimal(str(amount)) < t["small_loan_limit"]
        out.append(rule("HVCRE-EXCL-SMALL-LOAN", "applies" if small else "does_not_apply", "regulatory",
                        f"Loan originated for {amount}; loans under {t['small_loan_limit']} are excluded (2)(v).",
                        value=str(amount), threshold=str(t["small_loan_limit"]), operator="lt"))
    return out


def _date_rule(rid: str, basis: str, cutoff, cite: str, loan_date, changed: Any, change, missing: list) -> dict[str, Any]:
    """HVCRE-EFFECTIVE and HVCRE-IMPLEMENTATION. The exposure date is the day of closing, or the day of a material
    change after closing, which makes the loan a new exposure. A fact that is not recorded never gives `does_not_apply`."""
    extra = {"threshold": cutoff.isoformat(), "operator": "gte"}
    if loan_date >= cutoff:
        return rule(rid, "applies", basis, f"Loan made {loan_date}, on or after {cutoff} ({cite}).", value=loan_date.isoformat(), **extra)
    if changed is False:
        return rule(rid, "does_not_apply", basis, f"Loan made {loan_date}, before {cutoff}, with no material change after closing ({cite}).",
                    value=loan_date.isoformat(), **extra)
    if changed and change is not None:
        outcome = "applies" if change >= cutoff else "does_not_apply"
        side = "on or after" if outcome == "applies" else "before"
        return rule(rid, outcome, basis, f"Loan made {loan_date}; a material change on {change} made it a new exposure, {side} {cutoff} ({cite}).",
                    value=change.isoformat(), **extra)
    for field in ("material_change_after_closing",) if changed is None else ("material_change_date",):
        missing.append({"field": field, "reason": f"the loan was made before {cutoff}; a material change after closing makes it a new exposure ({cite})"})
    return rule(rid, "unable_to_determine", basis,
                f"Loan made {loan_date}, before {cutoff}; a material change after closing is not recorded or has no date ({cite}).",
                value=loan_date.isoformat(), **extra)


def _reclass_conditions(case: dict[str, Any]) -> dict[str, Any]:
    """Paragraph (6). Decide only when the case says that the institution reclassified the facility.
    A recorded false condition gives `not_satisfied`, also when the other condition is not recorded."""
    complete = case.get("development_substantially_complete")
    cash = (case.get("property") or {}).get("cash_flow_sufficient_for_permanent")
    failed = []
    if complete is not None and not complete:
        failed.append("condition 1, substantial completion of the development or construction")
    if cash is not None and not cash:
        failed.append("condition 2, sufficient cash flow for the debt service and expenses")
    if failed:
        message = ("The institution reclassified the facility, but the record shows that "
                   + " and ".join(failed) + " is not met (definition paragraph (6)).")
        return rule("HVCRE-RECLASS-CONDITIONS", "not_satisfied", "regulatory", message)
    if complete is None or cash is None:
        return rule("HVCRE-RECLASS-CONDITIONS", "unable_to_determine", "regulatory",
                    "The institution reclassified the facility, but substantial completion or sufficient cash flow is not recorded (definition paragraph (6)).")
    return rule("HVCRE-RECLASS-CONDITIONS", "satisfied", "regulatory",
                "The institution reclassified the facility; the development is substantially complete and the cash flow is sufficient (definition paragraph (6)).")


def _reclassification(case: dict[str, Any], missing: list) -> dict[str, Any]:
    """Paragraphs (4) and (6). Decide only when the case says that the institution reclassified the facility."""
    state = _conditions([("development_substantially_complete", case.get("development_substantially_complete"), True),
                         ("property.cash_flow_sufficient_for_permanent", (case.get("property") or {}).get("cash_flow_sufficient_for_permanent"), True)],
                        "reclassification needs substantial completion and sufficient cash flow (definition paragraph (6))", missing)
    message = {
        "applies": "The institution reclassified the facility as a non-HVCRE exposure; the development is substantially complete and the cash flow is sufficient (definition paragraphs (4), (6)).",
        "does_not_apply": "The facility is not treated as reclassified: the development is not substantially complete or the cash flow is not sufficient (definition paragraph (6)).",
        "unable_to_determine": "The facility is not treated as reclassified: substantial completion or sufficient cash flow is not recorded (definition paragraph (6)).",
    }[state]
    return rule("HVCRE-RECLASSIFIED", state, "regulatory", message)


def evaluate_hvcre(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical HVCRE case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("HVCRE input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical HVCRE input")
    t = pack.files["thresholds"]
    loan_date = as_date(case["loan_date"], "loan_date")
    base = base_record("hvcre", EVALUATOR_VERSION, pack, case, loan_date)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    ev: dict[str, Any] = {}

    def record(paths: tuple[str, ...]) -> None:
        """Write each recorded fact that a rule read to `facts_used`, once."""
        listed = {f["field"] for f in facts}
        for path in paths:
            node: Any = case
            for part in path.split("."):
                node = node.get(part) if isinstance(node, dict) else None
            if node is not None and path not in listed:
                facts.append({"field": path, "value": node})
                listed.add(path)

    def done(classification: str, status: str, result: str) -> dict[str, Any]:
        base["hvcre_evaluation"] = ev
        finalize(base, classification, status, result)
        validate_instance(base, pack.decision_schema, "HVCRE decision record")
        return base

    start = as_date(t["applies_to_loans_made_on_or_after"], "applies_to_loans_made_on_or_after")
    implementation = as_date(pack.files["policy"]["implementation_date"], "implementation_date")
    changed, change_date = case.get("material_change_after_closing"), case.get("material_change_date")
    change = as_date(change_date, "material_change_date") if change_date is not None else None
    facts.append({"field": "loan_date", "value": loan_date.isoformat()})
    facts.extend({"field": key, "value": case[key]} for key in ("material_change_after_closing", "material_change_date") if case.get(key) is not None)
    effective = _date_rule("HVCRE-EFFECTIVE", "regulatory", start, "definition paragraph (3)", loan_date, changed, change, missing)
    policy = _date_rule("HVCRE-IMPLEMENTATION", "institution_policy", implementation, "the FCA implementation date", loan_date, changed, change, missing)
    rules.extend([effective, policy])
    outcomes = {effective["outcome"], policy["outcome"]}
    if "does_not_apply" in outcomes:
        return done("Non-HVCRE", "Determined", "Not Applicable")
    # A date rule that is not decided does not stop the other rules. No exclusion may then give a better result than Potential HVCRE.
    date_unknown = "unable_to_determine" in outcomes
    reclassification_unknown = False
    conditions_failed = False
    if case.get("reclassified_to_non_hvcre"):
        record(RECLASS_FACTS)
        reclassified = _reclassification(case, missing)
        conditions = _reclass_conditions(case)
        rules.extend([reclassified, conditions])
        conditions_failed = conditions["outcome"] == "not_satisfied"
        if reclassified["outcome"] == "applies":
            return done("Non-HVCRE", "Determined", "Compliant")
        reclassification_unknown = reclassified["outcome"] == "unable_to_determine"
    values = {key: case.get(key) for key, _ in DEFINITION_PARTS}
    facts.extend({"field": key, "value": value} for key, value in values.items() if value is not None)
    failed = [text for key, text in DEFINITION_PARTS if values[key] is False]
    if failed:
        definition = "does_not_apply"
        message = "The facility does not meet the HVCRE definition: it does not satisfy: " + "; ".join(failed) + "."
    else:
        unrecorded = [key for key, value in values.items() if value is None]
        missing.extend({"field": key, "reason": "needed for the HVCRE definition (1)"} for key in unrecorded)
        definition = "unable_to_determine" if unrecorded else "applies"
        message = ("The HVCRE definition cannot be tested from the facts supplied." if unrecorded
                   else "All parts of the HVCRE definition are met (1).")
    rules.append(rule("HVCRE-DEFINITION", definition, "regulatory", message))
    # Only an HVCRE exposure can be reclassified. So a facility that does not meet the definition is Non-HVCRE, also when
    # the reclassification is not decided.
    if definition == "does_not_apply":
        return done("Non-HVCRE", "Determined", "Not Applicable")
    # The exclusions of paragraph (2) do not depend on the definition, so they run when the definition is not decided.
    record(EXCLUSION_FACTS)
    exclusions = _exclusions(case, t, missing, ev)
    rules.extend(exclusions)
    states = {r["outcome"] for r in exclusions}
    if "applies" in states:
        ev["exclusions_applied"] = ", ".join(r["rule_id"].replace("HVCRE-EXCL-", "") for r in exclusions if r["outcome"] == "applies")
        return done("Non-HVCRE", "Determined", "Compliant")
    if definition == "unable_to_determine" and not reclassification_unknown:
        # A recorded failed condition is a finding, but the record does not show an HVCRE exposure (suite convention S-1).
        return done("Unable To Determine", "Unable To Determine", "Potential Issue" if conditions_failed else "Unable To Determine")
    if date_unknown and conditions_failed:
        # The record does not show an HVCRE exposure, so a failed condition is a finding, not a violation (suite convention S-1).
        return done("Potential HVCRE", "Unable To Determine", "Potential Issue")
    potential = "unable_to_determine" in states or date_unknown or (reclassification_unknown and definition != "applies")
    if potential or reclassification_unknown:
        return done("Potential HVCRE" if potential else "HVCRE", "Review Required", "Potential Issue")
    # An HVCRE exposure that the institution reclassified without both conditions of paragraph (6) is a violation.
    return done("HVCRE", "Determined", "Non-Compliant" if conditions_failed else "Compliant")
