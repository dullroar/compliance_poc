import asyncio
import hashlib
import unittest
from unittest.mock import patch
from datetime import date
from decimal import Decimal
from pathlib import Path

import yaml

from compliance_common.calendar import add_business_days, creditor_business_day, nth_weekday, specific_business_day, subtract_business_days
from compliance_common.mcp_client import call_tool
from compliance_common.pack import EvaluatorValidationError
from compliance_mcp.trid import evaluate_trid, validate_trid_decision_record, validate_trid_rule_pack
from compliance_mcp.trid.server import server as trid_server
from compliance_mcp.trid.current import evaluate_calendar_day, evaluate_loan_estimate_timing, evaluate_receipt_evidence, release_settings

ROOT = Path(__file__).resolve().parents[1]
HOLIDAYS = yaml.safe_load((ROOT / "compliance_mcp/trid/pack/calendar.yaml").read_text(encoding="utf-8"))["holidays"]


# Facts that put a third-party charge in the ten percent group, 1026.19(e)(3)(ii).
SHOPPABLE = dict(paid_to_creditor_or_affiliate=False, consumer_permitted_to_shop=True)


def case(**changes):
    # Application Mon 2026-05-04; consummation Fri 2026-06-12.
    value = dict(
        closed_end=True, secured_by_real_property_or_cooperative_unit=True, consumer_purpose=True,
        consumer_natural_person=True,
        cd_changes_requiring_new_waiting_period=[],
        application_received_date="2026-05-04", consummation_date="2026-06-12",
        loan_estimate=dict(delivery_date="2026-05-06", delivery_method="in_person"),
        closing_disclosure=dict(delivery_date="2026-06-08", delivery_method="in_person"),
        charges=[dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1000),
                 dict(id="title", category="ten_percent_tolerance", disclosed_amount=2000, actual_amount=2000, **SHOPPABLE)],
    )
    value.update(changes)
    return value


def outcomes(result):
    return {r["rule_id"]: r["outcome"] for r in result["rule_results"]}


class CurrentTRIDTests(unittest.TestCase):
    def test_actual_receipt_and_presumption_keep_distinct_evidence(self):
        value = {"delivery_at": "2026-12-10T10:00:00-07:00", "reviewed_at": "2026-12-15T12:00:00-07:00",
                 "delivery_verified": True, "method": "mail", "consumer_id": "a", "document_id": "cd",
                 "document_version": "v1", "receipt_at": "2026-12-11T10:00:00-07:00", "receipt_verified": True}
        found = evaluate_receipt_evidence(value)
        self.assertEqual((found["actual_receipt_at"], found["presumed_receipt_date"], found["legal_receipt"]),
                         ("2026-12-11T10:00:00-07:00", "2026-12-14", "not_evaluated"))
        lock, settings = release_settings()
        with patch("compliance_mcp.trid.current.release_settings", return_value=(lock, settings)):
            settings["trid.presumed_receipt.after_mailing"]["rows"][0]["value"] = "2"
            self.assertEqual(evaluate_receipt_evidence(value)["presumed_receipt_date"], "2026-12-12")
        value["receipt_at"] = "2026-12-09T10:00:00-07:00"
        self.assertEqual(evaluate_receipt_evidence(value)["status"], "unable_to_determine")
        value.pop("receipt_at")
        value["method"] = "electronic"
        self.assertEqual(evaluate_receipt_evidence(value)["status"], "unable_to_determine")
        value.update(delivery_at="2027-03-03T10:00:00-07:00", reviewed_at="2027-03-10T12:00:00-07:00",
                     method="mail")
        self.assertEqual(evaluate_receipt_evidence(value)["presumed_receipt_date"], "2027-03-06")

    def test_legal_and_actual_office_calendars_are_separate(self):
        value = {"day": "2026-07-03", "review_date": "2026-07-04", "office_open": False,
                 "office_fact_verified": True, "observed_holiday": True, "dated_closure": False}
        found = evaluate_calendar_day(value)
        self.assertEqual((found["precise_business_day"], found["actual_creditor_business_day"], found["d19_policy"]),
                         (True, False, "review"))
        value.update(day="2026-07-04", review_date="2026-07-04")
        self.assertFalse(evaluate_calendar_day(value)["precise_business_day"])
        value.update(day="2027-06-18", review_date="2027-06-20")
        found = evaluate_calendar_day(value)
        self.assertEqual((found["precise_business_day"], found["actual_creditor_business_day"], found["d19_policy"]),
                         (True, False, "met"))
        value.update(office_open=True, substantially_all_functions=True, exception_approved=True,
                     exception_approval_date="2027-06-17")
        found = evaluate_calendar_day(value)
        self.assertEqual((found["actual_creditor_business_day"], found["d19_policy"], found["exception_approval_recorded"]),
                         (True, "review", True))
        lock, settings = release_settings()
        with patch("compliance_mcp.trid.current.release_settings", return_value=(lock, settings)):
            settings["trid.precise.legal_holidays"]["rows"][1]["value"].append("2027-06-18")
            self.assertFalse(evaluate_calendar_day(value)["precise_business_day"])
        value.update(day="2029-01-02", review_date="2029-01-03")
        self.assertIsNone(evaluate_calendar_day(value)["precise_business_day"])

    def test_sixth_item_and_verified_office_events(self):
        kinds = ("name", "income", "identifier", "property_address", "property_value", "loan_amount")
        value = {"items": [{"kind": kind, "received_at": "2026-10-07T10:00:00-06:00", "verified": True} for kind in kinds],
                 "sent_at": "2026-10-12T11:00:00-06:00", "reviewed_at": "2026-10-14T12:00:00-06:00",
                 "sent_method": "placed_in_mail", "sent_verified": True,
                 "office_days": [{"day": f"2026-10-{day:02}", "verified": True,
                                  "open": day not in (10, 11), "substantially_all_functions": day not in (10, 11)}
                                 for day in range(8, 14)]}
        self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "satisfied")
        value["sent_at"] = "2026-10-13T11:00:00-06:00"
        self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "not_satisfied")
        value["sent_at"] = "2026-10-12T11:00:00-06:00"
        value["office_days"][2].update(open=True, substantially_all_functions=True)
        self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "not_satisfied")
        value["office_days"][2].update(open=False, substantially_all_functions=False)
        value["office_days"][0]["verified"] = False
        self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "unable_to_determine")
        value["office_days"][0]["verified"] = True
        value["items"][-1]["verified"] = False
        self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "unable_to_determine")
        value["items"][-1]["verified"] = True
        lock, settings = release_settings()
        with patch("compliance_mcp.trid.current.release_settings", return_value=(lock, settings)):
            settings["trid.loan_estimate_timing"]["rows"][0]["value"]["application_notice_business_days"] = "2"
            self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "not_satisfied")
        value["items"][-1]["received_at"] = "2027-03-03T10:00:00-07:00"
        value["sent_at"] = "2027-03-04T10:00:00-07:00"
        value["reviewed_at"] = "2027-03-05T10:00:00-07:00"
        self.assertEqual(evaluate_loan_estimate_timing(value)["three_day_timing"], "unable_to_determine")


