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

EVALUATOR_VERSION = "0.10.0"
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
        missing.append({"field": k, "reason": "needed to decide whether monitoring-information collection is required"})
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
            missing.append({"field": f"monitoring.items.{name}", "reason": f"needed to test that {label} was requested"})
            rules.append(rule(f"VMI-REQUEST-{rid}", "unable_to_determine", "regulatory", f"No record of whether {label} was requested."))
            continue
        if item.get("requested") is False:
            rules.append(rule(f"VMI-REQUEST-{rid}", "not_satisfied", "regulatory", f"The case records that {label} was not requested."))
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
                outcome, text = "satisfied", f"{label.capitalize()} was requested; the applicant declined and the declination is noted on the form."
            elif item.get("declination_noted") is False:
                outcome, text = "not_satisfied", f"The applicant declined to give {label} but the declination is not noted on the form."
            else:
                missing.append({"field": f"monitoring.items.{name}.declination_noted", "reason": "needed to test the note of the declination"})
                outcome, text = "unable_to_determine", f"It is not recorded whether the declination of {label} was noted on the form."
        elif channel in ("mail", "online"):
            outcome, text = "satisfied", f"The form asked for {label} and the applicant left it blank on a {channel} application."
        else:
            missing.append({"field": f"monitoring.items.{name}", "reason": "neither a provided value nor a declination is recorded"})
            outcome, text = "unable_to_determine", f"Neither an answer nor a declination is recorded for {label}."
        rules.append(rule(f"VMI-REQUEST-{rid}", outcome, "regulatory", text))
        if name in OBSERVED and item.get("declined"):
            noted = item.get("observation_or_surname_noted")
            if noted is True:
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "satisfied", "regulatory", f"{label.capitalize()} was noted by visual observation or surname."))
            elif noted is False and channel is None:
                missing.append({"field": "application_channel", "reason": "needed to decide whether the application was taken face to face"})
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "unable_to_determine", "regulatory",
                                  f"{label.capitalize()} was not noted by visual observation or surname, and the application channel is not recorded."))
            elif noted is False:
                in_person = channel in ("face_to_face", "online_video")
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "not_satisfied" if in_person else "review_required", "regulatory",
                                  f"{label.capitalize()} was not noted by visual observation or surname on an application taken by {channel.replace('_', ' ')}." if in_person
                                  else "A reviewer judges whether a note by observation or surname was possible."))
            else:
                missing.append({"field": f"monitoring.items.{name}.observation_or_surname_noted", "reason": "needed to test the note by observation or surname"})
                rules.append(rule(f"VMI-OBSERVATION-{rid}", "unable_to_determine", "regulatory", f"It is not recorded whether {label} was noted by observation or surname."))


def _disclosure_rule(case: dict[str, Any], rules: list, missing: list) -> None:
    disclosure = (case.get("monitoring") or {}).get("disclosure_given")
    if disclosure is None:
        missing.append({"field": "monitoring.disclosure_given", "reason": "needed to test the disclosure to the applicant"})
        outcome, text = "unable_to_determine", "It is not recorded whether the applicant received the monitoring disclosure."
    elif disclosure:
        outcome, text = "satisfied", "The case records that the applicant received the monitoring disclosure."
    else:
        outcome, text = "not_satisfied", "The case records that the applicant did not receive the monitoring disclosure."
    rules.append(rule("VMI-DISCLOSURE", outcome, "regulatory", text))


def _application_duty_rules(case: dict[str, Any], rules: list, missing: list) -> None:
    """The written application (1002.4(c)) and the first co-applicant (1002.13(b)), when collection is required."""
    written = case.get("written_application")
    if written is None:
        missing.append({"field": "written_application", "reason": "needed to test that a written application was taken"})
        rules.append(rule("VMI-WRITTEN-APPLICATION", "unable_to_determine", "regulatory", "It is not recorded whether a written application was taken."))
    elif written:
        rules.append(rule("VMI-WRITTEN-APPLICATION", "satisfied", "regulatory", "The case records a written application."))
    else:
        rules.append(rule("VMI-WRITTEN-APPLICATION", "not_satisfied", "regulatory", "The case records that no written application was taken."))
    if case.get("co_applicant_present") is True:
        missing.append({"field": "co_applicant_monitoring", "reason": "the case holds no monitoring record for the first co-applicant"})
        rules.append(rule("VMI-CO-APPLICANT", "unable_to_determine", "regulatory", "The application has a co-applicant, and the case holds no monitoring record for the first co-applicant."))


