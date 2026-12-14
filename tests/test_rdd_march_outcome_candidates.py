"""Exact permitted structural outcomes in the March native rule guard."""
import ast
from collections import Counter
import copy
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_common import review
from scripts.check_rdd_coverage import digest
import test_review_engine

OUTCOMES = {
    'satisfied': '12c8d9a626a464ee8d333b31f272981b31acfc3d10f62a13c2c0e3a0f9454bcf',
    'review_required': '3645bfd4f4cd7e2d4785cb97d897ed012cc4a50e14064bc72b8f51ecd9384086',
    'not_eligible': '408b8f6c6997e23deb632546ea38994a09c5b7866714f019ccd9c77230447c02',
    'does_not_apply': '8f79d6b6f30dac42630a8f0c4a466142d3f252e381b87a9567baeccee331abd0',
    'not_satisfied': 'bf075af72ab2a5a265808e6e54ce288a65a743077cb8c75a55ffa0821916b165',
    'unable_to_determine': 'd025509ae5a9cbfe346dc6472666b476721c20cda1e6c67554a301361bf1a47e',
    'eligible': 'd7b174bbe1c0b4b56f9cc51c07bd83ddf2bd856430e7c0a43a23088869628bd3',
    'applies': 'f04fba74c9ac7f0ac2aa5f8afc57815fb83dee1c1baf3b67e7832584fd50a33d',
}


class MarchOutcomeCandidates(unittest.TestCase):
    def test_exact_outcome_set_occurrences(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        all_literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_march_diagnostic')
        assignment = next(n for n in function.body if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == 'outcomes' for t in n.targets))
        allowed = Counter(digest(n.value) for n in ast.walk(assignment.value) if isinstance(n, ast.Constant))
        for name, identity in OUTCOMES.items():
            with self.subTest(name=name):
                self.assertEqual(digest(name), identity)
                self.assertEqual(all_literals[identity], 1)
                self.assertEqual(allowed[identity], 1)

    def test_each_structural_outcome_and_changed_missing_values(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        case = copy.deepcopy(next(v['complete']['case'] for v in fixture.fixture.cases if v['domain'] == 'brr'))
        decision = review._march_diagnostic('brr', case, request)
        for outcome in (*OUTCOMES, 'invalid-outcome', None):
            changed = copy.deepcopy(decision)
            if outcome is None: del changed['rule_results'][0]['outcome']
            else: changed['rule_results'][0]['outcome'] = outcome
            with self.subTest(outcome=outcome), patch('compliance_mcp.brr.evaluate_brr', return_value=changed):
                if outcome in OUTCOMES:
                    self.assertEqual(review._march_diagnostic('brr', case, request)['rule_results'][0]['outcome'], outcome)
                else:
                    with self.assertRaisesRegex(review.DispatchError, 'malformed native rule'):
                        review._march_diagnostic('brr', case, request)