class CalendarTests(unittest.TestCase):
    def test_holiday_rules(self):
        self.assertEqual(nth_weekday(2025, 11, 3, 4), date(2025, 11, 27))   # Thanksgiving
        self.assertEqual(nth_weekday(2026, 5, 0, -1), date(2026, 5, 25))    # Memorial Day
        self.assertEqual(nth_weekday(2026, 9, 0, 1), date(2026, 9, 7))      # Labor Day

    def test_specific_business_days_skip_sundays_and_holidays_but_count_saturdays(self):
        sb = specific_business_day(HOLIDAYS)
        self.assertTrue(sb(date(2026, 6, 6)))                  # Saturday counts
        self.assertFalse(sb(date(2026, 6, 7)))                 # Sunday
        self.assertFalse(sb(date(2026, 5, 25)))                # Memorial Day
        self.assertFalse(sb(date(2026, 6, 19)))                # Juneteenth
        self.assertTrue(sb(date(2020, 6, 19)))                 # not a holiday before 2021
        self.assertEqual(subtract_business_days(date(2026, 6, 4), 3, sb), date(2026, 6, 1))
        self.assertEqual(subtract_business_days(date(2026, 6, 12), 7, sb), date(2026, 6, 4))   # Saturday counted
        self.assertEqual(add_business_days(date(2026, 5, 22), 3, sb), date(2026, 5, 27))       # Sun + Memorial Day skipped

    def test_creditor_business_days_follow_open_days(self):
        weekdays = creditor_business_day(["mon", "tue", "wed", "thu", "fri"])
        self.assertEqual(add_business_days(date(2026, 5, 4), 3, weekdays), date(2026, 5, 7))
        self.assertEqual(add_business_days(date(2026, 5, 7), 3, weekdays), date(2026, 5, 12))  # skips the weekend
        with_sat = creditor_business_day(["mon", "tue", "wed", "thu", "fri", "sat"])
        self.assertEqual(add_business_days(date(2026, 5, 7), 3, with_sat), date(2026, 5, 11))


