"""The rule messages of the eligibility evaluator.

A message says what the record shows: the value, the party, the fact that is not recorded, or what a reviewer judges.
It is one sentence of at most 25 words. It has no requirement sentence and no citation (`plans/archive/regaudit/reference/formats.md`, part F1).
"""
from __future__ import annotations

from typing import Any, Callable

Case = dict[str, Any]
Limits = dict[str, Any] | None
Say = Callable[[Case, str, list[str], Limits, list[int]], str]

_PERMITTED_USES = {"capital_structures", "equipment", "initial_working_capital"}


def _words(value: Any) -> str:
    return str(value).replace("_", " ")


def _not_recorded(gaps: list[str]) -> str:
    """Name the facts that are not recorded. At most three names show."""
    if not gaps:
        return "The record does not settle this rule."
    names = ", ".join(gaps[:3])
    more = f" and {len(gaps) - 3} more" if len(gaps) > 3 else ""
    return f"Not recorded: {names}{more}."


def _limit(limits: Limits, name: str) -> Any:
    return limits[name] if limits else "the pack value"


# --- Coverage and borrower ------------------------------------------------------------------------------------------

def _coverage(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    title, lender = case.get("act_title"), case.get("lender_kind")
    if outcome == "unable_to_determine":
        if case.get("similar_entity_participation") is True:
            return "The loan is recorded as a participation in a loan of a similar entity, which the pinned text does not decide."
        if lender == "other_financing_institution":
            return "The lender is recorded as an other financing institution, which the pinned text does not decide."
        if title == "III" and lender in ("association", "farm_credit_bank"):
            return f"Title III is recorded for {_words(lender)}, which does not lend under it: a wrong record or a participation."
        return _not_recorded(gaps)
    if outcome == "does_not_apply":
        if lender == "bank_for_cooperatives":
            return "The lender is a bank for cooperatives."
        if lender == "not_farm_credit":
            return "The lender is not a Farm Credit institution."
        return "The loan is made under title III by an agricultural credit bank."
    return f"The loan is under title {title} of {_words(lender)}, and it is not a similar-entity participation."


def _category(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return f"The lender relies on the category {_words(case.get('eligibility_basis'))}."
    if outcome == "not_satisfied":
        return "The record shows no category of eligible borrower."
    return _not_recorded(gaps)


def _speculation(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return "Speculative appreciation of agricultural assets is recorded as not a primary factor of the credit."
    if outcome == "not_satisfied":
        return "Speculative appreciation of agricultural assets is recorded as a primary factor of the credit."
    return _not_recorded(gaps)


def _person(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    status = _words(case.get("citizenship_status"))
    if outcome == "does_not_apply":
        return "The borrower is a legal entity."
    if outcome == "satisfied":
        return f"The citizenship status of the individual is recorded as {status}."
    if outcome == "not_satisfied":
        return (f"The citizenship status is {status}, not citizenship, permanent residency "
                "or a visa that authorizes owning property or operating a business.")
    return _not_recorded(gaps)


def _entity(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "does_not_apply":
        return "The borrower is an individual."
    if outcome == "satisfied":
        return "The entity is recorded as established under United States, State or tribal law and authorized to conduct business."
    if outcome == "not_satisfied":
        parts = []
        if case.get("entity_established_under_us_state_or_tribal_law") is False:
            parts.append("is not established under United States, State or tribal law")
        if case.get("entity_authorized_to_conduct_business") is False:
            parts.append("is not authorized to conduct business")
        return "The record shows the entity " + " and ".join(parts) + "."
    return _not_recorded(gaps)


def _farmer(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        shown = [text for name, text in (("owns_agricultural_land", "owns agricultural land"),
                                         ("produces_agricultural_products", "produces agricultural products"))
                 if case.get(name) is True]
        return "The record shows the borrower " + " and ".join(shown) + "."
    if outcome == "not_satisfied":
        return "The record shows no ownership of agricultural land and no production of agricultural products."
    return _not_recorded(gaps)


def _aquatic(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return ("The borrower produces or harvests aquatic products for economic gain "
                "in open waters under uncontrolled conditions.")
    if outcome == "not_satisfied":
        text = {"produces_or_harvests_aquatic_products": "no production or harvest of aquatic products",
                "aquatic_for_economic_gain": "no economic gain",
                "aquatic_in_open_waters_uncontrolled": "no open waters under uncontrolled conditions"}
        return "The record shows " + ", ".join(t for name, t in text.items() if case.get(name) is False) + "."
    return _not_recorded(gaps)


def _total(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        if case.get("full_time_farmer") is True:
            return "The borrower is recorded as a full-time farmer."
        if case.get("includes_nonagricultural_credit") is False:
            return "The credit includes no need that is not agricultural and not aquatic."
        if case.get("total_credit_primarily_agricultural") is True:
            return "The lender records the total credit as primarily agricultural."
        return "The other credit of the preferred part-time farmer is a mortgage or family needs only."
    if outcome == "not_satisfied":
        return ("The farmer is less than full-time, the credit includes a non-agricultural, non-aquatic need, "
                "and the lender records it as not primarily agricultural.")
    return _not_recorded(gaps)


def _nonfarm(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        if case.get("business_essentially_other_than_farming") is False:
            return "The lender records the business as not essentially other than farming."
        return "The credit includes no need that is not agricultural and not aquatic."
    if outcome == "not_satisfied":
        return ("The business is essentially other than farming, and the credit includes a need "
                "that is not agricultural and not aquatic.")
    if outcome == "review_required":
        return ("The preferred part-time farmer has a business essentially other than farming and other credit "
                "of a mortgage or family needs; a reviewer judges the case.")
    return _not_recorded(gaps)


# --- Processing and marketing ---------------------------------------------------------------------------------------

def _pm_eligibility(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return "The recorded facts meet path " + " and path ".join(str(n) for n in paths) + "."
    if outcome == "not_satisfied":
        return "The recorded facts meet none of the five paths."
    if "eligible_owners_regularly_produce_throughput" in gaps and "eligible_owner_regular_throughput_percent" in gaps:
        return (f"An eligible owner throughput share of {case.get('eligible_owner_regular_throughput_percent')} percent "
                "conflicts with a record that no eligible owner produces throughput.")
    return _not_recorded(gaps)


def _pm_basis(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return "The loan is recorded as not financing a processing or marketing operation."
    if outcome == "not_satisfied":
        return (f"The loan finances a processing or marketing operation under the basis {_words(case.get('eligibility_basis'))}, "
                "which has no path.")
    return _not_recorded(gaps)


def _file_record(thing: str, flag: str, date_field: str) -> Say:
    def say(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
        closing, closed = case.get("closing_date"), case.get("loan_closed")
        if outcome == "does_not_apply":
            return "The borrower is an individual."
        if outcome == "satisfied":
            if closing is not None and case.get(date_field) is not None:
                return f"The {thing} is dated {case[date_field]}, on or before the closing date {closing}."
            return f"The loan is recorded as not closed, and the {thing} is in the file."
        if outcome == "not_satisfied":
            if case.get(flag) is False:
                when = f"on {closing}" if closing is not None else "as recorded"
                return f"The loan closed {when}, and the {thing} is not in the file."
            return f"The {thing} is dated {case.get(date_field)}, after the closing date {closing}."
        if closed is False and closing is not None:
            return "The loan is recorded as not closed and also has a closing date."
        if case.get(flag) is False and closed is False:
            return f"The loan is recorded as not closed, and the {thing} is not in the file yet."
        return _not_recorded(gaps)
    return say


def _integration(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "does_not_apply":
        return f"The loan relies on path {case.get('pm_relied_path')}, and the recorded facts do not meet path 5 alone."
    if outcome == "satisfied":
        return ("The determination considered all relevant facts, including shared resources, "
                "coordination or reliance, and economic dependence.")
    if outcome == "not_satisfied":
        text = {"integration_considered_shared_resources": "shared resources",
                "integration_considered_coordination_or_reliance": "coordination or reliance",
                "integration_considered_economic_dependence": "economic dependence"}
        return "The determination did not consider " + ", ".join(t for name, t in text.items() if case.get(name) is False) + "."
    return _not_recorded(gaps)


# --- Farm-related service businesses --------------------------------------------------------------------------------

def _service_borrower(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return "The borrower furnishes services to farmers and ranchers that relate directly to agricultural production."
    if outcome == "not_satisfied":
        parts = []
        if case.get("furnishes_services_to_farmers") is False:
            parts.append("furnishes no services to farmers and ranchers")
        if case.get("services_directly_related_to_agricultural_production") is False:
            parts.append("furnishes services that do not relate directly to agricultural production")
        return "The record shows the borrower " + " and ".join(parts) + "."
    return _not_recorded(gaps)


def _service_purpose(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    activity, share = case.get("service_financed_activity"), case.get("farm_service_income_percent")
    cap = _limit(limits, "service_income_majority_percent")
    if outcome == "satisfied":
        if activity == "farm_related_service":
            return "The loan finances a farm-related service."
        return f"Farm-related services give {share} percent of income, above {cap} percent."
    if outcome == "not_satisfied":
        if activity == "not_farm_related":
            return "The loan finances an activity that is not a farm-related service."
        return f"Farm-related services give {share} percent of income, not above {cap} percent."
    return _not_recorded(gaps)


def _service_limit(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    uses = case.get("loan_proceeds_uses") or []
    if outcome == "does_not_apply":
        return "The lender is recorded as not limited to capital structures, equipment and initial working capital."
    if outcome == "satisfied":
        return f"Each use of the proceeds is a permitted use: {', '.join(_words(u) for u in uses)}."
    if outcome == "not_satisfied":
        other = [_words(u) for u in uses if u not in _PERMITTED_USES]
        return (f"The proceeds include {', '.join(other)}, outside capital structures, equipment "
                "and initial working capital.")
    return _not_recorded(gaps)


# --- Rural homes ----------------------------------------------------------------------------------------------------

def _homeowner(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return "The borrower is an individual who resides in a rural area and is not a farmer or an aquatic producer."
    if outcome == "review_required":
        return ("The borrower does not reside in a rural area yet and will occupy the home as the principal residence; "
                "a reviewer judges the case.")
    if outcome == "not_satisfied":
        parts = []
        if case.get("borrower_type") == "legal_entity":
            parts.append("The borrower is a legal entity")
        if case.get("owns_agricultural_land") or case.get("produces_agricultural_products") \
                or case.get("produces_or_harvests_aquatic_products"):
            parts.append("The borrower is a farmer or an aquatic producer")
        if case.get("resides_in_rural_area") is False and case.get("borrower_will_occupy_as_principal_residence") is False:
            parts.append("The borrower does not reside in a rural area and will not occupy the home as the principal residence")
        return "; ".join(parts) + "."
    return _not_recorded(gaps)


def _area(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    setting, population = case.get("home_setting"), case.get("town_population")
    cap = _limit(limits, "rural_town_population")
    if outcome == "satisfied":
        if setting == "open_country":
            return "The home is in open country in a State or Puerto Rico."
        return f"The home is in a town or village with a population of {population}, not more than {cap} persons."
    if outcome == "not_satisfied":
        parts = []
        if case.get("home_in_state_or_puerto_rico") is False:
            parts.append("The home is not in a State or Puerto Rico")
        if setting == "other":
            parts.append("the home setting is neither open country nor a town or village")
        elif setting == "town_or_village" and population is not None:
            parts.append(f"the town population is {population}, more than {cap} persons")
        return "; ".join(parts).capitalize() + "."
    return _not_recorded(gaps)


def _dwelling(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    if outcome == "satisfied":
        return "The home is a single-family dwelling that the borrower will own and occupy as the principal residence."
    if outcome == "not_satisfied":
        parts = [text for name, text in (("dwelling_single_family", "the dwelling is not single-family"),
                                         ("borrower_will_own_home", "the borrower will not own it"),
                                         ("borrower_will_occupy_as_principal_residence",
                                          "the borrower will not occupy it as the principal residence"))
                 if case.get(name) is False]
        return "; ".join(parts).capitalize() + "."
    return _not_recorded(gaps)


def _price(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    value, line = case.get("home_value"), case.get("housing_data_75th_percentile_value")
    if outcome == "satisfied":
        return f"The home value {value} is not above the 75th percentile value {line}."
    if outcome == "review_required":
        if case.get("price_determination_basis") == "section_8_0_criteria":
            return "The lender relies on the criteria of the Act for rural home loans; a reviewer judges whether the home meets them."
        return (f"The home value {value} is above the 75th percentile value {line}; the lender found it moderately priced "
                "and a reviewer judges the documentation.")
    if outcome == "not_satisfied":
        if case.get("price_determination_basis") == "none":
            return "The record shows no determination of the price of the home."
        if case.get("price_data_source_credible_independent_recognized") is False:
            return "The source of the price data is recorded as not credible, independent and recognized."
        return (f"The home value {value} is above the 75th percentile value {line}, "
                "and the lender did not find it moderately priced.")
    return _not_recorded(gaps)


def _rural_purpose(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    purpose = _words(case.get("rural_loan_purpose"))
    if outcome == "satisfied":
        return f"The purpose of the loan is {purpose}, a purpose that a rural home loan can have."
    if outcome == "not_satisfied":
        return "The purpose of the loan is recorded as other than a purpose that a rural home loan can have."
    return _not_recorded(gaps)


def _one_home(case: Case, outcome: str, gaps: list[str], limits: Limits, paths: list[int]) -> str:
    count = case.get("rural_homes_with_system_loan_after_loan")
    if outcome == "satisfied":
        return "The borrower has System loans on 1 rural home after this loan."
    if outcome == "not_satisfied":
        return f"The borrower has System loans on {count} rural homes after this loan."
    return _not_recorded(gaps)


_SAY: dict[str, Say] = {
    "ELIG-COVERAGE": _coverage,
    "ELIG-BORROWER-CATEGORY": _category,
    "ELIG-PERSON-STATUS": _person,
    "ELIG-LEGAL-ENTITY": _entity,
    "ELIG-FARMER": _farmer,
    "ELIG-AQUATIC": _aquatic,
    "ELIG-SPECULATION": _speculation,
    "ELIG-TOTAL-AGRICULTURAL": _total,
    "ELIG-NONFARM-PURPOSE": _nonfarm,
    "ELIG-PM-ELIGIBILITY": _pm_eligibility,
    "ELIG-PM-BASIS": _pm_basis,
    "ELIG-PM-DOCUMENTATION": _file_record("eligibility documentation", "eligibility_documentation_in_file",
                                          "eligibility_documentation_date"),
    "ELIG-PM-INTENT": _file_record("maintenance plan", "maintenance_plan_in_file", "maintenance_plan_date"),
    "ELIG-PM-INTEGRATION": _integration,
    "ELIG-SERVICE-BORROWER": _service_borrower,
    "ELIG-SERVICE-PURPOSE": _service_purpose,
    "ELIG-SERVICE-LIMIT": _service_limit,
    "ELIG-RURAL-HOMEOWNER": _homeowner,
    "ELIG-RURAL-AREA": _area,
    "ELIG-RURAL-DWELLING": _dwelling,
    "ELIG-RURAL-PRICE": _price,
    "ELIG-RURAL-PURPOSE": _rural_purpose,
    "ELIG-RURAL-ONE-HOME": _one_home,
}


def say(rule_id: str, outcome: str, case: Case, gaps: list[str], limits: Limits, paths_met: list[int]) -> str:
    """The message of one rule result."""
    return _SAY[rule_id](case, outcome, gaps, limits, paths_met)
