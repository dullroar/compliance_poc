"""Pinned LOS duty-source evidence, with optional live checkout verification."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
PIN = 'a6524b643334cd856f5235e09a86f9e7f846d0db'


class PinnedDutyEvidenceTests(unittest.TestCase):
    def test_001_is_the_pinned_application_identifier_artifact(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_bytes())['rows']
        rows = [r for r in catalog if r['repository'] == 'los' and r['id'] == '001']
        self.assertEqual(len(rows), 1)
        row = rows[0]
        source = row['source_disposition']
        self.assertEqual(row['kind'], 'native_trace_row')
        self.assertEqual(source['type'], 'foundational_fact')
        self.assertEqual(source['source_locator'], {'path': 'docs/spec/regulation-driven-loan-origination-requirements.md', 'line': 102})
        self.assertEqual(source['source_text'], '| 001 | Unique application identifier | HMDA, ECOA, FCA, ICFR | Application receipt |')
        self.assertIn('tests/api/test_application_number.py', source['test_paths'])
        receipt = json.loads((ROOT / 'docs/rdd-evidence/duty-los-001.json').read_bytes())
        self.assertEqual((receipt['id'], receipt['repository'], receipt['status'], receipt['los_revision']),
                         ('001', 'los', 'non_duty_artifact', PIN))
        self.assertEqual(receipt['test_sha256'], '51e5e59b6ccc1567a8b27acf164e3642ba51b314ed3fadbf033b9979f91b1d7a')
        self.assertEqual(receipt['log_sha256'], 'f79cd2cd4fd16701e41b502da07cacdebc6f334725d70f90e6c833ce19a7d7a1')
        self.assertEqual((receipt['passed'], receipt['failed']), (9, 0))
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            status = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True)
            self.assertEqual((head, status), (PIN, ''))
            for path, expected in ((source['source_locator']['path'], receipt['source_sha256']),
                                   ('tests/api/test_application_number.py', receipt['test_sha256'])):
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
