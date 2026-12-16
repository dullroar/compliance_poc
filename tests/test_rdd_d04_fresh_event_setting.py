from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.esign.current_transition import review_withdrawal_transition, release_transition_settings
from test_esign_current_transition import case

KEY = 'lender.d04.fresh_person_class_consent'


def fresh_case():
    data = case()
    data['review_at'] = '2027-03-06T15:00:00Z'
    fresh = deepcopy(data['initial_consent'])
    fresh.update(id='ref-fresh', at='2027-03-05T12:00:00Z')
    data['fresh_consent'] = fresh
    return data


class FreshEventSelectionTests(unittest.TestCase):
    def test_fresh_consent_event_selects_half_open_date_row(self):
        lock, settings = release_transition_settings()
        changed = deepcopy(settings); first = changed[KEY]['rows'][0]
        first['end'] = '2027-03-05'
        second = deepcopy(first); second.update(id='fresh-next', start='2027-03-05', end='ongoing')
        changed[KEY]['rows'].append(second)
        with patch('compliance_mcp.esign.current_transition.release_transition_settings', return_value=(lock, changed)):
            result = review_withdrawal_transition(fresh_case())
            self.assertEqual(result['policy_rows'][KEY], 'fresh-next')
            self.assertEqual(result['fresh_consent'], 'attested_recorded')
            self.assertEqual(result['consent_validity'], 'not_evaluated')
            self.assertEqual(review_withdrawal_transition(case())['policy_rows'][KEY], first['id'])
            second['value'] = 'changed'
            self.assertIsNone(review_withdrawal_transition(fresh_case()))
            self.assertIsNotNone(review_withdrawal_transition(case()))
            second['value'] = first['value']
            changed[KEY]['rows'].append(deepcopy(second))
            self.assertIsNone(review_withdrawal_transition(fresh_case()))
            changed[KEY]['rows'].pop()
            changed[KEY]['rows'].pop()
            self.assertIsNone(review_withdrawal_transition(fresh_case()))

    def test_source_projection_drift_holds(self):
        original = Path.read_bytes
        def altered(path):
            raw = original(path)
            if path.name == 'lending.json':
                registry = json.loads(raw)
                next(item for item in registry['settings'] if item['key'] == KEY)['rows'][0]['value'] = 'changed'
                return json.dumps(registry).encode()
            return raw
        with patch('compliance_mcp.esign.current_transition.verify_release', return_value={'bundle_id': 'test'}), patch.object(Path, 'read_bytes', altered):
            self.assertIsNone(review_withdrawal_transition(fresh_case()))

    def test_scoped_affirmative_new_record_and_order_are_required(self):
        data = fresh_case(); self.assertEqual(review_withdrawal_transition(data)['fresh_consent'], 'attested_recorded')
        for key, value in [('person_ref', 'ref-other'), ('document_class_ref', 'ref-other'),
                           ('affirmative', False), ('id', 'ref-consent'), ('at', '2027-03-03T10:01:00Z')]:
            changed = fresh_case(); changed['fresh_consent'][key] = value
            with self.subTest(key=key): self.assertIsNone(review_withdrawal_transition(changed))
        data['fresh_consent'] = None
        self.assertEqual(review_withdrawal_transition(data)['fresh_consent'], 'not_recorded')
