"""HMDA loan/application register: all 38 items of 12 CFR 1003.4(a), item by item.

For each numbered item the evaluator decides, from the supplied `lar` values and `lar_context` flags, whether the item
applies to this action and loan, whether a value was supplied, and whether the value is valid:
  satisfied       applies, supplied and valid
  not_satisfied   applies but is missing a required piece, is reported "not applicable", or is invalid
  unable          applies (or may apply) but the input does not say enough to tell: an input that is absent is never
                  treated as proof that the fact is absent
  not_applicable  the item does not apply to this action or loan
  exempt          a valid partial exemption (1003.3(d)) removes the item (the "optional data" items)
The rules for each item are the requirements HMDA-LAR-01 to HMDA-LAR-38 of `specs/regimes/hmda.md`.
Value domains come from the regulation text, Appendix B (ethnicity, race, sex) and Appendix C (ULI check digit) only. The
FFIEC Filing Instructions Guide code lists are not pinned in this pack, so free-form items (purchaser type, AUS name and
result, scoring model names) are checked for presence, not for membership in a code list.
"""
from __future__ import annotations

import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Any, Callable

NA = "not_applicable"
NOT_PROVIDED = "information_not_provided"
ACTIONS_LOAN = ("originated", "purchased")
ACTIONS_PRICED = ("originated", "purchased", "approved_not_accepted", "preapproval_approved_not_accepted")
PREAPPROVAL_ACTIONS = ("preapproval_denied", "preapproval_approved_not_accepted")
EXEMPT_INSTITUTIONS = ("insured_depository", "insured_credit_union")
# Appendix B, paragraph 9: one of these categories, with the text of the applicant for it, is one selection.
CATEGORIES_WITH_TEXT = {
    "ethnicity": ("Other Hispanic or Latino",),
    "race": ("American Indian or Alaska Native", "Other Asian", "Other Pacific Islander"),
}


# --------------------------------------------------------------------------------------------- ULI (Appendix C)
def uli_check_digits(base: str) -> str:
    """Two check digits for LEI + loan characters (ISO/IEC 7064 MOD 97-10, Appendix C steps 1-5)."""
    digits = "".join(str(int(c, 36)) if c.isalpha() else c for c in base.upper()) + "00"
    return f"{98 - int(digits) % 97:02d}"


def pack_limits() -> dict[str, int]:
    """The length and range limits of the pack file `lar_items.yaml`."""
    import yaml
    with open(Path(__file__).resolve().parent / "pack" / "lar_items.yaml", encoding="utf-8") as handle:
        return yaml.safe_load(handle)["limits"]


def valid_uli(uli: str, limits: dict[str, int] | None = None) -> list[str]:
    """Problems with a ULI under 1003.4(a)(1)(i) and Appendix C; empty when valid."""
    limits = limits or pack_limits()
    low, high = limits["uli_min_length"], limits["uli_max_length"]
    problems = []
    if not re.fullmatch(r"[A-Za-z0-9]+", uli):
        return ["The ULI has a character outside the letters and numerals."]
    if not uli[-2:].isdigit():
        problems.append(f"The last two characters of the ULI, '{uli[-2:]}', are not two numerals.")
    elif not low <= len(uli) <= high:
        problems.append(f"The ULI has {len(uli)} characters, outside the range {low}-{high}.")
    elif int("".join(str(int(c, 36)) if c.isalpha() else c for c in uli.upper())) % 97 != 1:
        problems.append("The ULI check digit does not validate.")
    return problems


# ----------------------------------------------------------------------------------------------- the engine
@dataclass
class Item:
    number: int
    status: str
    message: str = ""
    missing: list[str] = field(default_factory=list)
    over_limit: str = ""        # item 16 only: more reasons than the pack limit


class Ctx:
    """`lar_context` flags; asking for an absent flag records that the answer is unknown."""

    def __init__(self, flags: dict[str, Any]) -> None:
        self.flags, self.unknown = flags, set()

    def get(self, name: str) -> bool | None:
        value = self.flags.get(name)
        if value is None:
            self.unknown.add(name)
        return value

    def decide(self, applies: Any) -> tuple[bool | None, list[str]]:
        """Evaluate an applicability (a bool, or a callable using need/get) and report which flags were unknown for it."""
        self.unknown = set()
        value = applies() if callable(applies) else applies
        return value, sorted(self.unknown)

    def need(self, *names: str) -> bool | None:
        """True if all flags are True; False if any is False; None if any is unknown (and none False)."""
        values = [self.get(n) for n in names]
        if any(v is False for v in values):
            return False
        return None if any(v is None for v in values) else True


def _absent(v: Any) -> bool:
    return v is None or v == "" or v == [] or v == {}