class TRIDTimingTests(unittest.TestCase):
    def test_all_compliant(self):
        result = evaluate_trid(case())
        self.assertEqual((result["final_classification"], result["compliance_result"]), ("TRID Covered", "Compliant"))

    def test_loan_estimate_three_business_day_boundary(self):
        on_time = evaluate_trid(case(loan_estimate=dict(delivery_date="2026-05-07", delivery_method="in_person")))
        late = evaluate_trid(case(loan_estimate=dict(delivery_date="2026-05-08", delivery_method="in_person")))
        self.assertEqual(outcomes(on_time)["TRID-LE-3DAY"], "satisfied")
        self.assertEqual(outcomes(late)["TRID-LE-3DAY"], "not_satisfied")
        self.assertEqual(late["compliance_result"], "Non-Compliant")

    def test_creditor_open_days_change_the_three_day_deadline(self):
        # Application Thu 2026-05-07; with Saturday open the 3rd business day is Mon 05-11, otherwise Tue 05-12.
        late = dict(application_received_date="2026-05-07", loan_estimate=dict(delivery_date="2026-05-12", delivery_method="in_person"))
        self.assertEqual(outcomes(evaluate_trid(case(**late)))["TRID-LE-3DAY"], "satisfied")
        self.assertEqual(outcomes(evaluate_trid(case(creditor_open_days=["mon", "tue", "wed", "thu", "fri", "sat"], **late)))["TRID-LE-3DAY"], "not_satisfied")

    def test_holiday_inside_the_three_creditor_days_is_not_guessed(self):
        # Probe P1a. Application Fri 2026-05-22; Memorial Day is Mon 2026-05-25.
        # Open on the holiday: due Wed 05-27. Closed on the holiday: due Thu 05-28.
        late = case(application_received_date="2026-05-22", loan_estimate=dict(delivery_date="2026-05-28", delivery_method="in_person"))
        result = evaluate_trid(late)
        self.assertEqual(outcomes(result)["TRID-LE-3DAY"], "unable_to_determine")
        self.assertEqual(result["compliance_result"], "Potential Issue")
        self.assertIn("creditor_closed_dates", [m["field"] for m in result["missing_facts"]])
        # A delivery on time by both counts needs no closed dates.
        early = case(application_received_date="2026-05-22", loan_estimate=dict(delivery_date="2026-05-27", delivery_method="in_person"))
        self.assertEqual(outcomes(evaluate_trid(early))["TRID-LE-3DAY"], "satisfied")
        # A delivery late by both counts is a firm failure.
        later = case(application_received_date="2026-05-22", loan_estimate=dict(delivery_date="2026-05-29", delivery_method="in_person"))
        self.assertEqual(outcomes(evaluate_trid(later))["TRID-LE-3DAY"], "not_satisfied")

    def test_recorded_closed_date_decides_the_three_day_deadline(self):
        # Probe P1b and the empty list.
        late = dict(application_received_date="2026-05-22", loan_estimate=dict(delivery_date="2026-05-28", delivery_method="in_person"))
        closed = evaluate_trid(case(creditor_closed_dates=["2026-05-25"], **late))
        self.assertEqual(outcomes(closed)["TRID-LE-3DAY"], "satisfied")
        self.assertEqual(closed["compliance_result"], "Compliant")
        self.assertNotIn("creditor_closed_dates", [m["field"] for m in closed["missing_facts"]])
        open_all = evaluate_trid(case(creditor_closed_dates=[], **late))
        self.assertEqual(outcomes(open_all)["TRID-LE-3DAY"], "not_satisfied")
        self.assertEqual(open_all["compliance_result"], "Non-Compliant")

    def test_saturday_holiday_and_its_observed_friday_for_the_specific_business_days(self):
        # Probe P12. 2026-07-04 is a Saturday. Fri 07-03 stays a business day (comment 2(a)(6)-2).
        # Consummation Tue 2026-07-07: Mon 07-06, Fri 07-03, Thu 07-02 are the three days.
        base = dict(consummation_date="2026-07-07", loan_estimate=dict(delivery_date="2026-05-06", delivery_method="in_person"))
        on_time = case(closing_disclosure=dict(delivery_date="2026-07-02", delivery_method="in_person"), **base)
        late = case(closing_disclosure=dict(delivery_date="2026-07-03", delivery_method="in_person"), **base)
        self.assertEqual(evaluate_trid(on_time)["trid_evaluation"]["TRID-CD-3DAY_deadline"], "2026-07-02")
        self.assertEqual(outcomes(evaluate_trid(on_time))["TRID-CD-3DAY"], "satisfied")
        self.assertEqual(outcomes(evaluate_trid(late))["TRID-CD-3DAY"], "not_satisfied")

    def test_loan_estimate_dated_before_the_application_is_conflicting_evidence(self):
        # Probe P11.
        result = evaluate_trid(case(loan_estimate=dict(delivery_date="2026-05-01", delivery_method="in_person")))
        found = outcomes(result)
        self.assertEqual((found["TRID-LE-3DAY"], found["TRID-LE-7DAY"]), ("unable_to_determine", "unable_to_determine"))
        self.assertEqual(result["compliance_result"], "Potential Issue")
        reasons = [m["reason"] for m in result["missing_facts"]]
        self.assertTrue(any("conflicting evidence" in r for r in reasons))

    def test_loan_estimate_seven_business_day_boundary_and_waiver(self):
        self.assertEqual(outcomes(evaluate_trid(case(loan_estimate=dict(delivery_date="2026-06-04", delivery_method="in_person"))))["TRID-LE-7DAY"], "satisfied")
        late = case(loan_estimate=dict(delivery_date="2026-06-05", delivery_method="in_person"), application_received_date="2026-06-04")
        self.assertEqual(outcomes(evaluate_trid(late))["TRID-LE-7DAY"], "not_satisfied")
        waived = case(loan_estimate=dict(delivery_date="2026-06-05", delivery_method="in_person", waiver_documented=True), application_received_date="2026-06-04")
        self.assertEqual(outcomes(evaluate_trid(waived))["TRID-LE-7DAY"], "does_not_apply")

    def test_closing_disclosure_three_business_day_boundary(self):
        self.assertEqual(outcomes(evaluate_trid(case(closing_disclosure=dict(delivery_date="2026-06-09", delivery_method="in_person"))))["TRID-CD-3DAY"], "satisfied")
        result = evaluate_trid(case(closing_disclosure=dict(delivery_date="2026-06-10", delivery_method="in_person")))
        self.assertEqual(outcomes(result)["TRID-CD-3DAY"], "not_satisfied")
        self.assertEqual(result["compliance_result"], "Non-Compliant")

    def test_mailed_closing_disclosure_is_presumed_received_three_business_days_later(self):
        # Mailed Fri 06-05 -> presumed received Tue 06-09 (Sat, Mon, Tue; Sunday skipped): on time.
        ok = evaluate_trid(case(closing_disclosure=dict(delivery_date="2026-06-05", delivery_method="mail")))
        self.assertEqual(outcomes(ok)["TRID-CD-3DAY"], "satisfied")
        self.assertEqual(ok["trid_evaluation"]["TRID-CD-3DAY_receipt_date"], "2026-06-09")
        late = evaluate_trid(case(closing_disclosure=dict(delivery_date="2026-06-06", delivery_method="electronic")))
        self.assertEqual(outcomes(late)["TRID-CD-3DAY"], "not_satisfied")

    def test_recorded_receipt_evidence_replaces_the_presumption(self):
        # Probe P2a: emailed Mon 06-08 is presumed received Thu 06-11; the limit is Tue 06-09.
        base = dict(delivery_date="2026-06-08", delivery_method="electronic")
        self.assertEqual(outcomes(evaluate_trid(case(closing_disclosure=base)))["TRID-CD-3DAY"], "not_satisfied")
        proved = dict(base, receipt_date="2026-06-08", receipt_evidence_documented=True)
        result = evaluate_trid(case(closing_disclosure=proved))
        self.assertEqual(outcomes(result)["TRID-CD-3DAY"], "satisfied")
        self.assertEqual(result["trid_evaluation"]["TRID-CD-3DAY_receipt_date"], "2026-06-08")

    def test_receipt_date_without_the_evidence_flag_keeps_the_presumption(self):
        for flag in ({}, {"receipt_evidence_documented": False}):
            cd = dict(delivery_date="2026-06-08", delivery_method="electronic", receipt_date="2026-06-08", **flag)
            result = evaluate_trid(case(closing_disclosure=cd))
            self.assertEqual(outcomes(result)["TRID-CD-3DAY"], "not_satisfied")
            self.assertEqual(result["trid_evaluation"]["TRID-CD-3DAY_receipt_date"], "2026-06-11")

    def test_recorded_receipt_date_that_is_not_credible_keeps_the_presumption(self):
        # Before the delivery date, or not earlier than the presumed date: the presumption stands.
        for received in ("2026-06-05", "2026-06-11", "2026-06-12"):
            cd = dict(delivery_date="2026-06-08", delivery_method="electronic", receipt_date=received, receipt_evidence_documented=True)
            result = evaluate_trid(case(closing_disclosure=cd))
            self.assertEqual(result["trid_evaluation"]["TRID-CD-3DAY_receipt_date"], "2026-06-11")

    def test_recorded_receipt_evidence_applies_to_the_revised_and_loan_estimates(self):
        proved = dict(delivery_date="2026-06-08", delivery_method="mail", receipt_date="2026-06-09", receipt_evidence_documented=True)
        result = evaluate_trid(case(cd_changes_requiring_new_waiting_period=["loan_product_changed"], revised_closing_disclosure=proved))
        self.assertEqual(outcomes(result)["TRID-CD-REVISED-3DAY"], "satisfied")
        le = dict(delivery_date="2026-06-01", delivery_method="electronic", receipt_date="2026-06-02", receipt_evidence_documented=True)
        self.assertEqual(evaluate_trid(case(loan_estimate=le))["trid_evaluation"]["loan_estimate"]["presumed_receipt"], "2026-06-02")

    def test_waiver_with_a_mailed_disclosure_counts_only_if_receipt_is_by_consummation(self):
        # TRID-F16 item 4: mailed Thu 06-11 is presumed received after consummation Fri 06-12, so the waiver fails.
        mailed = dict(delivery_date="2026-06-11", delivery_method="mail", waiver_documented=True)
        result = evaluate_trid(case(closing_disclosure=mailed, loan_estimate=mailed))
        self.assertEqual((outcomes(result)["TRID-LE-7DAY"], outcomes(result)["TRID-CD-3DAY"]), ("not_satisfied", "not_satisfied"))
        proved = dict(mailed, receipt_date="2026-06-12", receipt_evidence_documented=True)
        result = evaluate_trid(case(closing_disclosure=proved))
        self.assertEqual(outcomes(result)["TRID-CD-3DAY"], "does_not_apply")

    def test_closing_disclosure_waiver(self):
        waived = case(closing_disclosure=dict(delivery_date="2026-06-11", delivery_method="in_person", waiver_documented=True))
        self.assertEqual(outcomes(evaluate_trid(waived))["TRID-CD-3DAY"], "does_not_apply")

    def test_changes_requiring_a_new_waiting_period(self):
        triggers = dict(cd_changes_requiring_new_waiting_period=["apr_inaccurate"])
        missing = evaluate_trid(case(**triggers))
        self.assertEqual(outcomes(missing)["TRID-CD-REVISED-3DAY"], "unable_to_determine")
        self.assertEqual(missing["compliance_result"], "Potential Issue")
        late = evaluate_trid(case(revised_closing_disclosure=dict(delivery_date="2026-06-11", delivery_method="in_person"), **triggers))
        self.assertEqual(outcomes(late)["TRID-CD-REVISED-3DAY"], "not_satisfied")
        ok = evaluate_trid(case(revised_closing_disclosure=dict(delivery_date="2026-06-09", delivery_method="in_person"), **triggers))
        self.assertEqual(outcomes(ok)["TRID-CD-REVISED-3DAY"], "satisfied")

    def test_corrected_disclosure_without_new_wait_must_arrive_by_consummation(self):
        ok = evaluate_trid(case(revised_closing_disclosure=dict(delivery_date="2026-06-12", delivery_method="in_person")))
        late = evaluate_trid(case(revised_closing_disclosure=dict(delivery_date="2026-06-12", delivery_method="mail")))
        self.assertEqual(outcomes(ok)["TRID-CD-CORRECTED"], "satisfied")
        self.assertEqual(outcomes(late)["TRID-CD-CORRECTED"], "not_satisfied")

    def test_two_corrected_disclosures_each_get_their_limit(self):
        # Comment 19(f)(2)(ii)-1.iii: a prepayment penalty is added (new waiting period), then removed (no new wait).
        # Consummation Fri 2026-06-12: the new waiting period limit is Tue 2026-06-09.
        def run(first, second):
            return evaluate_trid(case(cd_changes_requiring_new_waiting_period=["prepayment_penalty_added"],
                                      corrected_closing_disclosures=[dict(first, changes=["prepayment_penalty_added"]), dict(second, changes=[])]))
        in_person = lambda day: dict(delivery_date=day, delivery_method="in_person")
        ok = run(in_person("2026-06-09"), in_person("2026-06-12"))
        self.assertEqual((outcomes(ok)["TRID-CD-REVISED-3DAY"], outcomes(ok)["TRID-CD-CORRECTED"]), ("satisfied", "satisfied"))
        late_first = run(in_person("2026-06-11"), in_person("2026-06-12"))
        self.assertEqual((outcomes(late_first)["TRID-CD-REVISED-3DAY"], outcomes(late_first)["TRID-CD-CORRECTED"]), ("not_satisfied", "satisfied"))
        late_second = run(in_person("2026-06-09"), dict(delivery_date="2026-06-12", delivery_method="mail"))
        self.assertEqual((outcomes(late_second)["TRID-CD-REVISED-3DAY"], outcomes(late_second)["TRID-CD-CORRECTED"]), ("satisfied", "not_satisfied"))
        messages = {r["rule_id"]: r["message"] for r in late_second["rule_results"]}
        self.assertIn("Corrected Closing Disclosure 2", messages["TRID-CD-CORRECTED"])
        self.assertEqual(len(late_second["trid_evaluation"]["corrected_closing_disclosures"]), 2)

    def test_the_worst_outcome_of_the_entries_is_the_result(self):
        entries = [dict(delivery_date="2026-06-11", delivery_method="in_person", changes=["apr_inaccurate"]),
                   dict(delivery_date="2026-06-09", delivery_method="in_person", changes=["loan_product_changed"])]
        result = evaluate_trid(case(cd_changes_requiring_new_waiting_period=["apr_inaccurate", "loan_product_changed"], corrected_closing_disclosures=entries))
        self.assertEqual(outcomes(result)["TRID-CD-REVISED-3DAY"], "not_satisfied")
        self.assertIn("Corrected Closing Disclosure 1", {r["rule_id"]: r["message"] for r in result["rule_results"]}["TRID-CD-REVISED-3DAY"])
        self.assertEqual(result["compliance_result"], "Non-Compliant")

    def test_a_recorded_change_that_no_entry_corrects_is_not_decided(self):
        entry = dict(delivery_date="2026-06-09", delivery_method="in_person", changes=["apr_inaccurate"])
        result = evaluate_trid(case(cd_changes_requiring_new_waiting_period=["apr_inaccurate", "prepayment_penalty_added"], corrected_closing_disclosures=[entry]))
        self.assertEqual(outcomes(result)["TRID-CD-REVISED-3DAY"], "unable_to_determine")
        self.assertEqual(result["compliance_result"], "Potential Issue")

    def test_the_old_single_form_gives_the_same_outcome_as_a_one_entry_list(self):
        delivery = dict(delivery_date="2026-06-11", delivery_method="mail")
        for changes in (["loan_product_changed"], [], None):
            old, new = case(revised_closing_disclosure=delivery), case(corrected_closing_disclosures=[dict(delivery, **({} if changes is None else dict(changes=changes)))])
            for value in (old, new):
                if changes is None:
                    del value["cd_changes_requiring_new_waiting_period"]
                else:
                    value["cd_changes_requiring_new_waiting_period"] = changes
            self.assertEqual(outcomes(evaluate_trid(old)), outcomes(evaluate_trid(new)))

    def test_new_waiting_period_applies_to_a_timeshare(self):
        # TRID-F16 item 5: the limit of TRID-CD-REVISED-3DAY also applies to a timeshare (more restrictive reading).
        def run(day):
            entry = dict(delivery_date=day, delivery_method="in_person", changes=["prepayment_penalty_added"])
            return evaluate_trid(case(timeshare=True, cd_changes_requiring_new_waiting_period=["prepayment_penalty_added"], corrected_closing_disclosures=[entry]))
        self.assertEqual(outcomes(run("2026-06-11"))["TRID-CD-REVISED-3DAY"], "not_satisfied")
        self.assertEqual(outcomes(run("2026-06-09"))["TRID-CD-REVISED-3DAY"], "satisfied")

    def test_a_recorded_failure_with_coverage_not_determined_follows_the_stated_mapping(self):
        # Suite convention S-1. A timing failure with an unrecorded scope fact gives Potential Issue
        # with the classification and the status Unable To Determine (see the issue file).
        value = case(closing_disclosure=dict(delivery_date="2026-06-11", delivery_method="in_person"))
        del value["consumer_natural_person"]
        result = evaluate_trid(value)
        self.assertEqual(outcomes(result)["TRID-SCOPE"], "unable_to_determine")
        self.assertEqual(outcomes(result)["TRID-CD-3DAY"], "not_satisfied")
        self.assertEqual((result["final_classification"], result["determination_status"], result["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine", "Potential Issue"))
        unfailed = case()
        del unfailed["consumer_natural_person"]
        unfailed_result = evaluate_trid(unfailed)
        self.assertEqual(unfailed_result["compliance_result"], "Potential Issue")
        self.assertEqual(unfailed_result["final_classification"], "Review Required")

    def test_rules_with_the_basis_institution_policy_never_fail_a_case(self):
        # Suite convention S-3: TRID-CREDITOR-OPEN-DAYS and TRID-HOLIDAY-CALENDAR only give applies or does_not_apply.
        for value in (case(), case(creditor_open_days=["mon", "tue", "wed", "thu", "fri"])):
            result = evaluate_trid(value)
            policy = [r for r in result["rule_results"] if r["basis"] == "institution_policy"]
            self.assertTrue(policy)
            self.assertTrue(all(r["outcome"] in ("applies", "does_not_apply") for r in policy))
            self.assertEqual(result["compliance_result"], "Compliant")

    def test_missing_disclosures_never_guess(self):
        value = case()
        del value["loan_estimate"], value["closing_disclosure"]
        result = evaluate_trid(value)
        self.assertEqual({outcomes(result)[k] for k in ("TRID-LE-3DAY", "TRID-LE-7DAY", "TRID-CD-3DAY")}, {"unable_to_determine"})
        self.assertEqual(result["compliance_result"], "Potential Issue")


class TRIDScopeAndToleranceTests(unittest.TestCase):
    def test_scope_exclusions(self):
        for changes in ({"closed_end": False}, {"secured_by_real_property_or_cooperative_unit": False}, {"reverse_mortgage": True}):
            with self.subTest(changes=changes):
                result = evaluate_trid(case(**changes))
                self.assertEqual((result["final_classification"], result["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_pre_trid_applications_are_not_guessed(self):
        old = evaluate_trid(case(application_received_date="2015-09-01", consummation_date="2015-10-20"))
        self.assertEqual(old["final_classification"], "Unable To Determine")
        self.assertEqual(outcomes(old), {"TRID-APPLICATION-WINDOW": "unable_to_determine"})
        self.assertIn("before 2015-10-03", old["rule_results"][0]["message"])

    def test_application_window_starts_on_2018_10_01(self):
        before = evaluate_trid(case(application_received_date="2018-09-30", consummation_date="2018-11-20"))
        self.assertEqual(outcomes(before), {"TRID-APPLICATION-WINDOW": "unable_to_determine"})
        self.assertEqual(before["final_classification"], "Unable To Determine")
        self.assertIn("from 2015-10-03 to 2018-09-30", before["rule_results"][0]["message"])
        self.assertEqual(before["rule_results"][0]["basis"], "regulatory")
        on = evaluate_trid(case(application_received_date="2018-10-01", consummation_date="2018-11-20",
                                loan_estimate=dict(delivery_date="2018-10-03", delivery_method="in_person"),
                                closing_disclosure=dict(delivery_date="2018-11-14", delivery_method="in_person")))
        self.assertNotIn("TRID-APPLICATION-WINDOW", outcomes(on))
        self.assertEqual(outcomes(on)["TRID-SCOPE"], "applies")
        self.assertEqual(on["final_classification"], "TRID Covered")

    def test_reverse_mortgage_and_timeshare_default_to_false(self):
        value = case()
        self.assertNotIn("reverse_mortgage", value)
        self.assertNotIn("timeshare", value)
        result = evaluate_trid(value)
        self.assertEqual(outcomes(result)["TRID-SCOPE"], "applies")
        self.assertEqual(outcomes(result)["TRID-LE-7DAY"], "satisfied")
        self.assertNotIn({"field": "timeshare", "value": True}, result["facts_used"])
        self.assertIn({"field": "not_reverse_mortgage", "value": True}, result["facts_used"])
        late = evaluate_trid(case(closing_disclosure=dict(delivery_date="2026-06-12", delivery_method="in_person")))
        self.assertEqual(outcomes(late)["TRID-CD-3DAY"], "not_satisfied")

    def test_natural_person_decides_scope(self):
        corporation = evaluate_trid(case(consumer_natural_person=False))
        self.assertEqual((outcomes(corporation), corporation["compliance_result"]), ({"TRID-SCOPE": "does_not_apply"}, "Not Applicable"))
        self.assertIn("the borrower is not a natural person", corporation["rule_results"][0]["message"])
        self.assertEqual(corporation["final_classification"], "Not Covered")
        value = case()
        del value["consumer_natural_person"]
        unknown = evaluate_trid(value)
        self.assertEqual(outcomes(unknown)["TRID-SCOPE"], "unable_to_determine")
        self.assertEqual(outcomes(unknown)["TRID-LE-3DAY"], "satisfied")
        self.assertEqual((unknown["final_classification"], unknown["compliance_result"]), ("Review Required", "Potential Issue"))
        self.assertIn("consumer_natural_person", [m["field"] for m in unknown["missing_facts"]])
        self.assertNotIn("consumer_purpose", [m["field"] for m in unknown["missing_facts"]])
        # A trust for tax or estate planning counts as a natural person: the fact is recorded true.
        trust = evaluate_trid(case(consumer_natural_person=True))
        self.assertEqual(outcomes(trust)["TRID-SCOPE"], "applies")

    def test_a_false_fact_wins_over_an_unrecorded_one(self):
        value = case(consumer_purpose=False)
        del value["consumer_natural_person"]
        result = evaluate_trid(value)
        self.assertEqual(outcomes(result), {"TRID-SCOPE": "does_not_apply"})

    def test_partial_exemption_of_1026_3h_decides_scope(self):
        exempt = evaluate_trid(case(partial_exemption_1026_3h=True))
        self.assertEqual((outcomes(exempt), exempt["compliance_result"]), ({"TRID-SCOPE": "does_not_apply"}, "Not Applicable"))
        self.assertIn("the case records a partial exemption", exempt["rule_results"][0]["message"])
        for changes in ({"partial_exemption_1026_3h": False}, {}):
            with self.subTest(changes=changes):
                result = evaluate_trid(case(**changes))
                self.assertEqual(outcomes(result)["TRID-SCOPE"], "applies")
                self.assertEqual(result["compliance_result"], "Compliant")

    def test_zero_tolerance_any_increase_is_an_excess(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1000.01)]
        result = evaluate_trid(case(charges=charges))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(result["trid_evaluation"]["tolerance"]["total_excess"], "0.01")
        self.assertEqual(result["trid_evaluation"]["tolerance"]["cure_due_by"], "2026-08-11")

    def test_ten_percent_aggregate_boundary(self):
        def run(a, b):
            return evaluate_trid(case(charges=[
                dict(id="t1", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=a, **SHOPPABLE),
                dict(id="t2", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=b, **SHOPPABLE)]))
        self.assertEqual(outcomes(run(1500, 700))["TRID-TOLERANCE"], "satisfied")     # one charge up 50%, aggregate under 10%
        self.assertEqual(outcomes(run(1100, 1100))["TRID-TOLERANCE"], "satisfied")    # exactly 10%
        over = run(1100, 1100.01)
        self.assertEqual(outcomes(over)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(over["trid_evaluation"]["tolerance"]["ten_percent_excess"], "0.01")

    def test_no_tolerance_bona_fide_charges_need_recorded_facts(self):
        # Probe P9: a charge of 100 that became 900, with no recorded facts.
        charge = dict(id="prepaid", category="no_tolerance_bona_fide", disclosed_amount=100, actual_amount=900)
        result = evaluate_trid(case(charges=[charge]))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "unable_to_determine")
        self.assertIn("charges.bona_fide_facts", [m["field"] for m in result["missing_facts"]])
        self.assertNotEqual(result["compliance_result"], "Compliant")
        facts = dict(charge, estimate_best_information=True, paid_to_creditor_or_affiliate=False)
        self.assertEqual(outcomes(evaluate_trid(case(charges=[facts])))["TRID-TOLERANCE"], "satisfied")
        both = dict(charge, estimate_best_information=True, bona_fide=True)
        self.assertEqual(outcomes(evaluate_trid(case(charges=[both])))["TRID-TOLERANCE"], "satisfied")
        failed = evaluate_trid(case(charges=[dict(both, bona_fide=False)]))
        self.assertEqual(outcomes(failed)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(failed["trid_evaluation"]["tolerance"]["total_excess"], "800")

    def test_reduced_lender_credit_is_a_zero_tolerance_excess(self):
        # Probe P4: disclosed 750, received 500.
        credits = dict(disclosed_total=750, actual_total=500)
        result = evaluate_trid(case(lender_credits=credits))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(result["trid_evaluation"]["tolerance"]["total_excess"], "250")
        self.assertEqual(outcomes(evaluate_trid(case(lender_credits=dict(disclosed_total=750, actual_total=900))))["TRID-TOLERANCE"], "satisfied")
        documented = dict(credits, revised_total=500, revision_reason="consumer_requested", revision_documented=True)
        self.assertEqual(outcomes(evaluate_trid(case(lender_credits=documented)))["TRID-TOLERANCE"], "satisfied")
        unrecorded = evaluate_trid(case())
        self.assertIn("lender credits are untested", [r for r in unrecorded["rule_results"] if r["rule_id"] == "TRID-TOLERANCE"][0]["message"])

    def test_recording_fee_with_zero_tolerance_category_is_conflicting_evidence(self):
        # Probe P10.
        charges = [dict(id="record", category="zero_tolerance", disclosed_amount=100, actual_amount=100, recording_fee=True)]
        result = evaluate_trid(case(charges=charges))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "unable_to_determine")
        reasons = [m["reason"] for m in result["missing_facts"] if m["field"] == "charges.recording_fee"]
        self.assertTrue(reasons and "conflicting evidence" in reasons[0])

    def test_documented_revision_resets_the_baseline_but_undocumented_does_not(self):
        base = dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1200, revised_amount=1200, revision_reason="changed_circumstance_settlement")
        documented = evaluate_trid(case(charges=[dict(base, revision_documented=True)]))
        undocumented = evaluate_trid(case(charges=[base]))
        self.assertEqual(outcomes(documented)["TRID-TOLERANCE"], "satisfied")
        self.assertEqual(outcomes(undocumented)["TRID-TOLERANCE"], "not_satisfied")
        self.assertIn("ignored", undocumented["trid_evaluation"]["tolerance"]["notes"][0])

    def test_refund_cure_window(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1100)]
        cured = evaluate_trid(case(charges=charges, tolerance_refund=dict(
            amount=100, date="2026-08-11", corrected_disclosure_delivery_date="2026-08-11")))   # day 60
        self.assertEqual((outcomes(cured)["TRID-TOLERANCE"], cured["compliance_result"]), ("satisfied", "Compliant"))
        late = evaluate_trid(case(charges=charges, tolerance_refund=dict(amount=100, date="2026-08-12")))
        short = evaluate_trid(case(charges=charges, tolerance_refund=dict(amount=99.99, date="2026-07-01")))
        self.assertEqual(outcomes(late)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(outcomes(short)["TRID-TOLERANCE"], "not_satisfied")

    def test_uncured_excess_is_a_potential_issue_until_the_cure_period_has_run(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1100)]
        self.assertEqual(evaluate_trid(case(charges=charges))["compliance_result"], "Potential Issue")
        self.assertEqual(evaluate_trid(case(charges=charges, review_date="2026-08-11"))["compliance_result"], "Potential Issue")
        self.assertEqual(evaluate_trid(case(charges=charges, review_date="2026-08-12"))["compliance_result"], "Non-Compliant")


    def test_failed_cure_on_the_record_is_non_compliant(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1100)]   # day 60: 2026-08-11
        p5a = evaluate_trid(case(charges=charges, tolerance_refund=dict(
            amount=100, date="2026-08-12", corrected_disclosure_delivery_date="2026-08-12")))
        p5b = evaluate_trid(case(charges=charges, tolerance_refund=dict(
            amount=100, date="2026-07-01", corrected_disclosure_delivery_date="2026-08-12")))
        for result in (p5a, p5b):
            self.assertEqual((outcomes(result)["TRID-TOLERANCE"], result["compliance_result"]), ("not_satisfied", "Non-Compliant"))
            self.assertNotIn("review_date", [m["field"] for m in result["missing_facts"]])

    def test_uncured_excess_with_no_review_date_reports_the_missing_fact(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1100)]
        p5c = evaluate_trid(case(charges=charges))
        self.assertEqual(p5c["compliance_result"], "Potential Issue")
        self.assertIn("review_date", [m["field"] for m in p5c["missing_facts"]])
        dated = evaluate_trid(case(charges=charges, review_date="2026-08-11"))
        self.assertNotIn("review_date", [m["field"] for m in dated["missing_facts"]])

    def test_late_refund_without_corrected_disclosure_date_is_non_compliant(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1100)]
        result = evaluate_trid(case(charges=charges, tolerance_refund=dict(amount=100, date="2026-08-12")))
        self.assertEqual(result["compliance_result"], "Non-Compliant")


