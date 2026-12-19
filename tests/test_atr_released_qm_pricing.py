"""Verify dated General QM amounts through both existing native calculations."""

from datetime import date
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire
from compliance_common.pack import EvaluatorValidationError
from compliance_mcp.atr import qm_pricing


class ReleasedQMPricingTests(unittest.TestCase):
    def setUp(self):
        self.case = {
            "case_id": "recorded-amount-test", "review_date": "2027-03-08",
            "consummation_date": "2027-03-05", "loan_amount": 143215,
            "total_loan_amount": 140000, "total_points_and_fees": 4200,
            "qm_designation": "general", "rate_can_change_in_first_five_years": False,
            "apr": Decimal("8.25"), "apor": Decimal("6"), "lien_position": "first",
        }

    def _outcomes(self, **changes):
        result = qm_pricing.evaluate_released_pricing(dict(self.case, **changes))
        return {row["rule_id"]: row["outcome"] for row in result["rule_results"]}

    def test_date_selects_the_released_annual_thresholds(self):
        earlier = qm_pricing.released_thresholds(date(2026, 12, 31))
        later = qm_pricing.released_thresholds(date(2027, 1, 1))
        self.assertEqual(earlier["rate_spread"]["high_tier_loan_amount"], 137958)
        self.assertEqual(later["rate_spread"]["high_tier_loan_amount"], 143215)
        self.assertEqual(later["points_and_fees"]["middle_dollar_limit"], 4296)
        self.assertEqual(later["rows"]["atr.qm.annual_amounts"], "atr-qm-2027")
        self.assertIsNone(qm_pricing.released_thresholds(date(2028, 1, 1)))
        self.assertIsNone(qm_pricing.evaluate_released_pricing(dict(self.case, consummation_date="2027-03-09")))

    def test_equality_has_different_effects_for_fees_and_spread(self):
        equal = self._outcomes()
        self.assertEqual(equal, {"ATR-QM-POINTS-FEES": "satisfied", "ATR-QM-PRICE": "not_satisfied"})
        changed = self._outcomes(total_points_and_fees=Decimal("4200.01"), apr=Decimal("8.249"))
        self.assertEqual(changed, {"ATR-QM-POINTS-FEES": "not_satisfied", "ATR-QM-PRICE": "satisfied"})

    def test_manufactured_property_and_apr_ambiguity_remain_visible(self):
        data = dict(loan_amount=100000, apr=Decimal("9.5"))
        self.assertEqual(self._outcomes(**data)["ATR-QM-PRICE"], "unable_to_determine")
        self.assertEqual(self._outcomes(**data, manufactured_home=False)["ATR-QM-PRICE"], "not_satisfied")
        self.assertEqual(self._outcomes(**data, manufactured_home=True)["ATR-QM-PRICE"], "satisfied")
        self.assertEqual(self._outcomes(rate_can_change_in_first_five_years=True)["ATR-QM-PRICE"], "unable_to_determine")

    def test_booked_diagnostic_uses_the_released_amounts(self):
        case = dict(
            self.case, apr=8, apor=6, primary_purpose="consumer", borrower_is_natural_person=True,
            secured_by_dwelling=True, is_home_equity_line_of_credit=False, security_is_timeshare_interest=False,
            repayment_exemption="none",
        )
        lock = review_wire.verify_release(review_wire.ROOT)
        request = {"stage": "booked", "as_of": "2027-03-08T13:00:00Z", "bundle_digest": lock["bundle_id"]}
        decision = review._march_diagnostic("atr", case, request)
        self.assertEqual(decision["threshold_record"]["rows"]["atr.qm.annual_amounts"], "atr-qm-2027")
        self.assertEqual(decision["final_classification"], "Covered")
        outcomes = {row["rule_id"]: row["outcome"] for row in decision["rule_results"]}
        self.assertEqual(outcomes["ATR-QM-PRICE"], "satisfied")
        self.assertEqual(outcomes["ATR-QM-POINTS-FEES"], "satisfied")
        with self.assertRaisesRegex(EvaluatorValidationError, "native QM release mismatch"):
            review._march_diagnostic("atr", case, dict(request, bundle_digest="ref-wrong-release"))
        with patch.object(qm_pricing, "released_thresholds", return_value=None):
            held = review._march_diagnostic("atr", case, request)
        self.assertIsNone(held["threshold_record"])
        outcomes = {row["rule_id"]: row["outcome"] for row in held["rule_results"]}
        self.assertEqual(outcomes["ATR-QM-PRICE"], "unable_to_determine")
        self.assertEqual(outcomes["ATR-QM-POINTS-FEES"], "unable_to_determine")

    def test_changed_annual_amount_applies_in_the_validated_tier(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            sources = {
                "registry": qm_pricing.REPO_ROOT / "suite_data/config/lending.json",
                "projection": qm_pricing.REPO_ROOT / "suite_data/projections/compliance.json",
            }
            for source in sources.values():
                data = json.loads(source.read_bytes())
                item = next(row for row in data["settings"] if row["key"] == "atr.qm.annual_amounts")
                item["rows"][-1]["value"]["high"] = "145000"
                target = root / source.relative_to(qm_pricing.REPO_ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(data))
            with patch.object(qm_pricing, "REPO_ROOT", root), patch.object(
                qm_pricing, "verify_release", return_value={"bundle_id": "synthetic-mutation"}
            ):
                self.assertEqual(self._outcomes(manufactured_home=False)["ATR-QM-PRICE"], "satisfied")
                projected = root / "suite_data/projections/compliance.json"
                data = json.loads(projected.read_text())
                data["settings"] = [row for row in data["settings"] if row["key"] != "atr.qm.points_fees_tiers"]
                projected.write_text(json.dumps(data))
                self.assertIsNone(qm_pricing.evaluate_released_pricing(self.case))

    def test_unimplemented_rate_and_fee_tier_changes_hold(self):
        root = qm_pricing.REPO_ROOT
        registry = root / "suite_data/config/lending.json"
        projection = root / "suite_data/projections/compliance.json"
        read = Path.read_bytes
        for key, field, value in (
            ("atr.qm.points_fees_tiers", "limit", "4"),
            ("atr.qm.rate_spread_tiers", "threshold_percentage_points", "2.5"),
        ):
            altered = {}
            for source in (registry, projection):
                data = json.loads(source.read_bytes())
                row = next(setting for setting in data["settings"] if setting["key"] == key)["rows"][0]
                row["value"][0][field] = value
                altered[source] = json.dumps(data).encode()
            with self.subTest(key=key), patch.object(
                qm_pricing, "verify_release", return_value={"bundle_id": "synthetic-mutation"}
            ), patch.object(Path, "read_bytes", lambda path: altered[path] if path in altered else read(path)):
                self.assertIsNone(qm_pricing.evaluate_released_pricing(self.case))
