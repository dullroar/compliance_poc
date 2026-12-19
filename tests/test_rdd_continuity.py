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
        self.assertIs(profile['claim'], False)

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

    def test_missing_application_date_holds_threshold(self):
        self.assertIsNone(select_setting_with_continuity(ROOT, 'atr.qm.small_creditor.asset_threshold', '2027-03-03'))

    def test_exact_historical_rows(self):
        key = 'atr.qm.small_creditor.asset_threshold'
        for day, row_id, value in [('2025-05-01', 'small-creditor-assets-2025', '2717000000'),
                                   ('2026-05-01', 'small-creditor-assets-2026', '2785000000')]:
            result = select_setting_with_continuity(ROOT, key, day)
            self.assertEqual((result['source'], result['row']['id'], result['value']), ('foundation', row_id, value))

    def test_mla_three_sources_simultaneously(self):
        for key, citation in [('mla.mapr.maximum', '32 CFR 232.4'),
                              ('mla.covered_borrower.safe_harbor_timing', '32 CFR 232.5'),
                              ('mla.compliance_dates', '32 CFR 232.13')]:
            row = select_setting_with_continuity(ROOT, key, '2027-03-03')['row']
            self.assertEqual(row['citation'], citation)

    def test_corrupt_overlay_duplicate_key_and_overlap(self):
        import copy
        import json
        import tempfile
        from compliance_common.rdd_continuity import load_continuity_overlay, _overlay_canonical
        source = json.loads((ROOT / 'docs/rdd-continuity-decisions.json').read_text())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'docs').mkdir()
            path = root / 'docs/rdd-continuity-decisions.json'
            path.write_text('{"entries":[],"entries":[],"version":"1"}')
            with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
                load_continuity_overlay(root)
            duplicate = copy.deepcopy(source['entries'][0])
            duplicate['row_id'] += '-overlap'
            source['entries'].append(duplicate)
            path.write_bytes(_overlay_canonical(source))
            with self.assertRaisesRegex(ValueError, 'overlapping continuity entries'):
                load_continuity_overlay(root)

    def test_symlinked_registry_parent_rejected(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'payload/config').mkdir(parents=True)
            shutil.copyfile(ROOT / 'suite.lock.json', root / 'suite.lock.json')
            (root / 'suite_data').symlink_to(root / 'payload', target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'unsafe release directory'):
                select_setting_with_continuity(root, 'policy.native.lending_limit_base', '2027-03-03')

    def test_hmda_demo_is_explicit_and_never_resolves_real_identity(self):
        from compliance_common.rdd_continuity import load_hmda_demo_profile
        result = load_hmda_demo_profile(ROOT, '2027-03-03')
        self.assertEqual(result['source'], 'continuity_demo_only')
        self.assertIs(result['row']['demo_identity'], True)
        self.assertIs(result['row']['counsel_review_required_before_production'], True)
        profile = result['value']
        self.assertTrue(profile['demo_only'])
        self.assertEqual(profile['label'], 'Synthetic HMDA demo profile')
        for field in ('filed', 'filing_ready', 'registered', 'official', 'historical'):
            self.assertIs(profile[field], False)
        self.assertEqual(len(profile['fields']), 9)
        for name, value in profile['fields'].items():
            with self.subTest(name=name):
                self.assertTrue(value)
                self.assertIsNone(select_setting_with_continuity(ROOT, 'policy.native.' + name, '2027-03-03'))
        self.assertTrue(profile['fields']['hmda_contact_email'].endswith('@example.invalid'))
        self.assertIn('555-01', profile['fields']['hmda_contact_phone'])
        self.assertIsNone(select_setting_with_continuity(ROOT, 'demo.hmda.synthetic_profile', '2027-03-03'))

    def test_hmda_demo_rejects_unsafe_identity_and_status(self):
        import copy
        import json
        import tempfile
        from compliance_common.rdd_continuity import load_hmda_demo_profile, _overlay_canonical
        original = json.loads((ROOT / 'docs/rdd-continuity-decisions.json').read_text())
        for field, value in [('filed', True), ('filing_ready', True), ('official', True), ('registered', True), ('historical', True), ('filed', 0), ('demo_only', 1)]:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'docs').mkdir()
                data = copy.deepcopy(original)
                entry = next(e for e in data['entries'] if e['key'] == 'demo.hmda.synthetic_profile')
                entry['value'][field] = value
                (root / 'docs/rdd-continuity-decisions.json').write_bytes(_overlay_canonical(data))
                with self.assertRaisesRegex(ValueError, 'invalid HMDA demo profile'):
                    load_hmda_demo_profile(root, '2027-03-03')
