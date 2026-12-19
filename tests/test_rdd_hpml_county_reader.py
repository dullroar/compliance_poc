"""FHFA county table reader uses exact dated, digest-checked source bytes."""
import copy
from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from compliance_mcp.hpml import current

KEY = 'hpml.fhfa.county_limits'


class HpmlCountyReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.settings = current.release_settings()

    def test_released_years_and_changed_source_pointer(self):
        old = current.county_limit(self.settings, date(2026, 10, 7), '15', '003', 1)
        new = current.county_limit(self.settings, date(2027, 1, 4), '15', '003', 1)
        self.assertEqual(old['value'], 1249125)
        self.assertEqual(new['value'], 1283100)
        changed = copy.deepcopy(self.settings)
        changed[KEY]['rows'][0]['value']['sha256'] = new['sha256']
        # Synthetic mutation proves the pointer is used, not that another year's data applies.
        self.assertEqual(current.county_limit(changed, date(2026, 10, 7), '15', '003', 1)['value'], 1283100)

    def test_missing_ambiguous_invalid_and_tampered_sources(self):
        for mode in ('missing', 'ambiguous', 'inactive'):
            changed = copy.deepcopy(self.settings)
            rows = changed[KEY]['rows']
            if mode == 'missing': rows.pop(0)
            elif mode == 'ambiguous': rows.append(copy.deepcopy(rows[0]))
            else: rows[0]['start'] = '2026-10-08'
            with self.subTest(mode=mode):
                self.assertIsNone(current.county_limit(changed, date(2026, 10, 7), '15', '003', 1))
        self.assertIsNone(current.county_limit(self.settings, date(2026, 10, 7), '99', '999', 1))
        self.assertIsNone(current.county_limit(self.settings, date(2026, 10, 7), None, '003', 1))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            digest = self.settings[KEY]['rows'][0]['value']['sha256']
            target = root / 'suite_data/authorities/objects' / digest
            target.parent.mkdir(parents=True)
            target.write_bytes(b'changed source bytes')
            with patch.object(current, 'ROOT', root):
                with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                    current.county_limit(self.settings, date(2026, 10, 7), '15', '003', 1)
                target.unlink()
                with self.assertRaises(FileNotFoundError):
                    current.county_limit(self.settings, date(2026, 10, 7), '15', '003', 1)
