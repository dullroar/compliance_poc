"""Deterministic evaluator for ability to repay and qualified mortgages (12 CFR 1026.43).

It follows the regime specification `specs/regimes/atr.md`. Each rule ID is a requirement ID of that file.

The facts come from the case. A fact that is not recorded is never compliance. A recorded failure wins over a missing fact.
The evaluator does not price the loan, does not judge whether the determination was reasonable and gives no safe harbor.
"""
from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.12"
_EXCLUSION_REASONS = ("paid_off_at_or_before_consummation", "likely_paid_off_soon_after_consummation",
                      "credit_report_item_inaccurate_or_disputed")
PACK_DIR = Path(__file__).resolve().parent / "pack"

_CONSUMER_PURPOSE = "consumer"
_EXEMPT_ALWAYS = {"reverse_mortgage", "housing_finance_agency", "community_development_financial_institution",
                  "downpayment_assistance_provider", "emergency_economic_stabilization_program"}
_TERM_EXEMPTIONS = {"bridge_loan", "construction_phase"}
_QM_RULES = ("ATR-QM-PAYMENTS", "ATR-QM-TERM", "ATR-QM-POINTS-FEES", "ATR-QM-UNDERWRITING", "ATR-QM-PRICE", "ATR-QM-PACE")
_INCOME_DEBT_RULES = ("ATR-CONSIDER-INCOME", "ATR-CONSIDER-DEBTS", "ATR-CONSIDER-DTI", "ATR-VERIFY-INCOME", "ATR-VERIFY-DEBTS")
# The requirements that only paragraph (c) requires (specs/regimes/atr.md, "How the requirements work together").
_PARAGRAPH_C_ONLY = ("ATR-DETERMINATION", "ATR-CONSIDER-EMPLOYMENT", "ATR-PAYMENT-CALCULATION", "ATR-SIMULTANEOUS-LOAN",
                     "ATR-MORTGAGE-OBLIGATIONS", "ATR-CONSIDER-CREDIT-HISTORY", "ATR-VERIFY-EMPLOYMENT")
_NEW_STANDARD_MONTHS = 480
_NEW_FIXED_MONTHS = 60


def _pack() -> Pack:
    return load_pack("atr", PACK_DIR, ("thresholds", "annual_amounts", "authorities"))


def validate_atr_rule_pack() -> None:
    _pack()


def validate_atr_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "ATR decision record")


def _dec(value: Any) -> Decimal:
    return Decimal(str(value))


def _months_after(start: date, months: int) -> date:
    year, month = divmod(start.month - 1 + months, 12)
    year, month = start.year + year, month + 1
    return date(year, month, min(start.day, monthrange(year, month)[1]))


class _Case:
    """Reads the facts of a case and keeps the record of the facts used and the facts missing."""

    def __init__(self, case: dict[str, Any], facts: list, missing: list, threshold: dict[str, Any] | None,
                 policy: dict[str, Any] | None = None):
        self.case, self.facts, self.missing, self.threshold = case, facts, missing, threshold
        self.policy = policy or {}  # Top-level pack values of institution policy. They do not depend on the year.
        self._used: set[str] = set()
        self._absent: set[str] = set()

    def get(self, path: str) -> Any:
        """The value at a dotted path, or None when it is not recorded."""
        value: Any = self.case
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if value is not None and value != "" and path not in self._used:
            self._used.add(path)
            self.facts.append({"field": path, "value": value})
        return None if value == "" else value

    def lack(self, field: str, reason: str) -> None:
        if field not in self._absent:
            self._absent.add(field)
            self.missing.append({"field": field, "reason": reason})

    def verdict(self, rule_id: str, failed: bool, unknown: list[str], ok: str, bad: str, **extra: Any) -> dict[str, Any]:
        """A recorded failure wins. Else each unrecorded fact is reported and the duty is not shown as met.

        `bad` is the message for a failure and `ok` the message for a met duty. A missing fact gets its own message."""
        if failed:
            return rule(rule_id, "not_satisfied", "regulatory", bad, **extra)
        if unknown:
            return self.unable(rule_id, unknown, extra=extra)
        return rule(rule_id, "satisfied", "regulatory", ok, **extra)

    def unable(self, rule_id: str, unknown: list[str], basis: str = "regulatory", message: str | None = None,
               extra: dict[str, Any] | None = None) -> dict[str, Any]:
        for field in unknown:
            self.lack(field, f"needed to test {rule_id}")
        return rule(rule_id, "unable_to_determine", basis, message or _not_recorded(unknown), **(extra or {}))

    def flags(self, expected: dict[str, bool]) -> tuple[bool, list[str]]:
        """Test recorded true/false facts against the value that each one must have."""
        failed, unknown = False, []
        for path, wanted in expected.items():
            value = self.get(path)
            if value is None:
                unknown.append(path)
            elif value is not wanted:
                failed = True
        return failed, unknown

    def wrong(self, expected: dict[str, bool]) -> list[str]:
        """The paths of the recorded facts that do not have the wanted value."""
        return [path for path, wanted in expected.items() if self.get(path) not in (None, wanted)]

    def shown(self, paths: list[str]) -> str:
        """The recorded value of each path, as `path=value`."""
        return ", ".join(f"{_short(path)}={self.get(path)}" for path in paths)


def _short(path: str) -> str:
    return path.rsplit(".", 1)[-1]


def _limit_list(labels: list[str], limit: int = 3) -> str:
    """At most `limit` labels, then the count of the others."""
    labels = list(dict.fromkeys(labels))
    text = ", ".join(labels[:limit])
    return text + (f" and {len(labels) - limit} more" if len(labels) > limit else "")


def _not_recorded(fields: list[str]) -> str:
    if not fields:
        return "A fact that the test needs is not recorded."
    return f"The file does not record {_limit_list([_short(f) for f in fields], 4)}."


def _failed(labels: list[str]) -> str:
    return f"The file records a failed condition: {_limit_list(labels)}."


def _result(rule_id: str, outcome: str, message: str, **extra: Any) -> dict[str, Any]:
    return rule(rule_id, outcome, "regulatory", message, **extra)


# Applicability

def _purpose(c: _Case) -> dict[str, Any]:
    purpose, natural = c.get("primary_purpose"), c.get("borrower_is_natural_person")
    if natural is False or (purpose is not None and purpose != _CONSUMER_PURPOSE):
        facts = ([f"the recorded primary purpose is {purpose}, not consumer"] if purpose not in (None, _CONSUMER_PURPOSE) else []) \
            + (["the borrower is not a natural person"] if natural is False else [])
        return _result("ATR-APPLIES-PURPOSE", "does_not_apply", f"The file records that {' and '.join(facts)}.")
    unknown = [f for f, v in (("primary_purpose", purpose), ("borrower_is_natural_person", natural)) if v is None]
    if unknown:
        return c.unable("ATR-APPLIES-PURPOSE", unknown)
    return _result("ATR-APPLIES-PURPOSE", "applies", "The file records a consumer primary purpose and a natural-person borrower.")


