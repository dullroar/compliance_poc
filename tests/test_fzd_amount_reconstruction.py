"""Source-bounded amount arithmetic, without asserting native legal conclusions."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import unittest

from compliance_mcp.fzd.amounts import reconstruct_amount


def example():
    return {"transaction_type": "make", "transaction_date": "2024-05-01", "loan_balance": 200000,
        "collateral": {"structure": "building", "personal_property": True},
        "determination": {"completed": True, "standard_form_used": True, "date": "2024-04-01"},
        "sfha": {"in_sfha": True, "flood_insurance_available": True},
        "insurance": {"type": "nfip", "in_force": True, "effective_date": "2024-04-01", "expiration_date": "2025-04-01",
            "coverage_amount": 150000, "max_available_coverage": 150000,
            "personal_property_coverage_amount": 50000, "personal_property_max_available_coverage": 100000}}


class AmountTests(unittest.TestCase):
    def test_fca_example_and_cent_shortfall(self):
        value = example()
        self.assertEqual(reconstruct_amount(value)["state"], "amount_met")
        value["insurance"]["personal_property_coverage_amount"] = Decimal("49999.99")
        self.assertEqual(reconstruct_amount(value)["state"], "amount_shortfall")

    def test_absent_or_unproved_facts_do_not_establish_coverage(self):
        for group, key in (("insurance", "type"), ("insurance", "in_force"), ("insurance", "coverage_amount"),
                           ("insurance", "personal_property_coverage_amount"), ("sfha", "flood_insurance_available"),
                           ("collateral", "personal_property"), ("determination", "completed")):
            value = example()
            del value[group][key]
            with self.subTest(key=key): self.assertEqual(reconstruct_amount(value)["state"], "held")
        old = example(); old["transaction_date"] = "2018-01-01"
        self.assertEqual(reconstruct_amount(old)["state"], "held")
        for changed in ({"type": "private_compliant"}, {"in_force": False}, {"expiration_date": "2024-04-30"},
                        {"coverage_amount": 200000}, {"personal_property_coverage_amount": 0}):
            value = example(); value["insurance"].update(changed)
            with self.subTest(changed=changed): self.assertEqual(reconstruct_amount(value)["state"], "held")

    def test_los_observed_allocations_only_are_held(self):
        value = example()
        value["insurance"] = {"coverage_amount": 250000, "personal_property_coverage_amount": 50000,
                              "personal_property_max_available_coverage": 80000}
        value.pop("loan_balance")
        del value["sfha"]["flood_insurance_available"]
        for contents in (50000, 60000, None):
            candidate = deepcopy(value)
            if contents is None:
                candidate["insurance"].pop("personal_property_coverage_amount")
            else:
                candidate["insurance"]["personal_property_coverage_amount"] = contents
            result = reconstruct_amount(candidate)
            self.assertEqual(result["state"], "held")
            self.assertIn("loan_balance", result["unproved"])
            self.assertIn("insurance.max_available_coverage", result["unproved"])

    def test_offline_cli(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run([sys.executable, "scripts/fzd_amount_reconstruction.py"], cwd=root,
                                input=json.dumps(example()), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["state"], "amount_met")
