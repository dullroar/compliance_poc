"""Deterministic evaluator for the adverse action and risk-based pricing notices of the Fair Credit Reporting Act.

It follows the regime specification `specs/regimes/fcra.md` (12 CFR 1022.70 to 1022.75 and 15 U.S.C. 1681m).
Each rule ID is a requirement ID of that file.

The facts come from the case. A fact that is not recorded is never compliance. A recorded failure wins over a missing fact, except when the coverage rule of the duty is open.
The evaluator does not price the loan, does not read documents and does not decide a reasonable period.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.10"
PACK_DIR = Path(__file__).resolve().parent / "pack"

_REQUIRED = "FCRA-RBP-REQUIRED"
_ADVERSE = "FCRA-COVERAGE-ADVERSE-ACTION"
_RISK = "FCRA-COVERAGE-RISK-PRICING"
_FORMS = ("oral", "written", "electronic")
_NOTICE = "risk_based_pricing_notice"
_DISCLOSURE = "credit_score_disclosure"
_NOTICE_ITEMS = (
    "report_includes_credit_history", "terms_set_from_report", "terms_may_be_less_favorable", "verify_and_dispute",
    "agency_identity", "free_report_within_60_days", "how_to_obtain_report", "bureau_website")
_ADVERSE_SCORE_ITEMS = ("range", "key_factors", "date", "provider_name")
_SCORE_ITEMS = ("statement", "score", "range", "key_factors", "date", "provider_name")
_RESIDENTIAL_ITEMS = (
    "credit_report_record_statement", "score_statement", "score_affects_credit_statement", "section_609g_information",
    "score_distribution", "verify_and_dispute_statement", "free_report_right_statement", "centralized_source_contact",
    "bureau_website_statement")
_OTHER_ITEMS = (
    "credit_report_record_statement", "score_statement", "score_affects_credit_statement", "current_or_recent_score",
    "score_range", "score_distribution", "score_date", "score_provider_name", "verify_and_dispute_statement",
    "free_report_right_statement", "centralized_source_contact", "bureau_website_statement")
_NO_SCORE_ITEMS = (
    "credit_history_statement", "score_statement", "higher_scores_statement", "no_score_effect_statement",
    "score_unavailable_statement", "verify_and_dispute_statement", "free_report_right_statement",
    "centralized_source_contact", "bureau_website_statement")


def _pack() -> Pack:
    return load_pack("fcra", PACK_DIR, ("thresholds", "authorities"))


def validate_fcra_rule_pack() -> None:
    _pack()


def validate_fcra_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "FCRA decision record")


_UNKNOWN = "Not recorded: {missing}."


def _plain(name: str) -> str:
    """A field name as words. The section number of the score notice stays out: the record holds no authority for it."""
    return name.replace("_", " ").replace("section 609g notice", "credit score notice").replace("section 609g", "credit score notice")


def _names(items: list[str], empty: str) -> str:
    """Up to three distinct names or phrases, in order."""
    found = list(dict.fromkeys(items))
    if not found:
        return empty
    shown, count = [], 0
    for item in found:  # keep the sentence short: stop before the list is 13 words, but show one item at least
        if shown and (len(shown) == 3 or count + len(item.split()) > 13):
            break
        shown.append(item)
        count += len(item.split())
    return ", ".join(shown) + (f" and {len(found) - len(shown)} more" if len(found) > len(shown) else "")


def _msg(not_satisfied: str, satisfied: str, **others: str) -> dict[str, str]:
    """The message of each outcome that a requirement test can give."""
    return {"not_satisfied": not_satisfied, "satisfied": satisfied, "unable_to_determine": _UNKNOWN, **others}


def _says(*pairs: tuple[Any, str]) -> list[str]:
    """The phrases of the pairs whose condition is true."""
    return [phrase for condition, phrase in pairs if condition]


def _end_label(credit_type: str | None) -> str:
    return "first transaction" if credit_type == "open_end" else "consummation"


def _years_after(start: date, years: int) -> date:
    try:
        return start.replace(year=start.year + years)
    except ValueError:  # 29 February
        return start.replace(year=start.year + years, day=28)


class _Case:
    """Reads the facts of a case and keeps the record of the facts used and the facts missing."""

    def __init__(self, case: dict[str, Any], facts: list, missing: list, values: dict[str, Any] | None):
        self.case, self.facts, self.missing, self.values = case, facts, missing, values
        self.outcomes: dict[str, str] = {}
        self.suppressed: set[str] = set()  # rules with a recorded failure and an open duty
        self._used: set[str] = set()
        self._absent: set[str] = set()
        self.failed_items: list[str] = []  # the facts that failed in the rule that is now under test

    def get(self, path: str) -> Any:
        """The value at a dotted path, or None when it is not recorded."""
        value: Any = self.case
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if value is not None and value != "" and path not in self._used:
            self._used.add(path)
            self.facts.append({"field": path, "value": value})
        return None if value == "" else value

    def date(self, path: str) -> date | None:
        value = self.get(path)
        return None if value is None else as_date(value, path)

    def need(self, path: str, unknown: list[str]) -> Any:
        value = self.get(path)
        if value is None:
            unknown.append(path)
        return value

    def need_date(self, path: str, unknown: list[str]) -> date | None:
        value = self.need(path, unknown)
        return None if value is None else as_date(value, path)

    def value(self, name: str, unknown: list[str]) -> Any:
        """A value of the regulation from the pack, for the review date."""
        if self.values is None:
            unknown.append("pack_values_for_review_date")
            return None
        # A decision date before the start of the pack values gives the same outcome as a review date before it.
        decided = self.get("decision_date")
        if decided is not None and as_date(decided, "decision_date") < as_date(self.values["effective_start"], "effective_start"):
            unknown.append("pack_values_for_decision_date")
            return None
        return self.values[name]

    def result(self, rule_id: str, outcome: str, message: str | dict[str, str], missing: list[str] | None = None) -> dict[str, Any]:
        """The message is a sentence, or one sentence for each outcome. `{missing}` and `{failed}` hold the facts."""
        text = message[outcome] if isinstance(message, dict) else message
        names = [_plain(f.rsplit(".", 1)[-1]) for f in (missing or []) if not f.startswith("result:")]
        text = text.replace("{missing}", _names(names, "the coverage result of the duty"))
        text = text.replace("{failed}", _names(self.failed_items, "an item of the rule"))
        self.failed_items = []
        self.outcomes[rule_id] = outcome
        return rule(rule_id, outcome, "regulatory", text)

    def unable(self, rule_id: str, unknown: list[str], message: str | dict[str, str]) -> dict[str, Any]:
        for field in unknown:
            if field not in self._absent:
                self._absent.add(field)
                self.missing.append({"field": field, "reason": f"needed to test {rule_id}"})
        return self.result(rule_id, "unable_to_determine", message, unknown)

    def verdict(self, rule_id: str, failed: bool, unknown: list[str], message: str | dict[str, str],
                coverage: tuple[str, ...] = ()) -> dict[str, Any]:
        """A recorded failure gives `not_satisfied` only when the duty is shown (suite convention S-1).

        A fact of `unknown` that is a coverage result ("result:...") or is named in `coverage` leaves the duty open.
        Then the rule is `unable_to_determine`, also with a recorded failure, and the result is Potential Issue.
        Else each unrecorded fact is reported and the duty is not shown as met.
        """
        if failed:
            open_duty = [f for f in unknown if f.startswith("result:") or f in coverage]
            if not open_duty:
                return self.result(rule_id, "not_satisfied", message)
            self.suppressed.add(rule_id)
            return self.unable(rule_id, unknown, message)
        if unknown:
            return self.unable(rule_id, unknown, message)
        return self.result(rule_id, "satisfied", message)

    def coverage(self, rule_id: str, excluded: bool, unknown: list[str], message: dict[str, str]) -> dict[str, Any]:
        if excluded:
            return self.result(rule_id, "does_not_apply", message)
        if unknown:
            return self.unable(rule_id, unknown, message)
        return self.result(rule_id, "applies", message)

    def flags(self, prefix: str, names: tuple[str, ...]) -> tuple[bool, list[str]]:
        """Test recorded items that must each be true."""
        failed, unknown = False, []
        for name in names:
            value = self.need(f"{prefix}.{name}", unknown)
            if value is False:
                failed = True
                self.failed_items.append(_plain(name))
        return failed, unknown


# Applicability

def _adverse_taken(c: _Case) -> bool | None:
    """A denial is adverse action. For another action, the case records whether it is adverse action."""
    if c.get("action") == "denied":
        return True
    return c.get("action_is_adverse")


def _coverage_adverse(c: _Case) -> dict[str, Any]:
    consumer, adverse = c.get("applicant_is_consumer"), _adverse_taken(c)
    based = c.get("action_based_on_consumer_report")
    unknown = [f for f, v in (("applicant_is_consumer", consumer), ("action_is_adverse", adverse),
                              ("action_based_on_consumer_report", based)) if v is None]
    reasons = _says((consumer is False, "the applicant is not a consumer"), (adverse is False, "the action is not adverse"),
                    (based is False, "no consumer report was a basis for the action"))
    return c.coverage(_ADVERSE, False in (consumer, adverse, based), unknown, {
        "does_not_apply": f"The record shows that {_names(reasons, 'a coverage fact fails')}.",
        "applies": "The record shows adverse action to a consumer, with a consumer report as a basis.",
        "unable_to_determine": _UNKNOWN})


def _coverage_risk(c: _Case) -> dict[str, Any]:
    unknown: list[str] = []
    consumer = c.need("applicant_is_consumer", unknown)
    purpose = c.need("primary_purpose", unknown)
    used = c.need("consumer_report_used", unknown)
    granted = c.need("credit_granted", unknown)
    initial = c.need("lender_is_initial_creditor", unknown)
    excluded = False in (consumer, used, granted, initial) or purpose not in (None, "consumer")
    reasons = _says((consumer is False, "the applicant is not a consumer"),
                    (purpose not in (None, "consumer"), f"the primary purpose is {purpose}"),
                    (used is False, "no consumer report was used"), (granted is False, "credit was not granted"),
                    (initial is False, "the lender is not the initial creditor"))
    return c.coverage(_RISK, excluded, unknown, {
        "does_not_apply": f"The record shows that {_names(reasons, 'a coverage fact fails')}.",
        "applies": "The record shows credit granted by the initial creditor to a consumer for a consumer purpose, with a consumer report.",
        "unable_to_determine": _UNKNOWN})


# Risk-based pricing: who is due

def _method_due(c: _Case, unknown: list[str]) -> bool | None:
    """Whether the method of the lender makes a notice due. None when the case cannot show it."""
    method = c.need("pricing.method", unknown)
    if method == "none":
        # No method finds who is due. Only the disclosure approach makes each consumer due (1022.74(d), (e)).
        if c.get("notice_approach") != _DISCLOSURE:
            unknown.append("notice_approach")
        return None
    if method == "direct_comparison":
        return c.need("pricing.terms_materially_less_favorable", unknown)
    if method == "credit_score_proxy":
        available, score = c.get("pricing.score_available"), c.get("pricing.credit_score")
        if available is False:
            return True
        cutoff = c.need("pricing.cutoff_score", unknown)
        if score is None:
            unknown.append("pricing.credit_score")
        return None if score is None or cutoff is None else score < cutoff
    if method == "tiered_pricing":
        tiers = c.need("pricing.number_of_tiers", unknown)
        tier = c.need("pricing.consumer_tier", unknown)
        most = c.value("tiers_with_one_top_tier_maximum", unknown)
        if tiers is None or tier is None or most is None:
            return None
        if tier > tiers:
            unknown.append("pricing.consumer_tier")
            return None
        if tiers <= most:
            return tier > 1
        # The permitted groups are the whole numbers of tiers, from the minimum, that are in the percent range.
        # When no number is in the range, the only permitted group is the minimum (two top tiers).
        low, high = c.values["top_group_minimum_percent"], c.values["top_group_maximum_percent"]
        floor = c.value("top_group_minimum_tiers", unknown)
        if floor is None:
            return None
        smallest = max(floor, -(-tiers * low // 100))
        largest = tiers * high // 100
        if largest < smallest:
            smallest = largest = floor
        if tier <= smallest:
            return False
        if tier > largest:
            return True
        group = c.get("pricing.top_group_tiers")
        if group is None:
            unknown.append("pricing.top_group_tiers")
            return None
        # A recorded group above the largest permitted group does not remove a notice: tier <= largest here.
        return tier > group
    return None


def _exception_applies(c: _Case) -> tuple[bool | None, str]:
    """True when a recorded exception removes the notice. None when only an open adverse action coverage can decide it.

    The second value says which fact removes the notice.
    """
    granted = c.get("specific_terms.applied_for_and_granted")
    set_after = c.get("specific_terms.set_from_report_after_application")
    if granted is True and set_after is False:
        return True, "The credit was granted on the terms applied for, and the terms were not set from a report after the application."
    # 1022.74(c)(1): the exception covers only the firm offer. A later consumer report that sets the terms
    # keeps the notice due, and so does a case that does not record the fact.
    if (c.get("prescreened_firm_offer") is True
            and c.get("prescreened_terms_set_from_report_after_response") is False):
        return True, "The firm offer terms were not set from a consumer report after the consumer response."
    only_pricing = c.get("adverse_action_notice.only_notice_was_risk_based_pricing")
    if c.get("adverse_action_notice.sent") is True and only_pricing is not True:
        if c.outcomes[_ADVERSE] == "applies":
            return True, "An adverse action notice was sent, and it is not the pricing notice."
        if c.outcomes[_ADVERSE] == "unable_to_determine":
            return None, ""
    return False, ""


def _required(c: _Case) -> dict[str, Any]:
    message = {"applies": "The record shows a pricing method, or the disclosure approach, that makes a notice due, with no exception.",
               "unable_to_determine": _UNKNOWN}
    if c.outcomes[_RISK] == "does_not_apply":
        return c.result(_REQUIRED, "does_not_apply", "The risk-based pricing coverage does not apply to this credit.")
    unknown: list[str] = []
    method_unknown: list[str] = []
    due = _method_due(c, method_unknown)
    excepted, reason = _exception_applies(c)
    if due is None and c.get("notice_approach") == _DISCLOSURE:
        due = True  # 1022.74(d) and (e): each consumer gets the disclosure, so no pricing method is necessary.
    else:
        unknown += method_unknown
    if due is False:
        return c.result(_REQUIRED, "does_not_apply", f"The pricing method {c.get('pricing.method')} finds no notice due to this consumer.")
    if excepted is True:
        return c.result(_REQUIRED, "does_not_apply", reason)
    if c.outcomes[_RISK] == "unable_to_determine":
        unknown.append(f"result:{_RISK}")
    if excepted is None:
        unknown.append(f"result:{_ADVERSE}")
    if due is None or unknown:
        return c.unable(_REQUIRED, unknown, message)
    return c.result(_REQUIRED, "applies", message)


def _cutoff(c: _Case) -> dict[str, Any]:
    rid = "FCRA-RBP-CUTOFF-RECALCULATION"
    method = c.get("pricing.method")
    if c.outcomes[_RISK] == "does_not_apply":
        return c.result(rid, "does_not_apply", "The risk-based pricing coverage does not apply to this credit.")
    if method not in (None, "credit_score_proxy"):
        return c.result(rid, "does_not_apply", f"The pricing method is {method}, not the credit score proxy method.")
    # 1022.74(d)(1) and (e)(1): a lender that gives the disclosure has no cutoff duty for this credit.
    if c.get("notice_approach") == _DISCLOSURE and c.get(f"{_DISCLOSURE}.provided") is True:
        return c.result(rid, "does_not_apply", "The record shows a credit score disclosure given in place of the notice.")
    unknown: list[str] = []
    if method is None:
        unknown.append("pricing.method")
    if c.outcomes[_RISK] == "unable_to_determine":
        unknown.append(f"result:{_RISK}")
    decided = c.need_date("decision_date", unknown)
    source = c.need("cutoff.source", unknown)
    failed = False
    detail = "The cutoff score has no recorded date of calculation or first use"
    if source == "own_consumers":
        last = c.need_date("cutoff.last_calculation_date", unknown)
        detail = f"The cutoff score was last calculated on {last} and the decision date is {decided}"
        years = c.value("cutoff_recalculation_years", unknown)
        if last and decided and years:
            if last > decided:
                unknown.append("cutoff.last_calculation_date")
            failed = decided > _years_after(last, years)
    elif source is not None:  # market research, third-party data or an acquired portfolio
        first = c.need_date("cutoff.first_use_date", unknown)
        detail = f"The cutoff score was first used on {first} and the decision date is {decided}"
        initial = c.value("external_cutoff_years", unknown)
        years = c.value("cutoff_recalculation_years", unknown)
        if first and decided and first > decided:
            unknown.append("cutoff.first_use_date")
        if first and decided and initial and years and decided > _years_after(first, initial):
            sufficient = c.get("cutoff.sufficient_data_in_first_year")
            new_consumers = c.get("cutoff.credit_to_new_consumers_since_first_use")
            late_period = decided > _years_after(first, years)
            if sufficient is True or (late_period and new_consumers is True):
                failed = True
            elif sufficient is None:
                unknown.append("cutoff.sufficient_data_in_first_year")
            elif late_period and new_consumers is None:
                unknown.append("cutoff.credit_to_new_consumers_since_first_use")
    return c.verdict(rid, failed, unknown, _msg(f"{detail}, after the period for recalculation.",
                                                f"{detail}, within the period for recalculation."))


# Risk-based pricing notice

def _notice_gate(c: _Case, rule_id: str, approach: str | None) -> tuple[dict[str, Any] | None, list[str]]:
    """The result when no notice of this kind is due; else the facts that leave the duty open."""
    if c.outcomes[_REQUIRED] == "does_not_apply":
        return c.result(rule_id, "does_not_apply", "No risk-based pricing notice or credit score disclosure is due to this consumer."), []
    unknown = [f"result:{_REQUIRED}"] if c.outcomes[_REQUIRED] == "unable_to_determine" else []
    used = c.get("notice_approach")
    if used is None:
        unknown.append("notice_approach")
    elif approach is not None and used != approach:
        return c.result(rule_id, "does_not_apply", f"The recorded approach is {used}, not {approach}."), []
    return None, unknown


def _credit_end(c: _Case, unknown: list[str]) -> tuple[date | None, str | None]:
    """The date of consummation (closed-end) or of the first transaction (open-end)."""
    kind = c.need("credit_type", unknown)
    if kind is None:
        return None, None
    field = "consummation_date" if kind == "closed_end" else "first_transaction_date"
    return c.need_date(field, unknown), kind


def _notice_timing(c: _Case) -> dict[str, Any]:
    rid = "FCRA-RBP-NOTICE-TIMING"
    gate, unknown = _notice_gate(c, rid, _NOTICE)
    if gate:
        return gate
    if c.get("risk_based_pricing_notice.provided") is False:
        # 1022.74(d)(1) and (e)(1): a recorded disclosure replaces the notice. The document in the file decides.
        disclosed = c.get("credit_score_disclosure.provided")
        if disclosed is True:
            if c.get("notice_approach") == _NOTICE:  # the recorded approach and the document differ
                return c.unable(rid, [*unknown, "notice_approach"],
                                "The recorded approach is the notice, but the file holds a credit score disclosure and no notice.")
            return c.result(rid, "does_not_apply", "The file holds a credit score disclosure in place of the notice.")
        if disclosed is None:
            if any(f.startswith("result:") for f in unknown):  # a recorded "no notice" on an open duty (S-1)
                c.suppressed.add(rid)
            return c.unable(rid, [*unknown, "credit_score_disclosure.provided"],
                            "No notice was provided, and the file does not record a credit score disclosure.")
        c.failed_items.append("no notice and no credit score disclosure was provided")
        return c.verdict(rid, True, unknown, "The record shows: {failed}.")
    sent = c.need_date("risk_based_pricing_notice.date", unknown)
    approved = c.need_date("approval_communicated_date", unknown)
    end, credit_type = _credit_end(c, unknown)
    label = _end_label(credit_type)
    failed = bool(sent and approved and sent < approved)
    if failed:
        c.failed_items.append(f"the notice is dated {sent}, earlier than the approval communicated on {approved}")
    if sent and end:
        before = c.get("risk_based_pricing_notice.provided_before_consummation_or_first_transaction")
        if sent > end:
            c.failed_items.append(f"the notice is dated {sent}, after the {label} on {end}")
        elif sent == end and before is not True:
            c.failed_items.append(f"the notice is dated {sent}, the day of the {label}, and is not recorded as before it")
        failed = failed or sent > end or (sent == end and before is not True)
    return c.verdict(rid, failed, unknown, _msg(
        "The record shows: {failed}.",
        f"The notice is dated {sent}, not earlier than the approval on {approved} and before the {label} on {end}."))


def _notice_content(c: _Case) -> dict[str, Any]:
    rid = "FCRA-RBP-NOTICE-CONTENT"
    gate, unknown = _notice_gate(c, rid, _NOTICE)
    if gate:
        return gate
    failed, absent = c.flags("risk_based_pricing_notice.content", _NOTICE_ITEMS)
    return c.verdict(rid, failed, unknown + absent, _msg(
        "The notice is recorded as lacking these general items: {failed}.",
        f"Each of the {len(_NOTICE_ITEMS)} general items is recorded as present in the notice."))


def _notice_score(c: _Case) -> dict[str, Any]:
    rid = "FCRA-RBP-NOTICE-SCORE"
    gate, unknown = _notice_gate(c, rid, _NOTICE)
    if gate:
        return gate
    used = c.need("credit_score_used_in_terms", unknown)
    if used is False:
        if c.get("pricing.method") == "credit_score_proxy" and c.get("pricing.credit_score") is not None:
            # The proxy method and a recorded score conflict with "no score in the terms".
            return c.unable(rid, [*unknown, "credit_score_used_in_terms"],
                            "The record shows the credit score proxy method and a score, but no credit score used in the terms.")
        return c.result(rid, "does_not_apply", "The record shows that no credit score was used in the terms.")
    prefix = "risk_based_pricing_notice.score"
    failed, absent = c.flags(prefix, (*_SCORE_ITEMS, "score_is_one_used"))
    unknown += absent
    count = c.need(f"{prefix}.key_factor_count", unknown)
    maximum = c.value("key_factors_maximum", unknown)
    with_enquiries = c.value("key_factors_maximum_with_enquiries", unknown)
    if count is not None and maximum is not None and count > maximum:
        enquiries = c.get(f"{prefix}.enquiries_is_key_factor")
        if count > with_enquiries or enquiries is False:
            failed = True
            c.failed_items.append(f"{count} key factors, above the limit")
        elif enquiries is None:
            unknown.append(f"{prefix}.enquiries_is_key_factor")
    return c.verdict(rid, failed, unknown, _msg(
        "The notice is recorded as lacking these score items: {failed}.",
        "The notice is recorded as showing the score, each score item and no more key factors than the limit."))


def _notice_form(c: _Case) -> dict[str, Any]:
    rid = "FCRA-RBP-NOTICE-FORM"
    gate, unknown = _notice_gate(c, rid, _NOTICE)
    if gate:
        return gate
    clear = c.need("risk_based_pricing_notice.clear_and_conspicuous", unknown)
    form = c.need("risk_based_pricing_notice.form", unknown)
    return c.verdict(rid, clear is False, unknown, _msg(
        "The notice is recorded as not clear and conspicuous.",
        f"The notice is recorded as clear and conspicuous, in {form} form."))


# Credit score disclosure

def _disclosure_gate(c: _Case, rule_id: str, notice_type: str,
                     residential: bool | None) -> tuple[dict[str, Any] | None, list[str]]:
    gate, unknown = _notice_gate(c, rule_id, _DISCLOSURE)
    if gate:
        return gate, []
    used = c.need("credit_score_disclosure.notice_type", unknown)
    secured = None if residential is None else c.get("secured_by_one_to_four_residential_units")
    if used is not None and used != notice_type:
        return c.result(rule_id, "does_not_apply", f"The disclosure notice type is {used}, not {notice_type}."), []
    if secured is not None and secured is not residential:
        return c.result(rule_id, "does_not_apply", "The credit is " + (
            "secured by one to four residential units." if secured else "not secured by one to four residential units.")), []
    if residential is not None and secured is None:
        unknown.append("secured_by_one_to_four_residential_units")
    return None, unknown


def _disclosure_content(c: _Case, rule_id: str, residential: bool, items: tuple[str, ...]) -> dict[str, Any]:
    gate, unknown = _disclosure_gate(c, rule_id, "credit_score", residential)
    if gate:
        return gate
    failed, absent = c.flags("credit_score_disclosure.content", (*items, "score_is_one_used"))
    return c.verdict(rule_id, failed, unknown + absent, _msg(
        "The disclosure is recorded as lacking these items: {failed}.",
        f"Each of the {len(items)} items of the disclosure is recorded as present, and the score is one used."))


def _content_residential(c: _Case) -> dict[str, Any]:
    return _disclosure_content(c, "FCRA-CSD-CONTENT-RESIDENTIAL", True, _RESIDENTIAL_ITEMS)


def _content_other(c: _Case) -> dict[str, Any]:
    return _disclosure_content(c, "FCRA-CSD-CONTENT-OTHER", False, _OTHER_ITEMS)


def _no_score(c: _Case) -> dict[str, Any]:
    rid = "FCRA-CSD-NO-SCORE"
    gate, unknown = _disclosure_gate(c, rid, "no_score", None)
    if gate:
        return gate
    prefix = "credit_score_disclosure.no_score"
    regular = c.need(f"{prefix}.regularly_obtains_scores_and_gives_disclosures", unknown)
    available = c.need(f"{prefix}.score_available_from_regular_agency", unknown)
    other = c.need(f"{prefix}.score_obtained_from_another_agency", unknown)
    failed, absent = c.flags("credit_score_disclosure.content", _NO_SCORE_ITEMS)
    c.failed_items.extend(_says(
        (regular is False, "the lender does not regularly obtain scores and give disclosures"),
        (available is True, "a score was available from the regular agency"),
        (other is True, "a score was obtained from another agency")))
    failed = failed or regular is False or available is True or other is True
    return c.verdict(rid, failed, unknown + absent, _msg(
        "Recorded as not met: {failed}.",
        f"The no-score conditions are recorded as met, and each of the {len(_NO_SCORE_ITEMS)} items is recorded as present."))


def _disclosure_kind(c: _Case, unknown: list[str]) -> str | None:
    notice_type = c.need("credit_score_disclosure.notice_type", unknown)
    if notice_type != "credit_score":
        return notice_type
    secured = c.need("secured_by_one_to_four_residential_units", unknown)
    if secured is None:
        return None
    return "residential" if secured else "other"


def _disclosure_timing(c: _Case) -> dict[str, Any]:
    rid = "FCRA-CSD-TIMING"
    gate, unknown = _notice_gate(c, rid, _DISCLOSURE)
    if gate:
        return gate
    if c.get("credit_score_disclosure.provided") is False:
        c.failed_items.append("no credit score disclosure was provided")
        return c.verdict(rid, True, unknown, "The record shows: {failed}.")
    kind = _disclosure_kind(c, unknown)
    sent = c.need_date("credit_score_disclosure.date", unknown)
    end, credit_type = _credit_end(c, unknown)
    label = _end_label(credit_type)
    failed = bool(sent and end and sent > end)
    if failed:
        c.failed_items.append(f"the disclosure is dated {sent}, after the {label} on {end}")
    if kind in ("residential", "other") and credit_type == "open_end" and sent and end and sent == end:
        before = c.get("credit_score_disclosure.provided_before_first_transaction")
        if before is False:
            failed = True
            c.failed_items.append(f"the disclosure is dated {sent}, the day of the first transaction, and not before it")
        elif before is None:
            unknown.append("credit_score_disclosure.provided_before_first_transaction")
    if kind == "residential":
        with_609g = c.need_date("credit_score_disclosure.section_609g_date", unknown)
        if sent and with_609g and sent != with_609g:
            failed = True
            c.failed_items.append(f"the disclosure is dated {sent}, not the date of the credit score notice {with_609g}")
    elif kind is not None:
        start_field = "score_obtained_date" if kind == "other" else "score_requested_date"
        start = c.date(f"credit_score_disclosure.{start_field}")
        prompt = c.get("credit_score_disclosure.as_soon_as_practicable")
        if prompt is False:
            failed = True
            c.failed_items.append("the disclosure is recorded as not given as soon as practicable")
        elif sent and start and sent < start:
            unknown.append(f"credit_score_disclosure.{start_field}")
        elif prompt is None and not (sent and start and sent == start):
            unknown.append("credit_score_disclosure.as_soon_as_practicable")
    return c.verdict(rid, failed, unknown, _msg(
        "The record shows: {failed}.",
        f"The disclosure is dated {sent}, not after the {label} on {end}, and meets the timing facts of its kind."))


def _disclosure_form(c: _Case) -> dict[str, Any]:
    rid = "FCRA-CSD-FORM"
    gate, unknown = _notice_gate(c, rid, _DISCLOSURE)
    if gate:
        return gate
    kind = _disclosure_kind(c, unknown)
    names = ("clear_and_conspicuous", "in_writing", "consumer_can_keep", "segregated")
    if kind == "residential":
        names += ("on_or_with_section_609g_notice",)
    failed, absent = c.flags("credit_score_disclosure", names)
    return c.verdict(rid, failed, unknown + absent, _msg(
        "The disclosure is recorded as false on: {failed}.",
        f"The disclosure is recorded as true on each of {len(names)} form facts."))


def _each_consumer(c: _Case) -> dict[str, Any]:
    rid = "FCRA-NOTICE-EACH-CONSUMER"
    consumers = c.get("consumers")
    if c.outcomes[_REQUIRED] == "does_not_apply":
        return c.result(rid, "does_not_apply", "No risk-based pricing notice or credit score disclosure is due to this consumer.")
    if consumers and len(consumers) == 1:
        return c.result(rid, "does_not_apply", "The record lists one consumer.")
    _, unknown = _notice_gate(c, rid, None)
    if not consumers:
        return c.unable(rid, [*unknown, "consumers"], "The record does not list the consumers.")
    approach = c.get("notice_approach")
    failed = False
    for item in consumers:
        received, joint = item.get("notice_received"), item.get("joint_notice")
        holds_score, other_score = item.get("notice_includes_score"), item.get("includes_score_of_another_consumer")
        if received is False:
            c.failed_items.append("a consumer did not receive a notice")
        if other_score is True:
            c.failed_items.append("a notice holds the score of another consumer")
        if received is False or other_score is True:
            failed = True
        if received is None:
            unknown.append("consumers.notice_received")
        if joint is None:
            unknown.append("consumers.joint_notice")
        if holds_score is not False and other_score is None:
            unknown.append("consumers.includes_score_of_another_consumer")
        if joint is True:
            same_address = c.get("consumers_same_address")
            c.failed_items.extend(_says(
                (approach == _DISCLOSURE, "a joint notice was used with the disclosure approach"),
                (holds_score is True, "a joint notice holds a score"),
                (same_address is False, "a joint notice went to consumers at different addresses")))
            if approach == _DISCLOSURE or holds_score is True or same_address is False:
                failed = True
            if holds_score is None:
                unknown.append("consumers.notice_includes_score")
            if same_address is None:
                unknown.append("consumers_same_address")
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), _msg(
        "The record shows: {failed}.",
        f"Each of the {len(consumers)} consumers is recorded as getting a permitted notice with no score of another consumer."))


# Adverse action

def _adverse_gate(c: _Case, rule_id: str) -> tuple[dict[str, Any] | None, list[str]]:
    if c.outcomes[_ADVERSE] == "does_not_apply":
        return c.result(rule_id, "does_not_apply", "The adverse action coverage does not apply to this case."), []
    return None, [f"result:{_ADVERSE}"] if c.outcomes[_ADVERSE] == "unable_to_determine" else []


def _adverse_notice(c: _Case) -> dict[str, Any]:
    rid = "FCRA-ADVERSE-NOTICE"
    gate, unknown = _adverse_gate(c, rid)
    if gate:
        return gate
    only_pricing = c.get("adverse_action_notice.only_notice_was_risk_based_pricing")
    sent = c.need("adverse_action_notice.sent", unknown)
    form = None
    if sent is True:
        form = c.need("adverse_action_notice.form", unknown)
    c.failed_items.extend(_says((sent is False, "no notice of the adverse action was sent"),
                                (only_pricing is True, "the only notice sent was the risk-based pricing notice")))
    return c.verdict(rid, sent is False or only_pricing is True, unknown, _msg(
        "The record shows: {failed}.", f"A notice of the adverse action was sent in {form} form."))


def _adverse_score(c: _Case) -> dict[str, Any]:
    rid = "FCRA-ADVERSE-SCORE"
    gate, unknown = _adverse_gate(c, rid)
    if gate:
        return gate
    used = c.need("credit_score_used_in_adverse_action", unknown)
    if used is False:
        return c.result(rid, "does_not_apply", "The record shows that no credit score was used in the adverse action.")
    failed, absent = c.flags("adverse_action_notice", ("score_disclosed",))
    unknown += absent
    prefix = "adverse_action_notice.score"
    failed_items, absent_items = c.flags(prefix, _ADVERSE_SCORE_ITEMS)
    failed = failed or failed_items
    unknown += absent_items
    count = c.need(f"{prefix}.key_factor_count", unknown)
    maximum = c.value("key_factors_maximum", unknown)
    with_enquiries = c.value("key_factors_maximum_with_enquiries", unknown)
    if count is not None and maximum is not None and count > maximum:
        enquiries = c.get(f"{prefix}.enquiries_is_key_factor")
        if with_enquiries is not None and (count > with_enquiries or enquiries is False):
            failed = True
            c.failed_items.append(f"{count} key factors, above the limit")
        elif enquiries is None:
            unknown.append(f"{prefix}.enquiries_is_key_factor")
    form = c.need("adverse_action_notice.score_disclosure_form", unknown)
    if form == "oral":
        c.failed_items.append("the score was disclosed orally")
    return c.verdict(rid, failed or form == "oral", unknown, {
        "not_satisfied": "The adverse action notice is recorded as lacking these score items: {failed}.",
        "satisfied": f"The notice records the score with its range, key factors, date and provider name, in {form} form.",
        "unable_to_determine": "The adverse action notice does not record these score items: {missing}."})


def _adverse_agency(c: _Case) -> dict[str, Any]:
    rid = "FCRA-ADVERSE-AGENCY"
    gate, unknown = _adverse_gate(c, rid)
    if gate:
        return gate
    statement = c.need("adverse_action_notice.agency_did_not_decide_statement", unknown)
    failed = statement is False
    if failed:
        c.failed_items.append("the statement on the role of the agency is absent")
    agencies = c.get("adverse_action_notice.agencies")
    if not agencies:
        unknown.append("adverse_action_notice.agencies")
    for item in agencies or []:
        for name in ("name_given", "address_given", "telephone_given"):
            if item.get(name) is False:
                failed = True
                c.failed_items.append(f"the {name.split('_')[0]} of an agency was not given")
            elif item.get(name) is None:
                unknown.append(f"adverse_action_notice.agencies.{name}")
        nationwide, toll_free = item.get("nationwide"), item.get("telephone_is_toll_free")
        if nationwide is True and toll_free is False:
            failed = True
            c.failed_items.append("the telephone of a nationwide agency is not toll free")
        elif nationwide is not False and toll_free is not True:
            unknown.append("adverse_action_notice.agencies." + ("nationwide" if nationwide is None else "telephone_is_toll_free"))
    return c.verdict(rid, failed, list(dict.fromkeys(unknown)), _msg(
        "The record shows: {failed}.",
        f"Each of the {len(agencies or [])} agencies is recorded with name, address and telephone, and the statement on its role is given."))


def _adverse_rights(c: _Case) -> dict[str, Any]:
    rid = "FCRA-ADVERSE-RIGHTS"
    gate, unknown = _adverse_gate(c, rid)
    if gate:
        return gate
    failed, absent = c.flags("adverse_action_notice",
                             ("free_report_right_given", "free_report_sixty_day_period_shown", "dispute_right_given"))
    return c.verdict(rid, failed, unknown + absent, _msg(
        "The adverse action notice is recorded as false on: {failed}.",
        "The notice is recorded as giving the free report right, its 60-day period and the dispute right."))


# Information from a third party or an affiliate

def _third_party_notice(c: _Case) -> dict[str, Any]:
    rid = "FCRA-THIRD-PARTY-NOTICE"
    consumer, purpose = c.get("applicant_is_consumer"), c.get("primary_purpose")
    action, higher = c.get("action"), c.get("charge_increased")
    caused = c.get("third_party.information_caused_action")
    bears = c.get("third_party.information_bears_on_consumer")
    affected = True if action == "denied" or higher is True else (False if higher is False and action is not None else None)
    if False in (consumer, affected, caused, bears) or purpose not in (None, "consumer"):
        reasons = _says((consumer is False, "the applicant is not a consumer"),
                        (purpose not in (None, "consumer"), f"the primary purpose is {purpose}"),
                        (affected is False, "the action did not deny credit or raise a charge"),
                        (caused is False, "the third party information did not cause the action"),
                        (bears is False, "the information does not bear on the consumer"))
        return c.result(rid, "does_not_apply", f"The record shows that {_names(reasons, 'a coverage fact fails')}.")
    unknown = [f for f, v in (("applicant_is_consumer", consumer), ("primary_purpose", purpose),
                              ("third_party.information_caused_action", caused),
                              ("third_party.information_bears_on_consumer", bears)) if v is None]
    if affected is None:
        unknown.append("action" if action is None else "charge_increased")
    disclosed = c.need("third_party.right_disclosed", unknown)
    failed = disclosed is False
    told = stated = None
    if failed:
        c.failed_items.append("the right to ask for the reasons was not disclosed")
    if disclosed is True:
        told = c.need_date("action_communicated_date", unknown)
        stated = c.need_date("third_party.right_disclosure_date", unknown)
        failed = bool(told and stated and stated != told)
        if failed:
            c.failed_items.append(f"the right was disclosed on {stated}, not at the time the action was communicated on {told}")
    return c.verdict(rid, failed, unknown, _msg(
        "The record shows: {failed}.",
        f"The right to ask for the reasons was disclosed on {stated}, the day the action was communicated."),
                     ("applicant_is_consumer", "primary_purpose", "third_party.information_caused_action",
                      "third_party.information_bears_on_consumer", "action", "charge_increased"))


def _third_party_disclosure(c: _Case) -> dict[str, Any]:
    rid = "FCRA-THIRD-PARTY-DISCLOSURE"
    duty = c.outcomes["FCRA-THIRD-PARTY-NOTICE"]
    requested = c.get("third_party.written_request_received")
    if duty == "does_not_apply":
        return c.result(rid, "does_not_apply", "No duty to disclose the right to ask for the reasons applies to this case.")
    if requested is False:
        return c.result(rid, "does_not_apply", "The record shows no written request from the consumer.")
    unknown: list[str] = []
    if requested is None:
        unknown.append("third_party.written_request_received")
    learned = c.need_date("third_party.consumer_learned_date", unknown)
    received = c.need_date("third_party.request_received_date", unknown)
    days = c.value("third_party_request_days", unknown)
    if learned and received and days and received - learned > timedelta(days=days):
        return c.result(rid, "does_not_apply",
                        f"The request was received on {received}, more than {days} days after the consumer learned on {learned}.")
    # The case gives a reasonable period as a recorded judgment. The pinned text sets no day count.
    refused = c.get("third_party.lender_will_not_disclose")
    reasonable = c.get("third_party.period_was_reasonable")
    disclosed = c.get("third_party.reasons_disclosed")
    c.get("third_party.reasons_disclosure_date")
    failed = refused is True or reasonable is False
    c.failed_items.extend(_says((refused is True, "the lender will not disclose the nature of the information"),
                                (reasonable is False, "the period to disclose is recorded as not reasonable")))
    if duty == "unable_to_determine":
        unknown.append("result:FCRA-THIRD-PARTY-NOTICE")
    if not failed and not unknown:
        if reasonable is None:
            return c.result(rid, "review_required",
                            f"The request was received on {received}; a reviewer judges whether the period to disclose is reasonable.")
        if disclosed is not True:
            unknown.append("third_party.reasons_disclosed")
    return c.verdict(rid, failed, unknown, _msg(
        "The record shows: {failed}.",
        f"The nature of the information was disclosed after the request on {received}, in a period recorded as reasonable."))


def _affiliate_notice(c: _Case) -> dict[str, Any]:
    rid = "FCRA-AFFILIATE-NOTICE"
    prefix = "affiliate_information."
    facts = {
        "applicant_is_consumer": (c.get("applicant_is_consumer"), True),
        "action_is_adverse": (_adverse_taken(c), True),
        prefix + "basis_for_action": (c.get(prefix + "basis_for_action"), True),
        prefix + "from_person_under_common_control": (c.get(prefix + "from_person_under_common_control"), True),
        prefix + "only_own_transactions": (c.get(prefix + "only_own_transactions"), False),
        prefix + "in_consumer_report": (c.get(prefix + "in_consumer_report"), False),
        prefix + "transaction_initiated_by_consumer": (c.get(prefix + "transaction_initiated_by_consumer"), True),
        prefix + "information_bears_on_consumer": (c.get(prefix + "information_bears_on_consumer"), True),
    }
    removing = [f"{field.rsplit('.', 1)[-1].replace('_', ' ')} is {str(value).lower()}"
                for field, (value, wanted) in facts.items() if value is not None and value is not wanted]
    if removing:
        return c.result(rid, "does_not_apply", f"The record shows that {_names(removing, 'a coverage fact fails')}.")
    unknown = [field for field, (value, _) in facts.items() if value is None]
    failed, absent = c.flags("affiliate_information", ("notice_sent", "notice_states_right_to_information"))
    return c.verdict(rid, failed, unknown + absent, _msg(
        "The record shows false: {failed}.",
        "The notice is recorded as sent, with the statement of the right to the information."), tuple(facts))


def _affiliate_disclosure(c: _Case, review: date) -> dict[str, Any]:
    rid = "FCRA-AFFILIATE-DISCLOSURE"
    duty = c.outcomes["FCRA-AFFILIATE-NOTICE"]
    requested = c.get("affiliate_information.written_request_received")
    if duty == "does_not_apply":
        return c.result(rid, "does_not_apply", "No duty to give notice of the right to affiliate information applies to this case.")
    if requested is False:
        return c.result(rid, "does_not_apply", "The record shows no written request from the consumer.")
    unknown: list[str] = []
    if requested is None:
        unknown.append("affiliate_information.written_request_received")
    sent = c.need_date("affiliate_information.notice_date", unknown)
    received = c.need_date("affiliate_information.request_received_date", unknown)
    request_days = c.value("affiliate_request_days", unknown)
    disclosure_days = c.value("affiliate_disclosure_days", unknown)
    if sent and received and request_days and received - sent > timedelta(days=request_days):
        return c.result(rid, "does_not_apply",
                        f"The request was received on {received}, more than {request_days} days after the notice on {sent}.")
    disclosed = c.date("affiliate_information.disclosure_date")
    failed = False
    deadline = None
    if received and disclosure_days:
        deadline = received + timedelta(days=disclosure_days)
        failed = (disclosed or review) > deadline
        if disclosed is None and not failed:
            unknown.append("affiliate_information.disclosure_date")
    # A late disclosure is a failure only when the request is recorded and in time.
    failed = failed and requested is True and sent is not None
    if failed:
        c.failed_items.append(f"the disclosure was made on {disclosed}, after the deadline {deadline}" if disclosed
                              else f"no disclosure was recorded by the review date {review}, after the deadline {deadline}")
    if duty == "unable_to_determine":
        unknown.append("result:FCRA-AFFILIATE-NOTICE")
    return c.verdict(rid, failed, unknown, _msg(
        "The record shows: {failed}.",
        f"The request was received on {received} and the information was disclosed on {disclosed}, by the deadline {deadline}."))


_GATES = (_ADVERSE, _RISK, "FCRA-THIRD-PARTY-NOTICE", "FCRA-AFFILIATE-NOTICE")


def _evaluate_rules(c: _Case, rules: list, review: date) -> str:
    """Add the rule results to `rules` and return the classification."""
    rules.extend(step(c) for step in (_coverage_adverse, _coverage_risk, _third_party_notice, _affiliate_notice))
    gates = {c.outcomes[rule_id] for rule_id in _GATES}
    if gates == {"does_not_apply"}:
        return "Not Covered"
    rules.extend(step(c) for step in (
        _required, _cutoff, _notice_timing, _notice_content, _notice_score, _notice_form,
        _content_residential, _content_other, _no_score, _disclosure_timing, _disclosure_form, _each_consumer,
        _adverse_notice, _adverse_score, _adverse_agency, _adverse_rights, _third_party_disclosure))
    rules.append(_affiliate_disclosure(c, review))
    if gates & {"applies", "satisfied", "not_satisfied"}:
        return "Covered"
    return "Unable To Determine"


def _compliance_result(classification: str, rules: list, suppressed: set[str] = frozenset()) -> str:
    if classification == "Not Covered":
        return "Not Applicable"
    outcomes = {r["outcome"] for r in rules}
    if "not_satisfied" in outcomes:
        return "Non-Compliant"
    if suppressed:  # a recorded failure on a duty that is not shown (S-1)
        return "Potential Issue"
    if classification == "Unable To Determine":
        return "Unable To Determine"
    if outcomes & {"unable_to_determine", "review_required"}:
        return "Potential Issue"
    # A covered loan on which no notice is due has no duty to test.
    return "Compliant" if "satisfied" in outcomes else "Not Applicable"


def evaluate_fcra(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical FCRA case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("FCRA input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical FCRA input")
    review = as_date(case["review_date"], "review_date")
    base = base_record("fcra", EVALUATOR_VERSION, pack, case, review)
    values = threshold_record(pack.files["thresholds"], review)
    base["threshold_record"] = values
    rules = base["rule_results"]
    c = _Case(case, base["facts_used"], base["missing_facts"], values)
    classification = _evaluate_rules(c, rules, review)
    result = _compliance_result(classification, rules, c.suppressed)
    outcomes = {r["outcome"] for r in rules}
    if classification == "Unable To Determine" or (c.suppressed and "not_satisfied" not in outcomes):
        status = "Unable To Determine"
    elif "review_required" in outcomes and "not_satisfied" not in outcomes:
        status = "Review Required"
    else:
        status = "Determined"
    base["fcra_evaluation"] = {"notice_approach": case.get("notice_approach"),
                               "pricing_method": (case.get("pricing") or {}).get("method")}
    finalize(base, classification, status, result)
    validate_instance(base, pack.decision_schema, "FCRA decision record")
    return base
