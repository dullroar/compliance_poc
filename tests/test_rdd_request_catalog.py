"""Request-local authenticated catalog reuse and release bookends."""
from concurrent.futures import ThreadPoolExecutor
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from test_review_engine import EngineTests


class RequestCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        EngineTests.setUpClass()
        cls.fixture = EngineTests()

    def test_catalog_is_loaded_once_per_request_and_not_shared(self):
        raw = wire.canonical(self.fixture.request())
        with patch.object(wire, '_catalog', wraps=wire._catalog) as load:
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _: review.dispatch(raw, march_fixture=True), range(2)))
        self.assertEqual(load.call_count, 2)
        for result in results:
            for domain in ('brr', 'trid', 'ecoa'):
                self.assertEqual(next(r for r in result['domains'] if r['domain'] == domain)['state'], 'evaluated')

    def test_changed_verified_release_is_rejected_at_bookend(self):
        raw = wire.canonical(self.fixture.request())
        verify = wire.verify_release
        calls = []

        def changed(*args, **kwargs):
            lock = verify(*args, **kwargs)
            calls.append(lock)
            if len(calls) == 3:
                return dict(lock, manifest_sha256='0' * 64)
            return lock

        with patch.object(wire, 'verify_release', side_effect=changed):
            with self.assertRaisesRegex(review.DispatchError, 'release changed during dispatch'):
                review.dispatch(raw, march_fixture=True)
        self.assertEqual(len(calls), 3)

    def test_unknown_native_rule_is_withheld_without_affecting_sibling(self):
        request = self.fixture.request()
        case = next(e['case'] for e in request['cases'] if e['domain'] == 'brr')
        decision = review._march_diagnostic('brr', case, request)
        decision['rule_results'][0]['rule_id'] = 'BRR-NOT-REGISTERED'
        with patch('compliance_mcp.brr.evaluate_brr', return_value=decision):
            rows = review.dispatch(wire.canonical(request), march_fixture=True)['domains']
        self.assertEqual(next(r for r in rows if r['domain'] == 'brr')['reason'], 'native_evaluation_failed')
        self.assertEqual(next(r for r in rows if r['domain'] == 'ecoa')['state'], 'evaluated')

    def test_direct_helper_still_authenticates_its_catalog(self):
        request = self.fixture.request()
        case = next(e['case'] for e in request['cases'] if e['domain'] == 'brr')
        with patch.object(wire, '_catalog', wraps=wire._catalog) as load:
            self.assertTrue(review._march_diagnostic('brr', case, request)['rule_results'])
        self.assertEqual(load.call_count, 1)
