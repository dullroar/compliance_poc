"""Deterministic evaluator of Farm Credit borrower rights at origination (12 CFR part 617).

It follows the regime specification `specs/regimes/brr.md`. Each rule ID is a requirement ID of that file.
It reads recorded facts only. It does not calculate the effective interest rate again.
A fact that is not recorded is never compliance.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any

from compliance_common.decision import base_record, finalize, rule
from compliance_common.pack import EvaluatorValidationError, Pack, as_date, load_pack, threshold_record, validate_instance

EVALUATOR_VERSION = "0.1.9"
PACK_DIR = Path(__file__).resolve().parent / "pack"
_THREE_RIGHTS = {"distressed_loan_restructuring", "credit_review", "right_of_first_refusal"}
_CONTENT = ("states_interest_rate", "states_effective_interest_rate", "states_stock_amount", "states_origination_charges")
_FORM = ("clear_and_conspicuous", "in_writing", "easy_to_read", "keepable", "not_combined_with_unrelated")
_NOTICE_FORM = ("clear_and_conspicuous", "in_writing", "easy_to_read", "keepable")
_ADJUSTMENT = ("adjustment_circumstances", "adjustment_limits", "adjustment_frequency",
               "adjustment_amount_or_frequency_limitations", "adjustment_factors")
_INDEX = ("index_information_source", "index_notice_timing")
_SALE_DISCLOSURE = ("in_writing_before_consent", "describes_rights_waived", "states_term_changes_if_not_sold",
                    "states_waiver_not_effective_unless_sold", "states_rights_return_on_repurchase")
_DESIGNATION_FIRST_DAY = date(1996, 2, 10)
_DESIGNATION_DAYS = 180
_CRC_IDS = ("BRR-CRC-MEMBERS", "BRR-CRC-MEETING-NOTICE", "BRR-CRC-APPEARANCE", "BRR-CRC-COPIES", "BRR-CRC-EVALUATION", "BRR-CRC-CONSIDERATION",
            "BRR-CRC-DECISION", "BRR-CRC-RECORD")
_PROCESS = ("explains_process", "explains_collateral_review", "names_contact", "explains_right_to_appear")


def _pack() -> Pack:
    return load_pack("brr", PACK_DIR, ("thresholds", "authorities"))


def validate_brr_rule_pack() -> None:
    _pack()


def validate_brr_decision_record(record: dict[str, Any]) -> None:
    validate_instance(record, _pack().decision_schema, "BRR decision record")


# Three-valued logic: True, False, or None when the fact is not recorded.
def _all(*values: bool | None) -> bool | None:
    if any(v is False for v in values):
        return False
    return None if any(v is None for v in values) else True


def _any(*values: bool | None) -> bool | None:
    if any(v is True for v in values):
        return True
    return None if any(v is None for v in values) else False


def _not(value: bool | None) -> bool | None:
    return None if value is None else not value


def _d(source: dict[str, Any], key: str) -> date | None:
    value = source.get(key)
    return as_date(value, key) if value else None


class _Run:
    """The state of one evaluation."""

    def __init__(self, case: dict[str, Any], record: dict[str, Any], limits: dict[str, Any] | None):
        self.case, self.record, self.limits = case, record, limits
        self.review_date = as_date(case["review_date"], "review_date")
        self.closing_date = _d(case, "closing_date")
        # A recorded closing date shows a closed loan, also when the flag says otherwise.
        self.closed = case.get("loan_closed") is True or self.closing_date is not None
        # A duty to give notice of a decision starts with the decision.
        self.decided = case.get("decision") in ("approved", "denied") or case.get("decision_date") is not None
        self.adverse_unknown: list[str] = []

    def missing(self, field: str, reason: str = "needed by this rule and not recorded") -> None:
        # One entry for each field. The first reason stays: a date before the pack window keeps its own reason.
        if all(m["field"] != field for m in self.record["missing_facts"]):
            self.record["missing_facts"].append({"field": field, "reason": reason})

    def add(self, rule_id: str, outcome: str, message: str, unknown: tuple[str, ...] | list[str] = ()) -> str:
        if outcome == "unable_to_determine":
            for field in unknown:
                self.missing(field)
        self.record["rule_results"].append(rule(rule_id, outcome, "regulatory", message))
        return outcome

    def verdict(self, rule_id: str, message: str, failed: bool, unknown: list[str]) -> str:
        """A recorded failure wins. Else each unrecorded fact is reported and the duty is not shown as met."""
        outcome = "not_satisfied" if failed else ("unable_to_determine" if unknown else "satisfied")
        return self.add(rule_id, outcome, message, unknown)

    def items(self, rule_id: str, message: str, source: dict[str, Any], prefix: str, names: tuple[str, ...]) -> str:
        return self.verdict(rule_id, message, any(source.get(n) is False for n in names),
                            [f"{prefix}.{n}" for n in names if source.get(n) is None])

    def limit(self, name: str) -> int | None:
        if self.limits is None:
            self.missing("application_date", "no threshold record of the pack covers this date")
            return None
        return self.limits[name]


def _coverage(run: _Run) -> str:
    case = run.case
    kind = case.get("lender_kind")
    if kind is None:
        lender = None
    elif kind == "other_financing_institution":
        lender = case.get("discounted_or_pledged_under_1_7_b_1")
    else:
        lender = kind == "system_institution"
    borrower = case.get("borrower_farmer_rancher_or_aquatic")
    covered = _all(lender, borrower)
    unknown = []
    if lender is None:
        unknown.append("lender_kind" if kind is None else "discounted_or_pledged_under_1_7_b_1")
    if borrower is None:
        unknown.append("borrower_farmer_rancher_or_aquatic")
    outcome = {True: "applies", False: "does_not_apply", None: "unable_to_determine"}[covered]
    return run.add("BRR-COVERAGE", outcome, "Borrower rights apply to a loan of a qualified lender (12 CFR 617.7000).", unknown)


def _eir_timing(run: _Run) -> str:
    case, disclosure = run.case, run.case.get("eir_disclosure") or {}
    existing, events = case.get("existing_borrower"), case.get("transaction") or {}
    message = "The written effective interest rate disclosure is due no later than closing, or on the date of the 617.7105(b)(1) event."
    names = ("new_note", "new_stock_purchase", "added_origination_charge")
    flags = [events.get(n) for n in names]
    advance = events.get("advance_under_future_advance_contract")
    if existing is True and advance is True and all(f is False for f in flags):
        return run.add("BRR-EIR-TIMING", "does_not_apply",
                       "An advance under a contract for future advances, with no event of 617.7105(b)(1).")
    unknown: list[str] = []
    known_dates: list[date] = []  # The recorded dates that can be the last day. The earliest one limits it.
    if existing is None:
        unknown.append("existing_borrower")
    elif existing:
        for name, flag in zip(names, flags):
            happened = _d(events, f"{name}_date")
            if flag is None:
                unknown.append(f"transaction.{name}")
            elif flag and happened:
                known_dates.append(happened)
            elif flag:
                unknown.append(f"transaction.{name}_date")
        if all(f is False for f in flags):
            if advance is None:
                unknown.append("transaction.advance_under_future_advance_contract")
            elif not run.closing_date:
                unknown.append("closing_date")
        # 617.7105(a) also binds a new loan to an existing borrower: the closing date limits the last day.
        if run.closing_date:
            known_dates.append(run.closing_date)
        elif run.closed and "closing_date" not in unknown:
            unknown.append("closing_date")
    elif run.closing_date:
        known_dates.append(run.closing_date)
    else:
        unknown.append("closing_date")
    # A date for a disclosure that the case records as not provided does not count.
    sent = None if disclosure.get("provided") is False else _d(disclosure, "date")
    failed = (run.closed and disclosure.get("provided") is False) or disclosure.get("in_writing") is False
    # The earliest known date is an upper limit of the last day, also when another event date is not recorded.
    failed = failed or bool(sent and known_dates and sent > min(known_dates))
    if sent is None:
        unknown.append("eir_disclosure.date")
    if disclosure.get("in_writing") is None:
        unknown.append("eir_disclosure.in_writing")
    return run.verdict("BRR-EIR-TIMING", message, failed, unknown)


def _eir_recipient(run: _Run, no_disclosure: bool) -> None:
    case, disclosure = run.case, run.case.get("eir_disclosure") or {}
    message = "The disclosure goes to the designated person, or to a borrower who is primarily liable (12 CFR 617.7100(b))."
    count = case.get("borrower_count")
    if count == 1:
        run.add("BRR-EIR-RECIPIENT", "does_not_apply", "The loan has one borrower.")
        return
    if no_disclosure:
        # With an unrecorded borrower count, the loan can have one borrower.
        run.add("BRR-EIR-RECIPIENT", "not_satisfied" if count is not None else "unable_to_determine", message,
                ["borrower_count"])
        return
    designation = case.get("recipient_designation") or {}
    designated = designation.get("in_writing_by_all_borrowers")
    got = disclosure.get("recipients")
    unknown = [] if count is not None else ["borrower_count"]
    failed = False
    if got is None:
        unknown.append("eir_disclosure.recipients")
    if designated is None:
        unknown.append("recipient_designation.in_writing_by_all_borrowers")
    elif designated:
        person = designation.get("person")
        if person is None:
            unknown.append("recipient_designation.person")
        elif got is not None:
            failed = person not in got
    else:
        liable = case.get("primarily_liable_borrowers")
        if liable is None:
            unknown.append("primarily_liable_borrowers")
        elif got is not None:
            failed = not set(liable) & set(got)
    # With an unrecorded borrower count, a failure is not shown: the loan can have one borrower.
    run.verdict("BRR-EIR-RECIPIENT", message, failed and count is not None, unknown)


def _eir_disclosure_rules(run: _Run) -> None:
    case, disclosure = run.case, run.case.get("eir_disclosure") or {}
    no_disclosure = run.closed and disclosure.get("provided") is False
    if disclosure.get("provided") is False:
        disclosure = {}  # A disclosure that was not provided has no recorded content.
    _eir_recipient(run, no_disclosure)

    message = "The disclosure is clear, conspicuous, written, easy to read, keepable and not combined with unrelated information."
    if no_disclosure:
        run.add("BRR-EIR-FORM", "not_satisfied", message)
    else:
        run.items("BRR-EIR-FORM", message, disclosure, "eir_disclosure", _FORM)

    stock = case.get("stock_purchase_required")
    charges = case.get("origination_charges_exist")
    message = "The disclosure states the interest rate, the effective interest rate, the required stock and the origination charges."
    if no_disclosure:
        run.add("BRR-EIR-CONTENT", "not_satisfied", message)
    else:
        content = dict(disclosure)
        # An amount of stock or a charge that does not exist for the loan counts as stated.
        if stock is False:
            content["states_stock_amount"] = True
        if charges is False:
            content["states_origination_charges"] = True
        run.items("BRR-EIR-CONTENT", message, content, "eir_disclosure", _CONTENT)

    message = "The disclosure says that required stock is at risk and is retired only at the discretion of the board."
    statement = disclosure.get("stock_risk_statement")
    holds = case.get("borrower_holds_stock")
    # The statement is due when the loan requires a purchase or the borrower holds stock (617.7130(a)(5)).
    due = _any(stock, holds)
    if due is False:
        run.add("BRR-EIR-STOCK-RISK", "does_not_apply",
                "The loan requires no stock and the borrower holds no stock or participation certificates.")
    elif no_disclosure or statement in ("absent", "incomplete"):
        # An absent statement is a failure only when it is recorded that the statement is due.
        run.add("BRR-EIR-STOCK-RISK", "not_satisfied" if due is True else "unable_to_determine", message,
                [n for n, v in (("stock_purchase_required", stock), ("borrower_holds_stock", holds)) if v is None])
    else:
        unknown = [] if due is True else [n for n, v in (("stock_purchase_required", stock),
                                                         ("borrower_holds_stock", holds)) if v is None]
        if statement is None:
            unknown.append("eir_disclosure.stock_risk_statement")
        run.verdict("BRR-EIR-STOCK-RISK", message, False, unknown)

    message = "The disclosure gives the types of loans, with the terms and borrower rights of each type."
    if no_disclosure:
        run.add("BRR-EIR-LOAN-OPTIONS", "not_satisfied", message)
    else:
        run.items("BRR-EIR-LOAN-OPTIONS", message, disclosure, "eir_disclosure", ("loan_options_explained",))

    change, indexed = case.get("rate_can_change"), case.get("tied_to_external_index")
    message = "An adjustable rate loan disclosure gives the adjustment information of 12 CFR 617.7130(b)."
    if change is False:
        run.add("BRR-EIR-ADJUSTABLE", "does_not_apply", "The interest rate cannot change.")
    elif no_disclosure:
        run.add("BRR-EIR-ADJUSTABLE", "not_satisfied" if change is True else "unable_to_determine", message,
                ["rate_can_change"])
    else:
        required = _ADJUSTMENT + (_INDEX if indexed else ())
        unknown = [f"eir_disclosure.{n}" for n in required if disclosure.get(n) is None]
        if change is None:
            unknown.append("rate_can_change")
        if indexed is None:
            unknown.append("tied_to_external_index")
        # A failure needs the record that the rate can change.
        failed = change is True and any(disclosure.get(n) is False for n in required)
        run.verdict("BRR-EIR-ADJUSTABLE", message, failed, unknown)


def _eir_calculation(run: _Run) -> None:
    case = run.case
    calculation = case.get("eir_calculation") or {}
    method = calculation.get("method")
    # For a later loan to an existing borrower, only the cost of newly bought stock is included.
    no_new_stock = case.get("existing_borrower") is True and (case.get("transaction") or {}).get("new_stock_purchase") is False
    absent = {"includes_stock_cost": case.get("stock_purchase_required") is False or no_new_stock,
              "includes_origination_charges": case.get("origination_charges_exist") is False}
    names = ("includes_principal_and_interest", "includes_stock_cost", "includes_origination_charges")
    inputs = {n: True if absent.get(n) else calculation.get(n) for n in names}
    failed = method == "other" or any(v is False for v in inputs.values())
    unknown = [f"eir_calculation.{n}" for n, v in inputs.items() if v is None]
    if method is None:
        unknown.append("eir_calculation.method")
    run.verdict("BRR-EIR-CALCULATION",
                "The effective interest rate uses discounted cash flow with principal, interest, stock cost and origination charges.",
                failed, unknown)


def _effective_interest_rate(run: _Run) -> None:
    tila = run.case.get("subject_to_tila")
    outcome = run.add("BRR-EIR-COVERAGE",
                      "unable_to_determine" if tila is None else ("does_not_apply" if tila else "applies"),
                      "The disclosures apply to loans that are not subject to the Truth in Lending Act (12 CFR 617.7100(a)).",
                      ["subject_to_tila"])
    if outcome == "does_not_apply" or not (run.case.get("decision") == "approved" or run.closed):
        return
    if _eir_timing(run) == "does_not_apply":
        return
    _eir_disclosure_rules(run)
    _eir_calculation(run)


def _rate_review_notice(run: _Run) -> None:
    case = run.case
    if not (case.get("decision") == "approved" or run.closed):
        return
    message = "A lender with more than one rate gives notice of the right to a rate review no later than closing (12 CFR 617.7200)."
    if case.get("subject_to_tila") is True:
        run.add("BRR-RATE-REVIEW-NOTICE", "does_not_apply",
                "The loan is subject to the Truth in Lending Act (12 CFR 617.7100(a)).")
        return
    several = case.get("more_than_one_rate_offered")
    if several is False:
        run.add("BRR-RATE-REVIEW-NOTICE", "does_not_apply", "The lender offers one rate of interest only.")
        return
    notice = case.get("rate_review_notice") or {}
    provided = notice.get("provided") is not False
    sent = _d(notice, "date") if provided else None
    failed = several is True and ((run.closed and not provided)
                                  or bool(sent and run.closing_date and sent > run.closing_date))
    unknown = [] if several else ["more_than_one_rate_offered"]
    if sent is None:
        unknown.append("rate_review_notice.date")
    if run.closing_date is None:
        unknown.append("closing_date")
    # A notice that was not provided has no recorded form and no recipient.
    if provided:
        failed = failed or any(notice.get(n) is False for n in _NOTICE_FORM)
        unknown += [f"rate_review_notice.{n}" for n in _NOTICE_FORM if notice.get(n) is None]
        recipient_failed, recipient_unknown = _notice_recipient(run, notice)
        failed = failed or recipient_failed
        unknown += recipient_unknown
    run.verdict("BRR-RATE-REVIEW-NOTICE", message, failed, unknown)


def _notice_recipient(run: _Run, notice: dict[str, Any]) -> tuple[bool, list[str]]:
    """With more than one borrower, one notice goes to the designated person or to a borrower who is primarily liable."""
    case = run.case
    count = case.get("borrower_count")
    if count == 1:
        return False, []
    unknown = [] if count is not None else ["borrower_count"]
    failed = False
    got = notice.get("recipients")
    designation = case.get("recipient_designation") or {}
    designated = designation.get("in_writing_by_all_borrowers")
    if got is None:
        unknown.append("rate_review_notice.recipients")
    if designated is None:
        unknown.append("recipient_designation.in_writing_by_all_borrowers")
    elif designated:
        person = designation.get("person")
        if person is None:
            unknown.append("recipient_designation.person")
        elif got is not None:
            failed = person not in got
    else:
        liable = case.get("primarily_liable_borrowers")
        if liable is None:
            unknown.append("primarily_liable_borrowers")
        elif got is not None:
            failed = not set(liable) & set(got)
    # With an unrecorded borrower count, a failure is not shown: the loan can have one borrower.
    return failed and count is not None, unknown


def _waiver(run: _Run) -> None:
    case = run.case
    obtained, waiver = case.get("waiver_obtained"), case.get("waiver") or {}
    syndication = case.get("syndication") or {}
    permitted = "A waiver of borrower rights is permitted only as 12 CFR 617.7010(b) and (c) say."
    form = "A waiver is voluntary, written and clear; a syndication waiver states that legal counsel represented the borrower."
    if obtained is False:
        for rule_id in ("BRR-WAIVER-PERMITTED", "BRR-WAIVER-FORM"):
            run.add(rule_id, "does_not_apply", "No waiver of borrower rights was obtained.")
        return
    is_syndication = syndication.get("with_non_system_lenders")
    rights = waiver.get("rights_waived")
    three = None if rights is None else set(rights) <= _THREE_RIGHTS
    syndicated = _all(is_syndication, syndication.get("each_lender_direct_contract"),
                      _not(syndication.get("created_to_avoid_borrower_rights")),
                      _not(syndication.get("act_otherwise_requires_borrower_rights")))
    sba = _all(case.get("sba_guaranteed"), three)
    # The loan sale path (12 CFR 617.7015(c)): four items disclosed in writing before the consent, a signed consent,
    # and a loan that was not made conditioned on the consent.
    disclosure = waiver.get("sale_disclosure") or {}
    sale_items = {f"waiver.sale_disclosure.{n}": disclosure.get(n) for n in _SALE_DISCLOSURE}
    sale_items["waiver.signed_consent_states_waiver"] = waiver.get("signed_consent_states_waiver")
    conditioned = waiver.get("loan_conditioned_on_consent")
    sale_items["waiver.loan_conditioned_on_consent"] = None if conditioned is None else not conditioned
    sale = _all(waiver.get("relies_on_loan_sale"), three, *sale_items.values())
    unknown = [f"syndication.{n}" for n in ("with_non_system_lenders", "each_lender_direct_contract",
                                             "created_to_avoid_borrower_rights", "act_otherwise_requires_borrower_rights")
               if syndication.get(n) is None and syndicated is None]
    unknown += [name for name, value in (("sba_guaranteed", case.get("sba_guaranteed")), ("waiver.rights_waived", rights),
                                         ("waiver.relies_on_loan_sale", waiver.get("relies_on_loan_sale"))) if value is None]
    if sale is None and waiver.get("relies_on_loan_sale") is not False and three is not False:
        unknown += [name for name, value in sale_items.items() if value is None]
    if obtained is None:
        outcome, unknown = "unable_to_determine", ["waiver_obtained"]
    elif _any(syndicated, sba, sale) is True:
        outcome = "satisfied"
    elif _any(syndicated, sba, sale) is False:
        outcome = "not_satisfied"
    else:
        outcome = "unable_to_determine"
    run.add("BRR-WAIVER-PERMITTED", outcome, permitted, unknown)

    names = ("voluntary", "in_writing", "clearly_explains_rights")
    failed = any(waiver.get(n) is False for n in names)
    unknown = [f"waiver.{n}" for n in names if waiver.get(n) is None]
    # The counsel statement is a condition of a waiver that rests on 617.7010(c) only.
    # Paragraph (b) paths: SBA guarantee and loan sale. Paragraph (c) path: syndication.
    counsel = waiver.get("states_legal_counsel")
    if counsel is not True and syndicated is not False:
        paragraph_b = _any(sba, sale)
        if syndicated is True and paragraph_b is False:
            if counsel is False:
                failed = True
            else:
                unknown.append("waiver.states_legal_counsel")
        elif syndicated is True:
            # Both paragraphs are open: the record does not show which one applies.
            unknown.append("waiver.states_legal_counsel")
        else:
            unknown += [f"syndication.{n}" for n in ("with_non_system_lenders", "each_lender_direct_contract",
                                                      "created_to_avoid_borrower_rights",
                                                      "act_otherwise_requires_borrower_rights")
                        if syndication.get(n) is None]
    if obtained is None:
        failed, unknown = False, ["waiver_obtained"]
    run.verdict("BRR-WAIVER-FORM", form, failed, unknown)


def _electronic(run: _Run) -> None:
    used, agreed = run.case.get("electronic_delivery_used"), run.case.get("electronic_delivery_agreed")
    message = "Electronic delivery of borrower rights disclosures needs the agreement of the parties (12 CFR 617.7005)."
    if used is False:
        run.add("BRR-ELECTRONIC-DELIVERY", "does_not_apply", "Each disclosure and notice was on paper.")
        return
    unknown = [name for name, value in (("electronic_delivery_used", used), ("electronic_delivery_agreed", agreed))
               if value is None]
    run.verdict("BRR-ELECTRONIC-DELIVERY", message, used is True and agreed is False, unknown)


def _adverse_decision(run: _Run) -> str:
    case = run.case
    decision = case.get("decision")
    requested, approved = case.get("requested_amount"), case.get("approved_amount")
    unknown: list[str] = []
    if decision == "denied":
        outcome = "applies"
    elif decision == "withdrawn_before_decision":
        outcome = "does_not_apply"
    elif decision == "approved" and requested is not None and approved is not None:
        outcome = "applies" if approved < requested else "does_not_apply"
    else:
        outcome = "unable_to_determine"
        unknown = ["decision"] if decision is None else [
            name for name, value in (("requested_amount", requested), ("approved_amount", approved)) if value is None]
    run.adverse_unknown = unknown
    return run.add("BRR-ADVERSE-DECISION", outcome,
                   "A refusal, or an approval of less than the requested amount, is an adverse credit decision.", unknown)


def _decision_notice(run: _Run) -> None:
    case, notice = run.case, run.case.get("decision_notice") or {}
    withdrawn = case.get("decision") == "withdrawn_before_decision"
    message = "The lender gives prompt written notice of its decision (12 CFR 617.7300)."
    if withdrawn:
        for rule_id in ("BRR-DECISION-NOTICE", "BRR-DECISION-RECIPIENT"):
            run.add(rule_id, "does_not_apply", "The applicant withdrew before a decision.")
        return
    decided, sent = _d(case, "decision_date"), _d(notice, "date")
    unknown: list[str] = []
    if notice.get("sent") is False or notice.get("in_writing") is False:
        # A recorded "no notice" fails only after a decision.
        outcome = "not_satisfied" if run.decided else "unable_to_determine"
        unknown = [] if run.decided else ["decision"]
    else:
        unknown = [name for name, value in (("decision_date", decided), ("decision_notice.date", sent),
                                            ("decision_notice.in_writing", notice.get("in_writing"))) if value is None]
        if unknown:
            outcome = "unable_to_determine"
        else:
            if sent < decided:
                # The two dates are in conflict: the notice is older than the decision.
                outcome, unknown = "unable_to_determine", ["decision_date", "decision_notice.date"]
            else:
                outcome = "satisfied" if sent == decided else "review_required"
    run.add("BRR-DECISION-NOTICE", outcome, message, unknown)

    primary = case.get("primary_applicants")
    got = [] if notice.get("sent") is False else notice.get("recipients")
    message = "Each primary applicant receives the notice or a copy (12 CFR 617.7300)."
    if notice.get("sent") is False:
        run.add("BRR-DECISION-RECIPIENT", "not_satisfied" if run.decided else "unable_to_determine", message, ["decision"])
        return
    unknown = [name for name, value in (("primary_applicants", primary), ("decision_notice.recipients", got)) if value is None]
    failed = primary is not None and got is not None and not set(primary) <= set(got)
    run.verdict("BRR-DECISION-RECIPIENT", message, failed, unknown)


def _adverse_notice_content(run: _Run, adverse: str) -> None:
    notice = run.case.get("decision_notice") or {}
    no_notice = notice.get("sent") is False
    # A failure needs the record that the decision is adverse. Else the missing fact is the decision or an amount.
    applies = adverse == "applies"
    missing = [] if applies else list(run.adverse_unknown)

    reasons = notice.get("reasons")
    run.verdict("BRR-ADVERSE-REASONS", "The notice of an adverse credit decision gives the specific reasons.",
                applies and (no_notice or reasons in ("none", "not_specific")),
                missing + ([] if reasons is not None else ["decision_notice.reasons"]))

    required = run.limit("review_request_days")
    stated = notice.get("review_request_days")
    flags = ("states_review_right", "states_written_request_period")
    failed = no_notice or any(notice.get(n) is False for n in flags)
    failed = applies and (failed or (stated is not None and required is not None and stated != required))
    unknown = missing + [f"decision_notice.{n}" for n in flags if notice.get(n) is None]
    if stated is None:
        unknown.append("decision_notice.review_request_days")
    if required is None:
        unknown.append("application_date")
    run.verdict("BRR-ADVERSE-REVIEW-RIGHT", "The notice states the right to a review and the time for a written request.",
                failed, unknown)

    message = "The notice explains the review process, the collateral review, the contact and the right to appear."
    if no_notice and applies:
        run.add("BRR-ADVERSE-REVIEW-PROCESS", "not_satisfied", message)
    elif no_notice:
        run.add("BRR-ADVERSE-REVIEW-PROCESS", "unable_to_determine", message, missing)
    else:
        failed = applies and any(notice.get(n) is False for n in _PROCESS)
        run.verdict("BRR-ADVERSE-REVIEW-PROCESS", message, failed,
                    missing + [f"decision_notice.{n}" for n in _PROCESS if notice.get(n) is None])


def _crc_members(run: _Run, requested: bool | None, crc: dict[str, Any]) -> None:
    farmer, officer = crc.get("farmer_elected_board_member_served"), crc.get("loan_officer_served")
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("farmer_elected_board_member_served", farmer), ("loan_officer_served", officer))
                if v is None]
    run.verdict("BRR-CRC-MEMBERS", "The committee includes a farmer-elected board member and not the loan officer of the decision.",
                farmer is False or officer is True, unknown)


def _crc_meeting_notice(run: _Run, requested: bool | None, crc: dict[str, Any], meeting_occurred: bool | None) -> None:
    required = run.limit("crc_meeting_notice_days")
    meeting = _d(crc, "meeting_date")
    informed = None if crc.get("applicant_informed") is False else _d(crc, "applicant_informed_date")
    failed = meeting_occurred is True and crc.get("applicant_informed") is False
    failed = failed or bool(required is not None and meeting and informed and (meeting - informed).days < required)
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("meeting_date", meeting), ("applicant_informed_date", informed)) if v is None]
    if required is None:
        unknown.append("application_date")
    run.verdict("BRR-CRC-MEETING-NOTICE", "The applicant is informed of the committee meeting in advance (12 CFR 617.7310(a)).",
                failed, unknown)


def _crc_appearance(run: _Run, requested: bool | None, crc: dict[str, Any], meeting_occurred: bool | None) -> None:
    message = "The applicant may appear in person before the committee with counsel or another representative (12 CFR 617.7310(b))."
    appearance, representative = crc.get("appearance_refused"), crc.get("representative_refused")
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("appearance_refused", appearance), ("representative_refused", representative))
                if v is None]
    if meeting_occurred is not True:
        unknown.append("crc.meeting_date")  # The meeting did not occur yet, or its date is not recorded.
    run.verdict("BRR-CRC-APPEARANCE", message, appearance is True or representative is True, unknown)


def _crc_copies(run: _Run, requested: bool | None, crc: dict[str, Any]) -> None:
    message = "The applicant gets a copy of each collateral evaluation that the lender used (12 CFR 617.7310(c))."
    used, asked = crc.get("evaluation_used_by_lender"), crc.get("evaluation_copy_requested")
    if used is False or asked is False:
        run.add("BRR-CRC-COPIES", "does_not_apply", "No collateral evaluation was used, or no copy was requested.")
        return
    refused, given, decided = crc.get("evaluation_copy_refused"), crc.get("evaluation_copy_provided"), _d(crc, "decision_date")
    # The copy is due on a request (12 U.S.C. 2200). A request with no decision yet is not a failure.
    failed = asked is True and (refused is True or (given is False and decided is not None))
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("evaluation_used_by_lender", used), ("evaluation_copy_requested", asked)) if v is None]
    if asked is True and given is not True:
        unknown.append("crc.evaluation_copy_provided" if given is None else "crc.decision_date")
    run.verdict("BRR-CRC-COPIES", message, failed, unknown)


def _crc_evaluation(run: _Run, requested: bool | None, crc: dict[str, Any]) -> None:
    message = "The committee gives a list of independent evaluators in time and a copy of part 614, subpart F."
    wanted = crc.get("collateral_evaluation_requested")
    # A recorded refusal shows that there was a request, also when the case says "not requested".
    if wanted is False and crc.get("evaluation_request_refused") is not True:
        run.add("BRR-CRC-EVALUATION", "does_not_apply", "No independent collateral evaluation was requested.")
        return
    days, evaluators = run.limit("evaluation_list_days"), run.limit("independent_evaluators")
    asked, listed = _d(crc, "evaluation_request_date"), _d(crc, "evaluator_list_date")
    count, copy = crc.get("evaluator_count"), crc.get("part_614_subpart_f_copy_provided")
    due = asked + timedelta(days=days) if asked and days is not None else None
    # A refused request shows that there was a request.
    failed = crc.get("evaluation_request_refused") is True or (wanted is True and (
        copy is False
        or bool(listed and due and listed > due)
        or bool(count is not None and evaluators is not None and count < evaluators)
        or bool(listed is None and due and run.review_date > due)))
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("collateral_evaluation_requested", wanted), ("evaluation_request_date", asked),
                                        ("evaluator_list_date", listed), ("evaluator_count", count),
                                        ("part_614_subpart_f_copy_provided", copy)) if v is None]
    if days is None or evaluators is None:
        unknown.append("application_date")
    run.verdict("BRR-CRC-EVALUATION", message, failed, unknown)


def _crc_consideration(run: _Run, requested: bool | None, crc: dict[str, Any]) -> None:
    message = "The committee considers the independent collateral evaluation before its decision (12 CFR 617.7310(d)(3))."
    wanted, refused, conforms = crc.get("collateral_evaluation_requested"), crc.get("evaluation_request_refused"), crc.get("evaluation_conforms")
    # A refused request fails BRR-CRC-EVALUATION. An evaluation that does not conform need not be considered.
    if (wanted is False) or refused is True or conforms is False:
        run.add("BRR-CRC-CONSIDERATION", "does_not_apply", "No conforming independent collateral evaluation is due for consideration.")
        return
    delivered, arrived, decided = crc.get("evaluation_delivered"), _d(crc, "evaluation_delivery_date"), _d(crc, "decision_date")
    considered = crc.get("committee_considered_evaluation")
    # With no decision yet, the committee can still consider the evaluation.
    failed = conforms is True and considered is False and delivered is True and decided is not None
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("collateral_evaluation_requested", wanted), ("evaluation_delivered", delivered),
                                        ("evaluation_conforms", conforms), ("decision_date", decided)) if v is None]
    if delivered is True:
        unknown += [f"crc.{n}" for n, v in (("evaluation_delivery_date", arrived), ("committee_considered_evaluation", considered))
                    if v is None]
    # The committee decided before the evaluation came, or with no evaluation delivered. Counsel must review this case.
    early = decided is not None and ((delivered is False) or bool(arrived and decided < arrived))
    if not failed and early and "review_requested" not in unknown and "crc.collateral_evaluation_requested" not in unknown:
        run.add("BRR-CRC-CONSIDERATION", "review_required",
                "The committee decided before the applicant delivered the requested evaluation (12 CFR 617.7310(d)(3)).")
        return
    run.verdict("BRR-CRC-CONSIDERATION", message, failed, unknown)


def _crc_decision(run: _Run, requested: bool | None, crc: dict[str, Any]) -> None:
    message = "The committee decides in time and notifies the applicant in writing with the reasons (12 CFR 617.7310(e))."
    days = run.limit("crc_decision_days")
    meeting, decided, sent = _d(crc, "meeting_date"), _d(crc, "decision_date"), _d(crc, "notice_date")
    written, reasons = crc.get("notice_in_writing"), crc.get("notice_has_reasons")
    due = meeting + timedelta(days=days) if meeting and days is not None else None
    # A recorded "no notice" or a notice with a fault fails only when a committee decision date is recorded.
    failed = decided is not None and (written is False or reasons is False or crc.get("notice_sent") is False)
    failed = failed or bool(due and ((decided and decided > due) or (decided is None and run.review_date > due)))
    unknown = [] if requested else ["review_requested"]
    unknown += [f"crc.{n}" for n, v in (("meeting_date", meeting), ("decision_date", decided), ("notice_date", sent),
                                        ("notice_in_writing", written), ("notice_has_reasons", reasons)) if v is None]
    if days is None:
        unknown.append("application_date")
    if decided and sent and sent < decided:
        unknown.append("crc.notice_date")  # The two dates are in conflict.
    if decided and meeting and decided < meeting:
        unknown += ["crc.meeting_date", "crc.decision_date"]  # The two dates are in conflict.
    if not failed and not unknown and sent > decided:
        run.add("BRR-CRC-DECISION", "review_required", message)
        return
    run.verdict("BRR-CRC-DECISION", message, failed, unknown)


def _crc_record(run: _Run, requested: bool | None, crc: dict[str, Any], meeting_occurred: bool | None) -> None:
    message = "The lender keeps the request, the meeting minutes and the disposition of each review (12 CFR 617.7315)."
    decided = _d(crc, "decision_date")
    due = ["request_in_file"]
    unknown = [] if requested else ["review_requested"]
    if meeting_occurred:
        due.append("minutes_in_file")
    elif meeting_occurred is None:
        unknown.append("crc.meeting_date")
    if decided:
        due.append("disposition_in_file")
    else:
        # After the decision period, an unrecorded decision date cannot show that no disposition is due.
        meeting, days = _d(crc, "meeting_date"), run.limit("crc_decision_days")
        if meeting and (days is None or run.review_date > meeting + timedelta(days=days)):
            unknown.append("crc.decision_date")
    unknown += [f"crc.{n}" for n in due if crc.get(n) is None]
    run.verdict("BRR-CRC-RECORD", message, any(crc.get(n) is False for n in due), unknown)


def _designation(run: _Run) -> tuple[bool | None, list[str]]:
    """Does the secondary market designation remove the CRC rules? True, False, or None when a fact is not recorded."""
    market = run.case.get("secondary_market") or {}
    # A loan that was not made (a denied application) keeps the CRC rules. So does a designation that is not recorded.
    if not run.closed or market.get("designated_when_made") is not True:
        return False, []
    if run.closing_date and run.closing_date < _DESIGNATION_FIRST_DAY:
        return False, []
    designated, sold_on = _d(market, "designation_date"), _d(market, "sale_date")
    if sold_on:
        sold = sold_on <= run.review_date
    else:
        sold = None if market.get("sold") is True else False  # A sale that is not recorded is no sale.
    if sold:
        return True, []
    within = None if designated is None else (run.review_date - designated).days <= _DESIGNATION_DAYS
    if within is False and sold is False:
        return False, []
    missing = []
    if designated is None:
        missing.append("secondary_market.designation_date")
    if sold is None:
        missing.append("secondary_market.sale_date")
    return (True if within else None), missing


def _credit_review(run: _Run) -> None:
    requested, crc = run.case.get("review_requested"), run.case.get("crc") or {}
    if requested is False:
        for rule_id in _CRC_IDS:
            run.add(rule_id, "does_not_apply", "No review of the credit decision was requested.")
        return
    removed, missing = _designation(run)
    if removed is True:
        for rule_id in _CRC_IDS:
            run.add(rule_id, "does_not_apply", "The loan was designated for sale into a secondary market (12 CFR 617.7015(b)).")
        return
    if removed is None:
        for rule_id in _CRC_IDS:
            run.add(rule_id, "unable_to_determine",
                    "It is not recorded whether the secondary market designation removes the CRC rules (12 CFR 617.7015(b)).",
                    missing)
        return
    meeting = _d(crc, "meeting_date")
    if crc.get("decision_date") or (meeting and meeting <= run.review_date):
        occurred: bool | None = True
    else:
        occurred = False if meeting else None
    _crc_members(run, requested, crc)
    _crc_meeting_notice(run, requested, crc, occurred)
    _crc_appearance(run, requested, crc, occurred)
    _crc_copies(run, requested, crc)
    _crc_evaluation(run, requested, crc)
    _crc_consideration(run, requested, crc)
    _crc_decision(run, requested, crc)
    _crc_record(run, requested, crc, occurred)


def evaluate_brr(case: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical BRR case without network or model calls."""
    if not isinstance(case, dict):
        raise EvaluatorValidationError("BRR input must be an object")
    pack = _pack()
    validate_instance(case, pack.input_schema, "canonical BRR input")
    record = base_record("brr", EVALUATOR_VERSION, pack, case, as_date(case["review_date"], "review_date"))
    record["facts_used"].extend({"field": k, "value": v} for k, v in case.items() if k not in ("case_id", "evidence"))
    limits = threshold_record(pack.files["thresholds"], as_date(case["application_date"], "application_date"))
    record["threshold_record"] = limits
    run = _Run(case, record, limits)

    coverage = _coverage(run)
    if coverage != "does_not_apply":
        _effective_interest_rate(run)
        _rate_review_notice(run)
        _waiver(run)
        _electronic(run)
        adverse = _adverse_decision(run)
        _decision_notice(run)
        if adverse != "does_not_apply":
            _adverse_notice_content(run, adverse)
            _credit_review(run)

    by_id = {r["rule_id"]: r["outcome"] for r in record["rule_results"]}
    outcomes = set(by_id.values())
    status = "Determined"
    if coverage == "does_not_apply":
        classification, result = "Not Covered", "Not Applicable"
    elif coverage == "unable_to_determine":
        # Suite convention S-1: a recorded failure with coverage not determined is a Potential Issue.
        classification, status = "Unable To Determine", "Unable To Determine"
        result = "Potential Issue" if "not_satisfied" in outcomes else "Unable To Determine"
    else:
        classification = "Covered"
        failed = {i for i, o in by_id.items() if o == "not_satisfied"}
        # The duty may not exist when the fact that decides whether the rule applies is not determined (S-1).
        doubtful = {i for i in failed if (i.startswith("BRR-EIR-") and by_id.get("BRR-EIR-COVERAGE") == "unable_to_determine")
                    or ((i.startswith("BRR-ADVERSE-") or i.startswith("BRR-CRC-"))
                        and by_id.get("BRR-ADVERSE-DECISION") == "unable_to_determine")}
        if failed - doubtful:
            result = "Non-Compliant"
        elif doubtful:
            result, status = "Potential Issue", "Unable To Determine"
        elif outcomes & {"unable_to_determine", "review_required"}:
            result = "Potential Issue"
            status = "Review Required" if "review_required" in outcomes else "Determined"
        else:
            result = "Compliant"
    finalize(record, classification, status, result)
    validate_instance(record, pack.decision_schema, "BRR decision record")
    return record