def _sentence(problems: list[str]) -> str:
    """One sentence for a list of problems: the first one, and the count of the others (a message holds one sentence)."""
    if len(problems) <= 1:
        return "".join(problems)
    more = len(problems) - 1
    return problems[0].rstrip(".") + f"; {more} more {'problem follows' if more == 1 else 'problems follow'}."


def _show(v: Any) -> str:
    """A short form of a reported value for a message: a short scalar as it is, any other value as 'reported'."""
    return repr(v) if isinstance(v, (str, int, float, bool)) and len(repr(v)) <= 30 else "reported"


def _num(v: Any, minimum: float | None = None, exclusive: bool = False) -> bool:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    return True if minimum is None else (v > minimum if exclusive else v >= minimum)


def _int(v: Any, minimum: int = 0) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= minimum


def _demographic_problems(person: Any, block: str, label: str, natural: bool | None, appendix: dict[str, Any], mode: str | None,
                          purchased: bool) -> tuple[list[str], list[str]]:
    """Appendix B rules for one applicant's ethnicity / race / sex report: (invalid values, missing pieces).

    `block` is the input field of the report. `natural` says whether the applicant is a natural person."""
    natural_flag = f"lar_context.{block}_is_natural_person"
    if _absent(person):
        return [], [block]
    if person == NA:
        if purchased or natural is False:
            return [], []
        if natural is None:
            return [], [natural_flag]
        return [f"The report of the {label} is not applicable, and the case records a natural person on a loan that is not purchased."], []
    if natural is False:
        return [f"The report of the {label} gives demographic data, and the case records that the {label} is not a natural person."], []
    if not isinstance(person, dict):
        return [f"The report of the {label} is not an object with ethnicity, race, sex and the collection method."], []
    invalid, gaps = [], []
    observed = person.get("collected_by_visual_observation_or_surname")
    if observed is None:
        gaps.append(f"{label}.collected_by_visual_observation_or_surname")
    elif not isinstance(observed, bool):
        invalid.append(f"The collection method flag of the {label} is not true or false.")

    def special(name: str, entries: list[Any]) -> bool:
        """The values that stand for the whole answer: 'information not provided' and 'not applicable'."""
        if entries == [NOT_PROVIDED]:
            if block == "co_applicant":
                pass    # an absent co-applicant: valid in each application mode (Appendix B, paragraph 5)
            elif mode == "in_person":
                invalid.append(f"The {label} {name} is 'information not provided' for an in-person application.")
            elif mode is None:
                gaps.append("lar_context.application_mode")
            return True
        if entries == [NA]:
            if not purchased:
                if natural is None:
                    gaps.append(natural_flag)
                else:
                    invalid.append(f"The {label} {name} is reported not applicable, and the case records a natural person.")
            return True
        return False

    families = {
        "ethnicity": (appendix["ethnicity_aggregate"], appendix["ethnicity_subcategories"], appendix["max_ethnicity_entries"]),
        "race": (appendix["race_aggregate"], appendix["race_subcategories"], appendix["max_race_entries"]),
    }
    for name, (aggregate, subs, maximum) in families.items():
        value = person.get(name)
        if _absent(value):
            gaps.append(f"{label}.{name}")
            continue
        entries = value if isinstance(value, list) else [value]
        if special(name, entries):
            continue
        paired = set()            # categories whose text is a separate entry: the two are one selection
        for entry in entries:
            if isinstance(entry, dict):
                if not isinstance(entry.get("particular"), str) or not entry["particular"].strip():
                    invalid.append(f"A particular {name} entry of the {label} has no text.")
                category = entry.get("category")
                if category is not None and category not in CATEGORIES_WITH_TEXT[name]:
                    invalid.append(f"The {label} {name} category '{category}' is not one that takes the text of the applicant.")
                elif category in entries:
                    paired.add(category)
            elif entry not in aggregate + subs:
                invalid.append(f"The {label} {name} entry '{entry}' is not a listed category or subcategory.")
        count = len(entries) - len(paired)
        if count > maximum:
            invalid.append(f"The {label} reports {count} {name} entries; the maximum is {maximum}.")
        if observed is True and any(not isinstance(e, str) or e not in aggregate for e in entries):
            invalid.append(f"The {label} {name} was collected by visual observation or surname and uses a subcategory.")
    sex = person.get("sex")
    if _absent(sex):
        gaps.append(f"{label}.sex")
    else:
        sexes = sex if isinstance(sex, list) else [sex]
        if not special("sex", sexes) and any(s not in appendix["sex"] for s in sexes):
            invalid.append(f"The {label} sex value is not male, female or information not provided.")
    return invalid, gaps


