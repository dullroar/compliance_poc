"""Deterministic evaluator of borrower eligibility and scope of financing (12 CFR part 613 subpart A).

It follows the regime specification `specs/regimes/elig.md`. Each rule ID is a requirement ID of that file.

Each rule reads recorded facts. A fact that is not recorded is never compliance.
"""
from __future__ import annotations

from decimal import Decimal
from operator import ge, gt, le
from pathlib import Path
from typing import Any, Callable

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.7"
PACK_DIR = Path(__file__).resolve().parent / "pack"

PASS, FAIL, UNKNOWN, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES, REVIEW = "applies", "review_required"

# A condition is (value, names of the unrecorded facts). True is met, False is recorded as not met, None is not known.
Condition = tuple[bool | None, list[str]]
# A verdict is (outcome, names of the unrecorded facts).
Verdict = tuple[str, list[str]]
Case = dict[str, Any]
Limits = dict[str, Any] | None

_CATEGORIES = ("farmer", "aquatic", "processing_marketing", "farm_related_service", "rural_home")
_PERSON_BASES = ("farmer", "aquatic", "processing_marketing")
_ADMITTED = ("us_citizen", "permanent_resident", "authorizing_visa")
_PREFERRED_KINDS = ("mortgage", "family_needs")
_PERMITTED_USES ={"capital_structures", "equipment", "initial_working_capital"}


def _pack() -> Pack:
    return load_pack("elig", PACK_DIR, ("thresholds", "authorities"))


def validate_elig_rule_pack() -> None:
    _pack()


def validate_elig_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "ELIG decision record")


# --- Conditions -----------------------------------------------------------------------------------------------------

def _fact(case: Case, name: str, *allowed: str) -> Condition:
    """A recorded fact. With `allowed`, the condition is met when the value is one of them."""
    value = case.get(name)
    if value is None:
        return None, [name]
    return (value in allowed if allowed else bool(value)), []


def _number(case: Case, name: str, compare: Callable[[Any, Any], bool], limits: Limits, limit: str) -> Condition:
    """Compare a recorded number with a pack value. A date with no pack value gives no result."""
    value = case.get(name)
    if value is None:
        return None, [name]
    if limits is None:
        return None, ["transaction_date"]
    return compare(Decimal(str(value)), Decimal(str(limits[limit]))), []


def _all(*conditions: Condition) -> Condition:
    if any(value is False for value, _ in conditions):
        return False, []
    gaps = [name for value, names in conditions if value is None for name in names]
    return (None, gaps) if any(value is None for value, _ in conditions) else (True, [])


def _any(*conditions: Condition) -> Condition:
    if any(value is True for value, _ in conditions):
        return True, []
    gaps = [name for value, names in conditions if value is None for name in names]
    return (None, gaps) if any(value is None for value, _ in conditions) else (False, [])


def _not(condition: Condition) -> Condition:
    value, gaps = condition
    return (None if value is None else not value), gaps


def _verdict(condition: Condition) -> Verdict:
    value, gaps = condition
    if value is None:
        return UNKNOWN, gaps
    return (PASS if value else FAIL), []


def _farmer(case: Case) -> Condition:
    return _any(_fact(case, "owns_agricultural_land"), _fact(case, "produces_agricultural_products"))


def _aquatic(case: Case) -> Condition:
    return _all(_fact(case, "produces_or_harvests_aquatic_products"), _fact(case, "aquatic_for_economic_gain"),
                _fact(case, "aquatic_in_open_waters_uncontrolled"))


# --- Applicability and rules for each loan --------------------------------------------------------------------------

def _coverage(case: Case) -> Verdict:
    if case.get("similar_entity_participation") is True:
        return UNKNOWN, []
    lender = case.get("lender_kind")
    # Title III removes the regime only for the lenders that lend under it (619.9060, 619.9020).
    if lender in ("bank_for_cooperatives", "not_farm_credit"):
        return NA, []
    if case.get("act_title") == "III" and lender == "agricultural_credit_bank":
        return NA, []
    gaps = [name for name in ("act_title", "lender_kind", "similar_entity_participation") if case.get(name) is None]
    # An association or a Farm Credit Bank does not lend under title III: a wrong record or a participation.
    if gaps or lender == "other_financing_institution" or case.get("act_title") == "III":
        return UNKNOWN, gaps
    return APPLIES, []


def _category(case: Case) -> Verdict:
    basis = case.get("eligibility_basis")
    if basis in _CATEGORIES:
        return PASS, []
    return (FAIL, []) if basis == "none" else (UNKNOWN, ["eligibility_basis"])


