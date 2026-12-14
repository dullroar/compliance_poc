"""The dispatch cases key is required before native evaluation."""
import ast
from collections import Counter
import copy
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_common import review, review_wire
from scripts.check_rdd_coverage import digest
import test_review_dispatch

IDENTITY = '2b469e2ae20c002467d350290cf13255d1a820d2482d6eb7fc8f359afac58c90'


class CaseRegistryCandidate(unittest.TestCase):
    def test_exact_key(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        self.assertEqual(Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))[IDENTITY], 1)

    def test_valid_missing_and_duplicate_cases(self):
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        request = fixture.request()
        self.assertEqual(len(fixture.run_request(request)['domains']), 18)
        for mode in ('missing', 'duplicate'):
            changed = copy.deepcopy(request)
            if mode == 'missing': del changed['cases']
            else: changed['cases'].append(copy.deepcopy(changed['cases'][0]))
            with self.subTest(mode=mode), patch('compliance_mcp.hpml.rules.evaluate_hpml_current') as native:
                with self.assertRaises(review_wire.ContractError):
                    review.dispatch(review_wire.canonical(changed))
                native.assert_not_called()