def partial_exemption_status(case: dict[str, Any], items_meta: dict[str, Any]) -> tuple[str | None, str, list[str]]:
    """(outcome, why, missing fields) of a claimed partial exemption (1003.3(d)). The outcome is None with no claim.

    Only a `satisfied` exemption makes the 'optional data' items optional."""
    flags = case.get("lar_context") or {}
    if not flags.get("partial_exemption"):
        return None, "", []
    structure = case["credit_structure"]
    originations = (case.get("prior_year_originations") or {}).get(structure)
    limit = items_meta["partial_exemption_origination_limit"]
    kind = flags.get("institution_type")
    # A recorded fact that removes the exemption decides first.
    if kind is not None and kind not in EXEMPT_INSTITUTIONS:
        return "not_satisfied", f"the institution type is {kind}", []
    if originations is not None and max(originations) >= limit:
        return "not_satisfied", f"{max(originations)} originations reach the limit of {limit}", []
    if kind == "insured_depository" and flags.get("cra_poor_rating"):
        return "not_satisfied", "the case records a poor CRA rating", []
    unrecorded = []
    if kind is None:
        unrecorded.append("lar_context.institution_type")
    if originations is None:
        unrecorded.append(f"prior_year_originations.{structure}")
    if kind == "insured_depository" and flags.get("cra_poor_rating") is None:
        unrecorded.append("lar_context.cra_poor_rating")
    if unrecorded:
        return "unable_to_determine", "a fact that the exemption needs is not recorded", unrecorded
    return "satisfied", "", []