def _scope(c: _Case) -> dict[str, Any]:
    wanted = {"secured_by_dwelling": True, "is_home_equity_line_of_credit": False, "security_is_timeshare_interest": False}
    failed, unknown = c.flags(wanted)
    if failed:
        return _result("ATR-APPLIES-SCOPE", "does_not_apply", f"The file records {c.shown(c.wrong(wanted))}.")
    if unknown:
        return c.unable("ATR-APPLIES-SCOPE", unknown)
    return _result("ATR-APPLIES-SCOPE", "applies",
                   "The file records a dwelling as security, and no home equity line of credit and no timeshare plan.")


def _repayment(c: _Case) -> dict[str, Any]:
    kind = c.get("repayment_exemption")

    def result(outcome: str, message: str) -> dict[str, Any]:
        return _result("ATR-APPLIES-REPAYMENT", outcome, message)

    if kind is None:
        return c.unable("ATR-APPLIES-REPAYMENT", ["repayment_exemption"])
    if kind in _EXEMPT_ALWAYS:
        return result("does_not_apply", f"The recorded repayment exemption is {kind}.")
    if kind in _TERM_EXEMPTIONS:
        # The permanent phase is a case of its own (comment 43(a)(3)-2); a case that holds it is not exempt.
        if kind == "construction_phase" and c.get("permanent_phase_in_this_case") is True:
            return result("applies", "The case holds the permanent phase of a construction-to-permanent loan.")
        term = c.get("exemption_term_months")
        if term is None:
            return c.unable("ATR-APPLIES-REPAYMENT", ["exemption_term_months"])
        if term <= 12:
            return result("does_not_apply", f"The recorded exemption is {kind} with a term of {term} months, at most 12.")
        return result("applies", f"The recorded exemption is {kind} with a term of {term} months, more than 12.")
    if kind == "community_housing_development_organization":
        # Paragraph (a)(3)(v)(C) has a condition: the commitment and the project.
        committed = c.get("chdo_commitment_and_home_project")
        if committed is None:
            return c.unable("ATR-APPLIES-REPAYMENT", ["chdo_commitment_and_home_project"])
        if committed:
            return result("does_not_apply", "The file records the commitment and the HOME project of the community housing development organization.")
        return result("applies", "The file records no commitment and HOME project of the community housing development organization.")
    # "none" and "nonprofit_501c3" (the evaluator does not decide paragraph (a)(3)(v)(D)).
    return result("applies", f"The recorded repayment exemption is {kind}; the evaluator does not treat it as an exemption.")


def _refinance(c: _Case) -> dict[str, Any]:
    rid = "ATR-APPLIES-REFINANCE"
    claimed = c.get("refinance.exemption_claimed")
    if claimed is None:
        return c.unable(rid, ["refinance.exemption_claimed"])
    if claimed is False:
        return _result(rid, "applies", "The file does not claim the exemption for the refinancing of a non-standard mortgage.")
    expected = {
        "refinance.new_principal_can_increase": False,
        "refinance.new_principal_deferral_allowed": False,
        "refinance.new_balloon_payment": False,
        "refinance.new_points_and_fees_within_limit": True,
        "refinance.new_proceeds_only_payoff_and_closing_charges": True,
        "refinance.considered_likely_to_prevent_default": True,
    }
    _, unknown = c.flags(expected)
    why = [_short(path) for path in c.wrong(expected)]  # The conditions that the recorded facts fail.

    def need(path: str) -> Any:
        value = c.get(path)
        if value is None:
            unknown.append(path)
        return value

    relation = need("refinance.creditor_relation")
    if relation == "other":
        why.append("creditor_relation=other")
    old_type = need("refinance.old_loan_type")
    if old_type == "other":
        why.append("old_loan_type=other")
    if old_type == "adjustable_rate":
        fixed = need("refinance.old_introductory_fixed_months")
        if fixed is not None and fixed < 12:
            why.append(f"old_introductory_fixed_months={fixed}")
    term = need("refinance.new_term_months")
    if term is not None and term > _NEW_STANDARD_MONTHS:
        why.append(f"new_term_months={term}")
    rate_fixed = need("refinance.new_rate_fixed_months")
    if rate_fixed is not None and rate_fixed < _NEW_FIXED_MONTHS:
        why.append(f"new_rate_fixed_months={rate_fixed}")
    old_payment, new_payment = need("refinance.old_monthly_payment"), need("refinance.new_monthly_payment")
    reduced_enough = False
    if old_payment is not None and new_payment is not None:
        if _dec(new_payment) >= _dec(old_payment):
            why.append(f"new payment {new_payment} not below old payment {old_payment}")
        # Comment 43(d)(2)(ii)-1: a reduction of 10 percent or more is materially lower in all cases. No rounding.
        reduced_enough = _dec(new_payment) <= _dec(old_payment) * _dec("0.9")
    applied, recast = need("refinance.application_date"), need("refinance.recast_date")
    if applied and recast and as_date(applied, "application_date") > _months_after(as_date(recast, "recast_date"), 2):
        why.append(f"application_date={applied} is over 2 months after recast_date={recast}")
    late_year, late_half = need("refinance.late_payments_30_days_last_12_months"), need("refinance.late_payments_30_days_last_6_months")
    if late_year is not None and late_year > 1:
        why.append(f"late_payments_12_months={late_year}")
    if late_half is not None and late_half > 0:
        why.append(f"late_payments_6_months={late_half}")
    consummated = c.get("refinance.old_consummation_date")
    under = c.get("refinance.old_made_under_paragraph_c_or_e")
    if under is not True:
        if consummated is None:
            unknown.append("refinance.old_consummation_date")
        elif as_date(consummated, "old_consummation_date") >= date(2014, 1, 10):
            if under is False:
                why.append("old_made_under_paragraph_c_or_e=False")
            else:
                unknown.append("refinance.old_made_under_paragraph_c_or_e")
    if why:
        return _result(rid, "applies", f"The file records a failed condition of the exemption: {_limit_list(why)}.")
    if unknown:
        return c.unable(rid, unknown)
    if reduced_enough:
        return _result(rid, "does_not_apply",
                       f"Each condition is met and the new payment {new_payment} is at most 90 percent of the old payment {old_payment}.")
    return _result(rid, "review_required",
                   f"The new payment {new_payment} is below the old payment {old_payment} by less than 10 percent; a reviewer judges whether it is materially lower.")


# Repayment ability

def _determination(c: _Case) -> dict[str, Any]:
    made = c.get("determination.made")
    made_on, conclusion = c.get("determination.date"), c.get("determination.conclusion")
    consummated = c.get("consummation_date")
    late = bool(made_on and consummated) and as_date(made_on, "date") > as_date(consummated, "consummation_date")
    failed = made is False or conclusion == "cannot_repay" or late
    unknown = [f for f, v in (("determination.made", made), ("determination.date", made_on),
                              ("determination.conclusion", conclusion), ("consummation_date", consummated)) if v is None]
    why = (["no determination was made"] if made is False else []) \
        + ([f"the determination concludes {conclusion}"] if conclusion == "cannot_repay" else []) \
        + ([f"the determination is dated {made_on}, after consummation {consummated}"] if late else [])
    return c.verdict("ATR-DETERMINATION", failed, unknown,
                     f"The recorded determination is dated {made_on}, on or before consummation {consummated}, with the conclusion {conclusion}.",
                     "The file records that " + " and ".join(why[:2]) + ".")