def _person_status(case: Case) -> Verdict:
    kind = case.get("borrower_type")
    if kind is None:
        return UNKNOWN, ["borrower_type"]
    if kind == "legal_entity":
        return NA, []
    return _verdict(_fact(case, "citizenship_status", *_ADMITTED))


def _legal_entity(case: Case) -> Verdict:
    kind = case.get("borrower_type")
    if kind == "individual":
        return NA, []
    verdict = _verdict(_all(_fact(case, "entity_established_under_us_state_or_tribal_law"),
                            _fact(case, "entity_authorized_to_conduct_business")))
    if kind is None and verdict[0] != FAIL:
        return UNKNOWN, ["borrower_type", *verdict[1]]
    return verdict


def _preferred_kinds(case: Case) -> Condition:
    """Each kind of other credit is a mortgage or family needs. Kinds that are not recorded are not known."""
    kinds = case.get("other_credit_kinds")
    if not kinds:
        return None, ["other_credit_kinds"]
    return all(kind in _PREFERRED_KINDS for kind in kinds), []


def _preferred_position(case: Case) -> Condition:
    """A preferred part-time farmer whose other credit is only a mortgage or family needs (613.3005)."""
    return _all(_fact(case, "preferred_part_time_farmer"), _preferred_kinds(case))


def _total_agricultural(case: Case) -> Verdict:
    # A met condition of `satisfied` is enough. `not_satisfied` needs all conditions, each as not met.
    return _verdict(_any(_fact(case, "full_time_farmer"), _not(_fact(case, "includes_nonagricultural_credit")),
                         _fact(case, "total_credit_primarily_agricultural"), _preferred_position(case)))


def _nonfarm_purpose(case: Case) -> Verdict:
    other = _all(_fact(case, "business_essentially_other_than_farming"), _fact(case, "includes_nonagricultural_credit"))
    if other[0] is not True:
        return _verdict(_not(other))
    # The preferred position covers a mortgage and family needs only. Even then a reviewer judges the case.
    preferred = _preferred_position(case)
    if preferred[0] is None:
        return UNKNOWN, preferred[1]
    return (REVIEW if preferred[0] else FAIL), []


# --- Processing and marketing ---------------------------------------------------------------------------------------

def _paths(case: Case, limits: Limits) -> list[Condition]:
    """The five paths of 12 CFR 613.3010(a), in the order of the paragraphs."""
    legal = _fact(case, "borrower_type", "legal_entity")
    producer = _any(_farmer(case), _aquatic(case))
    owners_produce = _fact(case, "eligible_owners_regularly_produce_throughput")

    def share(compare: Callable[[Any, Any], bool], limit: str) -> Condition:
        return _number(case, "eligible_owner_percent", compare, limits, limit)

    return [
        _all(producer, _fact(case, "borrower_regularly_produces_throughput")),
        _all(legal, share(gt, "owner_majority_percent"), owners_produce),
        _all(legal, share(le, "owner_majority_percent"), owners_produce,
             _any(_fact(case, "eligible_owners_have_majority_voting_control"),
                  _fact(case, "eligible_owners_are_majority_of_controlling_persons"))),
        _all(legal, share(ge, "owner_minimum_percent"),
             _number(case, "eligible_owner_regular_throughput_percent", ge, limits, "owner_throughput_percent"),
             _fact(case, "eligible_owners_have_management_representation")),
        _all(legal, _fact(case, "direct_extension_of_eligible_borrower"),
             _fact(case, "created_primarily_for_eligible_borrower_throughput"),
             _fact(case, "supports_eligible_borrower_operation"), _fact(case, "functionally_integrated"),
             _any(_number(case, "eligible_borrower_percent_of_entity_throughput", ge, limits,
                          "extension_entity_throughput_percent"),
                  _number(case, "percent_of_eligible_borrower_output_received", ge, limits,
                          "extension_borrower_output_percent"))),
    ]


def _paths_conflict(case: Case, limits: Limits) -> bool:
    """Path 4 reads a throughput share of 20 percent or more. The same case says that no owner produces throughput."""
    share, produce = case.get("eligible_owner_regular_throughput_percent"), case.get("eligible_owners_regularly_produce_throughput")
    if share is None or produce is not False or limits is None:
        return False
    return Decimal(str(share)) >= Decimal(str(limits["owner_throughput_percent"]))


def _pm_eligibility(case: Case, limits: Limits, paths: list[Condition]) -> Verdict:
    """A path is met only when the recorded facts do not conflict (specification, ELIG-PM-ELIGIBILITY)."""
    if _paths_conflict(case, limits):
        return UNKNOWN, ["eligible_owner_regular_throughput_percent", "eligible_owners_regularly_produce_throughput"]
    return _verdict(_any(*paths))