def _not_required_rules(case: dict[str, Any], requested: set[str], rules: list, missing: list) -> None:
    """The limits of 12 CFR 1002.5 for a collection that 1002.13 does not require."""
    if "marital_status" in requested:
        unsecured = _unsecured(case)
        if unsecured is None:
            missing.append({"field": "individual_unsecured", "reason": "needed to decide whether marital status may be requested"})
            rules.append(rule("VMI-PROHIBITED", "unable_to_determine", "regulatory", "Marital status was requested, and it is not recorded whether the application is for individual unsecured credit."))
        elif unsecured and case.get("community_property") is None:
            missing.append({"field": "community_property", "reason": "needed to decide whether marital status may be requested"})
            rules.append(rule("VMI-PROHIBITED", "unable_to_determine", "regulatory", "Marital status was requested for individual unsecured credit, and the case does not record a community property state."))
        elif unsecured and case.get("community_property") is False:
            rules.append(rule("VMI-PROHIBITED", "not_satisfied", "regulatory", "Marital status was requested for individual unsecured credit, and the case records no community property state."))
    if case.get("hmda_reportable") is True:
        rules.append(rule("VMI-PERMITTED", "applies", "regulatory", "The loan is recorded as reportable under Regulation C."))
        return
    if not requested.intersection(OBSERVED):
        return
    permissions = case.get("inquiry_permissions") or {}
    asked = ", ".join(n for n in OBSERVED if n in requested)
    if any(permissions.get(k) for k in PERMISSIONS):
        granted = ", ".join(k.replace("_", " ") for k in PERMISSIONS if permissions.get(k))
        outcome, text = "review_required", f"Requested: {asked}. The recorded permission is {granted}; a reviewer judges whether its conditions are met."
    elif case.get("hmda_reportable") is False:
        outcome, text = "not_satisfied", f"Requested: {asked}. The loan is not reportable under Regulation C and the case records no permission."
    else:
        missing.append({"field": "hmda_reportable", "reason": "needed to decide whether ethnicity, race or sex may be requested"})
        outcome, text = "unable_to_determine", f"Requested: {asked}. It is not recorded whether the loan is reportable under Regulation C."
    rules.append(rule("VMI-INQUIRY-LIMIT", outcome, "regulatory", text))
    if permissions.get("self_test"):
        given = permissions.get("self_test_disclosure_given")
        if given is None:
            missing.append({"field": "inquiry_permissions.self_test_disclosure_given", "reason": "needed to test the disclosure for the self-test inquiry"})
            rules.append(rule("VMI-SELF-TEST-DISCLOSURE", "unable_to_determine", "regulatory", "The case records a self-test, and it does not record whether the four disclosures were given."))
        elif given:
            rules.append(rule("VMI-SELF-TEST-DISCLOSURE", "satisfied", "regulatory", "The case records that the four disclosures were given when the self-test information was requested."))
        else:
            rules.append(rule("VMI-SELF-TEST-DISCLOSURE", "not_satisfied", "regulatory", "The case records no disclosure for the self-test inquiry."))


def _marital_terms_rule(case: dict[str, Any], rules: list, missing: list) -> None:
    valid = case["monitoring"]["items"]["marital_status"].get("terms_valid")
    if valid is None:
        missing.append({"field": "monitoring.items.marital_status.terms_valid", "reason": "needed to test the terms of the marital status question"})
        outcome, text = "unable_to_determine", "It is not recorded whether the marital status question used only married, unmarried and separated."
    elif valid:
        outcome, text = "satisfied", "The marital status question used only the terms married, unmarried and separated."
    else:
        outcome, text = "not_satisfied", "The case records that the marital status question used terms other than married, unmarried and separated."
    rules.append(rule("VMI-MARITAL-TERMS", outcome, "regulatory", text))