def _income(c: _Case) -> dict[str, Any]:
    expected = {"income_or_assets_considered": True, "dwelling_value_counted_as_asset": False}
    failed, unknown = c.flags(expected)
    return c.verdict("ATR-CONSIDER-INCOME", failed, unknown,
                     "The file records that income or assets were considered, and that the value of the dwelling was not counted as an asset.",
                     f"The file records {c.shown(c.wrong(expected))}.")


def _employment_rule(c: _Case, rule_id: str, ok: str, bad, test) -> dict[str, Any]:
    """`ok` and `bad` give the messages. Each one runs after `test`, so that the facts used keep their order."""
    relies = c.get("relies_on_employment_income")
    if relies is False:
        return _result(rule_id, "does_not_apply", "The file records that the creditor does not rely on employment income.")
    failed, unknown = test()
    if relies is None:
        unknown = ["relies_on_employment_income", *unknown]
        failed = False  # The duty exists only when the creditor relies on employment income.
    return c.verdict(rule_id, failed, unknown, ok() if not failed and not unknown else "", bad() if failed else "")


def _employment_considered(c: _Case) -> dict[str, Any]:
    return _employment_rule(c, "ATR-CONSIDER-EMPLOYMENT",
                            lambda: "The file records that the creditor relies on employment income and considered the employment status.",
                            lambda: "The file records that the creditor relies on employment income and did not consider the employment status.",
                            lambda: c.flags({"employment_status_considered": True}))


def _higher_priced(c: _Case) -> bool | None:
    """Whether the loan is a higher-priced covered transaction (1026.43(b)(4)). None when the case cannot show it."""
    # For a rate that can change in the first five years, the test uses the APR at the maximum rate ((b)(4), second sentence).
    apr_field = "apr_at_maximum_rate" if c.get("rate_can_change_in_first_five_years") else "apr"
    apr, apor, lien = c.get(apr_field), c.get("apor"), c.get("lien_position")
    if apr is None or apor is None or lien is None:
        return None
    spread = _dec(apr) - _dec(apor)
    if lien == "subordinate":
        return spread >= Decimal("3.5")
    if spread < Decimal("1.5"):
        return False
    designation = c.get("qm_designation")
    if spread >= Decimal("3.5") or designation in ("none", "general", "agency", "seasoned"):
        return True
    return False if designation == "small_creditor" else None


def _small_creditor_band(c: _Case) -> bool:
    """A first-lien loan with the designation small_creditor and a spread of 1.5 points or more and less than 3.5 points."""
    apr_field = "apr_at_maximum_rate" if c.get("rate_can_change_in_first_five_years") else "apr"
    apr, apor = c.get(apr_field), c.get("apor")
    if apr is None or apor is None or c.get("lien_position") != "first" or c.get("qm_designation") != "small_creditor":
        return False
    return Decimal("1.5") <= _dec(apr) - _dec(apor) < Decimal("3.5")


def _payment(c: _Case) -> dict[str, Any]:
    rid = "ATR-PAYMENT-CALCULATION"
    considered, features = c.get("payment.considered"), c.get("payment.features")
    if considered is False:
        return _result(rid, "not_satisfied", "The file records that no payment on the loan was considered.")
    why: list[str] = []
    unknown: list[str] = []

    def need(path: str) -> Any:
        value = c.get(path)
        if value is None:
            unknown.append(path)
        return value

    if considered is None:
        unknown.append("payment.considered")
    if features is None:
        unknown.append("payment.features")
        return c.unable(rid, unknown)

    # A loan with no feature, an interest-only loan and a negative amortization loan use the greater rate.
    special = bool({"interest_only", "negative_amortization"} & set(features))
    if not features or special:
        used = need("payment.rate_used")
        indexed, intro = need("payment.fully_indexed_rate"), need("payment.introductory_rate")
        if used is not None and any(rate is not None and _dec(used) < _dec(rate) for rate in (indexed, intro)):
            why.append(f"rate_used {used} is below the fully indexed or introductory rate")
        # Paragraph (c)(5)(ii)(B)(2) does not say "fully amortizing": an interest-only or negative amortization loan
        # reads the facts monthly and substantially equal only. The principal and term tests below hold the rest.
        expected = {"payment.monthly": True, "payment.substantially_equal": True}
        if not special:
            expected["payment.fully_amortizing"] = True
        _, shape_unknown = c.flags(expected)
        why += [c.shown([path]) for path in c.wrong(expected)]
        unknown = unknown + shape_unknown
    for feature, amount_field in (("interest_only", "loan_amount"), ("negative_amortization", "maximum_loan_amount")):
        if feature not in features:
            continue
        repaid, amount = need("payment.principal_repaid"), need(amount_field)
        months, remaining = need("payment.term_repaid_months"), need("payment.term_remaining_at_recast_months")
        if repaid is not None and amount is not None and _dec(repaid) < _dec(amount):
            why.append(f"principal_repaid {repaid} is below {amount_field} {amount}")
        if months is not None and remaining is not None and months > remaining:
            why.append(f"term_repaid_months {months} is over the {remaining} months remaining")
    ok = f"The recorded payment features are {', '.join(features) or 'none'}, and each tested condition of the payment calculation is met."
    if "balloon" in features:
        amount = need("payment.monthly_payment")
        first_five = need("payment.maximum_payment_first_five_years")
        high = _higher_priced(c)
        schedule = c.get("payment.maximum_payment_in_schedule")
        if amount is not None:
            # The schedule maximum is never less than the maximum of the first five years.
            if first_five is not None and _dec(amount) < _dec(first_five):
                why.append(f"monthly_payment {amount} is below the first-five-years maximum {first_five}")
            if schedule is not None and high is True and _dec(amount) < _dec(schedule):
                why.append(f"monthly_payment {amount} is below the schedule maximum {schedule}")
        meets_schedule = amount is not None and schedule is not None and _dec(amount) >= _dec(schedule)
        if high is not False and not meets_schedule:
            if high is None:
                unknown += [f for f in ("apr", "apor", "lien_position", "qm_designation") if c.get(f) is None]
            if schedule is None:
                unknown.append("payment.maximum_payment_in_schedule")
        result = c.verdict(rid, bool(why), unknown, ok, _failed(why))
        if result["outcome"] == "satisfied" and not meets_schedule and _small_creditor_band(c):
            # The higher limit is for a loan that is a qualified mortgage of (e)(5), (e)(6) or (f). The evaluator does not test it.
            return _result(rid, "review_required",
                           "The balloon payment is below the schedule maximum and the file records a small creditor loan; "
                           "a reviewer judges the qualified mortgage type.")
        return result
    return c.verdict(rid, bool(why), unknown, ok, _failed(why))


