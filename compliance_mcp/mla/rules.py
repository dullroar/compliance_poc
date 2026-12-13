"""Deterministic evaluator for the Military Lending Act.

It follows the regime specification `specs/regimes/mla.md` (32 CFR 232.1 to 232.8 and 10 U.S.C. 987).
Each rule ID is a requirement ID of that file.

The facts come from the case. A fact that is not recorded is never compliance. A recorded failure wins over a missing fact.
The evaluator does not calculate the MAPR, does not query the covered-borrower database and does not judge a contract term.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.11"
PACK_DIR = Path(__file__).resolve().parent / "pack"

_PURPOSE = "MLA-COVERAGE-PURPOSE"
_EXCEPTION = "MLA-COVERAGE-EXCEPTION"
_BORROWER = "MLA-COVERAGE-BORROWER"
_SAFE_HARBOR = "MLA-STATUS-SAFE-HARBOR"
_COVERAGE = (_PURPOSE, _EXCEPTION, _BORROWER)
_STATUS_RULES = (_SAFE_HARBOR, "MLA-STATUS-NO-LOOKBACK")
_SAFE_METHODS = ("dod_database", "consumer_report_indicator")
_LISTED_CHARGES = (
    "credit_insurance", "debt_cancellation", "debt_suspension", "ancillary_product", "finance_charge", "application_fee",
    "participation_fee")
# 32 CFR 232.4(d)(2): the bona fide fee exclusion does not apply to these.
_NEVER_BONA_FIDE = ("credit_insurance", "debt_cancellation", "debt_suspension", "ancillary_product")


def _pack() -> Pack:
    return load_pack("mla", PACK_DIR, ("thresholds", "authorities"))


def validate_mla_rule_pack() -> None:
    _pack()


def validate_mla_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "MLA decision record")


def _all(*values: bool | None) -> bool | None:
    """False when one value is false, else None when one is not known, else True."""
    if False in values:
        return False
    return None if None in values else True


def _any(*values: bool | None) -> bool | None:
    """True when one value is true, else None when one is not known, else False."""
    if True in values:
        return True
    return None if None in values else False


def _not(value: bool | None) -> bool | None:
    return None if value is None else not value


class _Case:
    """Reads the facts of a case and keeps the record of the facts used and the facts missing."""

    def __init__(self, case: dict[str, Any], facts: list, missing: list, values: dict[str, Any] | None):
        self.case, self.facts, self.missing, self.values = case, facts, missing, values
        self.outcomes: dict[str, str] = {}
        self._used: set[str] = set()
        self._absent: set[str] = set()

    def used(self, name: str, value: Any) -> Any:
        if value is not None and name not in self._used:
            self._used.add(name)
            self.facts.append({"field": name, "value": value})
        return value

    def get(self, path: str) -> Any:
        """The value at a dotted path, or None when it is not recorded."""
        value: Any = self.case
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        return self.used(path, None if value == "" else value)

    def need(self, path: str, unknown: list[str]) -> Any:
        value = self.get(path)
        if value is None:
            unknown.append(path)
        return value

    def date(self, path: str) -> date | None:
        value = self.get(path)
        return None if value is None else as_date(value, path)

    def need_date(self, path: str, unknown: list[str]) -> date | None:
        value = self.need(path, unknown)
        return None if value is None else as_date(value, path)

    def value(self, name: str, unknown: list[str]) -> Any:
        """A value of the regulation from the pack, for the date that selects the pack values."""
        if self.values is None:
            unknown.append("pack_values_for_obligation_date")
            return None
        return self.values[name]

    def result(self, rule_id: str, outcome: str, message: str) -> dict[str, Any]:
        self.outcomes[rule_id] = outcome
        return rule(rule_id, outcome, "regulatory", message)

    def unable(self, rule_id: str, unknown: list[str], message: str) -> dict[str, Any]:
        for field in unknown:
            if field not in self._absent:
                self._absent.add(field)
                self.missing.append({"field": field, "reason": f"needed to test {rule_id}"})
        return self.result(rule_id, "unable_to_determine", message)

    def verdict(self, rule_id: str, failed: bool, unknown: list[str], message: str, review: bool = False) -> dict[str, Any]:
        """A recorded failure wins. A recorded matter for a reviewer comes next. Then each unrecorded fact is reported."""
        if failed:
            return self.result(rule_id, "not_satisfied", message)
        if review:
            return self.result(rule_id, "review_required", message)
        if unknown:
            return self.unable(rule_id, unknown, message)
        return self.result(rule_id, "satisfied", message)


# Coverage

def _coverage_purpose(c: _Case) -> dict[str, Any]:
    message = "The credit is for a personal, family or household purpose, with a finance charge or over four installments."
    unknown: list[str] = []
    person = c.need("borrower_is_natural_person", unknown)
    purpose = c.need("primary_purpose", unknown)
    charge, count = c.get("has_finance_charge"), c.get("installments")
    most = c.value("installments_without_finance_charge_maximum", unknown)
    costed = _any(charge, None if count is None or most is None else count > most)
    if person is False or purpose not in (None, "consumer") or costed is False:
        return c.result(_PURPOSE, "does_not_apply", message)
    if costed is None:
        unknown += [name for name, value in (("has_finance_charge", charge), ("installments", count)) if value is None]
    if unknown:
        return c.unable(_PURPOSE, unknown, message)
    return c.result(_PURPOSE, "applies", message)


def _purchase_exception(c: _Case, express: str, secured: str, unknown: list[str]) -> bool | None:
    """Whether a purchase exception is true. A purchase credit that also finances another amount is no exception."""
    first, second = c.get(express), c.get(secured)
    both = _all(first, second)
    if both is False:
        return False
    other = c.get("purchase_credit_has_other_money") if both else None
    if both and other is not None:
        return not other
    unknown += [name for name, value in ((express, first), (secured, second)) if value is None]
    if both:  # not recorded whether the credit finances another amount
        unknown.append("purchase_credit_has_other_money")
    return None


def _coverage_exception(c: _Case) -> dict[str, Any]:
    message = "No exception removes the credit from consumer credit (32 CFR 232.3(f)(2))."
    unknown: list[str] = []
    dwelling = c.need("secured_by_dwelling", unknown)
    exempt = c.need("regulation_z_exempt_or_not_subject", unknown)
    vehicle = _purchase_exception(c, "vehicle_purchase_express", "secured_by_purchased_vehicle", unknown)
    goods = _purchase_exception(c, "property_purchase_express", "secured_by_purchased_property", unknown)
    if True in (dwelling, exempt, vehicle, goods):
        return c.result(_EXCEPTION, "does_not_apply", message)
    if unknown:
        return c.unable(_EXCEPTION, unknown, message)
    return c.result(_EXCEPTION, "applies", message)


# Borrower status

def _borrowers(c: _Case) -> list[dict[str, Any]]:
    """The borrowers, with the facts of each recorded as used."""
    found = c.case.get("borrowers") or []
    for item in found:
        label = f"borrowers[{item['id']}]"
        for name, value in item.items():
            if name != "id":
                c.used(f"{label}.{name}", value)
    return found


def _conclusive_timing(c: _Case, checked: date | None, unknown: list[str]) -> bool | None:
    """Whether the check was made in one of the permitted times (32 CFR 232.5(b)(3))."""
    before = c.value("safe_harbor_days_before", unknown)
    limit = c.value("firm_offer_response_days", unknown)
    initiated, applied = c.date("initiation_date"), c.date("application_date")
    offered, answered = c.date("firm_offer_date"), c.date("firm_offer_response_date")
    if checked is None:
        unknown.append("borrowers.status_check.date")
        return None
    if before is None or limit is None:
        return None
    obligated = c.date("obligation_date")
    waiting = False
    for event in (initiated, applied):
        if event is None or checked < event - timedelta(days=before):
            continue
        if checked <= event:
            return True
        # After the initiation or application date, the check is in time up to the obligation date.
        if obligated is None:
            waiting = True
        elif checked <= obligated:
            return True
    if waiting:  # A rule-specific name, because MLA-DISCLOSURE-TIMING also needs the obligation date (MLA-F10).
        unknown.append("borrowers.status_check.obligation_date")
        return None
    # A firm offer: the check is made when the lender makes the offer, and the response is in time.
    if offered and checked == offered:
        if answered is None:
            unknown.append("firm_offer_response_date")
            return None
        if answered - offered <= timedelta(days=limit):
            return True
    if initiated is None and applied is None:
        # A necessary date is not recorded, also when the case records a firm offer (MLA-F18 item 1).
        unknown.append("application_date")
        return None
    return False


def _determination(c: _Case, check: dict[str, Any]) -> tuple[str, list[str]]:
    """Whether the determination of a status check is conclusive: satisfied, review_required or unable_to_determine."""
    unknown: list[str] = []
    method = check.get("method")
    if method is None:
        unknown.append("borrowers.status_check.method")
        return "unable_to_determine", unknown
    if method not in _SAFE_METHODS:
        return "review_required", unknown
    checked = check.get("date")
    in_time = _conclusive_timing(c, None if checked is None else as_date(checked, "status_check.date"), unknown)
    kept = check.get("record_kept")
    if kept is None:
        unknown.append("borrowers.status_check.record_kept")
    if in_time is False or kept is False:
        return "review_required", []
    return ("unable_to_determine" if unknown else "satisfied"), unknown


def _member(item: dict[str, Any], unknown: list[str]) -> bool | None:
    """Whether the recorded facts show a covered member on the obligation date (32 CFR 232.3(g)(2))."""
    duty, short = item.get("active_duty"), item.get("active_duty_order_30_days_or_fewer")
    reserve = item.get("active_guard_reserve")
    member = _any(_all(duty, _not(short)), reserve)
    if member is None:
        names = (("active_duty", duty), ("active_duty_order_30_days_or_fewer", short if duty is not False else False),
                 ("active_guard_reserve", reserve))
        unknown += [f"borrowers.{name}" for name, value in names if value is None]
    return member


def _borrower_status(c: _Case, item: dict[str, Any]) -> tuple[str, list[str]]:
    """The coverage of one borrower: applies, does_not_apply or unable_to_determine."""
    check = item.get("status_check") or {}
    result = check.get("result")
    # An inconclusive result is not a determination. The recorded facts decide.
    conclusive = result in ("covered", "not_covered") and _determination(c, check)[0] == "satisfied"
    if conclusive:
        return ("applies" if result == "covered" else "does_not_apply"), []
    unknown: list[str] = []
    member = _member(item, unknown)
    dependent = item.get("dependent_of_covered_member")
    if dependent is None:
        unknown.append("borrowers.dependent_of_covered_member")
    recorded = _any(member, dependent)
    if recorded is True:
        return "applies", []
    if recorded is False:
        if result != "covered":
            return "does_not_apply", []
        # The facts and a check that is not conclusive disagree.
        return "unable_to_determine", ["borrowers.conclusive_status_determination"]
    return "unable_to_determine", unknown


def _coverage_borrower(c: _Case) -> dict[str, Any]:
    message = "A borrower was a covered member or a dependent on the obligation date (32 CFR 232.3(g))."
    found = _borrowers(c)
    if not found:
        return c.unable(_BORROWER, ["borrowers"], message)
    results = [_borrower_status(c, item) for item in found]
    states = {state for state, _ in results}
    if "applies" in states:
        return c.result(_BORROWER, "applies", message)
    if states == {"does_not_apply"}:
        return c.result(_BORROWER, "does_not_apply", message)
    unknown = [name for state, names in results if state == "unable_to_determine" for name in names]
    return c.unable(_BORROWER, list(dict.fromkeys(unknown)), message)


def _safe_harbor(c: _Case) -> dict[str, Any]:
    message = "A determination that a borrower is not covered is conclusive only with a safe harbor method (232.5(b))."
    found = _borrowers(c)
    if not found:
        return c.unable(_SAFE_HARBOR, ["borrowers"], message)
    states: set[str] = set()
    unknown: list[str] = []
    for item in found:
        if not item.get("status_check"):
            continue  # The case records no check, so the lender relies on none (MLA-F18 item 2).
        check = item["status_check"]
        result, method = check.get("result"), check.get("method")
        if result in ("covered", "inconclusive") or (result is None and method == "none"):
            continue  # The lender does not rely on a determination that the borrower is not covered.
        if result is None:
            states.add("unable_to_determine")
            unknown.append("borrowers.status_check.result")
            continue
        state, names = _determination(c, check)
        states.add(state)
        unknown += names
    for outcome in ("review_required", "unable_to_determine", "satisfied"):
        if outcome in states:
            if outcome == "unable_to_determine":
                return c.unable(_SAFE_HARBOR, list(dict.fromkeys(unknown)), message)
            return c.result(_SAFE_HARBOR, outcome, message)
    return c.result(_SAFE_HARBOR, "does_not_apply", message)


def _no_lookback(c: _Case) -> dict[str, Any]:
    rid = "MLA-STATUS-NO-LOOKBACK"
    message = "No query of the Department database after the obligation asks for the earlier status (232.5(b)(2)(i)(B))."
    queries = c.get("database_queries")
    if queries is None:
        return c.unable(rid, ["database_queries"], message)
    unknown: list[str] = []
    failed = False
    obligated = c.date("obligation_date") if queries else None
    if queries and obligated is None:
        unknown.append("database_queries.obligation_date")
    for item in queries:
        asked, as_of = item.get("query_date"), item.get("status_as_of_date")
        asked = None if asked is None else as_date(asked, "query_date")
        as_of = None if as_of is None else as_date(as_of, "status_as_of_date")
        if asked is None:
            unknown.append("database_queries.query_date")
        if asked and obligated and asked <= obligated:
            continue
        if as_of is None:
            unknown.append("database_queries.status_as_of_date")
        elif asked and obligated and as_of <= obligated:
            failed = True
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), message)


# Cost of the credit

def _maprs(c: _Case, unknown: list[str], prefix: str = "") -> list[float]:
    """Each recorded MAPR. An open-end case can give one for each billing cycle.

    The type of credit decides the necessary value. Closed-end credit needs `mapr`. Open-end credit needs `mapr` at the
    opening of the account. A billing cycle value never replaces `mapr`, but each recorded one is tested.
    """
    single, cycles = c.get("mapr"), c.get("billing_cycle_maprs") or []
    found = [value for value in (single, *cycles) if value is not None]
    # The prefix gives the second rule that needs these facts its own field names (MLA-F10).
    kind = c.get("credit_type")
    if kind is None:
        unknown.append(f"{prefix}credit_type")
    if kind in ("closed_end", "open_end") and single is None:
        unknown.append(f"{prefix}mapr")
    elif single is None and not found:
        unknown.append(f"{prefix}mapr")
    if None in cycles:
        unknown.append(f"{prefix}billing_cycle_maprs")
    return found


def _rate_cap(c: _Case) -> dict[str, Any]:
    rid = "MLA-RATE-CAP"
    message = "The MAPR is not greater than 36 percent (32 CFR 232.4(b); 10 U.S.C. 987(b))."
    unknown: list[str] = []
    cap = c.value("mapr_cap_percent", unknown)
    found = _maprs(c, unknown)
    failed = cap is not None and any(value > cap for value in found)
    return c.verdict(rid, failed, unknown, message)


def _finance_charge_conflict(c: _Case, charges: list) -> bool:
    """Whether the case records a finance charge and the list has no charge of that type (conflict)."""
    return c.get("has_finance_charge") is True and not any(item.get("type") == "finance_charge" for item in charges)


def _application_fee_excluded(c: _Case, item: dict[str, Any], unknown: list[str]) -> bool:
    """The fee of a short-term, small amount loan (32 CFR 232.4(c)(1)(iii)(B)). Facts left open go to `unknown`."""
    facts = {
        "lender_is_federal_credit_union_or_insured_depository": c.get("lender_is_federal_credit_union_or_insured_depository"),
        "short_term_small_amount_loan": c.get("short_term_small_amount_loan"),
        "charges.charged_not_more_than_once_in_12_months": item.get("charged_not_more_than_once_in_12_months"),
    }
    state = _all(*facts.values())
    if state is None:
        unknown += [name for name, value in facts.items() if value is None]
    return state is not False


def _mapr_charges(c: _Case) -> dict[str, Any]:
    rid = "MLA-MAPR-CHARGES"
    message = "The MAPR counts each charge that it must count (32 CFR 232.4(c) and (d))."
    charges = c.get("charges")
    if charges is None:
        return c.unable(rid, ["charges"], message)
    failed, review = False, False
    unknown: list[str] = ["charges.finance_charge"] if _finance_charge_conflict(c, charges) else []
    for item in charges:
        kind, included = item.get("type"), item.get("included_in_mapr")
        if kind is None:
            unknown.append("charges.type")
            continue
        if kind not in _LISTED_CHARGES or included is True:
            continue
        if included is None:
            unknown.append("charges.included_in_mapr")
            continue
        if kind in _NEVER_BONA_FIDE:
            failed = True
            continue
        open_items: list[str] = []
        if kind == "application_fee" and _application_fee_excluded(c, item, open_items):
            unknown += open_items
            continue
        if item.get("excluded_as_bona_fide_fee") is not True:
            failed = True
            continue
        card, periodic = c.get("credit_card_account"), item.get("periodic_rate")
        if card is False or periodic is True:
            failed = True
            continue
        if card is None:
            unknown.append("credit_card_account")
        if periodic is None:
            unknown.append("charges.periodic_rate")
        review = review or (card is True and periodic is False)
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), message, review)


def _charges_agreed(c: _Case) -> dict[str, Any]:
    rid = "MLA-CHARGES-AGREED"
    message = "Each charge is in the agreement or note and law permits it (32 CFR 232.4(a))."
    charges = c.get("charges")
    if charges is None:  # Rule-specific names, because MLA-MAPR-CHARGES also needs the list (MLA-F10).
        return c.unable(rid, ["charges.agreement_list"], message)
    failed = False
    unknown: list[str] = ["charges.agreement_finance_charge"] if _finance_charge_conflict(c, charges) else []
    for item in charges:
        for name in ("stated_in_agreement", "permitted_by_law"):
            if item.get(name) is False:
                failed = True
            elif item.get(name) is None:
                unknown.append(f"charges.{name}")
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), message)


# Disclosures

_ITEMS = ("disclosures.mapr_statement", "disclosures.payment_obligation")


def _not_new(c: _Case) -> bool:
    """True when the case records a refinance or renewal that is not a new transaction under Regulation Z (232.6(e))."""
    return c.get("refinance.new_transaction_under_regulation_z") is False


def _provided(c: _Case, rule_id: str, path: str, message: str) -> dict[str, Any]:
    if _not_new(c):
        return c.result(rule_id, "does_not_apply", message)
    value = c.get(f"{path}.provided")
    return c.verdict(rule_id, value is False, [] if value is not None else [f"{path}.provided"], message)


def _mapr_statement(c: _Case) -> dict[str, Any]:
    return _provided(c, "MLA-DISCLOSURE-MAPR-STATEMENT", _ITEMS[0],
                     "The borrower gets a statement of the MAPR (32 CFR 232.6(a)(1) and (c)(1)).")


def _payment_obligation(c: _Case) -> dict[str, Any]:
    return _provided(c, "MLA-DISCLOSURE-PAYMENT-OBLIGATION", _ITEMS[1],
                     "The borrower gets a clear description of the payment obligation (32 CFR 232.6(a)(3)).")


def _item_times(c: _Case, paths: list[str], obligation: str = "obligation_date") -> tuple[bool, bool, list[str]]:
    """Whether an item is missing, whether an item is late, and the facts not recorded.

    `obligation` is the name that a missing obligation date gets. A second rule has its own name (MLA-F10).
    """
    missing = late = False
    unknown: list[str] = []
    for path in paths:
        if c.get(f"{path}.provided") is False:
            missing = True
            continue
        given = c.need_date(f"{path}.date", unknown)
        obligated = c.date("obligation_date")
        if obligated is None:
            unknown.append(obligation)
        if not given or not obligated or given < obligated:
            continue
        if given > obligated:
            late = True
            continue
        sent, signed = c.get(f"{path}.time"), c.get("obligation_time")
        if sent is not None and signed is not None:
            late = late or sent > signed
        elif c.get(f"{path}.given_at_obligation") is not True:
            unknown.append(f"{path}.given_at_obligation")
    return missing, late, unknown


def _timed(c: _Case, rid: str, paths: list[str], message: str, obligation: str = "obligation_date") -> dict[str, Any]:
    missing, late, unknown = _item_times(c, paths, obligation)
    # A time after the obligation is a matter for a reviewer only when the case records that Regulation Z permits it.
    permitted = c.get("disclosures.regulation_z_permits_later_time") is True
    failed = missing or (late and not permitted)
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), message, review=late)


def _timing(c: _Case) -> dict[str, Any]:
    rid = "MLA-DISCLOSURE-TIMING"
    message = "The statement, the payment description and the oral information come before or at the obligation (32 CFR 232.6(a))."
    if _not_new(c):
        return c.result(rid, "does_not_apply", message)
    # The oral information has a time only when the creditor gave it in person. A toll-free number is in time with its document.
    paths = list(_ITEMS) + (["disclosures.oral"] if c.get("disclosures.oral.in_person") is True else [])
    return _timed(c, rid, paths, message)


def _regulation_z(c: _Case) -> dict[str, Any]:
    rid = "MLA-DISCLOSURE-REGULATION-Z"
    message = "The borrower gets the disclosures of Regulation Z, before or at the obligation (32 CFR 232.6(a)(2))."
    if _not_new(c):
        return c.result(rid, "does_not_apply", message)
    return _timed(c, rid, ["disclosures.regulation_z"], message, "disclosures.regulation_z.obligation_date")


def _written(c: _Case) -> dict[str, Any]:
    rid = "MLA-DISCLOSURE-WRITTEN"
    message = "The statement and the payment description are in writing in a form to keep (32 CFR 232.6(d)(1))."
    if _not_new(c):
        return c.result(rid, "does_not_apply", message)
    failed = False
    unknown: list[str] = []
    for path in _ITEMS:
        if c.get(f"{path}.provided") is False:
            failed = True
            continue
        for name in ("in_writing", "consumer_can_keep"):
            value = c.need(f"{path}.{name}", unknown)
            failed = failed or value is False
    return c.verdict(rid, failed, unknown, message)


def _oral(c: _Case) -> dict[str, Any]:
    rid = "MLA-DISCLOSURE-ORAL"
    message = "The borrower also gets the information orally, in person or by a toll-free number (232.6(d)(2))."
    if _not_new(c):
        return c.result(rid, "does_not_apply", message)
    person = c.get("disclosures.oral.in_person")
    number = c.get("disclosures.oral.toll_free_number_provided")
    given = _any(person, number)
    unknown = [f"disclosures.oral.{name}" for name, value in
               (("in_person", person), ("toll_free_number_provided", number)) if value is None]
    return c.verdict(rid, given is False, unknown if given is None else [], message)


def _toll_free(c: _Case) -> dict[str, Any]:
    rid = "MLA-DISCLOSURE-TOLL-FREE-NUMBER"
    message = "A toll-free number for the oral information is on the application form or a disclosure (232.6(d)(2)(iii))."
    if _not_new(c):
        return c.result(rid, "does_not_apply", message)
    person = c.get("disclosures.oral.in_person")
    unknown: list[str] = []
    # "If applicable" means that the creditor relies on the number. A creditor who gave the information in person does not.
    if person is True:
        return c.result(rid, "does_not_apply", message)
    # Rule-specific names for the two facts that MLA-DISCLOSURE-ORAL also needs (MLA-F10).
    number = c.get("disclosures.oral.toll_free_number_provided")
    if number is None:
        unknown.append("disclosures.toll_free.number_provided")
    if number is False and person is not None:
        # With no number in use the condition of this rule is not met. MLA-DISCLOSURE-ORAL decides the oral duty.
        return c.result(rid, "does_not_apply", message)
    if number is not True:
        if person is None:
            unknown.append("disclosures.toll_free.in_person")
        return c.unable(rid, unknown, message)
    form = c.get("disclosures.oral.number_on_application_form")
    notice = c.get("disclosures.oral.number_on_written_disclosure")
    shown = _any(form, notice)
    if shown is None:
        unknown += [f"disclosures.oral.{name}" for name, value in
                    (("number_on_application_form", form), ("number_on_written_disclosure", notice)) if value is None]
    if shown is False and person is None:
        # The number is on neither document. Whether the creditor relies on it depends on the in-person fact.
        return c.unable(rid, unknown + ["disclosures.toll_free.in_person"], message)
    return c.verdict(rid, shown is False, unknown, message)


# Prohibitions

def _rollover(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-ROLLOVER"
    message = "A payday-type lender does not refinance its own consumer credit to a covered borrower (232.8(a))."
    unknown: list[str] = []
    refinances = c.need("refinance.refinances_same_lender_credit", unknown)
    covered = c.need("refinance.borrower_covered_at_original_transaction", unknown)
    payday = c.need("refinance.lender_subject_to_payday_law", unknown)
    chartered = c.need("lender_chartered_bank_savings_or_credit_union", unknown)
    if False in (refinances, covered, payday) or chartered is True:
        return c.result(rid, "does_not_apply", message)
    if unknown:
        return c.unable(rid, unknown, message)
    return c.result(rid, "not_satisfied", message)


def _term(c: _Case, rule_id: str, path: str, message: str) -> dict[str, Any]:
    """A term that must be recorded as absent."""
    value = c.get(path)
    return c.verdict(rule_id, value is True, [] if value is not None else [path], message)


def _savings_clause(c: _Case) -> bool:
    """True when the agreement has a savings clause that limits the prohibited terms to borrowers who are not covered."""
    return c.get("terms.savings_clause_excludes_covered_borrowers") is True


def _waiver(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-WAIVER"
    message = "The terms require no waiver of a right to legal recourse (32 CFR 232.8(b))."
    if _savings_clause(c):
        return c.result(rid, "satisfied", message)
    return _term(c, rid, "terms.requires_waiver_of_legal_recourse", message)


def _arbitration(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-ARBITRATION"
    message = "The covered borrower does not have to submit to arbitration (32 CFR 232.8(c); 10 U.S.C. 987(f)(4))."
    required = c.get("terms.requires_arbitration")
    if required is False or _savings_clause(c):
        return c.result(rid, "satisfied", message)
    if required is True:
        return c.result(rid, "not_satisfied", message)
    return c.unable(rid, ["terms.requires_arbitration"], message)


def _notice_provisions(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-NOTICE-PROVISIONS"
    message = "The terms have no onerous legal notice provision and no demand for unreasonable notice (232.8(c), (d))."
    if _savings_clause(c):
        return c.result(rid, "satisfied", message)
    review = c.get("terms.notice_provision_review")
    unknown = [] if review is not None else ["terms.notice_provision_review"]
    return c.verdict(rid, review == "onerous_or_unreasonable", unknown, message, review == "not_judged")


_PROHIBITED_ACCESS = ("remotely_created_check_or_payment_order", "post_dated_check")
_MAPR_LIMITED_ACCESS = ("electronic_fund_transfer_repayment", "direct_deposit_salary", "security_interest_in_deposits")


def _account_access(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-ACCOUNT-ACCESS"
    message = "The lender uses access to an account of the borrower only as 32 CFR 232.8(e) permits."
    methods = c.get("account_access")
    if methods is None:
        return c.unable(rid, ["account_access"], message)
    if not methods:
        return c.result(rid, "satisfied", message)
    unknown: list[str] = []
    failed, review, limited = False, False, False
    for item in methods:
        kind = item.get("type")
        if kind is None:
            unknown.append("account_access.type")
            continue
        if kind in _PROHIBITED_ACCESS:  # The Department reads these as prohibited, whatever other law says.
            failed = True
            continue
        if kind == "other_method":  # A method that the rule does not name needs a reviewer.
            review = True
            continue
        if kind in _MAPR_LIMITED_ACCESS:
            limited = True
        other_law = item.get("other_law")
        if other_law is None:  # Each permitted use depends on this. A fact that is not recorded is not a pass.
            unknown.append("account_access.other_law")
        failed = failed or other_law == "prohibits"
        review = review or other_law == "may_prohibit"
    if limited:  # The required transfer, the required deposit and the security interest need a MAPR within the limit.
        cap = c.value("mapr_cap_percent", unknown)
        found = _maprs(c, unknown, "account_access.")
        failed = failed or (cap is not None and any(value > cap for value in found))
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), message, review)


def _vehicle_title(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-VEHICLE-TITLE"
    message = "The lender does not use the title of a vehicle as security (32 CFR 232.8(f))."
    chartered = c.get("lender_chartered_bank_savings_or_credit_union")
    if chartered is True:
        return c.result(rid, "does_not_apply", message)
    unknown: list[str] = []
    title = c.need("vehicle_title_secures_credit", unknown)
    if title is False:
        return c.result(rid, "satisfied", message)
    if chartered is None:  # A rule-specific name, because MLA-PROHIBIT-ROLLOVER also needs the charter (MLA-F10).
        unknown.append("vehicle_title_secures_credit.lender_charter")
    if unknown:
        return c.unable(rid, unknown, message)
    return c.result(rid, "not_satisfied", message)


def _allotment(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-ALLOTMENT"
    message = "A military allotment to repay is not a condition of the credit (32 CFR 232.8(g))."
    society = c.get("lender_is_military_welfare_or_relief_society")
    if society is True:
        return c.result(rid, "does_not_apply", message)
    required = c.get("allotment_required")
    if required is None:
        return c.unable(rid, ["allotment_required"], message)
    if required is False:
        return c.result(rid, "satisfied", message)
    if society is None:  # A fact that is not recorded is never compliance.
        return c.unable(rid, ["lender_is_military_welfare_or_relief_society"], message)
    return c.result(rid, "not_satisfied", message)


def _prepayment(c: _Case) -> dict[str, Any]:
    rid = "MLA-PROHIBIT-PREPAYMENT"
    message = "The covered borrower can prepay all or part of the credit with no penalty fee (32 CFR 232.8(h))."
    if _savings_clause(c):
        return c.result(rid, "satisfied", message)
    permitted = c.get("terms.prepayment_permitted")
    fee = c.get("terms.prepayment_penalty_fee")
    unknown = [f"terms.{name}" for name, value in
               (("prepayment_permitted", permitted), ("prepayment_penalty_fee", fee)) if value is None]
    return c.verdict(rid, permitted is False or fee is True, unknown, message)


_COST_AND_TERMS = (
    _rate_cap, _mapr_charges, _charges_agreed, _mapr_statement, _payment_obligation, _timing, _regulation_z, _written, _oral, _toll_free,
    _rollover, _waiver, _arbitration, _notice_provisions, _account_access, _vehicle_title, _allotment, _prepayment)


def _evaluate_rules(c: _Case, rules: list) -> str:
    """Add the rule results to `rules` and return the classification."""
    for step in (_coverage_purpose, _coverage_exception):
        rules.append(step(c))
        if rules[-1]["outcome"] == "does_not_apply":
            return "Not Covered"
    rules.extend(step(c) for step in (_coverage_borrower, _safe_harbor, _no_lookback))
    if c.outcomes[_BORROWER] == "does_not_apply":
        return "Not Covered"
    rules.extend(step(c) for step in _COST_AND_TERMS)
    if all(c.outcomes[rule_id] == "applies" for rule_id in _COVERAGE):
        return "Covered"
    return "Unable To Determine"


def _status_outcomes(rules: list) -> set[str]:
    """The outcomes of the two status rules."""
    return {r["outcome"] for r in rules if r["rule_id"] in _STATUS_RULES}


def _compliance_result(classification: str, rules: list) -> str:
    """The result of the section "Results" of the specification."""
    outcomes = {r["outcome"] for r in rules}
    status = _status_outcomes(rules)
    if "not_satisfied" in status:
        return "Non-Compliant"
    if "not_satisfied" in outcomes:
        # A cost, information or term rule fails. The duty exists only for a covered borrower.
        return "Potential Issue" if classification == "Unable To Determine" else "Non-Compliant"
    if "unable_to_determine" in status:
        return "Potential Issue"
    if classification == "Not Covered":
        return "Not Applicable"
    if classification == "Unable To Determine":
        return "Unable To Determine"
    if outcomes & {"unable_to_determine", "review_required"}:
        return "Potential Issue"
    return "Compliant"


def evaluate_mla(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical MLA case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("MLA input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical MLA input")
    review = as_date(case["review_date"], "review_date")
    base = base_record("mla", EVALUATOR_VERSION, pack, case, review)
    # The obligation date selects the pack values, then the application date, then the review date (MLA-F17).
    selector = as_date(case.get("obligation_date") or case.get("application_date") or case["review_date"], "obligation_date")
    values = threshold_record(pack.files["thresholds"], selector)
    base["threshold_record"] = values
    rules = base["rule_results"]
    c = _Case(case, base["facts_used"], base["missing_facts"], values)
    classification = _evaluate_rules(c, rules)
    result = _compliance_result(classification, rules)
    outcomes = {r["outcome"] for r in rules}
    if classification == "Unable To Determine" or "unable_to_determine" in _status_outcomes(rules):
        status = "Unable To Determine"
    elif "review_required" in outcomes and "not_satisfied" not in outcomes:
        status = "Review Required"
    else:
        status = "Determined"
    base["mla_evaluation"] = {"credit_type": case.get("credit_type"), "mapr": case.get("mapr")}
    finalize(base, classification, status, result)
    validate_instance(base, pack.decision_schema, "MLA decision record")
    return base
