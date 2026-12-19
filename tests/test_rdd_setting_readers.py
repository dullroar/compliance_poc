"""Combined census and executed proofs for dated Compliance setting readers."""
import json
from pathlib import Path
import unittest

from scripts.check_rdd_coverage import readers_for_settings

ROOT = Path(__file__).resolve().parents[1]


class ComplianceReaderCensusTests(unittest.TestCase):
    def test_all_compliance_settings_have_direct_compliance_readers(self):
        settings = json.loads((ROOT / 'suite_data/config/lending.json').read_text())['settings']
        keys = [item['key'] for item in settings if 'compliance' in item['consumers']]
        self.assertEqual(len(keys), 235)
        self.assertEqual(len(keys), len(set(keys)))
        readers = readers_for_settings(ROOT, keys)
        missing = [key for key in keys if not any(
            reader.startswith(('compliance_mcp/', 'compliance_common/')) for reader in readers[key])]
        self.assertEqual(missing, [], f'Compliance settings without direct readers: {missing}')


def load_tests(loader, tests, pattern):
    """Include the focused producer proofs in the combined step gate."""
    if pattern is None:
        for name in ('test_rdd_mortgage_current_settings', 'test_rdd_farm_current_settings',
                     'test_rdd_notice_current_settings'):
            tests.addTests(loader.loadTestsFromName(name))
    return tests