def _simultaneous(c: _Case) -> dict[str, Any]:
    rid = "ATR-SIMULTANEOUS-LOAN"
    known = c.get("simultaneous_loan.known")
    if known is False:
        return _result(rid, "does_not_apply", "The file records that no simultaneous loan is known.")
    if known is None:
        return c.unable(rid, ["simultaneous_loan.known"])
    considered, kind = c.get("simultaneous_loan.payment_considered"), c.get("simultaneous_loan.type")
    if considered is False:
        return _result(rid, "not_satisfied", "The file records that the payment on the known simultaneous loan was not considered.")
    expected = {"simultaneous_loan.payment_considered": True}
    if kind == "covered_transaction":
        expected |= {"simultaneous_loan.calculated_per_paragraph_c5": True,
                     "simultaneous_loan.mortgage_obligations_taken_into_account": True}
    elif kind == "home_equity_line_of_credit":
        expected |= {"simultaneous_loan.uses_periodic_payment_of_the_plan": True,
                     "simultaneous_loan.uses_amount_drawn_at_or_before_consummation": True,
                     "simultaneous_loan.mortgage_obligations_taken_into_account": True}
    failed, unknown = c.flags(expected)
    if kind is None:
        unknown.append("simultaneous_loan.type")
    return c.verdict(rid, failed, unknown,
                     f"The file records the payment on the known simultaneous loan of type {kind} as considered, and each tested fact is met.",
                     f"The file records {c.shown(c.wrong(expected))}.")


def _items_rule(c: _Case, rule_id: str, field: str, ok: str, bad: str, test, empty_is_unknown: bool = False) -> dict[str, Any]:
    """Test each item of a recorded list. `test(item)` returns True (met), False (failed) or the name of a missing field.

    `ok` and `bad` are messages with the places `{n}` (the count of failed items) and `{total}` (the count of items)."""
    items = c.get(field)
    if items is None or (empty_is_unknown and not items):
        return c.unable(rule_id, [field])
    failed, unknown = 0, []
    for item in items:
        verdict = test(item)
        if verdict is False:
            failed += 1
        elif verdict is not True:
            unknown.append(f"{field}.{verdict}")
    counts = {"n": failed, "total": len(items)}
    return c.verdict(rule_id, failed > 0, unknown, ok.format(**counts), bad.format(**counts))


def _obligation_test(item: dict[str, Any]) -> bool | str:
    if item.get("monthly_amount") is None:
        return "monthly_amount"
    if item.get("included_amount") is None:
        return "included_amount"
    return _dec(item["included_amount"]) >= _dec(item["monthly_amount"])


def _obligations(c: _Case) -> dict[str, Any]:
    return _items_rule(c, "ATR-MORTGAGE-OBLIGATIONS", "mortgage_related_obligations",
                       "Each of the {total} mortgage-related obligations is included at or above its monthly amount.",
                       "{n} of {total} mortgage-related obligations are included below their monthly amount.",
                       _obligation_test, empty_is_unknown=True)


def _debts_considered(c: _Case) -> dict[str, Any]:
    considered, debts = c.get("debts_considered"), c.get("debts")
    total = c.get("total_monthly_debt_obligations")
    why = ["debts were not considered"] if considered is False else []
    unknown = [f for f, v in (("debts_considered", considered), ("debts", debts), ("total_monthly_debt_obligations", total))
               if v is None]
    included, reviewed, left_out = Decimal(0), 0, 0
    for item in debts or []:  # Each recorded item is tested, also an item that only the credit report shows.
        if item.get("included_in_total") is False:
            if item.get("exclusion_reason") in _EXCLUSION_REASONS:
                reviewed += 1
            else:
                left_out += 1
        elif item.get("included_in_total") is None:
            unknown.append("debts.included_in_total")
        elif item.get("monthly_amount") is None:
            unknown.append("debts.monthly_amount")
        else:
            included += _dec(item["monthly_amount"])
    if left_out:
        why.append(f"{left_out} debts are left out of the total with no accepted reason")
    if total is not None and _dec(total) < included:
        why.append(f"the total {total} is below the {included} sum of the included debts")
    if reviewed and not why and not unknown:
        return _result("ATR-CONSIDER-DEBTS", "review_required",
                       f"{reviewed} debts are left out of the total as paid off, soon paid off or disputed; a reviewer judges each reason.")
    return c.verdict("ATR-CONSIDER-DEBTS", bool(why), unknown,
                     f"Each recorded debt is in the total monthly debt obligations of {total}, or has an accepted reason to be left out.",
                     "The file records that " + " and ".join(why[:2]) + ".")


def _debt_parts(c: _Case) -> tuple[Decimal, list[str]]:
    """The sum of the recorded parts of the total monthly debt obligations, and the parts that are not recorded."""
    parts, unknown = Decimal(0), []

    def add(path: str) -> None:
        nonlocal parts
        value = c.get(path)
        if value is None:
            unknown.append(path)
        else:
            parts += _dec(value)

    add("payment.monthly_payment")
    if c.get("simultaneous_loan.known") is True:
        add("simultaneous_loan.monthly_payment")
    elif c.get("simultaneous_loan.known") is None:
        unknown.append("simultaneous_loan.known")
    obligations = c.get("mortgage_related_obligations")
    if obligations is None:
        unknown.append("mortgage_related_obligations")
    for item in obligations or []:
        if item.get("included_amount") is None:
            unknown.append("mortgage_related_obligations.included_amount")
        else:
            parts += _dec(item["included_amount"])
    debts = c.get("debts")
    if debts is None:
        unknown.append("debts")
    for item in debts or []:
        if item.get("included_in_total") is None:
            unknown.append("debts.included_in_total")
        elif item["included_in_total"]:
            if item.get("monthly_amount") is None:
                unknown.append("debts.monthly_amount")
            else:
                parts += _dec(item["monthly_amount"])
    return parts, unknown


def _dti(c: _Case) -> dict[str, Any]:
    rid = "ATR-CONSIDER-DTI"
    measure = c.get("dti.measure")
    if measure == "none":
        return _result(rid, "not_satisfied", "The file records that the creditor considered no debt-to-income ratio and no residual income.")
    value, debts, income = c.get("dti.value"), c.get("total_monthly_debt_obligations"), c.get("total_monthly_income")
    unknown = [f for f, v in (("dti.measure", measure), ("dti.value", value), ("total_monthly_debt_obligations", debts),
                              ("total_monthly_income", income)) if v is None]
    parts, missing_parts = _debt_parts(c)
    if debts is not None and _dec(debts) < parts:  # The total is less than its recorded parts (1026.43(c)(7)(i)(A)).
        return _result(rid, "not_satisfied", f"The total monthly debt obligations of {debts} is less than the {parts} sum of its recorded parts.",
                       total=str(debts), parts=str(parts))
    unknown += missing_parts
    if not unknown and measure == "debt_to_income" and _dec(income) <= 0:
        unknown.append("total_monthly_income")
    return c.verdict(rid, False, unknown,
                     f"The file records the {measure} measure, and a total monthly debt obligations of {debts} that covers its recorded parts of {parts}.",
                     "")


