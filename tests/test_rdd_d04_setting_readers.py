from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.esign.current_transition import review_withdrawal_transition, release_transition_settings
from test_esign_current_transition import case

KEYS = ('lender.d04.withdrawal_suppression', 'lender.d04.affirmative_before_first_act',
        'lender.d04.separate_receipt_effect')


class D04SettingsTests(unittest.TestCase):
    def test_each_selected_setting_changed_missing_or_ambiguous_holds(self):
        lock, settings = release_transition_settings()
        for key in KEYS:
            for action in ('changed', 'missing', 'duplicate'):
                changed = deepcopy(settings); rows = changed[key]['rows']
                if action == 'changed': rows[0]['value'] = 'changed'
                elif action == 'missing': rows.clear()
                else: rows.append(deepcopy(rows[0]))
                with self.subTest(key=key, action=action), patch(
                        'compliance_mcp.esign.current_transition.release_transition_settings', return_value=(lock, changed)):
                    self.assertIsNone(review_withdrawal_transition(case()))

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
            with self.subTest(key=key), patch('compliance_mcp.esign.current_transition.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
                self.assertIsNone(review_withdrawal_transition(case()))

    def test_withdrawal_suppression_from_receipt_and_recorded_send(self):
        data = case(); result = review_withdrawal_transition(data)
        self.assertEqual(result['suppression'], 'no_conflicting_send_recorded')
        self.assertEqual(result['evidence'], 'attested_not_independently_verified')
        self.assertEqual(result['delivery_action'], 'not_performed')
        send = deepcopy(data['sends'][0]); send.update(id='ref-post', at='2027-03-03T10:00:30Z')
        data['sends'].append(send)
        self.assertEqual(review_withdrawal_transition(data)['suppression'], 'exception_recorded')
        data['send_history_complete'] = False
        self.assertIsNone(review_withdrawal_transition(data))

    def test_initial_affirmative_consent_before_each_recorded_send(self):
        data = case(); self.assertEqual(review_withdrawal_transition(data)['prior_electronic_sends'], 1)
        data['initial_consent']['affirmative'] = False
        self.assertIsNone(review_withdrawal_transition(data))
        data = case(); data['sends'][0]['at'] = data['initial_consent']['at']
        self.assertIsNone(review_withdrawal_transition(data))
        data = case(); data['initial_consent']['document_class_ref'] = 'ref-other'
        self.assertIsNone(review_withdrawal_transition(data))
        data = case(); del data['initial_consent']
        self.assertIsNone(review_withdrawal_transition(data))

    def test_receipt_and_effect_are_separate_and_scoped(self):
        data = case(); self.assertIsNotNone(review_withdrawal_transition(data))
        data['withdrawal']['effective_at'] = '2027-03-03T09:59:59Z'
        self.assertIsNone(review_withdrawal_transition(data))
        data = case(); data['withdrawal']['person_ref'] = 'ref-other'
        self.assertIsNone(review_withdrawal_transition(data))
        data = case(); data['withdrawal']['document_class_ref'] = 'ref-other'
        self.assertIsNone(review_withdrawal_transition(data))
        data = case(); del data['withdrawal']['effective_at']
        self.assertIsNone(review_withdrawal_transition(data))