def _policy_rules(case: dict[str, Any], rules: list, missing: list) -> None:
    used = (case.get("data_use") or {}).get("used_in_underwriting")
    if used is None:
        missing.append({"field": "data_use.used_in_underwriting", "reason": "institution policy requires monitoring data to stay out of credit decisions"})
    if used is None:
        use_outcome, use_text = "unable_to_determine", "It is not recorded whether monitoring information was used in the credit decision."
    elif used:
        use_outcome, use_text = "not_satisfied", "The case records that monitoring information was used in the credit decision."
    else:
        use_outcome, use_text = "satisfied", "The case records that monitoring information was not used in the credit decision."
    rules.append(rule("VMI-USE", use_outcome, "institution_policy", use_text))
    fw = case.get("firewall") or {}
    fw_unknown = [k for k in FIREWALL_KEYS if fw.get(k) is None]
    for k in fw_unknown:
        missing.append({"field": f"firewall.{k}", "reason": "firewall control not recorded"})
    fw_failed = [k.replace("_", " ") for k in FIREWALL_KEYS if fw.get(k) is False]
    if fw_failed:
        fw_outcome, fw_text = "not_satisfied", f"The case records a failed firewall control: {', '.join(fw_failed)}."
    elif fw_unknown:
        fw_outcome, fw_text = "unable_to_determine", f"The case does not record the firewall control: {', '.join(k.replace('_', ' ') for k in fw_unknown)}."
    else:
        fw_outcome, fw_text = "satisfied", "The case records each firewall control as in place."
    rules.append(rule("VMI-FIREWALL", fw_outcome, "institution_policy", fw_text))


def evaluate_vmi(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical VMI case without network or model calls."""
    return _evaluate_vmi(case)


def _evaluate_vmi(case, *, application_day=None, release=None):
    if not isinstance(case, dict):
        raise EvaluatorValidationError("VMI input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical VMI input")
    t = pack.files["thresholds"]
    base = base_record("vmi", EVALUATOR_VERSION, pack, case, as_date(case["evaluation_date"], "evaluation_date"))
    facts, missing, rules = base["facts_used"], base["missing_facts"], base["rule_results"]
    if release is not None:
        bundle, row, maximum, synthetic = release
        t = {**t, "max_dwelling_units": maximum}
        facts.extend((
            {"field": "foundation_bundle_id", "value": bundle},
            {"field": "application_date", "value": application_day.isoformat()},
            {"field": "vmi.dwelling.maximum_units", "value": {"row": row, "value": maximum, "synthetic": synthetic}},
        ))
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
        maximum = t["max_dwelling_units"]
        rules.append(rule("VMI-COVERAGE", "applies", "regulatory", f"The case records a natural person and a purchase or refinancing of a 1-{maximum} unit principal-residence dwelling that secures the credit."))
        _application_duty_rules(case, rules, missing)
        if substitute:
            rules.append(rule("VMI-SUBSTITUTE", "review_required", "regulatory", "The case claims a substitute monitoring program; a reviewer judges whether an agency required it."))
        elif exception:
            rules.append(rule("VMI-REQUEST-EXCEPTION", "review_required", "regulatory", "The case claims same-creditor refinancing or a loan-shopping service; a reviewer judges whether the exception applies."))
        elif no_record:
            if release is None:
                missing.append({"field": "monitoring", "reason": "no record of the monitoring-information request"})
                message = "Collection is required but no record of the request was supplied."
            else:
                missing.append({"field": "monitoring", "reason": "joined review excludes monitoring records"})
                message = "Collection applies. The joined review excludes monitoring records."
            rules.append(rule("VMI-REQUEST", "unable_to_determine", "regulatory", message))
        else:
            _item_rules(case, rules, missing)
            _disclosure_rule(case, rules, missing)
    else:
        false_facts = [k.replace("_", " ") for k in COVERAGE_FACTS if k != "dwelling_units" and case.get(k) is False]
        if case.get("dwelling_units") is not None and case["dwelling_units"] > t["max_dwelling_units"]:
            false_facts.append(f"dwelling units is {case['dwelling_units']}")
        rules.append(rule("VMI-COVERAGE", "does_not_apply", "regulatory", f"The case records a false coverage fact: {', '.join(false_facts)}."))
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