def _pm_basis(case: Case) -> Verdict:
    """613.3010(a): financing of a processing or marketing operation needs a path, so it is not given under another basis."""
    return _verdict(_not(_fact(case, "finances_processing_marketing")))


def _dated(case: Case, flag: str, date_field: str) -> Verdict:
    """A file record that must exist at or before the time of the loan."""
    exists, written = case.get(flag), case.get(date_field)
    closed, closing = case.get("loan_closed"), case.get("closing_date")
    if exists is False:
        # The limit is the time the loan is made. Before a closing, the record can still arrive.
        if closing is None and closed is False:
            return UNKNOWN, [flag]
        if closed is None and closing is None:
            return UNKNOWN, ["loan_closed"]
        if closed is False:
            return UNKNOWN, ["loan_closed"]  # The record is in conflict.
        return FAIL, []
    if exists is None and written is None:
        return UNKNOWN, [flag]
    if closing is not None:
        if closed is False:
            return UNKNOWN, ["loan_closed"]  # The record is in conflict.
        closed = True
    if closed is False:
        return PASS, []
    if closed is None:
        return UNKNOWN, ["loan_closed"]
    gaps = [name for name, value in ((date_field, written), ("closing_date", closing)) if value is None]
    if gaps:
        return UNKNOWN, gaps
    return (PASS if as_date(written, date_field) <= as_date(closing, "closing_date") else FAIL), []


def _entity_record(case: Case, flag: str, date_field: str) -> Verdict:
    """The duty of 613.3010(d) is for each legal entity, on each path. Only an individual is outside it."""
    kind = case.get("borrower_type")
    if kind is None:
        return UNKNOWN, ["borrower_type"]
    if kind == "individual":
        return NA, []
    return _dated(case, flag, date_field)


def _integration(case: Case, paths_met: list[int]) -> Verdict:
    relied = case.get("pm_relied_path")
    if relied is None:
        return UNKNOWN, ["pm_relied_path"]
    # A loan to a borrower that meets only path 5 is made under paragraph (a)(5), whatever path is recorded.
    if relied != 5 and paths_met != [5]:
        return NA, []
    return _verdict(_all(*(_fact(case, name) for name in (
        "integration_considered_shared_resources", "integration_considered_coordination_or_reliance",
        "integration_considered_economic_dependence"))))


# --- Farm-related service businesses --------------------------------------------------------------------------------

def _service_borrower(case: Case) -> Verdict:
    return _verdict(_all(_fact(case, "furnishes_services_to_farmers"),
                         _fact(case, "services_directly_related_to_agricultural_production")))


def _service_purpose(case: Case, limits: Limits) -> Verdict:
    activity = case.get("service_financed_activity")
    if activity is None:
        return UNKNOWN, ["service_financed_activity"]
    if activity == "farm_related_service":
        return PASS, []
    if activity == "not_farm_related":
        return FAIL, []
    return _verdict(_number(case, "farm_service_income_percent", gt, limits, "service_income_majority_percent"))


def _service_limit(case: Case) -> Verdict:
    limited, uses = case.get("lender_operates_under_section_1_7a"), case.get("loan_proceeds_uses")
    if limited is False:
        return NA, []
    unrecorded = ["lender_operates_under_section_1_7a"] if limited is None else []
    if uses is None:
        return UNKNOWN, ["loan_proceeds_uses", *unrecorded]
    if set(uses) <= _PERMITTED_USES:
        return PASS, []
    return (UNKNOWN, unrecorded) if limited is None else (FAIL, [])


# --- Rural homes ----------------------------------------------------------------------------------------------------

def _rural_homeowner(case: Case) -> Verdict:
    resides = _fact(case, "resides_in_rural_area")
    others = _all(_fact(case, "borrower_type", "individual"), _not(_any(_farmer(case), _aquatic(case))))
    if resides[0] is not False or others[0] is False:
        return _verdict(_all(resides, others))
    # The borrower does not reside in a rural area. The principal residence fact decides (specification).
    occupy = _fact(case, "borrower_will_occupy_as_principal_residence")
    if occupy[0] is False:
        return FAIL, []
    if others[0] is None or occupy[0] is None:
        return UNKNOWN, others[1] + occupy[1]
    return REVIEW, []


def _rural_area(case: Case, limits: Limits) -> Verdict:
    town = _all(_fact(case, "home_setting", "town_or_village"),
                _number(case, "town_population", le, limits, "rural_town_population"))
    return _verdict(_all(_fact(case, "home_in_state_or_puerto_rico"),
                         _any(_fact(case, "home_setting", "open_country"), town)))