class TRIDSpecificationTests(unittest.TestCase):
    def test_creditor_open_days_rule_shows_which_days_were_used(self):
        self.assertEqual(outcomes(evaluate_trid(case()))["TRID-CREDITOR-OPEN-DAYS"], "applies")
        supplied = evaluate_trid(case(creditor_open_days=["mon", "tue"]))
        self.assertEqual(outcomes(supplied)["TRID-CREDITOR-OPEN-DAYS"], "does_not_apply")

    def test_holiday_calendar_rule_shows_only_when_a_disclosure_is_recorded(self):
        self.assertEqual(outcomes(evaluate_trid(case()))["TRID-HOLIDAY-CALENDAR"], "applies")
        value = case()
        del value["loan_estimate"], value["closing_disclosure"]
        self.assertNotIn("TRID-HOLIDAY-CALENDAR", outcomes(evaluate_trid(value)))

    def test_consumer_purpose_decides_scope(self):
        business = evaluate_trid(case(consumer_purpose=False))
        self.assertEqual((outcomes(business), business["compliance_result"]), ({"TRID-SCOPE": "does_not_apply"}, "Not Applicable"))
        value = case()
        del value["consumer_purpose"]
        unknown = evaluate_trid(value)
        self.assertEqual(outcomes(unknown)["TRID-SCOPE"], "unable_to_determine")
        self.assertEqual(outcomes(unknown)["TRID-LE-3DAY"], "satisfied")
        self.assertEqual((unknown["final_classification"], unknown["compliance_result"]), ("Review Required", "Potential Issue"))
        self.assertIn("consumer_purpose", [m["field"] for m in unknown["missing_facts"]])

    def test_timeshare_drops_only_the_seven_day_rule(self):
        late_cd = dict(delivery_date="2026-06-12", delivery_method="in_person", waiver_documented=True)
        result = evaluate_trid(case(timeshare=True, closing_disclosure=late_cd))
        self.assertEqual({k: outcomes(result)[k] for k in ("TRID-LE-3DAY", "TRID-LE-7DAY", "TRID-CD-3DAY", "TRID-TOLERANCE")},
                         {"TRID-LE-3DAY": "satisfied", "TRID-LE-7DAY": "does_not_apply", "TRID-CD-3DAY": "satisfied", "TRID-TOLERANCE": "satisfied"})
        after = evaluate_trid(case(timeshare=True, closing_disclosure=dict(delivery_date="2026-06-12", delivery_method="mail")))
        self.assertEqual(outcomes(after)["TRID-CD-3DAY"], "not_satisfied")
        value = case(timeshare=True)
        del value["loan_estimate"]
        self.assertEqual(outcomes(evaluate_trid(value))["TRID-LE-7DAY"], "does_not_apply")

    def test_waiver_does_not_count_when_the_disclosure_arrives_after_consummation(self):
        after = dict(delivery_date="2026-06-13", delivery_method="in_person", waiver_documented=True)
        result = evaluate_trid(case(closing_disclosure=after, loan_estimate=after))
        self.assertEqual((outcomes(result)["TRID-LE-7DAY"], outcomes(result)["TRID-CD-3DAY"]), ("not_satisfied", "not_satisfied"))

    def test_waiver_of_the_new_waiting_period(self):
        revised = dict(delivery_date="2026-06-11", delivery_method="in_person", waiver_documented=True)
        result = evaluate_trid(case(cd_changes_requiring_new_waiting_period=["loan_product_changed"], revised_closing_disclosure=revised))
        self.assertEqual(outcomes(result)["TRID-CD-REVISED-3DAY"], "does_not_apply")

    def test_changes_that_are_not_recorded(self):
        def run(**changes):
            value = case(**changes)
            del value["cd_changes_requiring_new_waiting_period"]
            return outcomes(evaluate_trid(value))
        self.assertEqual(run()["TRID-CD-REVISED-3DAY"], "unable_to_determine")
        early = run(revised_closing_disclosure=dict(delivery_date="2026-06-09", delivery_method="in_person"))
        self.assertEqual((early["TRID-CD-REVISED-3DAY"], early["TRID-CD-CORRECTED"]), ("satisfied", "satisfied"))
        late = run(revised_closing_disclosure=dict(delivery_date="2026-06-11", delivery_method="in_person"))
        self.assertEqual((late["TRID-CD-REVISED-3DAY"], late["TRID-CD-CORRECTED"]), ("unable_to_determine", "satisfied"))

    def test_empty_charge_list_is_not_compliance(self):
        self.assertEqual(outcomes(evaluate_trid(case(charges=[])))["TRID-TOLERANCE"], "unable_to_determine")

    def test_ten_percent_group_facts(self):
        def run(actual, **facts):
            return evaluate_trid(case(charges=[dict(id="t", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=actual, **facts)]))
        unknown = run(1050)
        self.assertEqual(outcomes(unknown)["TRID-TOLERANCE"], "unable_to_determine")
        self.assertIn("charges.group_facts", [m["field"] for m in unknown["missing_facts"]])
        self.assertEqual(outcomes(run(1000))["TRID-TOLERANCE"], "satisfied")        # the group does not change the result
        self.assertEqual(outcomes(run(1200))["TRID-TOLERANCE"], "not_satisfied")    # an excess in each group
        self.assertEqual(outcomes(run(1050, recording_fee=True))["TRID-TOLERANCE"], "satisfied")
        self.assertEqual(outcomes(run(1050, paid_to_creditor_or_affiliate=True))["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(outcomes(run(1050, consumer_permitted_to_shop=False))["TRID-TOLERANCE"], "not_satisfied")

    def test_ten_percent_baseline_leaves_out_services_not_performed(self):
        def run(**pest_facts):
            return evaluate_trid(case(charges=[
                dict(id="pest", category="ten_percent_tolerance", disclosed_amount=500, actual_amount=0, **SHOPPABLE, **pest_facts),
                dict(id="title", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1500, **SHOPPABLE)]))
        not_done = run(service_performed=False)    # probe P3: baseline 1000, limit 1100, excess 400
        self.assertEqual(outcomes(not_done)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(not_done["trid_evaluation"]["tolerance"]["ten_percent_baseline"], "1000")
        self.assertEqual(float(not_done["trid_evaluation"]["tolerance"]["ten_percent_excess"]), 400)
        done = run(service_performed=True)         # the estimate stays: baseline 1500, no excess
        self.assertEqual(outcomes(done)["TRID-TOLERANCE"], "satisfied")
        self.assertEqual(done["trid_evaluation"]["tolerance"]["ten_percent_baseline"], "1500")
        unknown = run()                            # the two cases differ
        self.assertEqual(outcomes(unknown)["TRID-TOLERANCE"], "unable_to_determine")
        self.assertEqual([m["field"] for m in unknown["missing_facts"]], ["service_performed"])
        self.assertEqual(unknown["compliance_result"], "Potential Issue")

    def test_unrecorded_service_fact_does_not_matter_when_the_result_is_the_same(self):
        def run(actual, **facts):
            return evaluate_trid(case(charges=[
                dict(id="pest", category="ten_percent_tolerance", disclosed_amount=500, actual_amount=0, **SHOPPABLE, **facts),
                dict(id="title", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=actual, **SHOPPABLE)]))
        self.assertEqual(outcomes(run(1000))["TRID-TOLERANCE"], "satisfied")      # within the limit in both cases
        self.assertEqual(outcomes(run(1800))["TRID-TOLERANCE"], "not_satisfied")  # an excess in both cases
        # The fact is tested only for an actual amount of 0: a charge with an amount keeps its estimate.
        paid = evaluate_trid(case(charges=[
            dict(id="pest", category="ten_percent_tolerance", disclosed_amount=500, actual_amount=100, **SHOPPABLE),
            dict(id="title", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1500, **SHOPPABLE)]))
        self.assertEqual(outcomes(paid)["TRID-TOLERANCE"], "satisfied")
        self.assertNotIn("service_performed", [m["field"] for m in paid["missing_facts"]])

    def test_service_not_performed_is_ignored_for_a_zero_tolerance_charge(self):
        result = evaluate_trid(case(charges=[
            dict(id="orig", category="zero_tolerance", disclosed_amount=500, actual_amount=0, service_performed=False)]))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "satisfied")

    def test_service_fact_and_group_facts_are_both_reported_when_both_matter(self):
        result = evaluate_trid(case(charges=[
            dict(id="pest", category="ten_percent_tolerance", disclosed_amount=500, actual_amount=0),
            dict(id="title", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1500, **SHOPPABLE)]))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "unable_to_determine")
        self.assertIn("service_performed", [m["field"] for m in result["missing_facts"]])

    def test_changed_circumstance_that_raises_the_total_by_exactly_ten_percent_is_ignored(self):
        def run(revised):
            return evaluate_trid(case(charges=[
                dict(id="a", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=revised, revised_amount=revised,
                     revision_reason="changed_circumstance_settlement", revision_documented=True, **SHOPPABLE),
                dict(id="b", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1200, **SHOPPABLE)]))
        exact = run(1200)   # the group rises from 2000 by 200: exactly 10 percent
        self.assertEqual(outcomes(exact)["TRID-TOLERANCE"], "not_satisfied")
        self.assertIn("ignored", exact["trid_evaluation"]["tolerance"]["notes"][0])
        self.assertEqual(outcomes(run(1201))["TRID-TOLERANCE"], "satisfied")

    def test_documented_revision_for_another_reason_replaces_the_baseline(self):
        def run(**revision):
            return evaluate_trid(case(charges=[dict(id="a", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1300,
                                                    **SHOPPABLE, **revision)]))
        revised = run(revised_amount=1300, revision_reason="consumer_requested", revision_documented=True)
        self.assertEqual(outcomes(revised)["TRID-TOLERANCE"], "satisfied")
        self.assertEqual(outcomes(run())["TRID-TOLERANCE"], "not_satisfied")

    def test_lower_revised_amount_does_not_lower_the_zero_tolerance_baseline(self):
        # Probe P15: disclosed 1000, documented revised 800, actual 900.
        def run(**extra):
            charge = dict(id="fee", category="zero_tolerance", disclosed_amount=1000, actual_amount=900, revised_amount=800, **extra)
            return evaluate_trid(case(charges=[charge]))
        used = run(revision_reason="consumer_requested", revision_documented=True)
        self.assertEqual(outcomes(used)["TRID-TOLERANCE"], "satisfied")
        self.assertTrue(any("800" in n and "not used" in n for n in used["trid_evaluation"]["tolerance"]["notes"]))
        lock = run(revision_reason="interest_rate_dependent", revision_documented=True)
        self.assertEqual(outcomes(lock)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(lock["trid_evaluation"]["tolerance"]["total_excess"], "100")
        silent = run()
        self.assertEqual(outcomes(silent)["TRID-TOLERANCE"], "unable_to_determine")
        self.assertIn("revision_reason", [m["field"] for m in silent["missing_facts"]])

    def test_ten_percent_baseline_compares_totals(self):
        charges = [
            dict(id="a", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1300, revised_amount=1300,
                 revision_reason="changed_circumstance_settlement", revision_documented=True, **SHOPPABLE),
            dict(id="b", category="ten_percent_tolerance", disclosed_amount=500, actual_amount=600, revised_amount=400,
                 revision_reason="changed_circumstance_settlement", revision_documented=True, **SHOPPABLE)]
        result = evaluate_trid(case(charges=charges))
        tolerance = result["trid_evaluation"]["tolerance"]
        self.assertEqual((tolerance["ten_percent_baseline"], tolerance["ten_percent_allowed"], tolerance["total_excess"]), ("1700", "1870.0", "30.0"))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "not_satisfied")

    def test_lender_credit_baseline_after_a_lower_revision_and_a_rate_lock(self):
        credits = dict(disclosed_total=750, actual_total=800)
        higher = dict(credits, revised_total=900, revision_reason="consumer_requested", revision_documented=True)
        self.assertEqual(outcomes(evaluate_trid(case(lender_credits=higher)))["TRID-TOLERANCE"], "satisfied")
        lock = evaluate_trid(case(lender_credits=dict(higher, revision_reason="interest_rate_dependent")))
        self.assertEqual(outcomes(lock)["TRID-TOLERANCE"], "not_satisfied")
        self.assertEqual(lock["trid_evaluation"]["tolerance"]["total_excess"], "100")

    def test_many_charges_with_unrecorded_group_facts_are_not_compliance(self):
        charges = [dict(id=f"c{i}", category="ten_percent_tolerance", disclosed_amount=100, actual_amount=100) for i in range(13)]
        result = evaluate_trid(case(charges=charges))
        self.assertEqual(outcomes(result)["TRID-TOLERANCE"], "unable_to_determine")
        self.assertIn("charges.group_facts", [m["field"] for m in result["missing_facts"]])

    def test_changed_circumstance_must_raise_the_ten_percent_total_by_more_than_ten_percent(self):
        def run(revised):
            return evaluate_trid(case(charges=[
                dict(id="a", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=revised, revised_amount=revised,
                     revision_reason="changed_circumstance_settlement", revision_documented=True, **SHOPPABLE),
                dict(id="b", category="ten_percent_tolerance", disclosed_amount=1000, actual_amount=1200, **SHOPPABLE)]))
        small = run(1100)   # the revision raises the group by 5 percent
        self.assertEqual(outcomes(small)["TRID-TOLERANCE"], "not_satisfied")
        self.assertIn("ignored", small["trid_evaluation"]["tolerance"]["notes"][0])
        self.assertEqual(outcomes(run(1300))["TRID-TOLERANCE"], "satisfied")

    def test_refund_needs_corrected_disclosures(self):
        charges = [dict(id="orig", category="zero_tolerance", disclosed_amount=1000, actual_amount=1100)]
        def run(**extra):
            return evaluate_trid(case(charges=charges, tolerance_refund=dict(amount=100, date="2026-07-01", **extra)))
        self.assertEqual(outcomes(run())["TRID-TOLERANCE"], "unable_to_determine")
        self.assertEqual(outcomes(run(corrected_disclosure_delivery_date="2026-08-12"))["TRID-TOLERANCE"], "not_satisfied")

    def test_record_holds_the_authorities_of_its_rules(self):
        record = evaluate_trid(case())
        ids = {a["id"] for a in record["authorities"]}
        for result in record["rule_results"]:
            with self.subTest(rule=result["rule_id"]):
                self.assertTrue(result["authority"])
                self.assertLessEqual(set(result["authority"]), ids)


class TRIDContractTests(unittest.TestCase):
    def test_pack_sources_and_contracts_validate(self):
        validate_trid_rule_pack()
        manifest = yaml.safe_load((ROOT / "compliance_mcp/trid/pack/manifest.yaml").read_text(encoding="utf-8"))
        for source in manifest["sources"]:
            with self.subTest(source=source["id"]):
                self.assertEqual(hashlib.sha256((ROOT / source["local_path"]).read_bytes()).hexdigest(), source["sha256"])

    def test_thresholds_match_the_pinned_regulation_text(self):
        text = (ROOT / "compliance_mcp/trid/pack/sources/12-cfr-1026-19.xml").read_text(encoding="utf-8")
        for needle in ("not later than the third business day after the creditor receives the consumer's application",
                       "not later than the seventh business day before consummation",
                       "no later than three business days before consummation",
                       "by more than 10 percent", "no later than 60 days after consummation"):
            self.assertIn(needle, text)

    def test_schema_rejects_malformed_input_and_output(self):
        with self.assertRaisesRegex(EvaluatorValidationError, "Additional properties"):
            evaluate_trid(case(surprise=1))
        with self.assertRaisesRegex(EvaluatorValidationError, "precedes"):
            evaluate_trid(case(consummation_date="2026-05-01"))
        record = evaluate_trid(case())
        del record["rule_pack"]
        with self.assertRaisesRegex(EvaluatorValidationError, "rule_pack"):
            validate_trid_decision_record(record)

    def test_replay_and_mcp_parity(self):
        direct = evaluate_trid(case())
        self.assertEqual(direct["decision_id"], evaluate_trid(case())["decision_id"])
        self.assertEqual(asyncio.run(call_tool(trid_server, "trid_evaluate", {"case": case()}))["decision_id"], direct["decision_id"])


if __name__ == "__main__":
    unittest.main()

class TRIDContinuityTests(unittest.TestCase):
    def test_2027_receipt_presumption_and_actual_evidence(self):
        value = {'delivery_at':'2027-03-03T10:00:00-07:00', 'reviewed_at':'2027-03-10T12:00:00-07:00',
                 'delivery_verified':True, 'method':'mail', 'consumer_id':'a', 'document_id':'cd', 'document_version':'v1',
                 'receipt_at':'2027-03-04T10:00:00-07:00', 'receipt_verified':True}
        result = evaluate_receipt_evidence(value)
        self.assertEqual(result['presumed_receipt_date'], '2027-03-06')
        self.assertTrue(result['presumption_provenance']['counsel_review_required_before_production'])
        self.assertEqual(result['actual_receipt_at'], '2027-03-04T10:00:00-07:00')
        self.assertEqual((result['effective_receipt_date'], result['receipt_basis']), ('2027-03-04', 'actual'))
        value['method'] = 'electronic'
        self.assertEqual(evaluate_receipt_evidence(value)['status'], 'unable_to_determine')
        value['electronic_consent_verified'] = True
        self.assertEqual(evaluate_receipt_evidence(value)['presumed_receipt_date'], '2027-03-06')

    def test_current_revision_and_cure_missing_are_held(self):
        from compliance_mcp.trid.current import review_trid_current
        result = review_trid_current(case())
        self.assertEqual(result['revision_and_cure_evidence']['status'], 'review')
        self.assertEqual(result['revision_and_cure_evidence']['reason'], 'evidence_gap')

    def test_2027_receipt_source_mutation_and_calendar_scope(self):
        from compliance_mcp.trid import current
        value = {'delivery_at':'2027-03-03T10:00:00-07:00', 'reviewed_at':'2027-03-10T12:00:00-07:00',
                 'delivery_verified':True, 'method':'mail', 'consumer_id':'a', 'document_id':'cd', 'document_version':'v1'}
        select = current.select_setting_with_continuity
        def changed(root, key, day):
            result = select(root, key, day)
            if key == 'trid.presumed_receipt.after_mailing' and result:
                result = dict(result, value='2', row=dict(result['row'], value='2'))
            return result
        self.assertEqual(current.evaluate_receipt_evidence(value)['presumed_receipt_date'], '2027-03-06')
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(current.evaluate_receipt_evidence(value)['presumed_receipt_date'], '2027-03-05')
        kinds = ('name', 'income', 'identifier', 'property_address', 'property_value', 'loan_amount')
        evidence = {'items':[{'kind':k, 'received_at':'2027-03-03T10:00:00-07:00', 'verified':True} for k in kinds],
                    'sent_at':'2027-03-08T10:00:00-07:00', 'reviewed_at':'2027-03-09T10:00:00-07:00',
                    'sent_method':'placed_in_mail', 'sent_verified':True,
                    'office_days':[{'day':f'2027-03-{day:02}', 'verified':True, 'open':day in (4,5,8),
                                    'substantially_all_functions':day in (4,5,8)} for day in range(4,9)]}
        self.assertEqual(current.evaluate_loan_estimate_timing(evidence)['three_day_timing'], 'satisfied')
        evidence['office_days'][0]['verified'] = False
        self.assertEqual(current.evaluate_loan_estimate_timing(evidence)['three_day_timing'], 'unable_to_determine')


class CurrentAggregateToleranceTests(unittest.TestCase):
    def fixture(self, day='2026-10-07', closing='2026-11-13', **changes):
        return case(application_received_date=day, consummation_date=closing,
                    loan_estimate={'delivery_date': day, 'delivery_method': 'in_person'},
                    closing_disclosure={'delivery_date': closing, 'delivery_method': 'in_person'}, **changes)

    def test_selected_mutation_preserves_historical_result(self):
        import copy
        from compliance_mcp.trid import current
        key = 'trid.estimated_charges.aggregate_tolerance'
        data = self.fixture(charges=[dict(id='title', category='ten_percent_tolerance',
                                          disclosed_amount=1000, actual_amount=1105, **SHOPPABLE)])
        original = current.select_setting_with_continuity
        def changed(root, setting, day):
            result = original(root, setting, day)
            if setting == key and result:
                result = copy.deepcopy(result)
                result['value'] = result['row']['value'] = '10.5'
            return result
        before = current.review_trid_current(data)
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            after = current.review_trid_current(data)
        left, right = before['current_aggregate_tolerance'], after['current_aggregate_tolerance']
        self.assertEqual((left['state'], right['state']), ('evaluated', 'evaluated'))
        left_limits = tuple(Decimal(left['calculation'][name]) for name in ('ten_percent_allowed', 'ten_percent_excess'))
        right_limits = tuple(Decimal(right['calculation'][name]) for name in ('ten_percent_allowed', 'ten_percent_excess'))
        self.assertEqual(left_limits, (Decimal(1100), Decimal(5)))
        self.assertEqual(right_limits, (Decimal(1105), Decimal(0)))
        self.assertEqual((left['finding']['rule_id'], right['finding']['rule_id']), ('TRID-TOLERANCE', 'TRID-TOLERANCE'))
        for field in ('trid_evaluation', 'threshold_record', 'rule_results'):
            self.assertEqual(before['historical_native_decision'][field], after['historical_native_decision'][field])
        self.assertEqual(before['legal_result'], after['legal_result'])
        self.assertEqual(before['revision_and_cure_evidence'], after['revision_and_cure_evidence'])

    def test_real_sources_and_malformed_provenance_hold(self):
        import copy
        from compliance_mcp.trid import current
        key = 'trid.estimated_charges.aggregate_tolerance'
        original = current.select_setting_with_continuity
        for day, closing, source in [('2026-10-07', '2026-11-13', 'foundation'),
                                     ('2027-03-03', '2027-04-09', 'continuity')]:
            data = self.fixture(day, closing)
            result = current.review_trid_current(data)
            self.assertEqual((result['current_aggregate_tolerance']['state'],
                              result['current_aggregate_tolerance']['source']['source']), ('evaluated', source))
            def malformed(root, setting, event):
                selected = original(root, setting, event)
                if setting == key:
                    selected = copy.deepcopy(selected)
                    target = selected['setting'] if source == 'foundation' else selected['row']
                    target['scope' if source == 'foundation' else 'citation'] = 'wrong'
                return selected
            with self.subTest(source=source), patch.object(current, 'select_setting_with_continuity', side_effect=malformed):
                held = current.review_trid_current(data)
            self.assertEqual(held['current_aggregate_tolerance']['reason'], 'unsupported_or_missing_source')
            self.assertEqual(result['historical_native_decision']['rule_results'], held['historical_native_decision']['rule_results'])
            self.assertEqual(result['legal_result'], held['legal_result'])
            self.assertEqual(result['revision_and_cure_evidence'], held['revision_and_cure_evidence'])

    def test_missing_and_no_tolerance_evidence_have_distinct_holds(self):
        from compliance_mcp.trid import current
        key = 'trid.estimated_charges.aggregate_tolerance'
        original = current.select_setting_with_continuity
        def missing(root, setting, day):
            return None if setting == key else original(root, setting, day)
        with patch.object(current, 'select_setting_with_continuity', side_effect=missing):
            held = current.review_trid_current(self.fixture())
        self.assertEqual(held['current_aggregate_tolerance']['reason'], 'unsupported_or_missing_source')
        empty = current.review_trid_current(self.fixture(charges=[]))
        self.assertEqual(empty['current_aggregate_tolerance']['reason'], 'no_applicable_tolerance_evidence')