def _dti_agreement(c: _Case) -> dict[str, Any]:
    """Institution policy: the recorded value agrees with the two totals within the pack tolerance. It never reads the pack year."""
    rid = "ATR-DTI-AGREEMENT"
    measure = c.get("dti.measure")
    if measure == "none":
        return c.unable(rid, [], "institution_policy", "The file records that the creditor considered no debt-to-income measure to compare.")
    value, debts, income = c.get("dti.value"), c.get("total_monthly_debt_obligations"), c.get("total_monthly_income")
    unknown = [f for f, v in (("dti.measure", measure), ("dti.value", value), ("total_monthly_debt_obligations", debts),
                              ("total_monthly_income", income)) if v is None]
    if not unknown and measure == "debt_to_income" and _dec(income) <= 0:
        unknown.append("total_monthly_income")
    if unknown:
        return c.unable(rid, unknown, "institution_policy")
    if measure == "debt_to_income":
        computed = (_dec(debts) / _dec(income) * 100).quantize(Decimal("0.0001"), ROUND_HALF_UP)
        tolerance = _dec(c.policy["dti_agreement_tolerance_points"])
    else:
        computed = _dec(income) - _dec(debts)
        tolerance = _dec(c.policy["residual_agreement_tolerance_dollars"])
    if abs(_dec(value) - computed) > tolerance:
        message = f"The recorded value {value} differs from the computed {computed} by more than the policy tolerance {tolerance}."
        return rule(rid, "review_required", "institution_policy", message, value=str(value), computed=str(computed))
    message = f"The recorded value {value} agrees with the computed {computed} within the policy tolerance {tolerance}."
    return rule(rid, "satisfied", "institution_policy", message, value=str(value), computed=str(computed))


def _credit_history(c: _Case) -> dict[str, Any]:
    failed, unknown = c.flags({"credit_history_considered": True})
    return c.verdict("ATR-CONSIDER-CREDIT-HISTORY", failed, unknown,
                     "The file records that the credit history was considered.",
                     "The file records that the credit history was not considered.")


# Verification

_RECORD_TYPES = ("none", "stated", "filed_tax_return", "creditor_account_record", "creditor_employee_record", "other_record")
_OWN_PARTIES = ("consumer", "creditor", "creditor_agent", "mortgage_broker", "mortgage_broker_agent")


def _third_party(item: dict[str, Any], employment: bool = False) -> bool | str:
    """Whether the record is a third-party record of 1026.43(b)(13). `employment`: the item is employment status or income.

    A word of `record_type` outside the closed list is a missing fact, never a failure."""
    kind, preparer, reviewer = item.get("record_type"), item.get("record_prepared_by"), item.get("record_reviewed_by")
    if kind not in _RECORD_TYPES:
        return "record_type"
    if kind in ("none", "stated"):
        return False
    if kind in ("filed_tax_return", "creditor_account_record"):  # (b)(13)(ii) and (iii), also when the consumer prepared it
        return True
    if employment and kind == "creditor_employee_record":  # (b)(13)(iv): the consumer is an employee of that person
        return True
    if preparer == "third_party" or reviewer == "third_party":  # (b)(13)(i): prepared or reviewed by a third party
        return True
    if preparer is None:
        return "record_prepared_by"
    if reviewer is None:
        return "record_reviewed_by"
    return False


def _verify_income(c: _Case) -> dict[str, Any]:
    return _items_rule(c, "ATR-VERIFY-INCOME", "income_items",
                       "Each of the {total} income or asset items has a third-party record.",
                       "{n} of {total} income or asset items have no third-party record.",
                       lambda item: _third_party(item, employment=item.get("kind") == "income"), empty_is_unknown=True)


def _verify_employment(c: _Case) -> dict[str, Any]:
    def test() -> tuple[bool, list[str]]:
        method = c.get("employment_verification.method")
        if method == "third_party_record":
            verdict = _third_party({"record_type": c.get("employment_verification.record_type") or "other_record",
                                    "record_prepared_by": c.get("employment_verification.record_prepared_by"),
                                    "record_reviewed_by": c.get("employment_verification.record_reviewed_by")},
                                   employment=True)
            if verdict is True:
                return False, []
            return verdict is False, [] if verdict is False else [f"employment_verification.{verdict}"]
        if method == "oral":
            return c.flags({"employment_verification.creditor_prepared_record": True})
        return (True, []) if method == "none" else (False, ["employment_verification.method"])

    return _employment_rule(c, "ATR-VERIFY-EMPLOYMENT",
                            lambda: f"The employment status is verified by the recorded method {c.get('employment_verification.method')}.",
                            lambda: f"The recorded employment verification method is {c.get('employment_verification.method')}, and it fails the test.",
                            test)


def _verify_debts(c: _Case) -> dict[str, Any]:
    relies = c.get("relies_on_credit_report")

    def test(item: dict[str, Any]) -> bool | str:
        record = _third_party(item)
        if record is True:
            return True
        shown, stated = item.get("shown_on_credit_report"), item.get("stated_on_application")
        if relies is True and (shown is True or (shown is False and stated is True)):
            return True
        if record is False and (relies is False or stated is False):
            return False
        if relies is None:
            return "relies_on_credit_report"
        if relies and shown is None:
            return "shown_on_credit_report"
        if relies and stated is None:
            return "stated_on_application"
        return record

    return _items_rule(c, "ATR-VERIFY-DEBTS", "debts",
                       "Each of the {total} debts is shown by a third-party record or by the credit report.",
                       "{n} of {total} debts are not shown by a third-party record or by the credit report.", test)


def _verify_obligations(c: _Case) -> dict[str, Any]:
    return _items_rule(c, "ATR-VERIFY-OBLIGATIONS", "mortgage_related_obligations",
                       "Each of the {total} mortgage-related obligations has a third-party record.",
                       "{n} of {total} mortgage-related obligations have no third-party record.",
                       _third_party, empty_is_unknown=True)


def _record_of(c: _Case, prefix: str) -> dict[str, Any]:
    """The three record facts under `prefix`, read one by one so that each one shows in the facts used."""
    return {name: c.get(f"{prefix}.{name}") for name in ("record_type", "record_prepared_by", "record_reviewed_by")}


def _verify_record(c: _Case, rule_id: str, prefix: str, subject: str) -> dict[str, Any]:
    record = _record_of(c, prefix)
    verdict = _third_party(record)
    shown = ", ".join(f"{name}={value or 'not recorded'}" for name, value in record.items())
    if verdict is True:
        return c.verdict(rule_id, False, [], f"The record of the {subject} has {shown}, so it is a third-party record.", "")
    if verdict is False:
        return c.verdict(rule_id, True, [], "", f"The record of the {subject} has {shown}, so it is not a third-party record.")
    return c.unable(rule_id, [f"{prefix}.{verdict}"])


