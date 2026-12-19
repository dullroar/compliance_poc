from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.fcra.current_person_notice import review_person_notice_evidence, release_person_notice_settings
from test_fcra_current_person_notice import case, notice

KEYS = ('lender.d18.residential_score_route', 'lender.d18.report_score_use_separate',
        'lender.d18.each_consumer_delivery')


class D18SettingsTests(unittest.TestCase):
    def test_each_selected_setting_changed_missing_or_ambiguous_holds(self):
        lock, settings = release_person_notice_settings()
        for key in KEYS:
            for action in ('changed', 'missing', 'duplicate'):
                changed = deepcopy(settings); rows = changed[key]['rows']
                if action == 'changed': rows[0]['value'] = 'changed'
                elif action == 'missing': rows.clear()
                else: rows.append(deepcopy(rows[0]))
                with self.subTest(key=key, action=action), patch(
                        'compliance_mcp.fcra.current_person_notice.release_person_notice_settings', return_value=(lock, changed)):
                    self.assertIsNone(review_person_notice_evidence(case()))

    def test_each_registry_projection_mismatch_holds(self):
        original = Path.read_bytes
        for key in KEYS:
            def altered(path):
                raw = original(path)
                if path.name == 'lending.json':
                    registry = json.loads(raw)
                    next(item for item in registry['settings'] if item['key'] == key)['rows'][0]['value'] = 'changed'
                    return json.dumps(registry).encode()
                return raw
            with self.subTest(key=key), patch('compliance_mcp.fcra.current_person_notice.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
                self.assertIsNone(review_person_notice_evidence(case()))

    def test_residential_qualification_is_recorded_per_consumer(self):
        self.assertIsNotNone(review_person_notice_evidence(case()))
        for field, value in [('qualification_ref', None), ('qualification_version', None),
                             ('qualification_confirmed', False), ('qualification_at', '2027-03-03T10:00:01Z')]:
            data = case(); data['consumers'][1][field] = value
            with self.subTest(field=field): self.assertIsNone(review_person_notice_evidence(data))
        data = case(); data['consumers'][0]['route'] = 'residential_score'
        self.assertIsNone(review_person_notice_evidence(data))

    def test_report_only_and_score_use_remain_distinct(self):
        result = review_person_notice_evidence(case())
        self.assertEqual((result['report_only_count'], result['score_used_count']), (1, 1))
        for field, value in [('score_owner_ref', 'ref-a'), ('score_report_version', 'ref-v2'),
                             ('score_source_ref', None), ('report_used', False)]:
            data = case(); data['consumers'][1][field] = value
            with self.subTest(field=field): self.assertIsNone(review_person_notice_evidence(data))
        data = case(); data['consumers'][0]['score_used'] = True
        self.assertIsNone(review_person_notice_evidence(data))

    def test_actual_presumed_and_unrecorded_receipts_remain_distinct(self):
        data = case(); result = review_person_notice_evidence(data)
        self.assertEqual(result['receipt_counts'], {'actual': 1, 'presumed': 0, 'not_recorded': 1})
        self.assertEqual(result['legal_applicability'], 'not_evaluated')
        self.assertEqual(result['notice_action'], 'not_performed')
        data['consumers'][1]['notice'] = notice('b', 'residential_score', 'presumed')
        self.assertEqual(review_person_notice_evidence(data)['receipt_counts'], {'actual': 1, 'presumed': 1, 'not_recorded': 0})
        for field, value in [('receipt_recipient_ref', 'ref-a'), ('receipt_notice_version', 'ref-v2'),
                             ('presumption_basis_ref', None), ('route', 'ordinary_risk')]:
            changed = deepcopy(data); changed['consumers'][1]['notice'][field] = value
            with self.subTest(field=field): self.assertIsNone(review_person_notice_evidence(changed))
