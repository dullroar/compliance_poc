"""Deterministic HMDA (Regulation C, 12 CFR part 1003) evaluator.

It follows the regime specification `specs/regimes/hmda.md`. Each rule ID is a requirement ID of that file.

Decides, from supplied facts only:
  * coverage: institution, excluded transactions (1003.3(c)), agricultural / business-purpose
    exclusions, and the origination-volume thresholds;
  * for covered transactions: action-taken validity and chronology (1003.4(a)(8)), the rate spread
    recomputed as APR - APOR (1003.4(a)(12)), partial-exemption eligibility (1003.3(d)), and ALL 38 LAR
    items of 1003.4(a), each with its own applicability, presence and value checks (see lar.py).
Judgment calls (primary agricultural / business purpose) are input facts: "undetermined" yields
Potentially Covered, never a guess.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from compliance_common.authority import attach
from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, validate_instance

from .lar import evaluate_items, partial_exemption_status

EVALUATOR_VERSION = "0.3.9"
PACK_DIR = Path(__file__).resolve().parent / "pack"
RATE_SPREAD_ACTIONS = {"originated", "approved_not_accepted", "preapproval_approved_not_accepted"}
# 1003.3(c)(4), (5), (6) and (8) exclude a purchase; (c)(1) excludes a loan that was originated or purchased.
_EXCLUSION_ACTIONS = {
    "fiduciary_capacity": ("originated", "purchased"),
    "pool_interest_purchase": ("purchased",), "servicing_rights_purchase": ("purchased",),
    "merger_acquisition_purchase": ("purchased",), "partial_interest_purchase": ("purchased",),
}
_EXCLUSION_CITES = {
    "fiduciary_capacity": "1003.3(c)(1)", "unimproved_land": "1003.3(c)(2)", "temporary_financing": "1003.3(c)(3)",
    "pool_interest_purchase": "1003.3(c)(4)", "servicing_rights_purchase": "1003.3(c)(5)",
    "merger_acquisition_purchase": "1003.3(c)(6)", "partial_interest_purchase": "1003.3(c)(8)",
    "ny_supplemental_consolidation": "1003.3(c)(13)",
}
# The fact that each exclusion flag records. The message of a rule states this fact; the rule ID and the catalog point to the paragraph.
_EXCLUSION_FACTS = {
    "fiduciary_capacity": "the institution acted in a fiduciary capacity",
    "unimproved_land": "the loan is secured by unimproved land",
    "temporary_financing": "the loan is temporary financing",
    "pool_interest_purchase": "the institution purchased an interest in a pool of loans",
    "servicing_rights_purchase": "the institution purchased servicing rights",
    "merger_acquisition_purchase": "the loan was purchased in a merger or acquisition",
    "partial_interest_purchase": "the institution purchased a partial interest in a loan",
    "ny_supplemental_consolidation": "the transaction is a New York supplemental consolidation",
}


def _pack() -> Pack:
    return load_pack("hmda", PACK_DIR, ("thresholds", "lar_items", "appendix_b", "authorities"))


def validate_hmda_rule_pack() -> None:
    _pack()


def validate_hmda_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "HMDA decision record")


def _not_covered(missing: list) -> str:
    """An exclusion decides, so no HMDA-COVERAGE result holds the text of the other exclusions: the open facts cite no paragraph."""
    for item in missing:
        item["reason"] = "not recorded; another exclusion already removes the transaction"
    return "Not Covered"


def _coverage(case: dict[str, Any], t: dict[str, Any], rules: list, facts: list, missing: list) -> str:
    """Return 'Covered', 'Not Covered', 'Potentially Covered' or 'Unable To Determine'."""
    facts.append({"field": "financial_institution", "value": case["financial_institution"]})
    if not case["financial_institution"]:
        rules.append(rule("HMDA-INSTITUTION", "does_not_apply", "regulatory", "The case records that the institution is not a financial institution, or is exempt."))
        return "Not Covered"
    rules.append(rule("HMDA-INSTITUTION", "applies", "regulatory", "The case records that the institution is a financial institution."))

    structure = case["credit_structure"]
    if not case["secured_by_dwelling"]:
        rules.append(rule("HMDA-DWELLING", "does_not_apply", "regulatory", "The case records that the loan is not secured by a lien on a dwelling."))
        return "Not Covered"
    rules.append(rule("HMDA-DWELLING", "applies", "regulatory", "The case records that the loan is secured by a lien on a dwelling."))

    unknown, excluded, review = False, False, False
    flags = case.get("exclusions") or {}
    for key, cite in _EXCLUSION_CITES.items():
        value = flags.get(key)
        if value is None:
            # HMDA-COVERAGE holds no authority for 1003.3(c)(3), so its reason names the exclusion and cites no paragraph.
            what = "the temporary financing exclusion" if key == "temporary_financing" else f"excluded transaction {cite}"
            missing.append({"field": f"exclusions.{key}", "reason": f"needed to test {what}"})
            unknown = True
        elif value:
            rule_id = f"HMDA-EXCL-{key.upper().replace('_', '-')}"
            fact = _EXCLUSION_FACTS[key]
            outcome, message = "applies", f"The case records that {fact}."
            if key == "ny_supplemental_consolidation":
                same_year = flags.get("ny_consolidation_same_year")
                if same_year is None:
                    missing.append({"field": "exclusions.ny_consolidation_same_year", "reason": f"needed to test excluded transaction {cite}"})
                    unknown = True
                    outcome, message = "unable_to_determine", "The case does not record the year of the final action on the New York consolidation."
                elif not same_year:
                    outcome, message = "does_not_apply", "The case records that the final action on the consolidation is not in the same calendar year."
            elif case["action_taken"] not in _EXCLUSION_ACTIONS.get(key, (case["action_taken"],)):
                if key == "fiduciary_capacity":
                    outcome, message = "review_required", (
                        f"The case records fiduciary capacity and the action {case['action_taken']}; a reviewer judges whether the exclusion reaches the request, "
                        "or only a loan originated or purchased.")
                    review = True
                else:
                    outcome, message = "does_not_apply", f"The case records that {fact} and the action {case['action_taken']}, which this exclusion does not reach."
            rules.append(rule(rule_id, outcome, "regulatory", message))
            excluded = excluded or outcome == "applies"
    amount = Decimal(str(case["amount"]))
    if amount < t["minimum_amount"]:
        rules.append(rule("HMDA-EXCL-AMOUNT", "applies", "regulatory", f"The case records a total dollar amount of {amount}, less than {t['minimum_amount']}.", value=str(amount), threshold=str(t["minimum_amount"]), operator="lt"))
        excluded = True
    if excluded:
        return _not_covered(missing)

    purpose, agri, business = case.get("loan_purpose"), case.get("agricultural_purpose"), case.get("business_commercial_purpose")
    prop = case.get("dwelling_on_agricultural_property")
    if agri is None:
        missing.append({"field": "agricultural_purpose", "reason": "needed to test the use-of-funds prong of the agricultural-purpose exclusion (1003.3(c)(9), comment 3(c)(9)-1)"})
        unknown = True
    if prop is None:
        missing.append({"field": "dwelling_on_agricultural_property", "reason": "needed to test the property prong of the agricultural-purpose exclusion (1003.3(c)(9), comment 3(c)(9)-1)"})
        unknown = True
    # The business purpose does not change coverage for a home purchase, home improvement or refinancing (1003.3(c)(10)).
    home_loan = purpose in t["business_purpose_covered_purposes"]
    if business is None and not home_loan:
        missing.append({"field": "business_commercial_purpose", "reason": "needed to test the business-purpose exclusion (1003.3(c)(10))"})
        unknown = True
    if agri == "primarily" or prop == "yes":
        prong = "the funds are used primarily for agricultural purposes" if agri == "primarily" else "the loan is secured by a dwelling on real property used primarily for agricultural purposes"
        rules.append(rule("HMDA-EXCL-AGRICULTURAL", "applies", "regulatory", f"The case records that {prong}."))
        return _not_covered(missing)
    if business == "primarily":
        if home_loan:
            rules.append(rule("HMDA-EXCL-BUSINESS", "does_not_apply", "regulatory", f"The case records a primarily business or commercial purpose and the loan purpose {purpose}."))
        elif purpose is None:
            missing.append({"field": "loan_purpose", "reason": "needed because a business-purpose loan is covered only if home purchase, home improvement or refinancing"})
            unknown = True
        else:
            rules.append(rule("HMDA-EXCL-BUSINESS", "applies", "regulatory", f"The case records a primarily business or commercial purpose and the loan purpose {purpose}, not a home purchase, home improvement or refinancing."))
            return _not_covered(missing)
    vol = case.get("prior_year_originations") or {}
    limit = t["closed_end_minimum_originations"] if structure == "closed_end" else t["open_end_minimum_originations"]
    counts = vol.get(structure)
    cite = "1003.3(c)(11)" if structure == "closed_end" else "1003.3(c)(12)"
    if counts is None:
        missing.append({"field": f"prior_year_originations.{structure}", "reason": f"needed to test the volume exclusion {cite}"})
        unknown = True
    elif min(counts) < limit:
        rules.append(rule("HMDA-EXCL-VOLUME", "applies", "regulatory", f"The case records {min(counts)} {structure.replace('_', '-')} originations in one of the two preceding calendar years, fewer than {limit}.", value=min(counts), threshold=limit, operator="lt"))
        return _not_covered(missing)
    if unknown:
        rules.append(rule("HMDA-COVERAGE", "unable_to_determine", "regulatory", "The case does not record the facts that settle coverage; the missing facts list them."))
        return "Unable To Determine"
    if review or "undetermined" in (agri, prop) or (business == "undetermined" and not home_loan):
        rules.append(rule("HMDA-COVERAGE", "review_required", "regulatory", "The case leaves a coverage question for review: a fiduciary request, or an undetermined agricultural or business purpose."))
        return "Potentially Covered"
    rules.append(rule("HMDA-COVERAGE", "applies", "regulatory", "The case records no fact that excludes the transaction."))
    return "Covered"


def _reporting(case: dict[str, Any], pack: Pack, rules: list, facts: list, missing: list, ev: dict) -> None:
    t, action = pack.files["thresholds"], case["action_taken"]
    # Action taken and chronology (1003.4(a)(8))
    facts.append({"field": "action_taken", "value": action})
    action_date = as_date(case["action_taken_date"], "action_taken_date")
    app_raw = case.get("application_date")
    if action == "purchased":
        rules.append(rule("HMDA-ACTION", "satisfied", "regulatory", f"The case records a purchased loan with the action taken date {action_date}."))
    elif app_raw is None:
        missing.append({"field": "application_date", "reason": "required to validate the action chronology (1003.4(a)(1)(ii))"})
        rules.append(rule("HMDA-ACTION", "unable_to_determine", "regulatory", "The case does not record the application date."))
    else:
        app = as_date(app_raw, "application_date")
        facts.append({"field": "application_date", "value": app_raw})
        ok = action_date >= app
        rules.append(rule("HMDA-ACTION", "satisfied" if ok else "not_satisfied", "regulatory",
                          f"The action {action} is dated {action_date}, {'on or after' if ok else 'before'} the application date {app}."))
    # Rate spread (1003.4(a)(12)): APR - APOR, only for originated / approved-not-accepted loans subject to Regulation Z
    # Each fact that decides whether the item exists must be recorded; a fact that is not recorded leaves the item open.
    reg_z, assumption, reverse = case.get("subject_to_reg_z"), case.get("assumption"), case.get("reverse_mortgage")
    conflict = case.get("business_commercial_purpose") == "primarily" and reg_z is True
    absent = [name for name, value in (("subject_to_reg_z", reg_z), ("assumption", assumption), ("reverse_mortgage", reverse)) if value is None]
    if action not in RATE_SPREAD_ACTIONS or reg_z is False or assumption is True or reverse is True:
        applicable = False
    elif conflict or absent:
        applicable = None
    else:
        applicable = True
    reported = case.get("reported_rate_spread")
    exemption, exemption_note, exemption_missing = partial_exemption_status(case, pack.files["lar_items"])
    exempt = exemption == "satisfied"
    if applicable is None:
        if conflict:
            rules.append(rule("HMDA-RATE-SPREAD", "unable_to_determine", "regulatory",
                              "The case records a primarily business or commercial purpose and also records that the loan is subject to Regulation Z."))
            missing.extend({"field": name, "reason": "conflicts with business_commercial_purpose; needed to decide if the rate spread exists (1003.4(a)(12))"} for name in ("subject_to_reg_z", "business_commercial_purpose"))
        else:
            rules.append(rule("HMDA-RATE-SPREAD", "unable_to_determine", "regulatory",
                              f"The case does not record the facts that decide whether a rate spread exists: {', '.join(absent)}."))
            missing.extend({"field": name, "reason": "needed to decide if the rate spread exists (1003.4(a)(12))"} for name in absent)
    elif applicable and exempt and reported is None:
        rules.append(rule("HMDA-RATE-SPREAD", "does_not_apply", "regulatory", "The case records a valid partial exemption and no reported rate spread."))
    elif not applicable:
        ok = reported is None
        rules.append(rule("HMDA-RATE-SPREAD", "does_not_apply" if ok else "not_satisfied", "regulatory",
                          "The case records an action or transaction type with no rate spread, and none is reported." if ok else
                          f"The case reports a rate spread of {reported} for an action or transaction type with no rate spread."))
    elif case.get("apr") is None or case.get("apor") is None:
        missing.append({"field": "apr/apor", "reason": "APR and the APOR (with apor_reference) are needed to compute the rate spread (1003.4(a)(12))"})
        rules.append(rule("HMDA-RATE-SPREAD", "unable_to_determine", "regulatory", "The case does not record the APR or the APOR."))
    else:
        difference = Decimal(str(case["apr"])) - Decimal(str(case["apor"]))
        shown = difference.quantize(Decimal("0.001"))
        computed = shown if shown == difference else difference        # no rounding: the values must be equal
        ev["rate_spread_computed"], ev["apor_reference"] = str(computed), case.get("apor_reference")
        facts.extend([{"field": "apr", "value": case["apr"]}, {"field": "apor", "value": case["apor"]}])
        if reported is None:
            missing.append({"field": "reported_rate_spread", "reason": "the LAR rate spread is not supplied; computed value shown"})
            rules.append(rule("HMDA-RATE-SPREAD", "unable_to_determine", "regulatory", f"The case reports no rate spread; APR minus APOR is {computed}."))
        else:
            ok = Decimal(str(reported)) == difference
            rules.append(rule("HMDA-RATE-SPREAD", "satisfied" if ok else "not_satisfied", "regulatory",
                              f"The reported rate spread {reported} {'equals' if ok else 'differs from'} APR minus APOR, {computed}.",
                              value=str(reported), threshold=str(computed), operator="eq"))
    # The 38 LAR items of 1003.4(a)
    rs_rule = next(r for r in rules if r["rule_id"] == "HMDA-RATE-SPREAD")
    action_rule = next(r for r in rules if r["rule_id"] == "HMDA-ACTION")
    max_reasons = t["max_denial_reasons"]
    items = evaluate_items(case, pack.files["lar_items"], pack.files["appendix_b"], action=action_rule, rate_spread=rs_rule,
                           exempt=exempt, max_denial_reasons=max_reasons)
    if exemption is not None:
        text = {"satisfied": "The case records a valid partial exemption for the optional data items.",
                "not_satisfied": f"The case claims a partial exemption that is not valid: {exemption_note}.",
                "unable_to_determine": "The case claims a partial exemption and does not record a fact that the exemption needs."}
        rules.append(rule("HMDA-PARTIAL-EXEMPTION", exemption, "regulatory", text[exemption]))
        missing.extend({"field": field, "reason": "needed to check the claimed partial exemption (1003.3(d))"} for field in exemption_missing)
    names = {m["number"]: m for m in pack.files["lar_items"]["items"]}
    for item in items:
        if item.over_limit:
            rules.append(rule("HMDA-LAR-DENIAL-REASON-LIMIT", "not_satisfied", "regulatory", item.over_limit,
                              threshold=max_reasons, operator="lte"))
            if not item.message:                       # the limit is the finding, in place of HMDA-LAR-16
                continue
        if item.status in ("not_satisfied", "unable"):
            rules.append(rule(f"HMDA-LAR-{item.number:02d}", "not_satisfied" if item.status == "not_satisfied" else "unable_to_determine", "regulatory", item.message))
            for field in item.missing:
                missing.append({"field": field, "reason": f"needed for LAR item {item.number} ({names[item.number]['name']}) {names[item.number]['cite']}"})
    counts = {k: sum(1 for i in items if i.status == k) for k in ("satisfied", "not_satisfied", "unable", "not_applicable", "exempt")}
    ev["lar_items"] = {str(i.number): i.status for i in items}
    ev["lar_summary"] = counts
    aggregate = "not_satisfied" if counts["not_satisfied"] else ("unable_to_determine" if counts["unable"] else "satisfied")
    rules.append(rule("HMDA-LAR-ITEMS", aggregate, "regulatory",
                      f"The 38 LAR items give {counts['satisfied']} satisfied, {counts['not_satisfied']} not satisfied, {counts['unable']} not determined, "
                      f"{counts['not_applicable']} not applicable and {counts['exempt']} exempt."))


def evaluate_hmda(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical HMDA case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("HMDA input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical HMDA input")
    t = pack.files["thresholds"]
    as_of = as_date(case["action_taken_date"], "action_taken_date")
    base = base_record("hmda", EVALUATOR_VERSION, pack, case, as_of)
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    ev: dict[str, Any] = {}
    classification = _coverage(case, t, rules, facts, missing)
    recorded_failure = False
    if classification in ("Covered", "Potentially Covered"):    # reporting checks apply if coverage is confirmed
        _reporting(case, pack, rules, facts, missing, ev)
    elif classification == "Unable To Determine":
        # Suite convention S-1: a failure that the record shows is not hidden while coverage is open.
        # The register checks run on a copy. Only a failure adds its results to the record.
        scratch_rules, scratch_facts, scratch_missing, scratch_ev = [], [], [], {}
        _reporting(case, pack, scratch_rules, scratch_facts, scratch_missing, scratch_ev)
        if any(r["outcome"] == "not_satisfied" for r in scratch_rules):
            recorded_failure = True
            rules.extend(scratch_rules)
            facts.extend(scratch_facts)
            missing.extend(scratch_missing)
            ev.update(scratch_ev)
    outcomes = {r["outcome"] for r in rules}
    if classification == "Not Covered":
        status, result = "Determined", "Not Applicable"
    elif classification == "Potentially Covered":
        status, result = "Review Required", "Potential Issue"      # coverage must be settled first; reporting rule outcomes apply if covered
    elif classification == "Unable To Determine":
        status, result = "Unable To Determine", ("Potential Issue" if recorded_failure else "Unable To Determine")
    else:
        status = "Determined"
        result = "Non-Compliant" if "not_satisfied" in outcomes else ("Potential Issue" if "unable_to_determine" in outcomes else "Compliant")
    base["hmda_evaluation"] = ev
    attach(base, pack.files["authorities"]["rules"])
    finalize(base, classification, status, result)
    validate_instance(base, pack.decision_schema, "HMDA decision record")
    return base
