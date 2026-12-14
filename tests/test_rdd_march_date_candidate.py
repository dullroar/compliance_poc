"""Exact March diagnostic date guard at both half-open boundaries."""
import ast
import copy
from pathlib import Path
import unittest
from compliance_common import review
from scripts.check_rdd_coverage import digest
import test_review_engine

DOMAIN_GUARD = '43ce43b844a5d70b7b409764ecf48ede185b11757fb89dc1153dfca1bb83bceb'
STAGE_GUARD = '327ed969193e9390151b4413e0ef1f75408c5ad6b5935941eaffefa374bf4e7e'
GUARD = '0ee5a2e6ae29048f37c9547727596fd44b2ce53509b7aa970400b016738d2eda'


class MarchDateCandidate(unittest.TestCase):
    def test_exact_guard(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare)]
        self.assertEqual(found.count(GUARD), 1)
        self.assertEqual(found.count(STAGE_GUARD), 1)
        self.assertEqual(found.count(DOMAIN_GUARD), 1)

    def test_half_open_dates_and_stage(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        request = fixture.request()
        case = copy.deepcopy(next(v['complete']['case'] for v in fixture.fixture.cases if v['domain'] == 'brr'))
        for day, accepted in (('2027-02-28', False), ('2027-03-01', True),
                              ('2027-03-31', True), ('2027-04-01', False)):
            changed = dict(request, as_of=day + 'T12:00:00Z')
            with self.subTest(day=day):
                if accepted:
                    self.assertEqual(review._march_diagnostic('brr', case, changed)['evaluator']['name'], 'brr')
                else:
                    with self.assertRaisesRegex(review.DispatchError, 'outside booked March'):
                        review._march_diagnostic('brr', case, changed)
        with self.assertRaisesRegex(review.DispatchError, 'outside booked March'):
            review._march_diagnostic('brr', case, dict(request, stage='application'))

    def test_decision_stage_scope(self):
        fixture = test_review_engine.EngineTests()
        fixture.setUpClass()
        fixture.test_decision_stage_allows_brr_and_ecoa_only()
