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

    def test_006_is_the_pinned_relationship_storage_artifact(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_bytes())['rows']
        rows = [r for r in catalog if r['repository'] == 'los' and r['id'] == '006']
        self.assertEqual(len(rows), 1)
        source = rows[0]['source_disposition']
        self.assertEqual(source['type'], 'foundational_fact')
        self.assertEqual(source['source_locator'], {'path': 'docs/spec/regulation-driven-loan-origination-requirements.md', 'line': 107})
        self.assertEqual(source['source_text'], '| 006 | Ownership interests and relationships between parties | FCA, HVCRE, YBS, lending limits | Before credit decision |')
        self.assertIn('tests/services/test_relationships.py', source['test_paths'])
        receipt = json.loads((ROOT / 'docs/rdd-evidence/duty-los-006.json').read_bytes())
        self.assertEqual((receipt['id'], receipt['repository'], receipt['status'], receipt['los_revision']), ('006', 'los', 'non_duty_artifact', PIN))
        self.assertEqual(receipt['test_sha256'], '16ed7a93776fe4dabf2c6401be43337eb3ede04901a4859e9e8690cb37d09127')
        self.assertEqual(receipt['log_sha256'], '1cce3ba4edbd626a3afe9b79c68de56d985784bdc8b31bee3c1ee66bccaef9b9')
        self.assertEqual((receipt['passed'], receipt['failed']), (6, 0))
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            status = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True)
            self.assertEqual((head, status), (PIN, ''))
            for path, field in ((source['source_locator']['path'], 'source_sha256'), (receipt['test'], 'test_sha256'), (receipt['implementation'], 'implementation_sha256')):
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), receipt[field])

class SettingReaderEvidenceTests(unittest.TestCase):
    def test_brr_independent_evaluator_minimum_drives_result(self):
        from compliance_mcp.brr.current import evaluate_brr_current
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from test_brr_evaluator import denied
        key = 'brr.independent_evaluators.minimum_count'
        self.assertEqual(select_setting_with_continuity(ROOT, key, '2027-03-03')['value'], '3')
        for count, expected in ((2, 'below_minimum'), (3, 'met')):
            result = evaluate_brr_current(denied(review_date='2027-03-03', crc={'evaluator_count': count}), {})
            self.assertEqual(result['evaluator_minimum']['outcome'], expected)

    def test_hmda_current_setting_boundaries_and_mutations(self):
        from unittest.mock import patch
        from compliance_mcp.hmda import current
        from test_hmda_evaluator import case
        amount_key = 'hmda.excluded.small_amount'
        volume_key = 'hmda.transaction.origination_exclusions'
        partial_key = 'hmda.partial_exemption.origination_threshold'
        annual_key = 'hmda.annual_reporting'
        actual = current.select_setting_with_continuity
        registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
        for key in (amount_key, volume_key, partial_key, annual_key):
            row = next(item for item in registry if item['key'] == key)['rows'][0]
            selected = actual(ROOT, key, row['start'])
            self.assertEqual((selected['source'], selected['value']), ('foundation', row['value']))
        loan = case(action_taken_date='2027-03-03', amount=500,
                    prior_year_originations={'closed_end': [499, 499]})
        loan['lar_context'].update(partial_exemption=True, institution_type='insured_credit_union')
        baseline = current.evaluate_continuity_case(loan)
        self.assertEqual((baseline['coverage'], baseline['partial_exemption']), ('Covered', 'satisfied'))
        for key, value, field, expected in ((amount_key, '501', 'coverage', 'Not Covered'),
                                             (partial_key, '499', 'partial_exemption', 'not_satisfied')):
            def changed(root, selected_key, day):
                result = actual(root, selected_key, day)
                return dict(result, value=value) if selected_key == key else result
            with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                self.assertEqual(current.evaluate_continuity_case(loan)[field], expected)
        limited = case(action_taken_date='2027-03-03', prior_year_originations={'closed_end': [25, 25]})
        def changed_volume(root, selected_key, day):
            result = actual(root, selected_key, day)
            if selected_key == volume_key:
                result = dict(result, value=dict(result['value'], closed_end_count='26'))
            return result
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed_volume):
            self.assertEqual(current.evaluate_continuity_case(limited)['coverage'], 'Not Covered')
        self.assertEqual(current.review_continuity_deadline(2025, '2027-03-03')['deadline'], '2026-03-02')
        def absent(root, selected_key, day):
            return None if selected_key == annual_key else actual(root, selected_key, day)
        with patch.object(current, 'select_setting_with_continuity', side_effect=absent):
            self.assertEqual(current.review_continuity_deadline(2025, '2027-03-03')['disposition'], 'review')
        self.assertEqual(current.review_continuity_deadline(2026, '2027-03-03')['filing'], 'not_evaluated')

    def test_synthetic_profile_guard_and_ordinary_selection(self):
        # 080a9456f8f5d5c9595b5a74a90543a90fa8c0588c3f08ab1ea389548ffee1ba
        import copy
        import tempfile
        from compliance_common.rdd_continuity import (load_continuity_overlay, load_hmda_demo_profile,
            select_setting_with_continuity, _overlay_canonical)
        profile = load_hmda_demo_profile(ROOT, '2027-03-03')
        self.assertEqual(profile['source'], 'continuity_demo_only')
        self.assertIsNone(select_setting_with_continuity(ROOT, 'demo.hmda.synthetic_profile', '2027-03-03'))
        for field in ('hmda_contact_name', 'hmda_contact_phone', 'hmda_contact_email', 'hmda_contact_street',
                      'hmda_contact_city', 'hmda_contact_postal_abbreviation', 'hmda_contact_zip',
                      'hmda_federal_agency', 'hmda_tax_id'):
            self.assertIsNone(select_setting_with_continuity(ROOT, 'policy.native.' + field, '2027-03-03'))
        data = load_continuity_overlay(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'docs/rdd-continuity-decisions.json'
            path.parent.mkdir()
            for field, value in (('demo_identity', False), ('authority_class', 'institutional_policy')):
                altered = copy.deepcopy(data)
                entry = next(e for e in altered['entries'] if e['key'] == 'demo.hmda.synthetic_profile')
                entry[field] = value
                path.write_bytes(_overlay_canonical(altered))
                with self.assertRaisesRegex(ValueError, 'invalid continuity entry'):
                    load_continuity_overlay(Path(tmp))

    def test_nine_hmda_identity_settings_are_los_only_unknown(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        keys = ('policy.native.hmda_contact_name', 'policy.native.hmda_contact_phone',
                'policy.native.hmda_contact_email', 'policy.native.hmda_contact_street',
                'policy.native.hmda_contact_city', 'policy.native.hmda_contact_postal_abbreviation',
                'policy.native.hmda_contact_zip', 'policy.native.hmda_federal_agency', 'policy.native.hmda_tax_id')
        registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
        projection = json.loads((ROOT / 'suite_data/projections/compliance.json').read_bytes())['settings']
        for key in keys:
            matches = [r for r in registry if r['key'] == key]
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0]['consumers'], ['los'])
            self.assertTrue(matches[0]['rows'])
            self.assertTrue(all(r['status'] == 'unknown' for r in matches[0]['rows']))
            self.assertFalse(any(r['key'] == key for r in projection))
