"""Deterministic VMI / monitoring-information evaluator (Regulation B, 12 CFR 1002.13 and 1002.5).

`specs/regimes/vmi.md` says what each rule decides. The ID of a requirement is the rule ID.
Collection is required when the application is primarily for the purchase or refinancing of a 1-4 unit dwelling
that is (or will be) the applicant's principal residence and secures the credit. When it is not required, the limits
of 12 CFR 1002.5 apply. VMI-USE and VMI-FIREWALL are institution policy.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, validate_instance

EVALUATOR_VERSION = "0.8.0"
PROHIBITED_RULES = frozenset({"VMI-PROHIBITED", "VMI-INQUIRY-LIMIT", "VMI-SELF-TEST-DISCLOSURE"})
POLICY_RULES = frozenset({"VMI-USE", "VMI-FIREWALL"})
UNTESTED_RULES = POLICY_RULES | {"VMI-COVERAGE", "VMI-PERMITTED"}
PACK_DIR = Path(__file__).resolve().parent / "pack"
ITEMS = ("ethnicity", "race", "sex", "marital_status", "age")
OBSERVED = ("ethnicity", "race", "sex")
COVERAGE_FACTS = ("primarily_purchase_or_refinance", "principal_residence", "secured_by_dwelling", "dwelling_units", "applicant_natural_person")
EXCEPTION_CLAIMS = ("same_creditor_refinancing", "loan_shopping_service")
FIREWALL_KEYS = ("underwriting_access_restricted", "decision_makers_without_access", "audit_logging")
# Permissions to request ethnicity, race or sex, other than a loan that is reportable under Regulation C.
PERMISSIONS = ("self_test", "special_purpose_credit_program", "court_or_agency_requirement", "excluded_transaction_permission")


def _pack() -> Pack:
    return load_pack("vmi", PACK_DIR, ("thresholds", "authorities"))


def validate_vmi_rule_pack() -> None:
    _pack()


def validate_vmi_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "VMI decision record")


def _required(case: dict[str, Any], t: dict[str, Any], missing: list) -> bool | None:
    absent = [k for k in COVERAGE_FACTS if case.get(k) is None]
    if any(case.get(k) is False for k in COVERAGE_FACTS if k != "dwelling_units") or (case.get("dwelling_units") is not None and case["dwelling_units"] > t["max_dwelling_units"]):
        return False  # a recorded fact settles the result; an absent fact is not asked for
    for k in absent:
        missing.append({"field": k, "reason": "needed to decide whether monitoring-information collection is required (1002.13(a))"})
    return None if absent else True


def _unsecured(case: dict[str, Any]) -> bool | None:
    """Whether the application is individual unsecured credit. A dwelling that secures the credit shows that it is not."""
    recorded = case.get("individual_unsecured")
    if recorded is None and case.get("secured_by_dwelling") is True:
        return False
    return recorded


def _item_rules(case: dict[str, Any], rules: list, missing: list) -> None:
    items = (case.get("monitoring") or {}).get("items") or {}
    channel = case.get("application_channel")
    for name in ITEMS:
        label, item = name.replace("_", " "), items.get(name)
        rid = name.upper().replace("_", "-")
        if item is None:
            missing.append({"field": f"monitoring.items.{name}", "reason": f"needed to test that {label} was requested (1002.13(a)(1))"})
            rules.append(rule(f"VMI-REQUEST-{rid}", "unable_to_determine", "regulatory", f"No record of whether {label} was requested."))
            continue
        if item.get("requested") is False:
            rules.append(rule(f"VMI-REQUEST-{rid}", "not_satisfied", "regulatory", f"{label.capitalize()} was not requested; it must be requested as part of the application (1002.13(a)(1))."))
            continue
        if item.get("requested") is None:
            missing.append({"field": f"monitoring.items.{name}.requested", "reason": "request not recorded"})
            rules.append(rule(f"VMI-REQUEST-{rid}", "unable_to_determine", "regulatory", f"It is not recorded whether {label} was requested."))
            continue
        if item.get("provided") and item.get("declined"):
            missing.append({"field": f"monitoring.items.{name}.answer_or_declination", "reason": "both an answer and a declination are recorded"})
            outcome, text = "unable_to_determine", f"Both an answer and a declination are recorded for {label}."
        elif item.get("provided"):
            outcome, text = "satisfied", f"{label.capitalize()} was requested and the applicant provided it."
        elif item.get("declined"):
            if item.get("declination_noted") is True:
                outcome, text = "satisfied", f"{label.capitalize()} was requested; the applicant declined and the declination is noted on the form (1002.13(b))."
            elif item.get("declination_noted") is False:
                outcome, text = "not_satisfied", f"The applicant declined to give {label} but the declination is not noted on the form (1002.13(b))."
            else:
                missing.append({"field": f"monitoring.items.{name}.declination_noted", "reason": "needed under 1002.13(b)"})
                outcome, text = "unable_to_determine", f"It is not recorded whether the declination of {label} was noted on the form."
        elif channel in ("mail", "online"):
            outcome, text = "satisfied", f"The form asked for {label} and the applicant left it blank; for a {channel} application no special request is needed (comments 13(b)-3.ii and 13(b)-4.ii)."
        else:
            missing.append({"field": f"monitoring.items.{name}", "reason": "neither a provided value nor a declination is recorded"})
            outcome, text = "unable_to_determine", f"Neither an answer nor a declination is recorded for {label}."
        rules.append(rule(f"VMI-REQUEST-{rid}", outcome, "regulatory", text))
        if name in OBSERVED and item.get("declined"):
            noted = item.get("observation_or_surname_noted")
            if noted is True:
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "satisfied", "regulatory", f"{label.capitalize()} was noted by visual observation or surname to the extent possible (1002.13(b))."))
            elif noted is False and channel is None:
                missing.append({"field": "application_channel", "reason": "needed to decide whether the application was taken face to face (1002.13(b))"})
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "unable_to_determine", "regulatory",
                                  f"{label.capitalize()} was not noted by visual observation or surname (1002.13(b)), and the application channel is not recorded."))
            elif noted is False:
                in_person = channel in ("face_to_face", "online_video")
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "not_satisfied" if in_person else "review_required", "regulatory",
                                  f"{label.capitalize()} was not noted by visual observation or surname (1002.13(b)); " + ("required for an application taken in person, including by video (comment 13(b)-4.i)." if in_person else "a reviewer must judge whether a note by observation or surname was possible.")))
            else:
                missing.append({"field": f"monitoring.items.{name}.observation_or_surname_noted", "reason": "needed under 1002.13(b)"})
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "unable_to_determine", "regulatory", f"It is not recorded whether {label} was noted by observation or surname."))


def _disclosure_rule(case: dict[str, Any], rules: list, missing: list) -> None:
    disclosure = (case.get("monitoring") or {}).get("disclosure_given")
    if disclosure is None:
        missing.append({"field": "monitoring.disclosure_given", "reason": "needed under 1002.13(c)"})
    rules.append(rule("VMI-DISCLOSURE", "unable_to_determine" if disclosure is None else ("satisfied" if disclosure else "not_satisfied"), "regulatory",
                      "The applicant must be told the information is requested by the Federal Government to monitor compliance and that, if declined, the creditor must note it by observation or surname (1002.13(c))."))


def _application_duty_rules(case: dict[str, Any], rules: list, missing: list) -> None:
    """The written application (1002.4(c)) and the first co-applicant (1002.13(b)), when collection is required."""
    written = case.get("written_application")
    if written is None:
        missing.append({"field": "written_application", "reason": "needed under 1002.4(c)"})
        rules.append(rule("VMI-WRITTEN-APPLICATION", "unable_to_determine", "regulatory", "It is not recorded whether a written application was taken (1002.4(c))."))
    elif written:
        rules.append(rule("VMI-WRITTEN-APPLICATION", "satisfied", "regulatory", "The case records a written application (1002.4(c))."))
    else:
        rules.append(rule("VMI-WRITTEN-APPLICATION", "not_satisfied", "regulatory", "The case records that no written application was taken (1002.4(c))."))
    if case.get("co_applicant_present") is True:
        missing.append({"field": "co_applicant_monitoring", "reason": "the case holds no monitoring record for the first co-applicant (1002.13(b))"})
        rules.append(rule("VMI-CO-APPLICANT", "unable_to_determine", "regulatory", "The application has a co-applicant, and the case holds no monitoring record for the first co-applicant (1002.13(b))."))


def _not_required_rules(case: dict[str, Any], requested: set[str], rules: list, missing: list) -> None:
    """The limits of 12 CFR 1002.5 for a collection that 1002.13 does not require."""
    if "marital_status" in requested:
        unsecured = _unsecured(case)
        if unsecured is None:
            missing.append({"field": "individual_unsecured", "reason": "needed to decide whether marital status may be requested (1002.5(d)(1))"})
            rules.append(rule("VMI-PROHIBITED", "unable_to_determine", "regulatory", "Marital status was requested, and it is not recorded whether the application is for individual unsecured credit (1002.5(d)(1))."))
        elif unsecured and case.get("community_property") is None:
            missing.append({"field": "community_property", "reason": "needed to decide whether marital status may be requested (1002.5(d)(1))"})
            rules.append(rule("VMI-PROHIBITED", "unable_to_determine", "regulatory", "Marital status was requested for individual unsecured credit, and the case does not record a community property state (1002.5(d)(1))."))
        elif unsecured and case.get("community_property") is False:
            rules.append(rule("VMI-PROHIBITED", "not_satisfied", "regulatory", "Marital status was requested for individual unsecured credit, and the case records no community property state (1002.5(d)(1))."))
    if case.get("hmda_reportable") is True:
        rules.append(rule("VMI-PERMITTED", "applies", "regulatory", "The loan is recorded as reportable under Regulation C; a creditor may obtain information that a regulation requires (1002.5(a)(2))."))
        return
    if not requested.intersection(OBSERVED):
        return
    permissions = case.get("inquiry_permissions") or {}
    if any(permissions.get(k) for k in PERMISSIONS):
        outcome, text = "review_required", "Ethnicity, race or sex was requested under a recorded permission; a reviewer must confirm its conditions (1002.5(a) and (b))."
    elif case.get("hmda_reportable") is False:
        outcome, text = "not_satisfied", "Ethnicity, race or sex was requested, the loan is not reportable under Regulation C and no other permission is recorded (1002.5(b))."
    else:
        missing.append({"field": "hmda_reportable", "reason": "needed to decide whether ethnicity, race or sex may be requested (1002.5(b))"})
        outcome, text = "unable_to_determine", "Ethnicity, race or sex was requested, and it is not recorded whether the loan is reportable under Regulation C (1002.5(b))."
    rules.append(rule("VMI-INQUIRY-LIMIT", outcome, "regulatory", text))
    if permissions.get("self_test"):
        given = permissions.get("self_test_disclosure_given")
        if given is None:
            missing.append({"field": "inquiry_permissions.self_test_disclosure_given", "reason": "needed under 1002.5(b)(1)"})
            rules.append(rule("VMI-SELF-TEST-DISCLOSURE", "unable_to_determine", "regulatory", "The case records a self-test, and it does not record whether the four disclosures were given (1002.5(b)(1))."))
        elif given:
            rules.append(rule("VMI-SELF-TEST-DISCLOSURE", "satisfied", "regulatory", "The case records that the four disclosures were given when the self-test information was requested (1002.5(b)(1))."))
        else:
            rules.append(rule("VMI-SELF-TEST-DISCLOSURE", "not_satisfied", "regulatory", "The case records no disclosure for the self-test inquiry (1002.5(b)(1))."))


def _marital_terms_rule(case: dict[str, Any], rules: list, missing: list) -> None:
    valid = case["monitoring"]["items"]["marital_status"].get("terms_valid")
    if valid is None:
        missing.append({"field": "monitoring.items.marital_status.terms_valid", "reason": "needed under 1002.5(d)(1)"})
        outcome, text = "unable_to_determine", "It is not recorded whether the marital status question used only married, unmarried and separated."
    elif valid:
        outcome, text = "satisfied", "The marital status question used only the terms married, unmarried and separated."
    else:
        outcome, text = "not_satisfied", "Marital status must use only married, unmarried and separated."
    rules.append(rule("VMI-MARITAL-TERMS", outcome, "regulatory", text))


def _policy_rules(case: dict[str, Any], rules: list, missing: list) -> None:
    used = (case.get("data_use") or {}).get("used_in_underwriting")
    if used is None:
        missing.append({"field": "data_use.used_in_underwriting", "reason": "institution policy requires monitoring data to stay out of credit decisions"})
    rules.append(rule("VMI-USE", "unable_to_determine" if used is None else ("not_satisfied" if used else "satisfied"), "institution_policy",
                      "Monitoring information must not be used in the credit decision (institution policy)."))
    fw = case.get("firewall") or {}
    fw_unknown = [k for k in FIREWALL_KEYS if fw.get(k) is None]
    for k in fw_unknown:
        missing.append({"field": f"firewall.{k}", "reason": "firewall control not recorded"})
    rules.append(rule("VMI-FIREWALL", "not_satisfied" if any(fw.get(k) is False for k in FIREWALL_KEYS) else ("unable_to_determine" if fw_unknown else "satisfied"), "institution_policy",
                      "Monitoring data must be segregated from underwriting: access restricted, decision-makers without access, and access audit logging (institution policy)."))


def evaluate_vmi(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical VMI case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("VMI input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical VMI input")
    t = pack.files["thresholds"]
    base = base_record("vmi", EVALUATOR_VERSION, pack, case, as_date(case["evaluation_date"], "evaluation_date"))
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    ev: dict[str, Any] = {"application_channel": case.get("application_channel")}
    required = _required(case, t, missing)
    ev["collection_required"] = required
    facts.extend({"field": k, "value": case[k]} for k in COVERAGE_FACTS if case.get(k) is not None)

    items = (case.get("monitoring") or {}).get("items") or {}
    requested = {name for name in ITEMS if (items.get(name) or {}).get("requested") is True}
    permitted = required is False and case.get("hmda_reportable") is True
    substitute = required is True and bool(case.get("substitute_monitoring_program"))
    exception = required is True and not substitute and any(case.get(k) is True for k in EXCEPTION_CLAIMS)
    no_record = required is True and not substitute and not exception and not case.get("monitoring")

    if required is None:
        rules.append(rule("VMI-COVERAGE", "unable_to_determine", "regulatory", "Whether collection is required cannot be decided from the facts supplied."))
    elif required:
        rules.append(rule("VMI-COVERAGE", "applies", "regulatory", "Natural person, purchase or refinancing of a 1-4 unit principal-residence dwelling secured by that dwelling: the creditor must request monitoring information (1002.13(a)(1))."))
        _application_duty_rules(case, rules, missing)
        if substitute:
            rules.append(rule("VMI-SUBSTITUTE", "review_required", "regulatory", "A substitute monitoring program is claimed (1002.13(d)); a reviewer must confirm that an agency required it."))
        elif exception:
            rules.append(rule("VMI-REQUEST-EXCEPTION", "review_required", "regulatory", "An exception to the duty to request is claimed (same-creditor refinancing or loan-shopping service); a reviewer must confirm it (comments 13(a)-6 and 13(b)-5)."))
        elif no_record:
            missing.append({"field": "monitoring", "reason": "no record of the monitoring-information request"})
            rules.append(rule("VMI-REQUEST", "unable_to_determine", "regulatory", "Collection is required but no record of the request was supplied."))
        else:
            _item_rules(case, rules, missing)
            _disclosure_rule(case, rules, missing)
    else:
        rules.append(rule("VMI-COVERAGE", "does_not_apply", "regulatory", "Not a natural person, or not primarily a purchase or refinancing of a 1-4 unit principal-residence dwelling secured by that dwelling; 1002.13 does not require collection."))
        _not_required_rules(case, requested, rules, missing)
    if "marital_status" in requested and (required is True or _unsecured(case) is False or (_unsecured(case) is True and case.get("community_property") is True)):
        _marital_terms_rule(case, rules, missing)
    if required is True or permitted or requested:
        _policy_rules(case, rules, missing)

    outcomes = {r["outcome"] for r in rules}
    open_item = bool(outcomes & {"unable_to_determine", "review_required"})
    failed = {r["rule_id"] for r in rules if r["outcome"] == "not_satisfied"}
    tested = [r for r in rules if r["rule_id"] not in UNTESTED_RULES]
    if failed and required is None:
        verdict = ("Unable To Determine", "Unable To Determine", "Potential Issue")
    elif failed & PROHIBITED_RULES:
        verdict = ("Prohibited Information Request", "Determined", "Non-Compliant")
    elif failed - POLICY_RULES:
        verdict = ("VMI Collection Deficiency", "Determined", "Non-Compliant")
    elif failed:
        verdict = ("Policy Exception", "Determined", "Potential Issue")
    elif required is None:
        verdict = ("Unable To Determine", "Unable To Determine", "Unable To Determine")
    elif substitute or exception:
        verdict = ("VMI Required", "Review Required", "Potential Issue")
    elif no_record:
        verdict = ("VMI Required", "Determined", "Potential Issue")
    elif open_item:
        verdict = ("Potential Issue", "Determined", "Potential Issue")
    elif required:
        verdict = ("VMI Collected Properly", "Determined", "Compliant")
    elif permitted:
        # A permission is not a duty. With no other tested duty, no compliance is shown.
        verdict = ("VMI Permitted", "Determined", "Compliant" if tested else "Not Applicable")
    else:
        verdict = ("VMI Not Required", "Determined", "Not Applicable")

    base["vmi_evaluation"] = ev
    finalize(base, *verdict)
    validate_instance(base, pack.decision_schema, "VMI decision record")
    return base