def _rural_dwelling(case: Case) -> Verdict:
    return _verdict(_all(_fact(case, "dwelling_single_family"), _fact(case, "borrower_will_own_home"),
                         _fact(case, "borrower_will_occupy_as_principal_residence")))


def _rural_price(case: Case) -> Verdict:
    basis = case.get("price_determination_basis")
    if basis == "none":
        return FAIL, []
    if basis == "section_8_0_criteria":
        return REVIEW, []
    if basis is None:
        return UNKNOWN, ["price_determination_basis"]
    source = case.get("price_data_source_credible_independent_recognized")
    if source is False:
        return FAIL, []
    gaps = [name for name in ("price_data_source_credible_independent_recognized", "home_value",
                              "housing_data_75th_percentile_value") if case.get(name) is None]
    if gaps:
        return UNKNOWN, gaps
    if Decimal(str(case["home_value"])) <= Decimal(str(case["housing_data_75th_percentile_value"])):
        return PASS, []
    # The 75th percentile is a line of deemed compliance, not a cap. The lender determination decides above it.
    determined = case.get("lender_determined_moderately_priced")
    if determined is None:
        return UNKNOWN, ["lender_determined_moderately_priced"]
    return (REVIEW if determined else FAIL), []


def _rural_purpose(case: Case) -> Verdict:
    purpose = case.get("rural_loan_purpose")
    if purpose is None:
        return UNKNOWN, ["rural_loan_purpose"]
    return (FAIL if purpose == "other" else PASS), []


def _one_home(case: Case) -> Verdict:
    count = case.get("rural_homes_with_system_loan_after_loan")
    if count is None:
        return UNKNOWN, ["rural_homes_with_system_loan_after_loan"]
    return (PASS if count == 1 else FAIL), []


# --- Record ---------------------------------------------------------------------------------------------------------

_MESSAGES = {
    "ELIG-COVERAGE": "These eligibility rules apply to a loan of a Farm Credit bank or association under title I or II.",
    "ELIG-BORROWER-CATEGORY": "The lender must rely on a category of eligible borrower.",
    "ELIG-PERSON-STATUS": "An individual must be a citizen or a lawfully admitted foreign national.",
    "ELIG-LEGAL-ENTITY": "An entity must be established under a recognized law and be authorized to conduct a business.",
    "ELIG-FARMER": "A bona fide farmer or rancher owns agricultural land or produces agricultural products.",
    "ELIG-AQUATIC": "A producer or harvester of aquatic products works for economic gain in open waters.",
    "ELIG-SPECULATION": "Speculative appreciation of agricultural assets must not be a primary factor of the credit.",
    "ELIG-TOTAL-AGRICULTURAL": "Credit to a less than full-time farmer must be primarily agricultural in total.",
    "ELIG-NONFARM-PURPOSE": "A business that is essentially other than farming gets credit for agricultural needs only.",
    "ELIG-PM-ELIGIBILITY": "A processing or marketing borrower must meet one of the five paths of eligibility.",
    "ELIG-PM-BASIS": "A loan that finances a processing or marketing operation needs a path of 613.3010(a).",
    "ELIG-PM-DOCUMENTATION": "The file must document the eligibility of a legal entity at or before the loan.",
    "ELIG-PM-INTENT": "The file must document the plan of a legal entity to keep its eligibility during the loan.",
    "ELIG-PM-INTEGRATION": "The determination of functional integration must consider the required factors.",
    "ELIG-SERVICE-BORROWER": "A service borrower must furnish farm-related services to farmers and ranchers.",
    "ELIG-SERVICE-PURPOSE": "The activity that the loan finances depends on the share of income from farm-related services.",
    "ELIG-SERVICE-LIMIT": "A lender under the limited authority finances only capital structures, equipment and initial working capital.",
    "ELIG-RURAL-HOMEOWNER": "A rural homeowner is an individual in a rural area who is not a farmer or aquatic producer.",
    "ELIG-RURAL-AREA": "The home must be in open country or in a small town or village.",
    "ELIG-RURAL-DWELLING": "The home must be a single-family principal residence that the borrower owns and occupies.",
    "ELIG-RURAL-PRICE": "The home must be moderately priced.",
    "ELIG-RURAL-PURPOSE": "The purpose of a rural home loan must be a permitted purpose.",
    "ELIG-RURAL-ONE-HOME": "A borrower can have System loans on only one rural home.",
}


