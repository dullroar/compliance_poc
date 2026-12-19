"""Exact resale decimal path identities, version/stage and fail-closed behavior."""
import ast
from collections import Counter
from decimal import Decimal
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from scripts.check_rdd_coverage import digest
from tests import test_rdd_hpml_resale_cents

COMPARISON = 'e77a9f33fc5b7aa88e6d53d2165d42d8e0068191393916d3534b00a028fc5d38'
LITERALS = {
    '91324d45a444f1657f4d7e3ace4034383de47defcc7e3adf4d845f469abc3a66': 1,
    'bb81798ce404dee7418bd8672957468368b48a92755d4008a58e13183290f4e8': 1,
}


class HPMLResalePathCandidates(unittest.TestCase):
    def test_exact_resale_path_and_comparison_identities(self):
        tree = ast.parse(Path(review.__file__).read_text())
        comparisons = Counter(digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree)
                              if isinstance(n, ast.Compare))
        literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        self.assertEqual(comparisons[COMPARISON], 1)
        self.assertEqual({key: literals[key] for key in LITERALS}, LITERALS)

    def test_only_named_resale_price_leaves_accept_cents(self):
        seller, buyer = ('seller_acquisition_price', 'consumer_agreement_price')
        for field in (seller, buyer):
            with self.subTest(field=field):
                self.assertFalse(review._unproved_decimal({'second_appraisal': {field: Decimal('1.01')}}))
                self.assertTrue(review._unproved_decimal({'second_appraisal': {field: Decimal('1.001')}}))
                for changed in ({field: Decimal('1.01')},
                                {'second_appraisal': {field + '/extra': Decimal('1.01')}},
                                {'second_appraisal': {field: [Decimal('1.01')]}},
                                {'other': {field: Decimal('1.01')}}):
                    self.assertTrue(review._unproved_decimal(changed))
        self.assertTrue(review._unproved_decimal({'second_appraisal': {'unproved': Decimal('1.01')}}))

    def test_real_dispatch_current_rate_source_at_both_stages(self):
        fixture = test_rdd_hpml_resale_cents.HPMLResaleCents()
        fixture.setUpClass()
        original = fixture.fixture.request
        available = wire.verify_release(wire.ROOT)['contract_version']
        versions = ('1.1', '1.3') if available == '1.3' else ('1.1',)
        for version in versions:
            for stage in ('decision', 'booked'):
                def scoped(**changes):
                    request = original(**changes)
                    request.update(version=version, stage=stage)
                    return request
                with self.subTest(version=version, stage=stage), patch.object(fixture.fixture, 'request', side_effect=scoped):
                    equal = fixture._dispatch('2026-09-01', Decimal('200000.10'), Decimal('220000.1100'))
                    self.assertEqual(equal['state'], 'evaluated')
                    rules = {r['rule_id']: r['outcome'] for r in equal['decision']['rule_results']}
                    self.assertEqual(rules['HPML-APPRAISAL-SECOND'], 'does_not_apply')
                    over = fixture._dispatch('2026-09-01', Decimal('200000.10'), Decimal('220000.12'))
                    rules = {r['rule_id']: r['outcome'] for r in over['decision']['rule_results']}
                    self.assertEqual(rules['HPML-APPRAISAL-SECOND'], 'unable_to_determine')
                    for paid, price in ((Decimal('200000.101'), Decimal('220000.11')),
                                        (Decimal('200000.10'), Decimal('220000.111'))):
                        held = fixture._dispatch('2026-09-01', paid, price)
                        self.assertEqual((held['state'], held['reason']), ('unavailable', 'fractional_path_unproved'))
                def unproved(**changes):
                    request = scoped(**{**changes, 'applicable_conforming_limit': Decimal('832750.01')})
                    return request
                with self.subTest(version=version, stage=stage, path='unproved_limit'), patch.object(
                        fixture.fixture, 'request', side_effect=unproved):
                    held = fixture._dispatch('2026-09-01', Decimal('200000.10'), Decimal('220000.11'))
                    self.assertEqual((held['state'], held['reason']), ('unavailable', 'fractional_path_unproved'))