def _verify_simultaneous(c: _Case) -> dict[str, Any]:
    rid = "ATR-VERIFY-SIMULTANEOUS-LOAN"
    known = c.get("simultaneous_loan.known")
    if known is False:
        return _result(rid, "does_not_apply", "The file records that no simultaneous loan is known.")
    if known is None:
        return c.unable(rid, ["simultaneous_loan.known"])
    return _verify_record(c, rid, "simultaneous_loan", "simultaneous loan")


def _verify_credit_history(c: _Case) -> dict[str, Any]:
    return _verify_record(c, "ATR-VERIFY-CREDIT-HISTORY", "credit_history_record", "credit history")


# Qualified mortgage

def _qm_gate(c: _Case, rule_id: str) -> dict[str, Any] | None:
    """The result for a loan that is not a general qualified mortgage; None when the test must run."""
    designation = c.get("qm_designation")
    if designation == "general":
        return None
    if designation == "none":
        return _result(rule_id, "does_not_apply", "The file does not call the loan a qualified mortgage.")
    if designation is None:
        return c.unable(rule_id, ["qm_designation"])
    return _result(rule_id, "review_required",
                   f"The file records the qualified mortgage designation {designation}; a reviewer tests this type, and the evaluator does not.")


def _qm_payments(c: _Case) -> dict[str, Any]:
    rid = "ATR-QM-PAYMENTS"
    gate = _qm_gate(c, rid)
    if gate:
        return gate
    expected = {"payments_substantially_equal": True, "principal_can_increase": False,
                "principal_deferral_allowed": False, "balloon_payment": False}
    failed, unknown = c.flags(expected)
    return c.verdict(rid, failed, unknown,
                     "The file records substantially equal payments, no principal increase, no deferral and no balloon payment.",
                     f"The file records {c.shown(c.wrong(expected))}.")


def _qm_term(c: _Case) -> dict[str, Any]:
    rid = "ATR-QM-TERM"
    gate = _qm_gate(c, rid)
    if gate:
        return gate
    term = c.get("loan_term_months")
    return c.verdict(rid, term is not None and term > 360, [] if term is not None else ["loan_term_months"],
                     f"The recorded loan term is {term} months, at most 360.", f"The recorded loan term is {term} months, over 360.")


def _points_and_fees_limit(threshold: dict[str, Any], loan: Decimal, total: Decimal) -> Decimal:
    amounts = threshold["points_and_fees"]
    if loan >= _dec(amounts["three_percent_minimum_loan_amount"]):
        return total * Decimal("0.03")
    if loan >= _dec(amounts["middle_dollar_limit_minimum_loan_amount"]):
        return _dec(amounts["middle_dollar_limit"])
    if loan >= _dec(amounts["five_percent_minimum_loan_amount"]):
        return total * Decimal("0.05")
    if loan >= _dec(amounts["low_dollar_limit_minimum_loan_amount"]):
        return _dec(amounts["low_dollar_limit"])
    return total * Decimal("0.08")


def _qm_points(c: _Case) -> dict[str, Any]:
    rid = "ATR-QM-POINTS-FEES"
    gate = _qm_gate(c, rid)
    if gate:
        return gate
    loan, total = c.get("loan_amount"), c.get("total_loan_amount")
    fees, consummated = c.get("total_points_and_fees"), c.get("consummation_date")
    unknown = [f for f, v in (("loan_amount", loan), ("total_loan_amount", total), ("total_points_and_fees", fees),
                              ("consummation_date", consummated)) if v is None]
    if consummated is not None and c.threshold is None:
        unknown.append("pack_amounts_for_consummation_date")
    if unknown:
        return c.unable(rid, unknown)
    limit = _points_and_fees_limit(c.threshold, _dec(loan), _dec(total))
    return c.verdict(rid, _dec(fees) > limit, [],
                     f"The recorded points and fees are {_dec(fees)}, within the limit of {limit} for a loan amount of {loan}.",
                     f"The recorded points and fees are {_dec(fees)}, over the limit of {limit} for a loan amount of {loan}.",
                     value=str(_dec(fees)), threshold=str(limit), operator="lte")


def _qm_underwriting(c: _Case) -> dict[str, Any]:
    rid = "ATR-QM-UNDERWRITING"
    gate = _qm_gate(c, rid)
    if gate:
        return gate
    rate, maximum = c.get("underwriting.rate"), c.get("underwriting.maximum_rate_first_five_years")
    basis = c.get("underwriting.payment_basis")
    expected = {"underwriting.includes_mortgage_obligations": True}
    failed, unknown = c.flags(expected)
    why = [f"{_short(path)}={c.get(path)}" for path in c.wrong(expected)]
    unknown += [f for f, v in (("underwriting.rate", rate), ("underwriting.maximum_rate_first_five_years", maximum),
                               ("underwriting.payment_basis", basis)) if v is None]
    if rate is not None and maximum is not None and _dec(rate) < _dec(maximum):
        why.append(f"the underwriting rate {rate} is below the maximum rate {maximum} of the first five years")
    if basis == "other":
        why.append("payment_basis=other")
    return c.verdict(rid, bool(why), unknown,
                     f"The underwriting rate {rate} is at least the maximum rate {maximum} of the first five years, with mortgage obligations included.",
                     "The file records " + _limit_list(why, 2) + ".")


def _price_limits(c: _Case, loan: Decimal, lien: str, threshold: dict[str, Any]) -> set[Decimal]:
    """The limits that can apply. Two values when the manufactured home fact is necessary and not recorded."""
    high, middle = _dec(threshold["rate_spread"]["high_tier_loan_amount"]), _dec(threshold["rate_spread"]["low_tier_loan_amount"])
    if lien == "subordinate":
        return {Decimal("3.5") if loan >= middle else Decimal("6.5")}
    if loan >= high:
        return {Decimal("2.25")}
    other = Decimal("3.5") if loan >= middle else Decimal("6.5")
    manufactured = c.get("manufactured_home")
    if manufactured is None:
        return {Decimal("6.5"), other}
    return {Decimal("6.5") if manufactured else other}


def _qm_price(c: _Case) -> dict[str, Any]:
    rid = "ATR-QM-PRICE"
    gate = _qm_gate(c, rid)
    if gate:
        return gate
    changes = c.get("rate_can_change_in_first_five_years")
    apr_field = "apr_at_maximum_rate" if changes else "apr"
    apr = c.get(apr_field)
    apor, lien = c.get("apor"), c.get("lien_position")
    loan, consummated = c.get("loan_amount"), c.get("consummation_date")
    unknown = [f for f, v in (("rate_can_change_in_first_five_years", changes), (apr_field, apr), ("apor", apor),
                              ("lien_position", lien), ("loan_amount", loan), ("consummation_date", consummated)) if v is None]
    if consummated is not None and c.threshold is None:
        unknown.append("pack_amounts_for_consummation_date")
    if unknown:
        return c.unable(rid, unknown)
    spread = _dec(apr) - _dec(apor)
    limits = _price_limits(c, _dec(loan), lien, c.threshold)
    extra = {"value": str(spread), "threshold": str(min(limits)), "operator": "lt"}
    ok = f"The recorded APR is {spread} points above the APOR, below the limit of {min(limits)} points."
    bad = f"The recorded APR is {spread} points above the APOR, at or over the limit of {max(limits)} points."
    if spread >= max(limits):
        return c.verdict(rid, True, [], ok, bad, **extra)
    return c.verdict(rid, False, ["manufactured_home"] if spread >= min(limits) else [], ok, bad, **extra)


