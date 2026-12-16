"""Cross-domain mortgage evidence and issue-ledger checks."""
import copy
import csv
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_mcp.atr import continuity as atr
from compliance_mcp.atr.current import evaluate_d17_evidence
from compliance_mcp.hpml.rules import evaluate_hpml_current
from compliance_mcp.trid import current as trid
import test_atr_current_reader as atr_fixture
import test_hpml_evaluator as hpml_fixture
import test_trid_evaluator as trid_fixture

ROOT = Path(__file__).resolve().parents[1]


class MortgageIntegrationTests(unittest.TestCase):
    def test_ledger_preserves_all_source_fields_and_assigned_ids(self):
        def read(path):
            with (ROOT / path).open(newline='') as stream:
                return list(csv.DictReader(stream))
        sources = ('docs/rdd-atr-trid.csv', 'docs/rdd-hpml.csv')
        rows = read('docs/rdd-mortgage.csv')
        indexed = {row['seed']: row for row in rows}
        expected = {row['seed_id'] for row in read('plans/archive/rdd-review/reference/issues.csv')
                    if row['repository'] == 'compliance_poc' and row['seed_id'].split('-')[0] in {'ATR', 'TRID', 'HPML'}}
        self.assertEqual(len(rows), len(indexed))
        self.assertEqual(set(indexed), expected)
        self.assertEqual(len(expected), 65)
        for path in sources:
            for original in read(path):
                found = indexed[original['seed']]
                self.assertEqual(found['source_fragment'], path)
                for field, value in original.items():
                    self.assertEqual(found[field], value, (original['seed'], field))

    def test_rate_product_and_loan_amount_are_independent(self):
        ref = {**hpml_fixture.REF, 'table_date':'2026-10-01', 'source':'synthetic'}
        data = hpml_fixture.case(rate_set_date='2026-10-07', principal_obligation=900000, apr=7.75,
                  pricing_product={'amortization_type':'fixed', 'term_years':30}, apor_reference=ref,
                  property_state_fips='15', property_county_fips='003', units=1)
        self.assertEqual(evaluate_hpml_current(data)['final_classification'], 'HPML')
        low = dict(data, property_state_fips='01', property_county_fips='001')
        self.assertEqual(evaluate_hpml_current(low)['final_classification'], 'Not HPML')
        missing = dict(data); missing.pop('pricing_product')
        self.assertEqual(evaluate_hpml_current(missing)['final_classification'], 'Unable To Determine')
        stale = dict(data, apor_reference={**ref, 'table_date':'2026-09-30'})
        self.assertEqual(evaluate_hpml_current(stale)['final_classification'], 'Unable To Determine')
        self.assertIsNone(atr.select_demo_apor('2027-03-03', 'ref-apor-fixed-15-year', demo_evidence=True))
        self.assertEqual(atr.select_demo_apor('2027-03-03', 'ref-apor-fixed-30-year', demo_evidence=True)['rate'], '7.280')

    def test_annual_qm_asset_windows_and_independent_d17_policy(self):
        fee = {'consummation_date':'2027-03-03', 'loan_amount':'100000', 'points_fees':'4296'}
        self.assertEqual(atr.evaluate_fee_arithmetic(fee)['fee_arithmetic'], 'within_limit')
        fee['points_fees'] = '4296.01'
        self.assertEqual(atr.evaluate_fee_arithmetic(fee)['fee_arithmetic'], 'over_limit')
        fee['consummation_date'] = '2028-03-03'
        self.assertEqual(atr.evaluate_fee_arithmetic(fee)['fee_arithmetic'], 'unable_to_determine')
        assets = {'consummation_date':'2027-12-01', 'application_date':'2027-03-31', 'assets_as_of':'2025-12-31',
                  'assets':'2784999999.99', 'verified':True, 'source_ref':'ref-assets'}
        self.assertEqual(atr.evaluate_small_creditor_assets(assets)['comparison'], 'within_limit')
        assets['assets'] = '2785000000'
        self.assertEqual(atr.evaluate_small_creditor_assets(assets)['comparison'], 'at_or_above_limit')
        assets.update(application_date='2027-04-01', assets_as_of='2026-12-31', assets='2885000000')
        self.assertEqual(atr.evaluate_small_creditor_assets(assets)['comparison'], 'at_or_above_limit')
        assets.pop('application_date')
        self.assertEqual(atr.evaluate_small_creditor_assets(assets)['comparison'], 'review')
        facts = atr_fixture.case()
        self.assertEqual(evaluate_d17_evidence(facts)['reconciliation'], 'met')
        facts['event_date'] = '2027-03-01'
        for group in ('income_items', 'obligations', 'tradelines'):
            for item in facts[group]:
                item['as_of'] = '2027-03-01'
        self.assertIsNone(evaluate_d17_evidence(facts))

    def test_calendar_actual_receipt_and_missing_cure_are_distinct(self):
        receipt = {'delivery_at':'2027-03-03T10:00:00-07:00', 'reviewed_at':'2027-03-10T12:00:00-07:00',
                   'delivery_verified':True, 'method':'mail', 'consumer_id':'a', 'document_id':'cd', 'document_version':'v1',
                   'receipt_at':'2027-03-04T10:00:00-07:00', 'receipt_verified':True}
        result = trid.evaluate_receipt_evidence(receipt)
        self.assertEqual((result['presumed_receipt_date'], result['effective_receipt_date'], result['receipt_basis']),
                         ('2027-03-06', '2027-03-04', 'actual'))
        receipt.pop('receipt_verified')
        self.assertEqual(trid.evaluate_receipt_evidence(receipt)['receipt_basis'], 'presumed')
        receipt['method'] = 'electronic'
        self.assertEqual(trid.evaluate_receipt_evidence(receipt)['status'], 'unable_to_determine')
        calendar = trid.evaluate_calendar_day({'day':'2027-03-06', 'review_date':'2027-03-10',
                                                'office_open':False, 'office_fact_verified':True,
                                                'observed_holiday':False, 'dated_closure':False})
        self.assertIs(calendar['precise_business_day'], True)
        self.assertIs(calendar['actual_creditor_business_day'], False)
        current = trid.review_trid_current(trid_fixture.case())
        self.assertEqual(current['revision_and_cure_evidence']['reason'], 'evidence_gap')
        self.assertIn('rule_results', current['historical_native_decision'])

    def test_changed_receipt_source_and_missing_setting_hold(self):
        receipt = {'delivery_at':'2027-03-03T10:00:00-07:00', 'reviewed_at':'2027-03-10T12:00:00-07:00',
                   'delivery_verified':True, 'method':'mail', 'consumer_id':'a', 'document_id':'cd', 'document_version':'v1'}
        select = trid.select_setting_with_continuity
        def changed(root, key, day):
            found = select(root, key, day)
            if key == 'trid.presumed_receipt.after_mailing' and found:
                return dict(found, value='2', row=dict(found['row'], value='2'))
            return found
        self.assertEqual(trid.evaluate_receipt_evidence(receipt)['presumed_receipt_date'], '2027-03-06')
        with patch.object(trid, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(trid.evaluate_receipt_evidence(receipt)['presumed_receipt_date'], '2027-03-05')
        with patch.object(trid, 'select_setting_with_continuity', return_value=None):
            self.assertIsNone(trid.evaluate_receipt_evidence(receipt)['presumed_receipt_date'])
        from compliance_mcp.atr import current as d17_current
        d17 = atr_fixture.case()
        d17.update(reported_dti='30.05', reported_residual='3500.50')
        lock, settings = d17_current.release_d17_settings()
        settings = copy.deepcopy(settings)
        self.assertEqual(evaluate_d17_evidence(d17)['reconciliation'], 'met')
        settings['lender.d17.residual_tolerance']['rows'][0]['value'] = '0.49'
        with patch.object(d17_current, 'release_d17_settings', return_value=(lock, settings)):
            self.assertEqual(evaluate_d17_evidence(d17)['reconciliation'], 'review')
        d17['incomes_complete'] = False
        self.assertIsNone(evaluate_d17_evidence(d17))