def evaluate_items(case: dict[str, Any], items_meta: dict[str, Any], appendix: dict[str, Any], *, action: dict[str, Any],
                   rate_spread: dict[str, Any], exempt: bool, max_denial_reasons: int) -> list[Item]:
    """Return the 38 item results. `action` and `rate_spread` are the rule results of HMDA-ACTION and HMDA-RATE-SPREAD."""
    lar, ctx = case.get("lar") or {}, Ctx(case.get("lar_context") or {})
    taken = case["action_taken"]
    purchased = taken == "purchased"
    meta = {m["number"]: m for m in items_meta["items"]}
    limits = items_meta["limits"]
    results: list[Item] = []

    def put(number: int, status: str, message: str = "", missing: list[str] | None = None) -> None:
        results.append(Item(number, status, message, missing or []))

    def judge(number: int, applies_spec: Any, value: Any, problems: Callable[[Any], list[str]], *, field_name: str,
              special: Callable[[Any], tuple[Callable[[], bool | None], Any] | None] | None = None) -> None:
        """`special(value)` gives None, or (rule, rest) for a value that "not applicable" may validly stand for.

        The rule uses `ctx` and returns True (the report is valid), False (the item applies) or None (the deciding fact is not recorded).
        `rest` is the value that `problems` still checks after a valid report, or None for no further check."""
        m = meta[number]
        applies, names = ctx.decide(applies_spec)
        if m["optional"] is True and exempt:
            return put(number, "exempt", f"The case records a partial exemption, and item {number} ({m['name']}) is optional data.")
        if applies is False:
            return put(number, "not_applicable", f"The case records facts under which item {number} ({m['name']}) does not apply.")
        if applies is None:
            return put(number, "unable", f"The case does not record the facts that decide whether item {number} ({m['name']}) applies: {', '.join(names)}.", [f"lar_context.{n}" for n in names])
        if _absent(value):
            return put(number, "unable", f"The case records no value for item {number} ({m['name']}).", [f"lar.{field_name}"])
        rule = special(value) if special else None
        if rule is not None:
            valid, fact_names = ctx.decide(rule[0])
            if valid is None:
                return put(number, "unable", f"Item {number} ({m['name']}) is reported not applicable, and the case does not record: {', '.join(fact_names)}.",
                           [f"lar_context.{n}" for n in fact_names])
            if not valid:
                return put(number, "not_satisfied", f"Item {number} ({m['name']}) is reported not applicable, and the recorded facts say it applies.")
            bad = problems(rule[1]) if rule[1] is not None else []
            return put(number, "not_satisfied" if bad else "satisfied", _sentence(bad) if bad else "")
        if value == NA:
            return put(number, "not_satisfied", f"Item {number} ({m['name']}) is reported not applicable, and the recorded facts say it applies.")
        bad = problems(value)
        put(number, "not_satisfied" if bad else "satisfied", _sentence(bad) if bad else "")

    enum = lambda allowed: (lambda v: [] if v in allowed else [f"The value '{v}' is not one of {sorted(allowed)}."])  # noqa: E731
    number = lambda minimum=None, exclusive=False: (lambda v: [] if _num(v, minimum, exclusive) else [f"The value {_show(v)} is not a number" + ("" if minimum is None else f" {'greater than' if exclusive else 'of at least'} {minimum}") + "."])  # noqa: E731
    integer = lambda minimum=0: (lambda v: [] if _int(v, minimum) else [f"The value {_show(v)} is not a whole number of at least {minimum}."])  # noqa: E731
    text = lambda v: [] if isinstance(v, str) and v.strip() else ["The value is empty or is not text."]  # noqa: E731
    flag = lambda v: [] if isinstance(v, bool) else [f"The value {_show(v)} is not true or false."]  # noqa: E731

    # 1 ULI (the identifier itself is optional data; a NULI may replace it when partially exempt)
    uli, nuli = lar.get("uli"), lar.get("nuli")
    if meta[1]["optional"] == "partial" and exempt and _absent(uli) and not _absent(nuli):
        bad = [] if isinstance(nuli, str) and re.fullmatch(r"[A-Za-z0-9]{1,%d}" % limits["nuli_max_length"], nuli) else [f"The NULI is not 1 to {limits['nuli_max_length']} letters and numerals."]
        put(1, "not_satisfied" if bad else "satisfied", _sentence(bad))
    elif meta[1]["optional"] == "partial" and not exempt and _absent(uli) and not _absent(nuli):
        put(1, "not_satisfied", "The case gives a NULI and no ULI, and records no valid partial exemption.")
    else:
        judge(1, True, uli, lambda v: valid_uli(v, limits) if isinstance(v, str) else ["The ULI is not text."], field_name="uli")
    # 2-3
    judge(2, True, lar.get("loan_type_government_program"), enum({"not_insured_or_guaranteed", "fha", "va", "rhs_fsa"}), field_name="loan_type_government_program")
    judge(3, True, lar.get("loan_purpose"), lambda v: enum({"home_purchase", "home_improvement", "refinance", "cash_out_refinance", "other"})(v)
          + ([f"The register loan purpose differs from the case loan purpose '{case['loan_purpose']}'."] if case.get("loan_purpose") and v != case["loan_purpose"] else []), field_name="loan_purpose")

    # 4 preapproval
    def preapproval(v: Any) -> list[str]:
        if v not in ("requested", "not_requested"):
            return [f"The value {_show(v)} is not requested or not_requested."]
        if v == "requested":
            bad = []
            if case.get("loan_purpose") not in (None, "home_purchase"):
                bad.append(f"The register reports a preapproval request, and the case records the loan purpose '{case['loan_purpose']}'.")
            if case.get("credit_structure") == "open_end":
                bad.append("The register reports a preapproval request for an open-end line of credit.")
            if case.get("reverse_mortgage") is True:
                bad.append("The register reports a preapproval request for a reverse mortgage.")
            if ctx.flags.get("is_multifamily") is True:
                bad.append("The register reports a preapproval request for a multifamily dwelling.")
            if taken in ("purchased", "denied", "withdrawn", "closed_incomplete"):
                bad.append(f"The register reports a preapproval request, and the case records the action {taken}.")
            return bad
        if v == "not_requested" and taken in PREAPPROVAL_ACTIONS:
            return [f"The register reports no preapproval request, and the case records the action {taken}."]
        return []
    pre_value = lar.get("preapproval")
    pre_unknown = [n for n, known in (("reverse_mortgage", case.get("reverse_mortgage")), ("lar_context.is_multifamily", ctx.flags.get("is_multifamily"))) if known is None]
    if pre_value == "requested" and pre_unknown and not preapproval(pre_value):
        put(4, "unable", f"The register reports a preapproval request, and the case does not record: {', '.join(pre_unknown)}.", pre_unknown)
    else:
        judge(4, True, pre_value, preapproval, field_name="preapproval")

    # 5 construction method, which must agree with the manufactured home fact
    def construction(v: Any) -> list[str]:
        bad = enum({"site_built", "manufactured_home"})(v)
        manufactured = ctx.flags.get("is_manufactured_home")
        if not bad and manufactured is not None and (v == "manufactured_home") != manufactured:
            bad = [f"The construction method '{v}' differs from the is_manufactured_home fact of the case."]
        return bad
    judge(5, True, lar.get("construction_method"), construction, field_name="construction_method")
    judge(6, True, lar.get("occupancy_type"), enum({"principal_residence", "second_residence", "investment_property"}), field_name="occupancy_type")
    # 7 amount equals the case amount
    judge(7, True, lar.get("loan_amount"), lambda v: [] if _num(v, 0, True) and float(v) == float(case["amount"]) else [f"The register loan amount differs from the case amount {case['amount']}."], field_name="loan_amount")
    # 8 action taken and date: the result of HMDA-ACTION
    put(8, {"satisfied": "satisfied", "not_satisfied": "not_satisfied"}.get(action["outcome"], "unable"), action["message"])

    # 9 location: address (optional data), state/county (MSA with an office, or CRA data reporting), census tract (county over 30,000)
    m9 = meta[9]
    in_msa = ctx.get("property_in_msa_with_office")
    cra = None if in_msa else ctx.get("subject_to_cra_data_reporting")
    needed = True if in_msa or cra else (False if in_msa is False and cra is False else None)
    bad9, unknown9 = [], []
    address = lar.get("property_address")
    if not (exempt and m9["optional"] == "partial"):
        if _absent(address):
            unknown9.append("lar.property_address")
        elif address == NA:
            known = ctx.get("property_address_known")
            if known is None:
                unknown9.append("lar_context.property_address_known")
            elif known:
                bad9.append("The register reports the street address as not applicable, and the case records that the address is known.")

    def location_na(part: str) -> None:
        """A part of the location that is "not applicable": valid for an application whose part was not known (comments 4(a)(9)(ii)(A)-1, (B)-2, (C)-2)."""
        known = ctx.get("property_location_known") if taken not in ACTIONS_LOAN else True
        if known is None:
            unknown9.append("lar_context.property_location_known")
        elif known:
            bad9.append(f"The register reports the {part} as not applicable, and the property location is known.")
    if needed is None:
        if in_msa is None:
            unknown9.append("lar_context.property_in_msa_with_office")
        if cra is None:
            unknown9.append("lar_context.subject_to_cra_data_reporting")
    if needed is not False:
        state, county, tract = lar.get("property_state"), lar.get("property_county"), lar.get("property_census_tract")
        if needed:
            unknown9 += [f"lar.{f}" for f in ("property_state", "property_county") if _absent(lar.get(f))]
        if state == NA:
            location_na("State")
        elif not _absent(state) and not re.fullmatch(r"[A-Za-z]{2}", str(state)):
            bad9.append(f"The state {_show(state)} is not a 2-letter code.")
        if county == NA:
            location_na("county")
        big_county = ctx.get("county_population_over_30000")
        if big_county is not False:
            if tract == NA:
                location_na("census tract")
            elif not _absent(tract) and not re.fullmatch(r"[0-9]{11}", str(tract)):
                bad9.append(f"The census tract {_show(tract)} is not an 11-digit code, and the county population is over 30,000.")
            elif _absent(tract) and needed and big_county:
                unknown9.append("lar.property_census_tract")
        if big_county is None and needed:
            unknown9.append("lar_context.county_population_over_30000")
    unknown9 = list(dict.fromkeys(unknown9))
    if bad9:
        put(9, "not_satisfied", _sentence(bad9))
    elif unknown9:
        put(9, "unable", f"The case does not record what item 9 ({m9['name']}) needs: {', '.join(unknown9)}.", unknown9)
    else:
        put(9, "satisfied")

    # 10 applicant demographics, age, income: invalid values fail; missing pieces cannot be determined
    mode = ctx.flags.get("application_mode")
    invalid, gaps = _demographic_problems(lar.get("applicant"), "applicant", "applicant", ctx.get("applicant_is_natural_person"), appendix, mode, purchased)
    has_co, co = ctx.get("co_applicant_present"), lar.get("co_applicant")
    if has_co is None:
        gaps.append("lar_context.co_applicant_present")
    if has_co is False:
        if _absent(co):
            gaps.append("co_applicant.none")
        elif co != "none":
            invalid.append("The case records no co-applicant, and the report does not say that there is none.")
    elif co == "none":
        if has_co:
            invalid.append("The case records a co-applicant, and the report says that there is none.")
    elif has_co or not _absent(co):
        co_invalid, co_gaps = _demographic_problems(co, "co_applicant", "co-applicant", ctx.get("co_applicant_is_natural_person"), appendix, mode, purchased)
        invalid += co_invalid
        gaps += co_gaps
    applicant_natural = ctx.get("applicant_is_natural_person")
    age_ctx = [("age", "age", "applicant_is_natural_person", applicant_natural)]
    if has_co is not False and co != "none":
        age_ctx.append(("co_applicant_age", "co-applicant age", "co_applicant_is_natural_person", ctx.get("co_applicant_is_natural_person")))
    for field, label, natural_fact, natural in age_ctx:
        age = lar.get(field)
        if _absent(age):
            if not purchased:
                gaps.append(field)
        elif age == NA:
            if not purchased and natural is not False:
                if natural is None:
                    gaps.append(f"lar_context.{natural_fact}")
                else:
                    invalid.append(f"The {label} is reported not applicable, and the case records a natural person on a loan that is not purchased.")
        elif natural is False:
            invalid.append(f"The {label} is reported as a value, and the case records a person who is not a natural person.")
        elif not (_int(age, 0) and age <= limits["max_age_years"]):
            invalid.append(f"The {label} value {_show(age)} is not a whole number of years.")
    considered, income = ctx.get("income_considered"), lar.get("income")
    if considered is None and not purchased:
        gaps.append("lar_context.income_considered")
    if _absent(income):
        if considered and not purchased:
            gaps.append("income")
    elif income == NA:
        if considered and not purchased:
            # "Not applicable" is valid for a multifamily dwelling, an employee loan or an applicant who is not a natural person
            # (comments 4(a)(10)(iii)-8, -3 and -7). Each fact that is false must be recorded before the report is wrong.
            reasons = {"is_multifamily": True, "loan_to_employee": True, "applicant_is_natural_person": False}
            if has_co is not False:
                reasons["co_applicant_is_natural_person"] = False
            facts = {name: ctx.get(name) for name in reasons}
            if not any(facts[name] is value for name, value in reasons.items()):
                missing = [f"lar_context.{name}" for name in reasons if facts[name] is None]
                if missing:
                    gaps += missing
                else:
                    invalid.append("The income is reported not applicable, and the recorded facts say that income was relied on.")
    elif considered is False:
        invalid.append("The register reports an income, and the case records that the credit decision did not consider income.")
    elif applicant_natural is False:
        invalid.append("The register reports an income, and the case records an applicant who is not a natural person.")
    elif not _num(income):
        invalid.append(f"The income {_show(income)} is not a number.")
    gaps = list(dict.fromkeys(gaps))
    if invalid:
        put(10, "not_satisfied", _sentence(invalid))
    elif gaps:
        put(10, "unable", f"The case does not record what item 10 ({meta[10]['name']}) needs: " + ", ".join(gaps) + ".",
            [g if g.startswith("lar_context.") else f"lar.{g}" for g in gaps])
    else:
        put(10, "satisfied")
    # 11 purchaser type (loans sold in the same calendar year)
    judge(11, lambda: ctx.get("sold_same_year") if taken in ACTIONS_LOAN else False, lar.get("purchaser_type"), text, field_name="purchaser_type")
    # 12 rate spread: the result of HMDA-RATE-SPREAD
    if meta[12]["optional"] is True and exempt and rate_spread["outcome"] not in ("not_satisfied", "unable_to_determine"):
        put(12, "exempt", "Rate spread is optional data for a partially exempt institution.")
    elif rate_spread["outcome"] == "does_not_apply":
        put(12, "not_applicable", rate_spread["message"])
    else:
        put(12, {"satisfied": "satisfied", "not_satisfied": "not_satisfied"}.get(rate_spread["outcome"], "unable"), rate_spread["message"])
    # 13-14
    judge(13, lambda: ctx.need("subject_to_hoepa") if taken in ACTIONS_LOAN else False, lar.get("hoepa_status"), enum({"high_cost_mortgage", "not_high_cost_mortgage"}), field_name="hoepa_status")
    judge(14, True, lar.get("lien_status"), enum({"first_lien", "subordinate_lien"}), field_name="lien_status")
    # 15-16
    def credit_scores(v: Any) -> list[str]:
        scores = v if isinstance(v, list) else []
        if not scores:
            return ["The register lists no credit score with a model name and version."]
        return [f"Score entry {i + 1} lacks a numeric score, a model name or a version." for i, s in enumerate(scores)
                if not (isinstance(s, dict) and _num(s.get("score"), 0) and text(s.get("model")) == [] and text(s.get("version")) == [])]
    judge(15, lambda: ctx.need("credit_score_relied_on") if not purchased else False, lar.get("credit_scores"), credit_scores, field_name="credit_scores")
    reasons = lar.get("denial_reasons") or case.get("denial_reasons")
    judge(16, taken in ("denied", "preapproval_denied"), reasons,
          lambda v: [] if isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v) else ["The denial reasons are not a list of non-empty text."], field_name="denial_reasons")
    item16 = results[-1]
    if item16.status in ("satisfied", "not_satisfied") and isinstance(reasons, list) and len(reasons) > max_denial_reasons:
        item16.status = "not_satisfied"
        item16.over_limit = f"The register reports {len(reasons)} denial reasons; the limit of the pack is {max_denial_reasons}."
    # 17-20 Regulation Z disclosure-based items
    disclosed = ctx.flags.get("subject_to_1026_19f")

    def costs_apply() -> bool | None:
        """Item 17: total loan costs with a disclosure; else total points and fees, except for a purchased loan."""
        if taken not in ACTIONS_LOAN:
            return False
        in_43c = ctx.get("subject_to_1026_43c")
        if in_43c is False:
            return False
        in_19f = ctx.get("subject_to_1026_19f")
        if purchased and in_19f is False:
            return False
        return None if in_43c is None or in_19f is None else True

    cost_field = "total_points_and_fees" if disclosed is False else "total_loan_costs"
    judge(17, costs_apply, lar.get(cost_field), number(0), field_name=cost_field)
    in_19f = lambda: ctx.need("subject_to_1026_19f") if taken in ACTIONS_LOAN else False   # noqa: E731
    judge(18, in_19f, lar.get("total_borrower_paid_charges"), number(0), field_name="total_borrower_paid_charges")
    judge(19, in_19f, lar.get("discount_points"), number(0), field_name="discount_points")
    judge(20, in_19f, lar.get("lender_credits"), number(0), field_name="lender_credits")
    # 21-28
    judge(21, taken in ACTIONS_PRICED, lar.get("interest_rate"), lambda v: [] if _num(v, 0, True) and v < limits["percentage_upper_bound"] else [f"The interest rate {_show(v)} is not above 0 and below {limits['percentage_upper_bound']}."], field_name="interest_rate")
    def na_report(fact: str, valid_when: bool) -> Callable[[Any], tuple[Callable[[], bool | None], Any] | None]:
        """A report of "not applicable" is valid when the context fact has the value `valid_when`."""
        def special(v: Any) -> tuple[Callable[[], bool | None], Any] | None:
            def rule() -> bool | None:
                known = ctx.get(fact)
                return None if known is None else known is valid_when
            return (rule, None) if v == NA else None
        return special

    # Item 22 exists for a loan subject to Regulation Z, except a reverse mortgage or a purchased loan (1003.4(a)(22)).
    # A fact of the case that is not recorded leaves the item open. A business purpose with `subject_to_reg_z` true is a conflict.
    reg_z, reverse = case.get("subject_to_reg_z"), case.get("reverse_mortgage")
    conflict22 = case.get("business_commercial_purpose") == "primarily" and reg_z is True
    if purchased or reg_z is False or reverse is True:
        applies22: bool | None = False
    elif conflict22 or reg_z is None or reverse is None:
        applies22 = None
    else:
        applies22 = True
    if applies22 is None and not (meta[22]["optional"] is True and exempt):
        if conflict22:
            put(22, "unable", "The case records a primarily business or commercial purpose and also records that the loan is subject to Regulation Z.",
                ["subject_to_reg_z", "business_commercial_purpose"])
        else:
            names22 = [n for n, v in (("subject_to_reg_z", reg_z), ("reverse_mortgage", reverse)) if v is None]
            put(22, "unable", f"The case does not record the facts that decide whether item 22 ({meta[22]['name']}) applies: {', '.join(names22)}.", names22)
    else:
        judge(22, True if applies22 is None else applies22, lar.get("prepayment_penalty_term_months"), integer(0),
              field_name="prepayment_penalty_term_months", special=na_report("has_prepayment_penalty", False))
    judge(23, lambda: ctx.need("dti_relied_on") if not purchased else False, lar.get("debt_to_income_ratio"), number(0), field_name="debt_to_income_ratio")
    judge(24, lambda: ctx.need("cltv_relied_on") if not purchased else False, lar.get("combined_loan_to_value_ratio"), number(0), field_name="combined_loan_to_value_ratio")
    judge(25, True, lar.get("loan_term_months"), integer(1), field_name="loan_term_months", special=na_report("has_definite_term", False))
    judge(26, lambda: ctx.need("rate_may_change"), lar.get("introductory_rate_period_months"), integer(1), field_name="introductory_rate_period_months")
    judge(27, True, lar.get("non_amortizing_features"), lambda v: [] if isinstance(v, dict) and all(isinstance(v.get(k), bool) for k in ("balloon_payment", "interest_only_payments", "negative_amortization", "other_non_fully_amortizing")) else ["The register does not give true or false for each of the four non-amortizing features."], field_name="non_amortizing_features")
    judge(28, lambda: ctx.need("value_relied_on"), lar.get("property_value"), number(0, True), field_name="property_value")
    # 29-32
    def manufactured_home_only() -> bool | None:
        """Items 29-30 apply to a manufactured home that is not a multifamily dwelling."""
        manufactured, multifamily = ctx.get("is_manufactured_home"), ctx.get("is_multifamily")
        if manufactured is False or multifamily is True:
            return False
        return None if manufactured is None or multifamily is None else True
    judge(29, manufactured_home_only, lar.get("manufactured_home_secured_property_type"), enum({"manufactured_home_and_land", "manufactured_home_not_land"}), field_name="manufactured_home_secured_property_type")
    judge(30, manufactured_home_only, lar.get("manufactured_home_land_property_interest"), enum({"direct_ownership", "indirect_ownership", "paid_leasehold", "unpaid_leasehold"}), field_name="manufactured_home_land_property_interest")
    def total_units(v: Any) -> list[str]:
        bad = integer(1)(v)
        if not bad and v < limits["multifamily_minimum_units"] and ctx.get("is_multifamily") is True:
            return [f"The register reports {v} total units for a multifamily dwelling, fewer than {limits['multifamily_minimum_units']}."]
        return bad
    judge(31, True, lar.get("total_units"), total_units, field_name="total_units")

    def affordable_units(v: Any) -> list[str]:
        total = lar.get("total_units")
        if _int(v, 0) and _int(total, 1) and v > total:
            return [f"The register reports {v} affordable units, more than the {total} total units."]
        return integer(0)(v)
    judge(32, lambda: ctx.need("is_multifamily"), lar.get("multifamily_affordable_units"), affordable_units, field_name="multifamily_affordable_units")
    # 33-38
    def channel_na(v: Any) -> tuple[Callable[[], bool | None], Any] | None:
        """Item 33: the second fact is "not applicable" for an application whose initial payee was not determined (comment 4(a)(33)(ii)-2)."""
        if not (isinstance(v, dict) and v.get("initially_payable_to_institution") == NA):
            return None

        def rule() -> bool | None:
            if taken in ACTIONS_LOAN:
                return False
            determined = ctx.get("initially_payable_determined")
            return None if determined is None else determined is False
        return rule, {**v, "initially_payable_to_institution": True}

    judge(33, not purchased, lar.get("application_channel"), lambda v: [] if isinstance(v, dict) and all(isinstance(v.get(k), bool) for k in ("submitted_directly", "initially_payable_to_institution")) else ["The register does not give true or false for submitted_directly and initially_payable_to_institution."], field_name="application_channel",
          special=channel_na)

    def nmlsr_na(v: Any) -> tuple[Callable[[], bool | None], Any] | None:
        """Item 34: "not applicable" when the originator has no NMLSR identifier, or for a purchased loan that predates the identifier (comments 4(a)(34)-2 and -4)."""
        def rule() -> bool | None:
            has_id = ctx.get("mlo_has_nmlsr_id")
            if has_id is False:
                return True
            before = ctx.get("purchased_before_nmlsr_dates") if purchased else False
            if before is True:
                return True
            return None if has_id is None or before is None else False
        return (rule, None) if v == NA else None

    judge(34, True, lar.get("nmls_identifier"), text, field_name="nmls_identifier", special=nmlsr_na)
    judge(35, lambda: ctx.need("aus_used") if not purchased else False, lar.get("automated_underwriting"), lambda v: [] if isinstance(v, dict) and text(v.get("system")) == [] and text(v.get("result")) == [] else ["The register gives no AUS name or no AUS result."], field_name="automated_underwriting")
    if reverse is None:         # the item is compared with a fact of the case; it does not assume "not a reverse mortgage"
        put(36, "unable", f"The case does not record the reverse_mortgage fact that item 36 ({meta[36]['name']}) is checked against.",
            ["reverse_mortgage"] + (["lar.reverse_mortgage"] if _absent(lar.get("reverse_mortgage")) else []))
    else:
        judge(36, True, lar.get("reverse_mortgage"), lambda v: flag(v) or ([] if reverse == v else ["The register value differs from the reverse_mortgage fact of the case."]), field_name="reverse_mortgage")
    judge(37, True, lar.get("open_end_line_of_credit"), lambda v: flag(v) or ([] if (case["credit_structure"] == "open_end") == v else ["The register value differs from the credit structure of the case."]), field_name="open_end_line_of_credit")
    business = case.get("business_commercial_purpose")
    judge(38, True, lar.get("business_or_commercial_purpose"), lambda v: flag(v) or ([] if business in (None, "undetermined") or (business == "primarily") == v else ["The register value differs from the business purpose of the case."]), field_name="business_or_commercial_purpose")
    if results[-1].status == "satisfied" and business in (None, "undetermined"):
        results[-1] = Item(38, "unable", f"The case does not decide the business or commercial purpose that item 38 ({meta[38]['name']}) is checked against.",
                           ["business_commercial_purpose.register"])     # its own field: coverage can be settled without it
    results.sort(key=lambda r: r.number)
    return results