def _qm_pace(c: _Case) -> dict[str, Any]:
    rid = "ATR-QM-PACE"
    pace = c.get("pace_transaction")
    if pace is False:
        return _result(rid, "does_not_apply", "The loan is not a PACE transaction.")
    designation = c.get("qm_designation")
    unknown = [f for f, v in (("pace_transaction", pace), ("qm_designation", designation)) if v is None]
    if pace and designation == "agency" and not unknown:
        # Paragraph (i)(2) lists (e)(2), (e)(5), (e)(7) and (f), and does not list (e)(4).
        return _result(rid, "review_required",
                       "The loan is a PACE transaction with the agency designation; a reviewer decides whether the PACE exclusion reaches it.")
    return c.verdict(rid, bool(pace) and designation not in (None, "none", "agency"), unknown,
                     "The loan is a PACE transaction and the file calls it no qualified mortgage.",
                     f"The loan is a PACE transaction and the file records the qualified mortgage designation {designation}.")


# Prepayment penalty

def _penalty_gate(c: _Case, rule_id: str) -> dict[str, Any] | None:
    has = c.get("prepayment_penalty.has_penalty")
    if has is False:
        return _result(rule_id, "does_not_apply", "The loan has no prepayment penalty.")
    if has is None:
        return c.unable(rule_id, ["prepayment_penalty.has_penalty"])
    return None


def _before_consummation(c: _Case, result: dict[str, Any]) -> dict[str, Any]:
    """Paragraph (g)(6): with no consummation date, a failed prepayment condition waits for a reviewer.

    The file can be a review before consummation. Then the creditor can still remove the penalty."""
    if result["outcome"] != "not_satisfied" or c.get("consummation_date") is not None:
        return result
    return _result(result["rule_id"], "review_required",
                   "The file records a failed prepayment penalty condition and no consummation date; "
                   "a reviewer judges whether the penalty is removed before consummation.")


def _prepay_permitted(c: _Case, outcomes: dict[str, str]) -> dict[str, Any]:
    rid = "ATR-PREPAY-PERMITTED"
    gate = _penalty_gate(c, rid)
    if gate:
        return gate
    can_increase, designation = c.get("apr_can_increase"), c.get("qm_designation")
    hpml = c.get("higher_priced_mortgage_loan")
    other_law = c.get("prepayment_penalty.permitted_by_other_law")
    listed = {r: outcomes.get(r) for r in (*_QM_RULES, *_INCOME_DEBT_RULES)}
    why = (["an annual percentage rate that can increase"] if can_increase is True else []) \
        + ([f"the designation {designation}"] if designation in ("none", "seasoned") else []) \
        + (["a higher-priced mortgage loan"] if hpml is True else []) \
        + (["no permission by other law"] if other_law is False else []) \
        + (["an exemption from the repayment duty"] if outcomes.get("ATR-APPLIES-REPAYMENT") == "does_not_apply" else []) \
        + ([f"not satisfied: {_limit_list([r for r, o in listed.items() if o == 'not_satisfied'], 2)}"]
           if "not_satisfied" in listed.values() else [])
    if why:
        return _before_consummation(c, _result(rid, "not_satisfied", f"The loan has a prepayment penalty with {_limit_list(why, 2)}."))
    if designation in ("small_creditor", "agency"):
        return _result(rid, "review_required",
                       f"The file records the designation {designation}; a reviewer confirms the qualified mortgage type before a penalty is permitted.")
    unknown = [f for f, v in (("apr_can_increase", can_increase), ("qm_designation", designation),
                              ("higher_priced_mortgage_loan", hpml),
                              ("prepayment_penalty.permitted_by_other_law", other_law)) if v is None]
    for name, outcome in listed.items():
        if outcome != "satisfied" and not (name == "ATR-QM-PACE" and outcome == "does_not_apply"):
            unknown.append(f"result:{name}")
    return c.verdict(rid, False, unknown,
                     "The loan has an annual percentage rate that cannot increase, is not a higher-priced mortgage loan and meets each qualified mortgage test.",
                     "")


def _prepay_limits(c: _Case) -> dict[str, Any]:
    rid = "ATR-PREPAY-LIMITS"
    gate = _penalty_gate(c, rid)
    if gate:
        return gate
    period = c.get("prepayment_penalty.period_months")
    why = [f"the penalty period is {period} months, over 36"] if period is not None and period > 36 else []
    unknown = [] if period is not None else ["prepayment_penalty.period_months"]
    for year, limit in ((1, 2), (2, 2), (3, 1)):
        field = f"prepayment_penalty.max_percent_year_{year}"
        percent = c.get(field)
        if percent is not None:
            if _dec(percent) > limit:
                why.append(f"year {year} percent {percent} is over {limit}")
        elif period is None or period > 12 * (year - 1):
            unknown.append(field)
    return _before_consummation(c, c.verdict(
        rid, bool(why), unknown,
        f"The recorded penalty period is {period} months, and each recorded yearly percent is within its limit.",
        "The file records that " + _limit_list(why, 2) + "."))


def _prepay_alternative(c: _Case) -> dict[str, Any]:
    rid = "ATR-PREPAY-ALTERNATIVE"
    gate = _penalty_gate(c, rid)
    if gate:
        return gate
    if c.get("prepayment_penalty.alternative.offered") is False:
        return _before_consummation(
            c, _result(rid, "not_satisfied", "The file records that no alternative loan was offered."))
    prefix = "prepayment_penalty.alternative."
    expected = {prefix + name: wanted for name, wanted in (
        ("offered", True), ("apr_can_increase", False), ("payments_substantially_equal", True), ("principal_can_increase", False),
        ("principal_deferral_allowed", False), ("balloon_payment", False), ("points_and_fees_within_limit", True),
        ("consumer_likely_qualifies_good_faith", True))}
    failed, unknown = c.flags(expected)
    why = [c.shown([path]) for path in c.wrong(expected)]
    for name in ("rate_type", "loan_term_months"):
        offered, loan = c.get(prefix + name), c.get(name)
        unknown += [f for f, v in ((prefix + name, offered), (name, loan)) if v is None]
        if offered is not None and loan is not None and offered != loan:
            why.append(f"{name} is {offered} for the alternative and {loan} for the loan")
    return _before_consummation(c, c.verdict(
        rid, bool(why), unknown,
        "The recorded alternative loan has the rate type and term of the loan, no prohibited feature and points and fees within the limit.",
        "The file records " + _limit_list(why, 2) + "."))


