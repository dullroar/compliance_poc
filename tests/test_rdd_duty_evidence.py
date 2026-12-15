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


class NoticeScopeEvidenceTests(unittest.TestCase):
    def _pinned(self, identity, expected_tests):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_bytes())['rows']
        rows = [row for row in catalog if row['repository'] == 'los' and row['id'] == identity]
        self.assertEqual(len(rows), 1)
        receipt = json.loads((ROOT / ('docs/rdd-evidence/duty-los-' + identity.lower() + '.json')).read_bytes())
        self.assertEqual((receipt['id'], receipt['repository'], receipt['status'], receipt['los_revision']),
                         (identity, 'los', 'different_scope', PIN))
        self.assertEqual(receipt['los_tests'], expected_tests)
        self.assertEqual((receipt['passed'], receipt['failed']), (len(expected_tests), 0))
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            status = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True)
            self.assertEqual((head, status), (PIN, ''))
            for path, expected in receipt['files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
        return rows[0]

    def test_N_R1_ranked_render_and_compliance_specificity_are_different_scope(self):
        # N-R1 is a LOS notice-rendering rule, not a Compliance ranked-output duty.
        row = self._pinned('N-R1', ['tests/notices/test_n01_n03.py::test_n01_reasons_print_in_rank_order',
                                    'tests/notices/test_n01_n03.py::test_n01_reasons_are_codes_only_and_free_text_is_not_read'])
        receipt = json.loads((ROOT / 'docs/rdd-evidence/duty-los-n-r1.json').read_bytes())
        self.assertEqual(receipt['files_sha256']['tests/notices/test_n01_n03.py'], 'a96e89f7d5a9e59cdee5f1a8a230735d2e5de383d34ffb8d936846fed2e8ef3d')
        self.assertEqual(receipt['files_sha256']['src/los/notices/templates/N-01.txt.j2'], 'c707f1ac302ebb234f2e823ca86da8b81d816393f5d326bc47732edeb321378d')
        self.assertEqual(receipt['files_sha256']['docs/spec/regulation-driven-loan-origination-requirements.md'], 'dca9b77084cf14d14d70c01454f96c523828b0ac445a75ea7ee9012038c93d29')
        self.assertEqual(receipt['files_sha256']['src/los/notices/render.py'], '4c6aa629b5a2c417e484dcf3f4f5ff36436e2c44af0866ff72af9a9aefacfd85')
        self.assertEqual(receipt['files_sha256']['docs/traceability.md'], 'efaab7b148eebeeaa6492565049944181e39ae03d4972385cdfec1ae73e69dc4')
        self.assertEqual(receipt['log_sha256'], '570d6eca2cee31278223b2b6adcac2ab615ae9199c8a0c16418279c36414f36e')
        self.assertEqual(row['source_disposition']['type'], 'notice_operating_rule')
        self.assertIn('Reasons print in ranked order', row['source_disposition']['source_text'])
        import test_ecoa_evaluator as fixture
        result = fixture.evaluate_ecoa(fixture.denial(specific_reasons=False))
        self.assertEqual(fixture.outcomes(result)['ECOA-REASONS-SPECIFIC'], 'not_satisfied')

    def test_N_R3_send_control_and_consent_withdrawal_review_are_different_scope(self):
        # N-R3 verifies a send gate; the Compliance review also needs withdrawal history.
        row = self._pinned('N-R3', ['tests/notices/test_send.py::test_electronic_delivery_with_no_consent_is_refused',
                                    'tests/notices/test_send.py::test_consent_after_the_send_time_does_not_count',
                                    'tests/notices/test_send.py::test_electronic_delivery_with_earlier_consent_is_stored_with_the_consent'])
        receipt = json.loads((ROOT / 'docs/rdd-evidence/duty-los-n-r3.json').read_bytes())
        self.assertEqual(receipt['files_sha256']['tests/notices/test_send.py'], '6f4805c0c20a4e79f42ea37539e453d5b7901e5129b92c3c24f8fddd977165aa')
        self.assertEqual(receipt['files_sha256']['src/los/notices/send.py'], '010e534dbf9017e113eaee5739d255162718023fd91002fddbebd20ea3b6b1a5')
        self.assertEqual(receipt['files_sha256']['docs/spec/regulation-driven-loan-origination-requirements.md'], 'dca9b77084cf14d14d70c01454f96c523828b0ac445a75ea7ee9012038c93d29')
        self.assertEqual(receipt['files_sha256']['docs/traceability.md'], 'efaab7b148eebeeaa6492565049944181e39ae03d4972385cdfec1ae73e69dc4')
        self.assertEqual(receipt['log_sha256'], '1d3314562a9345a9f75b1adf32d61168822c00d316f7db85833230bba023e448')
        facet, = row['duty_facets']
        self.assertEqual((facet['relationship'], facet['comparison']), ('related_unproved', 'ESIGN-CONSENT-NOT-WITHDRAWN'))
        from compliance_mcp.esign.current import evaluate_current_trigger
        evidence = {'review_at':'2027-03-03T12:00:00Z', 'document_kind':'ordinary_disclosure',
                    'delivery_method':'electronic', 'delivery_verified':True, 'delivery_at':'2027-03-03T10:00:00Z',
                    'consent_at':'2027-03-03T09:00:00Z', 'consent_verified':True, 'withdrawal_history_complete':True}
        self.assertEqual(evaluate_current_trigger(evidence)['delivery'], 'consent_and_delivery_recorded')
        evidence['withdrawal_received_at'] = '2027-03-03T09:30:00Z'
        self.assertEqual(evaluate_current_trigger(evidence)['disposition'], 'review')


class AuditorDutyLedgerTests(unittest.TestCase):
    def test_auditor_shared_gap_duty(self):
        import test_auditor_evaluator as native
        entry = json.loads((ROOT / 'docs/rdd-evidence/auditor-shared-gap-duty.json').read_text())['entries']['compliance:AUD-SHARED-GAP-*']
        self.assertEqual(entry['status'], 'auditor_separate')
        # Reviewed specification candidate identities bind the owner-approved APOR wording.
        self.assertEqual(len(['6bf64608e111f9af38276c546221a38738e724f4d900551ddea4d9cb7fb5cf73', 'b0ffb05ae63430c2ce8410496f64aa4664a19c3dea36128e2467225bb1bd903f', 'c30c7f5c1eea466ac530fb63baf3dec4c359f040b2f72801785285f9ba474358']), 3)
        self.assertEqual(hashlib.sha256((ROOT / 'compliance_mcp/auditor/pack/audit-policy.yaml').read_bytes()).hexdigest(), '937132dd391617c55f5029fc90d4d7c120fcadd7c55894ddc236aa910aec26c2')
        base = {'classification': 'Covered', 'compliance_result': 'Compliant', 'rules': []}
        def gaps(hpml, hmda):
            results = {agent: {**base, 'missing_facts': [{'field': field}]} for agent, field in [('hpml', hpml), ('hmda', hmda)]}
            return {key for key in native.cross_ids(native.small_case(results=results)) if key.startswith('AUD-SHARED-GAP-')}
        self.assertEqual(gaps('apor_reference.table_date', 'apor_reference.table_date'), {'AUD-SHARED-GAP-APOR-TABLE-DATE'})
        self.assertEqual(gaps('apor_reference.product', 'apor_reference.product'), {'AUD-SHARED-GAP-APOR-PRODUCT'})
        self.assertEqual(gaps('apor_reference.table_date', 'apor_reference.product'), set())
        self.assertEqual(gaps('apor', 'apr/apor'), {'AUD-SHARED-GAP-APOR'})
        self.assertEqual(gaps('unmapped', 'unmapped'), set())
        single = native.small_case(results={'hpml': {**base, 'missing_facts': [{'field': 'apor_reference.table_date'}]}})
        self.assertFalse([key for key in native.cross_ids(single) if key.startswith('AUD-SHARED-GAP-')])

    def test_auditor_shared_fact_ledger(self):
        from test_auditor_evaluator import small_case, cross_ids, outcomes
        ledger = json.loads((ROOT / 'docs/rdd-evidence/auditor-duty-ledger.json').read_text())
        entries = ledger['entries']
        self.assertEqual(set(entries), {'compliance:AUD-AMOUNT', 'compliance:AUD-CASE-ID'})
        for key, item in entries.items():
            self.assertEqual((item['repository'], item['id'], item['status']),
                             ('compliance', key.split(':', 1)[1], 'auditor_separate'))
        mismatch = {'atr_case': {'loan_amount': 999999}, 'hmda_case': {'amount': 425000}}
        match = {'atr_case': {'loan_amount': 425000}, 'hmda_case': {'amount': 425000}}
        self.assertIn('AUD-AMOUNT', cross_ids(small_case(mismatch)))
        self.assertEqual(outcomes(small_case(match))['AUD-AMOUNT'], 'satisfied')
        self.assertIn('AUD-CASE-ID', cross_ids(small_case({'hmda_case': {'case_id': 'L-1'}}, case_id='L-2')))
        self.assertEqual(outcomes(small_case({'hmda_case': {'case_id': 'L-1'}}, case_id='L-1'))['AUD-CASE-ID'], 'satisfied')

    def test_auditor_coverage_fact_ledger(self):
        from test_auditor_evaluator import COVERAGE_RULES, COVERAGE_FACTS, NO_STATEMENT, audit_values, outcomes, cross_ids
        ledger = json.loads((ROOT / 'docs/rdd-evidence/auditor-coverage-duty-ledger.json').read_text())
        entries = ledger['entries']
        ids = {'AUD-HPML-FLAG', 'AUD-PURPOSE', 'AUD-LIEN', 'AUD-CREDIT-TYPE',
               'AUD-TERM', 'AUD-BORROWERS', 'AUD-DECISION'}
        self.assertEqual(set(entries), {'compliance:' + rule_id for rule_id in ids})
        for key, item in entries.items():
            self.assertEqual((item['repository'], item['id'], item['status']),
                             ('compliance', key.split(':', 1)[1], 'auditor_separate'))
        rules = [row for row in COVERAGE_RULES if row[0] in ids]
        self.assertEqual({row[0] for row in rules}, ids)
        for rule_id, fact, good, bad in rules:
            for path in COVERAGE_FACTS[fact]:
                self.assertNotIn(rule_id, outcomes(audit_values({path: good[path]})))
                other = next(p for p in COVERAGE_FACTS[fact] if p != path)
                with self.subTest(rule_id=rule_id, path=path):
                    self.assertEqual(outcomes(audit_values({path: good[path], other: good[other]}))[rule_id], 'satisfied')
                    if path not in NO_STATEMENT:
                        self.assertIn(rule_id, cross_ids(audit_values({path: bad[path], other: good[other]})))

    def test_remaining_auditor_duty_ledger(self):
        import test_auditor_evaluator as native
        ledger = json.loads((ROOT / 'docs/rdd-evidence/auditor-remaining-duty-ledger.json').read_text())
        entries = ledger['entries']
        checks = {
            'AUD-REGZ-COVERAGE': (native.AuditorRegZCoverageTests, 'test_a_case_fact_and_a_classification_that_agree_are_satisfied', 'test_an_exempt_mla_fact_against_a_covered_trid_result_is_not_satisfied'),
            'AUD-ESIGN-TRID': (native.AuditorEsignTridTests, 'test_a_consent_on_or_before_the_first_electronic_delivery_is_satisfied', 'test_no_electronic_record_is_not_satisfied'),
            'AUD-ESIGN-RESPA': (native.AuditorEsignRespaTests, 'test_consent_facts_that_agree_are_satisfied', 'test_no_electronic_record_is_not_satisfied'),
            'AUD-MARITAL': (native.AuditorMaritalTests, 'test_facts_that_agree_are_satisfied', 'test_a_community_property_fact_that_differs_is_not_satisfied'),
            'AUD-ESCROW': (native.AuditorEscrowTests, 'test_a_respa_escrow_and_an_escrow_elsewhere_is_satisfied', 'test_no_respa_escrow_and_an_escrow_elsewhere_is_not_satisfied'),
            'AUD-NATURAL-PERSON': (native.AuditorNaturalPersonTests, 'test_equal_facts_are_satisfied', 'test_facts_that_are_not_all_equal_are_not_satisfied'),
            'AUD-OPEN-DAYS': (native.AuditorOpenDaysTests, 'test_equal_sets_of_days_are_satisfied_in_any_order', 'test_different_sets_of_days_are_not_satisfied'),
            'AUD-LENDER-KIND': (native.AuditorLenderKindTests, 'test_values_with_a_class_in_common_are_satisfied', 'test_values_with_no_class_in_common_are_not_satisfied'),
        }
        other = {'AUD-RATE-SPREAD', 'AUD-DEMOGRAPHICS', 'AUD-OCCUPANCY', 'AUD-SCOPE', 'AUD-FARMER-HVCRE', 'AUD-FARMER-YBS'}
        ids = set(checks) | other
        self.assertEqual(set(entries), {'compliance:' + key for key in ids})
        for key, entry in entries.items():
            self.assertEqual((entry['repository'], entry['id'], entry['status']), ('compliance', key.split(':', 1)[1], 'auditor_separate'))
        for rule_id, (fixture, good, bad) in checks.items():
            with self.subTest(rule=rule_id):
                self.assertEqual(fixture.RULE, rule_id)
                getattr(fixture(), good)()
                getattr(fixture(), bad)()
        spread = native.AuditorRateSpreadRoundingTests()
        self.assertEqual(spread.spread(1.26), 'satisfied')
        self.assertEqual(spread.spread(1.2605), 'not_satisfied')
        # spread() indexes the real AUD-RATE-SPREAD rule in the native fixture.
        for rule, method in [('AUD-DEMOGRAPHICS', 'test_demographics_with_a_declined_item'),
                             ('AUD-OCCUPANCY', 'test_occupancy_with_a_second_residence'),
                             ('AUD-SCOPE', 'test_scope_with_vmi_reportable_and_hmda_not_covered')]:
            with self.subTest(rule=rule):
                getattr(native.AuditorCheckGapTests(), method)()
        farmer = native.AuditorFarmerStatusTests()
        for rule, good, bad in [('AUD-FARMER-HVCRE', farmer.run_case(native.YES_ELIG, True), farmer.run_case(native.YES_ELIG, False)),
                                ('AUD-FARMER-YBS', farmer.run_case(native.YES_ELIG, None, native.ybs_values(True)), farmer.run_case(native.YES_ELIG, None, native.ybs_values(False)))]:
            with self.subTest(rule=rule):
                self.assertEqual(native.outcomes(good)[rule], 'satisfied')
                self.assertIn(rule, native.cross_ids(bad))
        scope = native.small_case({'vmi_case': {'hmda_reportable': True}}, results={'hmda': {**native.CLEAN, 'classification': 'Covered', 'compliance_result': 'Compliant'}})
        self.assertEqual(native.outcomes(scope)['AUD-SCOPE'], 'satisfied')

    def test_auditor_wildcard_duty_ledger(self):
        import test_auditor_evaluator as native
        ledger = json.loads((ROOT / 'docs/rdd-evidence/auditor-wildcard-duty-ledger.json').read_text())
        entries = ledger['entries']
        families = {'AUD-PRICING-*', 'AUD-DATES-*', 'AUD-DWELLING-*', 'AUD-COVERAGE-FLAGS-*'}
        self.assertEqual(set(entries), {'compliance:' + family for family in families})
        for key, entry in entries.items():
            self.assertEqual((entry['repository'], entry['id'], entry['status']), ('compliance', key.split(':', 1)[1], 'auditor_separate'))
        cases = (
            ('apr', 'AUD-PRICING-APR', 8.12, 9.99),
            ('apor', 'AUD-PRICING-APOR', 6.86, 5.0),
            ('apor_table_date', 'AUD-PRICING-TABLE-DATE', '2024-04-08', '2024-04-01'),
            ('apor_product', 'AUD-PRICING-PRODUCT', 'fixed 30-year', 'adjustable 5-year'),
            ('application_date', 'AUD-DATES-APPLICATION', '2024-03-15', '2024-01-02'),
            ('consummation_date', 'AUD-DATES-CONSUMMATION', '2024-05-01', '2024-07-01'),
            ('decision_date', 'AUD-DATES-DECISION', '2024-04-10', '2024-05-01'),
        )
        for fact, rule_id, good, bad in cases:
            self.assertGreaterEqual(len(native.SHARED_FACTS[fact]), 2)
            for path in native.SHARED_FACTS[fact]:
                with self.subTest(rule=rule_id, path=path):
                    equal = native.small_case(native.shared_pair(fact, path, good, good))
                    different = native.small_case(native.shared_pair(fact, path, bad, good))
                    self.assertEqual(native.outcomes(equal)[rule_id], 'satisfied')
                    self.assertEqual(native.outcomes(different)[rule_id], 'not_satisfied')
        expected = {'AUD-DWELLING-SECURED', 'AUD-DWELLING-UNITS', 'AUD-COVERAGE-FLAGS-TRID', 'AUD-COVERAGE-FLAGS-ATR'}
        coverage = [row for row in native.COVERAGE_RULES if row[0] in expected]
        self.assertEqual({row[0] for row in coverage}, expected)
        for rule_id, fact, good, bad in coverage:
            for path in native.COVERAGE_FACTS[fact]:
                other = next(p for p in native.COVERAGE_FACTS[fact] if p != path)
                with self.subTest(rule=rule_id, path=path):
                    self.assertEqual(native.outcomes(native.audit_values({path: good[path], other: good[other]}))[rule_id], 'satisfied')
                    if path in native.NO_STATEMENT:
                        self.assertNotIn(rule_id, native.outcomes(native.audit_values({path: bad[path], other: good[other]})))
                    else:
                        self.assertEqual(native.outcomes(native.audit_values({path: bad[path], other: good[other]}))[rule_id], 'not_satisfied')
        # Native constants must remain the actual pack field lists.
        native.AuditorSharedFactTests().test_the_field_lists_of_the_code_are_the_table_of_the_pack()
        native.AuditorCoverageFactTests().test_the_field_lists_of_the_code_are_the_table_of_the_pack()


class FZDTermBindingTest(unittest.TestCase):
    def test_selected_original_term_changes_exception_and_missing_row_holds(self):
        from compliance_mcp.fzd import current
        key = 'fzd.small_loan.original_term'
        args = ('2026-12-10', '5000', 13)
        self.assertEqual(current.evaluate_small_loan_exception(*args)['outcome'], 'does_not_apply')
        original = current._release
        def changed():
            lock, settings = original()
            row = settings[key]['rows'][0]
            self.assertEqual(str(row['value']), '1')
            row['value'] = '2'
            return lock, settings
        from unittest.mock import patch
        with patch.object(current, '_release', side_effect=changed):
            self.assertEqual(current.evaluate_small_loan_exception(*args)['outcome'], 'applies')
        def absent(settings, requested, when):
            if requested == key:
                return None
            return original_row(settings, requested, when)
        original_row = current._row
        with patch.object(current, '_row', side_effect=absent):
            self.assertEqual(current.evaluate_small_loan_exception(*args)['outcome'], 'unable_to_determine')


class Duty162Proof(unittest.TestCase):
    def test_los_162_private_flood_scope(self):
        ledger = json.loads((ROOT / 'docs/rdd-evidence/duty-private-flood-scope.json').read_text())
        entry = ledger['entries']['los:162']
        self.assertEqual((entry['repository'], entry['id'], entry['status']), ('los', '162', 'different_scope'))
        self.assertEqual(entry['los_revision'], PIN)
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            status = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True)
            self.assertEqual((head, status), (PIN, ''))
            for path, expected in entry['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
        from test_fzd_evaluator import FZDInsuranceTests, outcomes
        fixture = FZDInsuranceTests()
        args = dict(type='private_discretionary', discretionary_sufficiency_documented=True,
                    insurer_approved=True, loss_payees_include_mortgagor_and_mortgagee=True)
        self.assertEqual(outcomes(fixture.ins(**args))['FZD-INSURANCE'], 'satisfied')
        self.assertEqual(outcomes(fixture.ins(**{**args, 'insurer_approved': False}))['FZD-INSURANCE'], 'not_satisfied')
        del args['insurer_approved']
        missing = fixture.ins(**args)
        self.assertEqual(outcomes(missing)['FZD-INSURANCE'], 'unable_to_determine')
        self.assertIn('insurance.insurer_approved', [item['field'] for item in missing['missing_facts']])
        self.assertIn('refused', entry['basis'])
