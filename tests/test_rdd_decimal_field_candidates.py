"""Exact decimal field and HMDA routing identities with native probes."""
import ast
from collections import Counter
from decimal import Decimal
from pathlib import Path
import unittest
from compliance_common import review
from scripts.check_rdd_coverage import digest
import test_rdd_march_candidates
import test_review_engine

EXPECTED = {
    '1b63b80f75871e6242bf15e98b6ba376ed3c544e821bd010e3c988c5c2cc67be': 1,
    '230e6bec5ff8a73c236c9f17d2607e3d7479917c80c9afe48e3bd3444c88c058': 2,
    '2d4f365c413be4f21e708a730fe292120ce575075ded7147040509d127df5458': 2,
    'e66609173abdf87b65f55a81cec668b1aaecc7398645bc0222d1d15269e5341f': 3,
}


class DecimalFieldCandidates(unittest.TestCase):
    def test_exact_literal_counts(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity): self.assertEqual(counts[identity], count)

    def test_exact_decimal_paths_domains_and_missing_values(self):
        self.assertIn('hmda', review._MARCH_DIAGNOSTIC_ROUTES)
        self.assertFalse(review._has_decimal({}, domain='hmda'))
        for field in ('apr', 'apor', 'reported_rate_spread'):
            value = {field: Decimal('1.26000001')}
            with self.subTest(field=field):
                self.assertFalse(review._has_decimal(value, domain='hmda'))
                self.assertTrue(review._has_decimal(value, domain='brr'))
                self.assertTrue(review._has_decimal({field: [value[field]]}, domain='hmda'))
        for field in ('apr', 'apor'):
            self.assertFalse(review._unproved_decimal({field: Decimal('1.25')}))
            self.assertTrue(review._unproved_decimal({field + '/x': Decimal('1.25')}))

    def test_apor_scope_and_native_hmda_precision(self):
        apor = test_rdd_march_candidates.MarchCandidateTests()
        apor.setUp()
        apor.test_complete_consistent_evidence_and_scope()
        hmda = test_review_engine.EngineTests()
        hmda.setUpClass()
        hmda.test_hmda_spread_retains_exact_fractional_values()
