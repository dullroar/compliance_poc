"""Exercise the isolated synthetic March numeric proof against a pinned release."""
import os
import unittest
from datetime import date, timedelta

from compliance_mcp.march_diagnostic import evaluate, load_scenario


class MarchDiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = os.environ.get('RDD_MARCH_BUNDLE')
        revision = os.environ.get('RDD_MARCH_REVISION')
        digest = os.environ.get('RDD_MARCH_LOCK_SHA256')
        if not all((bundle, revision, digest)):
            raise unittest.SkipTest('independent March bundle and pins are required')
        cls.bundle, cls.revision, cls.digest = bundle, revision, digest
        cls.scenario = load_scenario(bundle, expected_revision=revision, expected_lock_sha256=digest)

    def test_trust_pin_and_source_binding(self):
        with self.assertRaises(ValueError):
            load_scenario(self.bundle, expected_revision=self.revision, expected_lock_sha256='0' * 64)
        rows = self.scenario['values']
        self.assertEqual([rows[k]['value'] for k in rows], ['180', '30', '15'])
        self.assertEqual(rows['brr.secondary_market.designation_period']['source_end'], '2026-12-11')
        self.assertEqual(rows['ecoa.action_notice_timing']['source_end'], '2026-10-08')

    def test_normal_changed_and_missing_facts(self):
        case = dict(review_date='2027-03-31', coverage=True, loan_closed=True, designated_when_made=True,
                    designation_date='2027-03-01', closing_date='2027-03-01', sold=False,
                    application_date='2027-02-28', notice_date='2027-03-30', base='1000000', exposure='150000')
        normal = evaluate(self.scenario, **case)
        self.assertEqual((normal['status'], normal['brr_designation_effect'], normal['ecoa_timing'], normal['llim_limit']),
                         ('synthetic_assumption', 'excluded', 'satisfied', 'satisfied'))
        changed = evaluate(self.scenario, **{**case, 'notice_date': '2027-03-31', 'exposure': '150001'})
        self.assertEqual((changed['ecoa_timing'], changed['llim_limit']), ('not_satisfied', 'not_satisfied'))
        missing = evaluate(self.scenario, review_date='2027-03-31')
        self.assertEqual((missing['brr_designation_effect'], missing['ecoa_timing'], missing['llim_limit']),
                         ('unable_to_determine',) * 3)

    def test_designation_boundary_and_scope(self):
        review = date(2027, 3, 31)
        def result(elapsed):
            prior = (review - timedelta(days=elapsed)).isoformat()
            return evaluate(self.scenario, review_date=review.isoformat(), coverage=True, loan_closed=True, designated_when_made=True,
                            designation_date=prior, closing_date=prior, sold=False)['brr_designation_effect']
        self.assertEqual([result(n) for n in (0, 178, 179, 180, 181)],
                         ['excluded', 'excluded', 'excluded', 'not_excluded', 'not_excluded'])
        with self.assertRaises(ValueError):
            evaluate(self.scenario, review_date='2027-04-01')

    def test_sale_evidence_and_coverage_are_required(self):
        case = dict(review_date='2027-03-31', coverage=True, loan_closed=True, designated_when_made=True,
                    designation_date='2026-09-01', closing_date='2026-09-01')
        def effect(**facts):
            return evaluate(self.scenario, **{**case, **facts})['brr_designation_effect']
        self.assertEqual(effect(sold=False), 'not_excluded')
        self.assertEqual(effect(sold=True, sale_date='2027-03-30'), 'excluded')
        for facts in ({'sold': True}, {'sold': False, 'sale_date': '2027-03-30'},
                      {'sold': True, 'sale_date': '2027-04-01'},
                      {'sold': True, 'sale_date': '2026-08-31'},
                      {'sold': False, 'coverage': None}, {'sold': False, 'designated_when_made': None}):
            self.assertEqual(effect(**facts), 'unable_to_determine')


if __name__ == '__main__':
    unittest.main()