def _prepay_channel(c: _Case, rid: str, channel: str, flags: tuple[str, ...]) -> dict[str, Any]:
    """The offer rules of paragraphs (g)(4) and (g)(5): a channel fact and the facts that the channel needs."""
    gate = _penalty_gate(c, rid)
    if gate:
        return gate
    prefix = "prepayment_penalty."
    through = c.get(prefix + channel)
    if through is False:
        return _result(rid, "does_not_apply", "The file records that the loan is not offered through this channel.")
    if through is None:
        return c.unable(rid, [prefix + channel])
    expected = {prefix + name: True for name in flags}
    failed, unknown = c.flags(expected)
    return _before_consummation(c, c.verdict(
        rid, failed, unknown,
        f"The file records {' and '.join(flags)} as true.",
        f"The file records {c.shown(c.wrong(expected))}."))


def _prepay_broker(c: _Case) -> dict[str, Any]:
    return _prepay_channel(
        c, "ATR-PREPAY-BROKER", "offered_through_mortgage_broker", ("broker_given_alternative", "broker_agreement_to_present_alternative"))


def _prepay_originator(c: _Case) -> dict[str, Any]:
    return _prepay_channel(c, "ATR-PREPAY-ORIGINATOR", "table_funded_for_assignee", ("assignee_alternative_presented",))


def _evaluate_rules(c: _Case, rules: list) -> str:
    """Add the rule results to `rules` and return the classification."""
    rules.extend([_purpose(c), _scope(c)])
    coverage = {r["outcome"] for r in rules}
    if "does_not_apply" in coverage:
        return "Not Covered"
    repayment = _repayment(c)
    rules.append(repayment)
    exempt = repayment["outcome"] == "does_not_apply"
    if not exempt:
        refinance = _refinance(c)  # Paragraph (d) is one of the paragraphs that the exemption removes.
        rules.append(refinance)
        if refinance["outcome"] != "does_not_apply":
            rules.extend(step(c) for step in (_determination, _income, _employment_considered, _payment, _simultaneous,
                                              _obligations, _debts_considered, _dti, _dti_agreement, _credit_history,
                                              _verify_income, _verify_employment, _verify_debts, _verify_obligations,
                                              _verify_simultaneous, _verify_credit_history))
        elif c.get("qm_designation") != "none":
            # Paragraph (d)(3) removes paragraph (c) only. The five income and debt rules run for a qualified mortgage claim.
            rules.extend(step(c) for step in (_income, _debts_considered, _dti, _verify_income, _verify_debts))
        rules.extend(step(c) for step in (_qm_payments, _qm_term, _qm_points, _qm_underwriting, _qm_price, _qm_pace))
    outcomes = {r["rule_id"]: r["outcome"] for r in rules}
    rules.extend([_prepay_permitted(c, outcomes), _prepay_limits(c), _prepay_alternative(c),
                  _prepay_broker(c), _prepay_originator(c)])
    if "unable_to_determine" in coverage:
        return "Unable To Determine"
    return "Exempt From Repayment Ability" if exempt else "Covered"


def _paragraph_c_relief(c: _Case, rules: list) -> bool:
    """Whether each failed rule is one that only paragraph (c) requires, and the file shows a way out of paragraph (c).

    The way out is a qualified mortgage that is not higher-priced (1026.43(e)(1)), or a refinancing exemption that waits
    for a reviewer (1026.43(d)(3)). A failed rule of another kind keeps the result Non-Compliant."""
    outcomes = {r["rule_id"]: r["outcome"] for r in rules}
    failed = {rule_id for rule_id, outcome in outcomes.items() if outcome == "not_satisfied"}
    if not failed or not failed <= set(_PARAGRAPH_C_ONLY):
        return False
    if outcomes.get("ATR-APPLIES-REFINANCE") == "review_required":
        return True
    if c.get("qm_designation") != "general" or _higher_priced(c) is not False:
        return False
    qm_met = all(outcomes.get(r) == "satisfied" or (r == "ATR-QM-PACE" and outcomes.get(r) == "does_not_apply") for r in _QM_RULES)
    return qm_met and all(outcomes.get(r) == "satisfied" for r in _INCOME_DEBT_RULES)


def _compliance_result(classification: str, rules: list, relief: bool = False) -> str:
    if classification == "Not Covered":
        return "Not Applicable"
    outcomes = {r["outcome"] for r in rules}
    if relief:
        return "Potential Issue"
    if "not_satisfied" in outcomes:
        # Suite convention S-1: the file does not show that the duty exists, so a failure is a question for a reviewer.
        return "Potential Issue" if classification == "Unable To Determine" else "Non-Compliant"
    if classification == "Unable To Determine":
        return "Unable To Determine"
    if outcomes & {"unable_to_determine", "review_required"}:
        return "Potential Issue"
    # An exempt loan with no prepayment penalty has no duty to test.
    return "Compliant" if "satisfied" in outcomes else "Not Applicable"


def evaluate_atr(case: dict[str, Any], *, released_qm=False) -> dict[str, Any]:
    """Evaluate a canonical ATR case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("ATR input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical ATR input")
    review = as_date(case["review_date"], "review_date")
    base = base_record("atr", EVALUATOR_VERSION, pack, case, review)
    consummated = case.get("consummation_date")
    consummation = as_date(consummated, "consummation_date") if consummated else None
    if released_qm and case.get("qm_designation") == "general":
        from .qm_pricing import released_thresholds

        threshold = released_thresholds(consummation) if consummation is not None and consummation <= review else None
    else:
        threshold = threshold_record(pack.files["annual_amounts"], consummation) if consummation is not None else None
    base["threshold_record"] = threshold
    rules = base["rule_results"]
    c = _Case(case, base["facts_used"], base["missing_facts"], threshold, pack.files["thresholds"])
    classification = _evaluate_rules(c, rules)
    relief = classification == "Covered" and _paragraph_c_relief(c, rules)
    result = _compliance_result(classification, rules, relief)
    outcomes = {r["outcome"] for r in rules}
    if classification == "Unable To Determine":
        status = "Unable To Determine"
    elif relief or (classification != "Not Covered" and "review_required" in outcomes and "not_satisfied" not in outcomes):
        status = "Review Required"
    else:
        status = "Determined"
    base["atr_evaluation"] = {"qm_designation": case.get("qm_designation")}
    finalize(base, classification, status, result)
    validate_instance(base, pack.decision_schema, "ATR decision record")
    return base


def evaluate_atr_march_fixture(case, request):
    """Run the opted-in diagnostic with General QM amounts from that release."""
    decision = evaluate_atr(case, released_qm=True)
    threshold = decision.get("threshold_record")
    if (case.get("qm_designation") == "general" and threshold is not None
            and threshold.get("bundle_id") != request["bundle_digest"]):
        raise EvaluatorValidationError("native QM release mismatch")
    return decision
