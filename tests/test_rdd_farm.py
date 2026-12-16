"""Cross-domain farm evidence and ledger integration checks."""
import copy
import csv
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common.rdd_continuity import select_setting_with_continuity
from compliance_mcp.brr.current import evaluate_brr_current
from compliance_mcp.elig.current import evaluate_d15_screen
from compliance_mcp.llim import d16
from compliance_mcp.terr.current import evaluate_d05_policy
from test_brr_evaluator import case as brr_case, designated, outcomes
from compliance_mcp.brr.rules import evaluate_brr
import test_llim_evaluator
from test_terr_current_reader import case as terr_case

ROOT = Path(__file__).resolve().parents[1]
DAY = '2027-03-03'


def territory_on_demo_date():
    value = terr_case()
    for key in ('loan_at', 'review_at', 'search_at', 'reviewed_at'):
        value[key] = value[key].replace('2027-03-05', DAY)
    value['peers'][0]['response_at'] = value['peers'][0]['response_at'].replace('2027-03-05', DAY)
    return value


class FarmIntegrationTests(unittest.TestCase):
    def test_family_fragment_preserves_all_source_fields_and_ids(self):
        def read(path):
            with (ROOT / path).open(newline='') as stream:
                return list(csv.DictReader(stream))
        sources = ('docs/rdd-borrower-rights.csv', 'docs/rdd-farm-eligibility.csv')
        merged = read('docs/rdd-farm.csv')
        by_id = {row['seed']: row for row in merged}
        expected = {row['seed_id'] for row in read('plans/archive/rdd-review/reference/issues.csv')
                    if row['repository'] == 'compliance_poc' and row['seed_id'].split('-')[0] in {'BRR', 'ELIG', 'TERR', 'LLIM'}}
        self.assertEqual(len(merged), len(by_id))
        self.assertEqual(set(by_id), expected)
        self.assertEqual(len(expected), 59)
        for path in sources:
            for original in read(path):
                found = by_id[original['seed']]
                self.assertEqual(found['source_fragment'], path)
                for field, value in original.items():
                    self.assertEqual(found[field], value, (original['seed'], field))

    def test_common_date_preserves_signed_portfolio_and_independent_limits(self):
        evidence = test_llim_evaluator.D16ContinuityEvidenceTest().evidence()
        base = select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', DAY)
        warning = select_setting_with_continuity(ROOT, 'policy.native.internal_hold_limit_pct', DAY)
        law = select_setting_with_continuity(ROOT, 'llim.borrower.maximum_fraction', DAY)
        self.assertEqual((base['value'], warning['value'], law['value']), ('200000000.00', '10', '15'))
        for amount, expected in [('20000000.00', ('within', 'within')), ('20000000.01', ('exceeded', 'within')),
                                 ('30000000.00', ('exceeded', 'within')), ('30000000.01', ('exceeded', 'exceeded'))]:
            evidence['independent_total'] = evidence['obligations'][0]['amount'] = amount
            result = d16.evaluate_d16_evidence(evidence)
            self.assertEqual((result['policy_warning'], result['legal_result']), expected)
        actual = d16.select_setting_with_continuity
        for absent, expected in [('policy.native.internal_hold_limit_pct', ('review', 'exceeded')),
                                 ('llim.borrower.maximum_fraction', ('exceeded', 'review'))]:
            with patch.object(d16, 'select_setting_with_continuity', side_effect=lambda root, key, date: None if key == absent else actual(root, key, date)):
                result = d16.evaluate_d16_evidence(evidence)
            self.assertEqual((result['policy_warning'], result['legal_result']), expected)
        evidence['finance_signed'] = False
        result = d16.evaluate_d16_evidence(evidence)
        self.assertEqual((result['policy_warning'], result['legal_result']), ('review', 'review'))
        self.assertIsNone(select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-08-01'))

    def test_d15_d05_and_brr_separate_policy_and_legal_evidence(self):
        measure = {'agricultural':'50.01', 'total':'100.00', 'as_of':DAY, 'independently_reviewed':True}
        evidence = {'event_date':DAY, 'borrowers_complete':True,
                    'borrowers':[{'id':'a', 'request':dict(measure), 'aggregate':dict(measure)}]}
        positive = evaluate_d15_screen(evidence)
        self.assertEqual(positive['borrowers'][0]['result'], 'meets_screen')
        self.assertEqual(positive['legal_result'], 'not_evaluated')
        evidence['borrowers'][0]['request']['agricultural'] = '50.00'
        self.assertEqual(evaluate_d15_screen(evidence)['borrowers'][0]['result'], 'review')
        evidence['borrowers'][0]['aggregate'].pop('independently_reviewed')
        self.assertEqual(evaluate_d15_screen(evidence)['borrowers'][0]['aggregate'], 'review')
        territory = territory_on_demo_date()
        self.assertEqual(evaluate_d05_policy(territory)['required_peer_action'], 'written_notice')
        territory['headquarters'] = 'outside'
        self.assertIsNone(evaluate_d05_policy(territory))
        territory['peers'][0]['response_kind'] = 'affirmative_concurrence'
        self.assertEqual(evaluate_d05_policy(territory)['required_peer_action'], 'affirmative_concurrence')
        territory['search_complete'] = False
        self.assertIsNone(evaluate_d05_policy(territory))
        case = brr_case(application_date='2027-03-01', decision_date='2027-03-02', closing_date=DAY, review_date=DAY)
        result = evaluate_brr_current(case, {})
        self.assertEqual(result['party_evidence']['reason'], 'evidence_gap')
        self.assertEqual(result['d02']['formal_notice_on_non_tila'], True)
        tila = copy.deepcopy(case); tila['subject_to_tila'] = True
        self.assertEqual(evaluate_brr_current(tila, {})['formal_rate_review'], 'does_not_apply')
        unknown = copy.deepcopy(case); unknown.pop('subject_to_tila')
        self.assertEqual(evaluate_brr_current(unknown, {})['formal_rate_review'], 'unable_to_determine')

    def test_current_and_legacy_designation_boundary_stay_distinct(self):
        loan = designated(review_date=DAY, closing_date='2026-09-04',
                          secondary_market={'designation_date':'2026-09-04', 'sold':False})
        current = evaluate_brr_current(loan, {})
        self.assertEqual(current['designation']['reason'], 'after_designation_period')
        self.assertEqual(current['designation']['effect'], 'not_excluded')
        self.assertEqual(outcomes(evaluate_brr(loan))['BRR-CRC-DECISION'], 'does_not_apply')
        self.assertEqual(current['designation']['provenance']['authority_class'], 'regulatory_continuity')
        loan['secondary_market']['sold'] = True
        loan['secondary_market']['sale_date'] = DAY
        self.assertEqual(evaluate_brr_current(loan, {})['designation']['reason'], 'actual_sale')

    def test_changed_d15_policy_does_not_change_territory_or_legal_scope(self):
        from compliance_mcp.elig import current as elig
        measure = {'agricultural': '55', 'total': '100', 'as_of': DAY, 'independently_reviewed': True}
        evidence = {'event_date': DAY, 'borrowers_complete': True,
                    'borrowers': [{'id': 'a', 'request': dict(measure), 'aggregate': dict(measure)}]}
        lock, settings = elig.release_settings()
        settings = copy.deepcopy(settings)
        with patch.object(elig, 'release_settings', return_value=(lock, settings)):
            self.assertEqual(elig.evaluate_d15_screen(evidence)['borrowers'][0]['result'], 'meets_screen')
            settings['lender.d15.request_proceeds_screen']['rows'][0]['value'] = 'more than 60 percent agricultural request allocated proceeds'
            result = elig.evaluate_d15_screen(evidence)
            self.assertEqual(result['borrowers'][0]['result'], 'review')
            self.assertEqual(result['legal_result'], 'not_evaluated')
            self.assertEqual(evaluate_d05_policy(territory_on_demo_date())['required_peer_action'], 'written_notice')
        with patch.object(elig, 'verify_release', side_effect=ValueError('release drift')):
            with self.assertRaisesRegex(ValueError, 'release drift'):
                elig.evaluate_d15_screen(evidence)
