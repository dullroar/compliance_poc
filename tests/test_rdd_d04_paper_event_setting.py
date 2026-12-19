from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.esign.current_transition import review_withdrawal_transition, release_transition_settings
from test_esign_current_transition import case

KEY = 'lender.d04.paper_route'


def paper_case():
    data = case()
    data['paper_delivery']['sent_at'] = '2027-03-04T09:00:00Z'
    return data


class PaperEventSelectionTests(unittest.TestCase):
    def test_paper_event_selects_half_open_date_row(self):
        lock, settings = release_transition_settings()
        changed = deepcopy(settings); first = changed[KEY]['rows'][0]
        first['end'] = '2027-03-04'
        second = deepcopy(first); second.update(id='paper-next', start='2027-03-04', end='ongoing')
        changed[KEY]['rows'].append(second)
        with patch('compliance_mcp.esign.current_transition.release_transition_settings', return_value=(lock, changed)):
            result = review_withdrawal_transition(paper_case())
            self.assertEqual(result['policy_rows'][KEY], 'paper-next')
            self.assertEqual(result['paper_delivery'], 'attested_received')
            self.assertEqual(result['delivery_action'], 'not_performed')
            self.assertEqual(review_withdrawal_transition(case())['policy_rows'][KEY], first['id'])
            no_paper = paper_case(); no_paper['paper_delivery'] = None
            self.assertEqual(review_withdrawal_transition(no_paper)['paper_delivery'], 'not_recorded')
            second['value'] = 'changed'
            self.assertIsNone(review_withdrawal_transition(paper_case()))
            second['value'] = first['value']; changed[KEY]['rows'].append(deepcopy(second))
            self.assertIsNone(review_withdrawal_transition(paper_case()))
            changed[KEY]['rows'].pop(); changed[KEY]['rows'].pop()
            self.assertIsNone(review_withdrawal_transition(paper_case()))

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
            self.assertIsNone(review_withdrawal_transition(paper_case()))

    def test_paper_event_requires_scope_version_and_order(self):
        self.assertEqual(review_withdrawal_transition(paper_case())['paper_delivery'], 'attested_received')
        for key, value in [('person_ref', 'ref-other'), ('document_class_ref', 'ref-other'),
                           ('receipt_person_ref', 'ref-other'), ('receipt_document_version', 'ref-v2'),
                           ('source_version', ''), ('sent_at', '2027-03-02T09:00:00Z'),
                           ('receipt_at', '2027-03-03T09:00:00Z')]:
            data = paper_case(); data['paper_delivery'][key] = value
            with self.subTest(key=key): self.assertIsNone(review_withdrawal_transition(data))
        data = paper_case(); del data['paper_delivery']['sent_at']
        self.assertIsNone(review_withdrawal_transition(data))