def evaluate_elig(case: Case) -> dict[str, Any]:
    """Evaluate a canonical eligibility case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("ELIG input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical ELIG input")
    when = as_date(case["transaction_date"], "transaction_date")
    base = base_record("elig", EVALUATOR_VERSION, pack, case, when)
    limits = threshold_record(pack.files["thresholds"], when)
    base["threshold_record"] = limits
    base["facts_used"] += [{"field": k, "value": v} for k, v in case.items() if k not in ("case_id", "evidence")]
    missing, rules = base["missing_facts"], base["rule_results"]
    basis = case.get("eligibility_basis")
    paths_met: list[int] = []

    def add(rule_id: str, verdict: Verdict) -> None:
        outcome, gaps = verdict
        rules.append(rule(rule_id, outcome, "regulatory", _MESSAGES[rule_id]))
        if outcome == UNKNOWN:
            # One entry for each unrecorded fact; the first rule that needs it names it.
            for name in gaps:
                if not any(m["field"] == name for m in missing):
                    missing.append({"field": name, "reason": f"needed for {rule_id}"})

    def done(classification: str, compliance: str, status: str) -> dict[str, Any]:
        base["elig_evaluation"] = {"eligibility_basis": basis, "processing_marketing_paths_met": paths_met}
        finalize(base, classification, status, compliance)
        validate_instance(base, pack.decision_schema, "ELIG decision record")
        return base

    coverage = _coverage(case)
    add("ELIG-COVERAGE", coverage)
    if coverage[0] == NA:
        return done("Not Covered", "Not Applicable", "Determined")
    if case.get("similar_entity_participation") is True:
        return done("Unable To Determine", "Unable To Determine", "Unable To Determine")

    add("ELIG-BORROWER-CATEGORY", _category(case))
    add("ELIG-SPECULATION", _verdict(_not(_fact(case, "speculative_appreciation_primary_factor"))))
    if basis in _PERSON_BASES:
        add("ELIG-PERSON-STATUS", _person_status(case))
    if basis in (*_PERSON_BASES, "farm_related_service"):
        add("ELIG-LEGAL-ENTITY", _legal_entity(case))
    if basis == "farmer":
        add("ELIG-FARMER", _verdict(_farmer(case)))
    if basis == "aquatic":
        add("ELIG-AQUATIC", _verdict(_aquatic(case)))
    if basis in ("farmer", "aquatic"):
        add("ELIG-TOTAL-AGRICULTURAL", _total_agricultural(case))
        add("ELIG-NONFARM-PURPOSE", _nonfarm_purpose(case))
    if basis in ("farmer", "aquatic", "farm_related_service", "rural_home"):
        add("ELIG-PM-BASIS", _pm_basis(case))
    if basis == "processing_marketing":
        paths =_paths(case, limits)
        met_here = [number for number, (value, _) in enumerate(paths, 1) if value]
        paths_met += met_here
        add("ELIG-PM-ELIGIBILITY", _pm_eligibility(case, limits, paths))
        add("ELIG-PM-DOCUMENTATION", _entity_record(case, "eligibility_documentation_in_file",
                                                    "eligibility_documentation_date"))
        add("ELIG-PM-INTENT", _entity_record(case, "maintenance_plan_in_file", "maintenance_plan_date"))
        add("ELIG-PM-INTEGRATION", _integration(case, met_here))
    if basis == "farm_related_service":
        add("ELIG-SERVICE-BORROWER", _service_borrower(case))
        add("ELIG-SERVICE-PURPOSE", _service_purpose(case, limits))
        add("ELIG-SERVICE-LIMIT", _service_limit(case))
    if basis == "rural_home":
        add("ELIG-RURAL-HOMEOWNER", _rural_homeowner(case))
        add("ELIG-RURAL-AREA", _rural_area(case, limits))
        add("ELIG-RURAL-DWELLING", _rural_dwelling(case))
        add("ELIG-RURAL-PRICE", _rural_price(case))
        add("ELIG-RURAL-PURPOSE", _rural_purpose(case))
        add("ELIG-RURAL-ONE-HOME", _one_home(case))

    outcomes = {r["outcome"] for r in rules}
    if coverage[0] == UNKNOWN:
        # A recorded failure stays visible when the coverage is not known (specification, part "Result").
        return done("Unable To Determine", "Potential Issue" if FAIL in outcomes else "Unable To Determine",
                    "Unable To Determine")
    compliance = ("Non-Compliant" if FAIL in outcomes
                  else "Potential Issue" if outcomes & {UNKNOWN, REVIEW} else "Compliant")
    return done("Covered", compliance, "Review Required" if REVIEW in outcomes else "Determined")
