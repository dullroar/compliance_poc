"""Acceptance references require exact pinned, passed, case-specific evidence."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from scripts.rdd_acceptance_evidence import verify_receipt


class AcceptanceEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for path in ('suite_data', 'docs', 'los/tests'):
            (self.root / path).mkdir(parents=True)
        (self.root / 'suite.lock.json').write_text(json.dumps({'bundle_id': 'bundle'}))
        (self.root / 'suite_data/manifest.json').write_text(json.dumps({'core': {'native_pins': {'los': 'pin'}}}))
        (self.root / 'los/tests/a.py').write_text('# AT-01 test')
        (self.root / 'los/spec.md').write_text('### 11. Acceptance tests\n| AT-01 | Given | When | Then |\n')
        self.catalog = [{'repository': 'los', 'id': 'AT-01', 'kind': 'acceptance_test',
                         'duty_facets': [], 'test_paths': ['tests/a.py'], 'nonduty_locator': {'path': 'spec.md'}, 'fact_and_timing_text': ['Given']}]
        self.receipt = {'bundle_id': 'bundle', 'los_revision': 'pin', 'records': [{
            'id': 'AT-01', 'test_paths': ['tests/a.py'], 'executions': [{'nodeid': 'tests/a.py::test_x',
            'markers': ['AT-01'], 'outcomes': {'setup': 'passed', 'call': 'passed', 'teardown': 'passed'}}]}]}

    def check(self):
        self.receipt['files'] = [{'path': 'tests/a.py', 'process_status': 0, 'items': self.receipt['records'][0]['executions']}]
        (self.root / 'docs/rdd-acceptance-results.json').write_text(json.dumps(self.receipt))
        with patch('scripts.rdd_acceptance_evidence.subprocess.check_output', side_effect=['pin\n', '']):
            return verify_receipt(self.root, self.catalog, {'AT-01'}, self.root / 'los')

    def test_standalone_digest_pair(self):
        self.receipt['files'] = [{'path': 'tests/a.py', 'process_status': 0, 'items': self.receipt['records'][0]['executions']}]
        receipt = self.root / 'docs/rdd-acceptance-results.json'
        manifest = self.root / 'suite_data/manifest.json'
        receipt.write_text(json.dumps(self.receipt))
        manifest_digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
        receipt_digest = hashlib.sha256(receipt.read_bytes()).hexdigest()
        with patch('scripts.rdd_acceptance_evidence.MANIFEST_SHA256', manifest_digest), \
             patch('scripts.rdd_acceptance_evidence.RECEIPT_SHA256', receipt_digest):
            self.assertEqual(verify_receipt(self.root, self.catalog, {'AT-01'}, None), 1)
            receipt.write_text(receipt.read_text() + ' ')
            with self.assertRaisesRegex(ValueError, 'digest differs'):
                verify_receipt(self.root, self.catalog, {'AT-01'}, None)
            receipt.write_text(json.dumps(self.receipt))
            manifest.write_text(manifest.read_text() + ' ')
            with self.assertRaisesRegex(ValueError, 'digest differs'):
                verify_receipt(self.root, self.catalog, {'AT-01'}, None)

    def test_matching_evidence(self):
        self.assertEqual(self.check(), 1)

    def test_changed_missing_and_failed_evidence(self):
        for mutation in ('kind', 'path', 'marker', 'failure', 'missing'):
            self.setUp()
            row = self.receipt['records'][0]
            if mutation == 'kind': self.catalog[0]['kind'] = 'duty'
            if mutation == 'path': row['test_paths'] = ['tests/other.py']
            if mutation == 'marker': row['executions'][0]['markers'] = ['AT-02']
            if mutation == 'failure': row['executions'][0]['outcomes']['call'] = 'failed'
            if mutation == 'missing': row['executions'] = []
            with self.subTest(mutation=mutation), self.assertRaises(ValueError): self.check()

    def test_dirty_or_wrong_pin_is_rejected(self):
        self.receipt['files'] = [{'path': 'tests/a.py', 'process_status': 0, 'items': self.receipt['records'][0]['executions']}]
        (self.root / 'docs/rdd-acceptance-results.json').write_text(json.dumps(self.receipt))
        for outputs in (['other\n', ''], ['pin\n', ' M source.py\n']):
            with self.subTest(outputs=outputs), patch('scripts.rdd_acceptance_evidence.subprocess.check_output', side_effect=outputs):
                with self.assertRaises(ValueError):
                    verify_receipt(self.root, self.catalog, {'AT-01'}, self.root / 'los')

    def test_each_catalog_path_requires_its_own_marked_execution(self):
        (self.root / 'los/tests/b.py').write_text('# AT-01 test')
        paths = ['tests/a.py', 'tests/b.py']
        self.catalog[0]['test_paths'] = paths
        self.receipt['records'][0]['test_paths'] = paths
        self.receipt['files'] = [
            {'path': 'tests/a.py', 'process_status': 0, 'items': self.receipt['records'][0]['executions']},
            {'path': 'tests/b.py', 'process_status': 0, 'items': []},
        ]
        (self.root / 'docs/rdd-acceptance-results.json').write_text(json.dumps(self.receipt))
        with patch('scripts.rdd_acceptance_evidence.subprocess.check_output', side_effect=['pin\n', '']):
            with self.assertRaisesRegex(ValueError, 'no matching execution'):
                verify_receipt(self.root, self.catalog, {'AT-01'}, self.root / 'los')
