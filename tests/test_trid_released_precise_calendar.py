"""Verify released legal holiday dates in the booked TRID evaluator."""

from datetime import date
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire
from compliance_common.pack import EvaluatorValidationError
from compliance_mcp.trid import evaluate_trid, evaluate_trid_march_fixture
from compliance_mcp.trid.precise_calendar import SETTING, released_calendar
from test_trid_evaluator import case, outcomes


class ReleasedPreciseCalendarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = review_wire.verify_release(review_wire.ROOT)["bundle_id"]

    def test_released_holiday_is_not_shifted_to_an_office_closure(self):
        precise, used = released_calendar(self.bundle)
        for day, expected in (
            (date(2026, 7, 3), True), (date(2026, 7, 4), False), (date(2026, 7, 5), False),
            (date(2027, 7, 3), True), (date(2027, 7, 4), False), (date(2027, 7, 5), True),
            (date(2028, 6, 19), False),
        ):
            with self.subTest(day=day):
                self.assertEqual(precise(day), expected)
        self.assertEqual(list(used.values()), ["trid-holidays-2026", "trid-holidays-2027", "trid-holidays-2028"])
        with self.assertRaisesRegex(EvaluatorValidationError, "calendar year unavailable"):
            precise(date(2029, 1, 1))

    def test_march_booked_native_timing_records_the_row_that_it_uses(self):
        loan = case(
            application_received_date="2027-03-01", consummation_date="2027-03-16",
            creditor_closed_dates=["2027-03-03"],
            loan_estimate={"delivery_date": "2027-03-05", "delivery_method": "in_person"},
            closing_disclosure={"delivery_date": "2027-03-12", "delivery_method": "in_person"},
        )
        request = {"stage": "booked", "as_of": "2027-03-17T13:00:00Z", "bundle_digest": self.bundle}
        diagnostic = review._march_diagnostic("trid", loan, request)
        self.assertIn(
            {"field": "trid.precise.legal_holidays", "value": ["trid-holidays-2027"], "source": self.bundle},
            diagnostic["facts_used"],
        )
        self.assertEqual(diagnostic["trid_evaluation"]["loan_estimate"]["three_day_deadline"], "2027-03-05")
        self.assertEqual(diagnostic["trid_evaluation"]["TRID-CD-3DAY_deadline"], "2027-03-12")
        baseline = evaluate_trid(loan)
        self.assertEqual(outcomes(diagnostic), outcomes(baseline))
        self.assertNotIn(SETTING, {fact["field"] for fact in baseline["facts_used"]})
        with self.assertRaisesRegex(EvaluatorValidationError, "calendar release mismatch"):
            review._march_diagnostic("trid", loan, dict(request, bundle_digest="other"))

    def test_cross_year_deadline_uses_both_rows_and_holds_without_a_year(self):
        loan = case(
            application_received_date="2026-12-21", consummation_date="2027-01-05",
            loan_estimate={"delivery_date": "2026-12-22", "delivery_method": "in_person"},
            closing_disclosure={"delivery_date": "2026-12-31", "delivery_method": "in_person"},
        )
        decision = evaluate_trid_march_fixture(loan, {"bundle_digest": self.bundle})
        self.assertEqual(decision["trid_evaluation"]["TRID-CD-3DAY_deadline"], "2026-12-31")
        self.assertIn(
            {"field": SETTING, "value": ["trid-holidays-2026", "trid-holidays-2027"], "source": self.bundle},
            decision["facts_used"],
        )
        with patch("compliance_mcp.trid.precise_calendar.verify_release", side_effect=ValueError("tampered")):
            with self.assertRaisesRegex(ValueError, "tampered"):
                evaluate_trid_march_fixture(loan, {"bundle_digest": self.bundle})
        later = dict(
            loan, application_received_date="2028-12-21", consummation_date="2029-01-05",
            loan_estimate={"delivery_date": "2028-12-22", "delivery_method": "in_person"},
            closing_disclosure={"delivery_date": "2028-12-31", "delivery_method": "in_person"},
        )
        with self.assertRaisesRegex(EvaluatorValidationError, "calendar year unavailable"):
            evaluate_trid_march_fixture(later, {"bundle_digest": self.bundle})

    def test_authorized_date_change_reaches_the_native_wait(self):
        loan = case(
            application_received_date="2026-12-21", consummation_date="2027-01-05",
            closing_disclosure={"delivery_date": "2027-01-01", "delivery_method": "in_person"},
        )
        self.assertEqual(outcomes(evaluate_trid(loan))["TRID-CD-3DAY"], "not_satisfied")
        read = Path.read_bytes

        def changed_files(path):
            raw = read(path)
            if path.name not in {"lending.json", "compliance.json"}:
                return raw
            data = json.loads(raw)
            setting = next(item for item in data["settings"] if item["key"] == SETTING)
            annual = next(row for row in setting["rows"] if row["id"] == "trid-holidays-2027")
            annual["value"].remove("2027-01-01")
            return json.dumps(data).encode()

        with patch("compliance_mcp.trid.precise_calendar.verify_release", return_value={"bundle_id": "test-release"}):
            with patch.object(Path, "read_bytes", changed_files):
                released = evaluate_trid_march_fixture(loan, {"bundle_digest": "test-release"})
        self.assertEqual(released["trid_evaluation"]["TRID-CD-3DAY_deadline"], "2027-01-01")
        self.assertEqual(outcomes(released)["TRID-CD-3DAY"], "satisfied")
