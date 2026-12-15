import unittest
from pathlib import Path
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[1]


class ContinuityTest(unittest.TestCase):
    def test_bounded_policy_and_foundation_precedence(self):
        march = select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-05-03')
        self.assertEqual(march['value'], '200000000.00')
        self.assertEqual(march['source'], 'continuity')
        self.assertIsNone(select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-08-01'))
        feb = select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-03-03')
        self.assertEqual(feb['source'], 'foundation')

    def test_law_snapshot_continuity_and_mla(self):
        import json
        settings = json.loads((ROOT / 'suite_data/config/lending.json').read_text())['settings']
        laws = [s for s in settings if s['kind'] == 'law']
        self.assertEqual(len(laws), 89)
        for setting in laws:
            for day in ('2027-03-01', '2027-03-03'):
                with self.subTest(key=setting['key'], day=day):
                    result = select_setting_with_continuity(ROOT, setting['key'], day)
                    self.assertIsNotNone(result)
                    self.assertIn('.gov/', result['row']['source_url'])
                    self.assertTrue(result['row']['counsel_review_required_before_production'])

    def test_grace_is_application_date_specific(self):
        key = 'atr.qm.small_creditor.asset_threshold'
        early = select_setting_with_continuity(ROOT, key, '2027-12-03', application_date='2027-03-31')
        late = select_setting_with_continuity(ROOT, key, '2027-12-03', application_date='2027-04-01')
        self.assertEqual(early['value'], '2785000000')
        self.assertEqual(late['value'], '2885000000')
        self.assertEqual(early['row']['authority_class'], 'federal_published_2026_grace')

    def test_flood_profile_is_text_encoded_json(self):
        import json
        row = select_setting_with_continuity(ROOT, 'policy.native.flood_escrow_lender_profile', '2027-03-03')
        profile = json.loads(row['value'])
        self.assertEqual(profile['total_assets_usd'], '2450000000')
        self.assertIs(profile['small_lender_escrow_exempt'], False)

    def test_unknown_hmda_contact_remains_unresolved(self):
        self.assertIsNone(select_setting_with_continuity(ROOT, 'policy.native.hmda_contact_name', '2027-03-03'))

    def test_apor_only_verified_product_is_projected(self):
        row = select_setting_with_continuity(ROOT, 'hpml.apor.synthetic_schedule', '2027-03-03')
        self.assertEqual(set(row['value']), {'ref-apor-fixed-30-year'})
        self.assertEqual(row['value']['ref-apor-fixed-30-year']['rate'], '7.280')
        self.assertIsNone(select_setting_with_continuity(ROOT, 'hpml.apor.synthetic_schedule', '2028-01-01'))

    def test_rejects_future_application_and_noncanonical_dates(self):
        with self.assertRaises(ValueError):
            select_setting_with_continuity(ROOT, 'atr.qm.small_creditor.asset_threshold', '2027-03-03', application_date='2027-04-01')
        with self.assertRaises(ValueError):
            select_setting_with_continuity(ROOT, 'atr.qm.small_creditor.asset_threshold', '20270303')

    def test_registry_bytes_are_verified(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'suite_data/config').mkdir(parents=True)
            shutil.copyfile(ROOT / 'suite.lock.json', root / 'suite.lock.json')
            shutil.copyfile(ROOT / 'suite_data/manifest.json', root / 'suite_data/manifest.json')
            (root / 'suite_data/config/lending.json').write_text('{}\n')
            with self.assertRaisesRegex(ValueError, 'registry digest mismatch'):
                select_setting_with_continuity(root, 'policy.native.lending_limit_base', '2027-03-03')
