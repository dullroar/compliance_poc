"""Exact dispatcher result envelope and verified request binding."""
import ast
from collections import Counter
from pathlib import Path
import unittest

from compliance_common import review, review_wire as wire
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch
import test_rdd_request_catalog


class DispatchEnvelope(unittest.TestCase):
    def test_exact_literal_counts(self):
        tree = ast.parse(Path(review.__file__).read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        expected = {
            '6035c7459e58f5795e86d8aa7cb4df5512416eef5bd82f758dbefe3c85aa4bce': 1,  # domains
            'b5f7a6e30a618ef970c4dd74db5469578bc1044281b37456581c672bc9012862': 4,  # config_digest
            'fdd058f31c0b45eb73b6b397c090af42bff3aded230340786df9e0aaf74b3fcb': 2,  # input_digest
        }
        for identity, count in expected.items():
            with self.subTest(identity=identity):
                self.assertEqual(counts[identity], count)

    def test_domain_results_and_binding_are_preserved(self):
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        request = fixture.request()
        result = review.dispatch(wire.canonical(request))
        self.assertEqual(set(result), {'bundle_digest', 'config_digest', 'input_digest', 'domains'})
        self.assertEqual([r['domain'] for r in result['domains']], list(wire.DOMAIN_KEYS))
        self.assertEqual(result['config_digest'], request['config_digest'])
        self.assertEqual(result['input_digest'], request['input_digest'])
        for name in ('config_digest', 'input_digest'):
            bad = fixture.request()
            bad[name] = '0' * 64
            with self.subTest(name=name), self.assertRaises(wire.ContractError):
                review.dispatch(wire.canonical(bad))

    def test_config_is_verified_at_load_and_bookend(self):
        fixture = test_rdd_request_catalog.RequestCatalogTests()
        fixture.setUpClass()
        fixture.test_bundle_and_config_mismatch_at_load_or_bookend()
