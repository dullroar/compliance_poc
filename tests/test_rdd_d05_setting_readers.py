from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.terr.current import evaluate_d05_policy, release_d05_settings
from test_terr_current_reader import case

KEYS = ('lender.d05.dated_charter', 'lender.d05.peer_search_scope',
        'lender.d05.each_peer_notice_concurrence', 'lender.d05.no_peer_signoff',
        'lender.d05.silence_is_not_concurrence')


class D05SettingsTests(unittest.TestCase):
    def test_each_selected_setting_changed_missing_or_ambiguous_holds(self):
        lock, settings = release_d05_settings()
        for key in KEYS:
            for action in ('changed', 'missing', 'duplicate'):
                changed = deepcopy(settings)
                rows = changed[key]['rows']
                if action == 'changed': rows[0]['value'] = 'changed'
                elif action == 'missing': rows.clear()
                else: rows.append(deepcopy(rows[0]))
                with self.subTest(key=key, action=action), patch(
                        'compliance_mcp.terr.current.release_d05_settings', return_value=(lock, changed)):
                    self.assertIsNone(evaluate_d05_policy(case()))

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
            with self.subTest(key=key), patch('compliance_mcp.terr.current.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
                self.assertIsNone(evaluate_d05_policy(case()))

    def test_dated_charter_and_search_scope(self):
        result = evaluate_d05_policy(case())
        self.assertEqual(result['recorded_screen'], 'met')
        self.assertEqual(result['charter_and_peer_search'], 'attested_not_independently_verified')
        self.assertEqual(result['legal_territory'], 'not_evaluated')
        for key, value in [('charter_ref', ''), ('charter_version', ''),
                           ('charter_effective_at', '2027-03-06T00:00:00Z'),
                           ('charter_expires_at', '2027-03-05T12:00:00Z'),
                           ('search_complete', False), ('different_terms_included', False),
                           ('different_collateral_included', False),
                           ('search_credit_purpose_ref', 'ref-other'),
                           ('search_borrower_class_ref', 'ref-other')]:
            data = case(); data[key] = value
            with self.subTest(key=key): self.assertIsNone(evaluate_d05_policy(data))

    def test_each_peer_action_and_silence(self):
        data = case(); second = deepcopy(data['peers'][0]); second['id'] = 'ref-second'; data['peers'].append(second)
        self.assertEqual(evaluate_d05_policy(data)['peer_count'], 2)
        data['peers'][1]['response_kind'] = 'silence'
        self.assertIsNone(evaluate_d05_policy(data))
        data = case(); data['headquarters'] = 'outside'; data['peers'][0]['response_kind'] = 'affirmative_concurrence'
        self.assertEqual(evaluate_d05_policy(data)['required_peer_action'], 'affirmative_concurrence')
        data['peers'][0]['response_kind'] = 'silence'
        self.assertIsNone(evaluate_d05_policy(data))
        data['peers'][0]['response_kind'] = 'written_notice'
        self.assertIsNone(evaluate_d05_policy(data))

    def test_no_peer_requires_independent_signed_record(self):
        data = case(); data['peers'] = []
        data['no_peer_signoff'] = {'signer_ref': 'ref-independent', 'source_ref': 'ref-signoff',
                                   'source_version': 'ref-v1', 'signed_at': '2027-03-05T10:30:00Z', 'signed': True}
        self.assertEqual(evaluate_d05_policy(data)['peer_count'], 0)
        for key, value in [('signer_ref', 'ref-compliance'), ('source_ref', ''), ('signed', False),
                           ('signed_at', '2027-03-05T11:01:00Z')]:
            changed = deepcopy(data); changed['no_peer_signoff'][key] = value
            with self.subTest(key=key): self.assertIsNone(evaluate_d05_policy(changed))
        data['no_peer_signoff'] = None
        self.assertIsNone(evaluate_d05_policy(data))
