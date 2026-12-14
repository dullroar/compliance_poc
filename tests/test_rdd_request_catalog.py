"""Request-local authenticated catalog reuse and release bookends."""
import ast
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from test_review_engine import EngineTests
from scripts.check_rdd_coverage import digest


class RequestCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        EngineTests.setUpClass()
        cls.fixture = EngineTests()

    def test_exact_guard_candidates(self):
        tree = ast.parse(Path(review.__file__).read_text())
        counts = Counter(digest(ast.dump(n, include_attributes=False)) for n in ast.walk(tree) if isinstance(n, ast.Compare))
        expected = ['478aa004179ed865110545551322e58d9f17ebb2a0c30e76241c83426c75b93d', 'f2b7782598b882d52adbd77159f2ab68f72d3ff16c20e24e4ce5e12269b60cf8', '4a852411d2d8dd148ecbfc9ca380bd4b3dd571fbf76f8085a6d597620990e3ed', 'f9ff5df62c8043e464729b02217bd3ff54df02fdea6cce86910ca87d7526b223', '8de119f6d2e1a46ea26b7aabe21e5ae762161daf62b6e298594d1077b2157a9d', 'a78d080fbe15118c76a7ea14f6e8a688e4e37581faccd529a6eb5e1318920f6e', '8db03ff2e91188c119391eb00f51a7344f79522909b63a7368091d87b654a51c', 'dc66648116324bf4c8057293c7f5a8177b87c12a1317ec346755dac7085b742d']
        for identity in expected:
            with self.subTest(identity=identity):
                self.assertEqual(counts[identity], 1)

    def test_exact_catalog_error_literals(self):
        tree = ast.parse(Path(review.__file__).read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        expected = {'13f8b2b97a7d871dd5e692b03e6b4cb88debd0cbc50a0176d27d88ef4ab2c059': 3, '60c68e00ddd44a81a67db5a7ae5492034909788543a9befffe2fc99cabc1ff1e': 1}
        for identity, count in expected.items():
            with self.subTest(identity=identity):
                self.assertEqual(counts[identity], count)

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

    def test_bundle_and_config_mismatch_at_load_or_bookend(self):
        raw = wire.canonical(self.fixture.request())
        verify = wire.verify_release
        for position in (2, 3):
            for field in ('bundle_id', 'config_sha256'):
                with self.subTest(position=position, field=field):
                    calls = []
                    def changed(*args, **kwargs):
                        lock = verify(*args, **kwargs)
                        calls.append(lock)
                        return dict(lock, **{field: '0' * 64}) if len(calls) == position else lock
                    with patch.object(wire, 'verify_release', side_effect=changed), \
                         patch.object(wire, '_catalog', wraps=wire._catalog) as load:
                        if position == 3:
                            with self.assertRaisesRegex(review.DispatchError, 'release changed during dispatch'):
                                review.dispatch(raw, march_fixture=True)
                        else:
                            rows = review.dispatch(raw, march_fixture=True)['domains']
                            for domain in ('brr', 'trid', 'ecoa'):
                                self.assertEqual(next(r for r in rows if r['domain'] == domain)['reason'],
                                                 'native_evaluation_failed')
                    self.assertEqual(load.call_count, 0 if position == 2 else 1)
                    self.assertEqual(len(calls), 3)

    def test_catalog_load_failure_withholds_all_diagnostics(self):
        raw = wire.canonical(self.fixture.request())
        with patch.object(wire, '_catalog', side_effect=ValueError('private')) as load:
            rows = review.dispatch(raw, march_fixture=True)['domains']
        self.assertEqual(load.call_count, 1)
        for domain in ('brr', 'trid', 'ecoa'):
            row = next(r for r in rows if r['domain'] == domain)
            self.assertEqual(row['reason'], 'native_evaluation_failed')
            self.assertNotIn('private', repr(row))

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
