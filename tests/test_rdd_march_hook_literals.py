"""Exact March hook, chronology and native rule-result literals."""
import ast
from collections import Counter
import copy
from decimal import Decimal
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from scripts.check_rdd_coverage import digest
from tests import test_review_engine
import test_march_rule_validation
import test_rdd_march_date_candidate
import test_rdd_march_identity_candidate
import test_rdd_march_candidates

EXPECTED = {
    '035c20c3724fdedde5e4e1af8a5df05b3b6d0d39a7ed3a7fd8f2d088e59a7594': 1,  # '_march_fixture'
    '2c94fe5e03b8475637629e6b7489b9e973be69e4da88a9befed92b404ff5f6fe': 2,  # '2027-04-01'
    '458ac3d74e92bb9975eae8fef3bafc2e6385101104422046fda16c9c82502f6c': 3,  # 'booked'
    '4a44dc15364204a80fe80e9039455cc1608281820fe2b24f1e5233ade6af1dd5': 1,  # 10
    '5371385ba4a0066688dc9330c5f45221a17a73db4a43e36896acfd4fa0e354a5': 1,  # 'compliance_mcp.'
    '5e97912a6511ce3d6017a574c11ee7020823e3bebad9d0e5055fe5a59d365333': 4,  # 'rule_id'
    '5f681f0913a840653a7869bf680de91aa9e5a38b9c13a463b433a761f2a5b881': 1,  # 'fractional path unproved'
    '6b1dada8e7136a66f1212986e223ef716b09d5b95161cb19561127a5aab123e0': 1,  # 'diagnostic outside booked March fixture'
    '8397acf69af03696cd662f21ef683ad2b9cc50f5a47bb08b3352e95fdd7ef053': 1,  # 'native rules unavailable'
    '83c91dca063f90675a922f6d6206d297e36bd3a936de4a2d4f0362afe634bda1': 1,  # 'rule_results'
    '8f9c29754daa8802b1c373aaa5368709eae09424cd56d34cce82a8562ac5904b': 1,  # 'malformed native rule'
    '9247681c6fbeb5ec4ab01209f3f8a82d4f60a16efc984aba3148d1e29bd1691a': 2,  # 'ecoa'
    '92a3f522c89ee24b0e2812a44bc2279a525bbf70c6dd745cd014d74c97e840c2': 1,  # 'outcome'
    '92e590c9eefab28e8a6cce5254660e360ce1c859d96536250263c11dad8425c5': 2,  # 'basis'
    'adf8bd7c0fc1d2e8e86605d7fa7c850b27afeb8e1d464fed3d26037058f40736': 2,  # 'brr'
    'afae44193e2453ed8000b36bddf611e7bc353eaf514606743c51185c02a6cbf4': 1,  # 'as_of'
    'de696bbee079b9f147ac02562b9c456ede7d445110c388859ca94c363fdd9fbb': 1,  # 'evaluate_'
    'e9fc3ec7f363f375ca69d26f0d826d701b2af9e6519a2f984a45b58402bf0ca9': 2,  # '2027-03-01'
    'f0122973a228dfee0c0ed515bca6edf26ad455cec6072117bbb1f7063187be7e': 2,  # 'stage'
    'f41b76a4ee1a1e8b75e1f64d7c19f4ae1210bf1a9fd61b77f958b8328bd63f50': 1,  # 'native identity mismatch'
}

class MarchHookLiterals(unittest.TestCase):
    def test_exact_literal_counts(self):
        tree = ast.parse(Path(review.__file__).read_text())
        values = Counter(digest(node.value) for node in ast.walk(tree) if isinstance(node, ast.Constant))
        self.assertEqual({key: values[key] for key in EXPECTED}, EXPECTED)

    def test_named_hook_preferred_and_fallback_retained(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        case = copy.deepcopy(next(v["complete"]["case"] for v in fixture.fixture.cases if v["domain"] == "brr"))
        valid = review._march_diagnostic("brr", case, request)
        with patch("compliance_mcp.brr.evaluate_brr_march_fixture", return_value=valid, create=True) as hook, \
                patch("compliance_mcp.brr.evaluate_brr", side_effect=AssertionError("wrong fallback")) as fallback:
            self.assertEqual(review._march_diagnostic("brr", case, request), valid)
            hook.assert_called_once_with(case, request)
            fallback.assert_not_called()
        with patch("compliance_mcp.brr.evaluate_brr_march_fixture", None, create=True), \
                patch("compliance_mcp.brr.evaluate_brr", return_value=valid) as fallback:
            self.assertEqual(review._march_diagnostic("brr", case, request), valid)
            fallback.assert_called_once_with(case)

    def test_opt_in_11_and_fail_closed_hook_failure(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        request["version"] = "1.1"
        request["input_digest"] = wire.input_digest(request)
        plain = review.dispatch(wire.canonical(request))
        self.assertEqual(next(r for r in plain["domains"] if r["domain"] == "brr")["reason"], "current_route_unproved")
        with patch("compliance_mcp.brr.evaluate_brr_march_fixture", side_effect=ValueError("private text"), create=True):
            result = review.dispatch(wire.canonical(request), march_fixture=True)
        brr = next(r for r in result["domains"] if r["domain"] == "brr")
        self.assertEqual(brr, {"domain": "brr", "state": "unavailable", "reason": "native_evaluation_failed"})
        self.assertNotIn("private text", repr(result))
        changed = copy.deepcopy(request)
        entry = next(item for item in changed["cases"] if item["domain"] == "brr")
        entry["case"]["requested_amount"] = Decimal("100.01")
        changed["input_digest"] = wire.input_digest(changed)
        result = review.dispatch(wire.canonical(changed), march_fixture=True)
        brr = next(row for row in result["domains"] if row["domain"] == "brr")
        self.assertEqual((brr["state"], brr["reason"]), ("unavailable", "fractional_path_unproved"))
        with self.assertRaisesRegex(review.DispatchError, "fractional path unproved"):
            review._march_diagnostic("brr", entry["case"], changed)

    def test_dated_stages_identity_and_registered_rules(self):
        date_test = test_rdd_march_date_candidate.MarchDateCandidate()
        date_test.test_half_open_dates_and_stage()
        date_test.test_decision_stage_scope()
        projected = test_rdd_march_candidates.MarchCandidateTests()
        projected.setUp()
        projected.test_march_window_is_half_open()
        projected.test_booked_stage_and_fixture_opt_in()
        identity = test_rdd_march_identity_candidate.MarchIdentityCandidate()
        identity.test_matching_changed_and_missing_evaluator_identity()
        identity.test_matching_changed_and_missing_pack_identity()
        shape = test_march_rule_validation.MarchRuleValidationTests()
        shape.setUpClass()
        shape.test_complete_and_malformed_native_results()
