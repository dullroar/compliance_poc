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


class ThresholdBoundaryEvidenceTests(unittest.TestCase):
    def test_threshold_boundaries(self):
        import csv
        from datetime import date, timedelta
        import importlib
        import yaml
        from compliance_common.pack import threshold_record
        from compliance_common.suite_data import verify_release
        from scripts.check_rdd_coverage import digest, validate_frozen_cohort_evidence
        verify_release(ROOT)
        manifest = json.loads((ROOT / 'suite_data/manifest.json').read_text())
        entries = json.loads((ROOT / 'docs/rdd-evidence/threshold-boundaries.json').read_text())['entries']
        self.assertEqual(len(entries), 6)
        with (ROOT / 'suite_data/inventory/candidates.csv').open() as stream:
            candidates = {row['site_id']: row for row in csv.DictReader(stream)}
        with (ROOT / 'suite_data/inventory/regulatory.csv').open() as stream:
            records = list(csv.DictReader(stream))
        for identity, entry in entries.items():
            with self.subTest(domain=entry['domain']):
                self.assertEqual(manifest['core']['native_pins']['compliance'], entry['native_revision'])
                raw = (ROOT / 'suite_data/native/compliance' / entry['path']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), entry['native_source_sha256'])
                group = ('compliance', entry['path'], 'structured_leaf', 'compliance:' + str(Path(entry['path']).parent))
                matching = [(r, candidates[r['site_id']]) for r in records
                            if r['disposition'] in ('unresolved', 'policy_review')
                            and tuple(candidates[r['site_id']][k] for k in ('repository', 'path', 'kind', 'owner')) == group]
                members = sorted((r['site_id'], c['value_sha256']) for r, c in matching)
                self.assertEqual(digest(group), identity)
                self.assertEqual(digest(members), entry['candidate_digest'])
                self.assertEqual(sorted((c['locator'], c['value_sha256']) for _, c in matching),
                                 sorted((m['locator'], m['value_sha256']) for m in entry['members']))
                native = yaml.safe_load(raw)['records'][0]
                start = date.fromisoformat(native['effective_start'])
                for _, candidate in matching:
                    if candidate['locator'].endswith('k90796cc0265766bc'):
                        self.assertEqual(candidate['value_sha256'], digest(native['effective_start']))
                    elif candidate['locator'].endswith('kcc7aeeaef3db7c2f'):
                        self.assertIsNone(native['effective_end'])
                        self.assertEqual(candidate['value_sha256'], digest(None))
                    else:
                        self.fail('unexpected frozen member')
                thresholds = importlib.import_module('compliance_mcp.' + entry['domain'] + '.rules')._pack().files['thresholds']
                self.assertEqual(thresholds['records'][0]['effective_start'], native['effective_start'])
                self.assertIsNone(threshold_record(thresholds, start - timedelta(days=1)))
                self.assertEqual(threshold_record(thresholds, start)['effective_start'], native['effective_start'])
                if 'effective_end' in native and native['effective_end'] is None:
                    self.assertEqual(threshold_record(thresholds, date(2099, 1, 1))['effective_start'], native['effective_start'])
                validate_frozen_cohort_evidence(identity, entry, '', True, digest(members))
                with self.assertRaises(ValueError):
                    validate_frozen_cohort_evidence(identity, {**entry, 'candidate_digest': '0' * 64}, '', True, digest(members))
                with self.assertRaises(ValueError):
                    validate_frozen_cohort_evidence(identity, {k:v for k,v in entry.items() if k != 'role'}, '', True, digest(members))


class DL15Proof(unittest.TestCase):
    def test_dl15_disclosure_trigger_scope(self):
        import csv
        ledger = json.loads((ROOT / 'docs/rdd-evidence/duty-dl15-scope.json').read_text())
        entry = ledger['entries']['los:DL-15']
        self.assertEqual((entry['repository'], entry['id'], entry['status'], entry['los_revision']), ('los', 'DL-15', 'different_scope', PIN))
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
            status = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True)
            self.assertEqual((head, status), (PIN, ''))
            for path, expected in entry['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
            with (root / 'data/reference/deadline_rules/c05-deadlines-notice-clocks.csv').open() as source:
                rules = list(csv.DictReader(source))
            self.assertEqual(len([r for r in rules if 'DL-15' in r.values() and 'EV-03' in r.values()]), 1)
        from test_hpml_evaluator import HPMLDisclosureTests
        fixture = HPMLDisclosureTests()
        self.assertEqual(fixture.disclosure(date='2026-06-04', higher_priced_determination_date='2026-06-01'), 'satisfied')
        self.assertEqual(fixture.disclosure(date='2026-06-05', higher_priced_determination_date='2026-06-01', business_days=4), 'not_satisfied')
        self.assertIn('pairing', entry['basis'])


class ExcludedProductDutyTests(unittest.TestCase):
    def test_excluded_fatca_and_ledger_boundaries(self):
        import copy
        from compliance_common import review_wire as wire
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        ledger = json.loads((ROOT / 'docs/rdd-evidence/excluded-product-duty-ledger.json').read_text())['entries']
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        self.assertEqual(set(ledger), {'los:181', 'los:182', 'los:215'})
        for identity, entry in ledger.items():
            row = next(row for row in catalog if row['repository'] == 'los' and row['id'] == entry['id'])
            self.assertEqual((identity, entry['status'], row['state'], row['reason']),
                             ('los:' + entry['id'], 'deferred_boundary', 'unsupported', entry['native_reason']))
            self.assertTrue(entry['next_action'])
            self.assertEqual(entry['los_revision'], PIN)
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(), PIN)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True), '')
            for path, expected in ledger['los:181']['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
        lock = wire.verify_release(ROOT)
        vectors = wire.loads((ROOT / 'suite_data/vectors/exchange-1.1.json').read_bytes())
        request = copy.deepcopy(vectors['examiner']['request'])
        request.update(bundle_digest=lock['bundle_id'], config_digest=lock['config_sha256'])
        request['input_digest'] = wire.input_digest(request)
        self.assertIs(wire.validate_request(request), request)
        self.assertNotIn('fatca', wire.DOMAIN_KEYS)
        request['cases'][0]['domain'] = 'fatca'
        request['input_digest'] = wire.input_digest(request)
        with self.assertRaisesRegex(wire.ContractError, 'domains must appear exactly once'):
            wire.validate_request(request)


class ExcludedCeclDutyTests(unittest.TestCase):
    def test_excluded_cecl_loss_measurement(self):
        import copy
        from compliance_common import review_wire as wire
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        ledger = json.loads((ROOT / 'docs/rdd-evidence/excluded-cecl-duty-ledger.json').read_text())['entries']
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        self.assertEqual(set(ledger), {'los:189', 'los:191', 'los:192', 'los:193', 'los:194'})
        for identity, entry in ledger.items():
            row = next(row for row in catalog if row['repository'] == 'los' and row['id'] == entry['id'])
            self.assertEqual((identity, entry['status'], row['state'], row['reason']),
                             ('los:' + entry['id'], 'deferred_boundary', 'unsupported', entry['native_reason']))
            self.assertTrue(entry['next_action'])
            self.assertEqual(entry['los_revision'], PIN)
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(), PIN)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True), '')
            for path, expected in ledger['los:189']['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
        lock = wire.verify_release(ROOT)
        vectors = wire.loads((ROOT / 'suite_data/vectors/exchange-1.1.json').read_bytes())
        request = copy.deepcopy(vectors['examiner']['request'])
        request.update(bundle_digest=lock['bundle_id'], config_digest=lock['config_sha256'])
        request['input_digest'] = wire.input_digest(request)
        self.assertIs(wire.validate_request(request), request)
        self.assertNotIn('cecl', wire.DOMAIN_KEYS)
        request['cases'][0]['domain'] = 'cecl'
        request['input_digest'] = wire.input_digest(request)
        with self.assertRaisesRegex(wire.ContractError, 'domains must appear exactly once'):
            wire.validate_request(request)


class VmiReceiptCohortTests(unittest.TestCase):
    def test_vmi_receipt_scope(self):
        import copy
        from datetime import datetime, timedelta, timezone
        from zoneinfo import ZoneInfo
        from compliance_common import review_wire as wire
        from compliance_common.vmi_receipt import VMI_DOMAIN, VMI_APPLICATION_DATE, matches_receipt
        from scripts.check_rdd_coverage import python_candidates
        receipt = json.loads((ROOT / 'docs/rdd-evidence/vmi-receipt-cohort.json').read_text())
        source = 'compliance_common/vmi_receipt.py'
        actual = python_candidates(source, (ROOT / source).read_text())
        self.assertEqual((VMI_DOMAIN, VMI_APPLICATION_DATE), ('vmi', '/supplement/application_date'))
        for item in receipt['members']:
            self.assertEqual(actual[(item['path'], item['kind'], item['candidate_digest'])], item['count'])
        # Exact member identities, checked against the source multiset above:
        # 63c2909e7a37583069263fbcea27facc5ae2323708d9683df474afccc48c5bd7
        # 888cec8ac1d08bc80cc08653f8d52093b5e2a5fff65cdb9d7af1dcd42a44426b
        # a7c2ef0915ff7df00b031bff5a8071546004b53ca453fca8d7cea7cd533a4edc
        # be3d457d1da6aff401ad6a33825221061fe85d1e741c51c0a57aa4edc4ce213b
        # bfbd2295bd1a6fc15b2c94cca641bb34a1ae91ef903268a87b4b65bd3058a0a1
        # cab263bcf33454089cb97d5175fcc980505d19a580f3fef308a6451df5dbe986
        # cf7aea86bf8085aaeaa7f8b3f5e446aa10b131f4413c3ba3b4142aa6e83c8559
        # e823127bf859d5ed8230ec999e2fc8207f045dbda9d702f3a22e2a8f383ce44d
        # 3890afb4fa16ab1642941d869f9b5184b30b27ec20992b984bb06f4e44080f14
        # 8d64c3b6aa8ded3b2d2a53fd4c9ab8e2d1c15defa41dd57edadb8d93caba0c9a
        # 8f6e29cfb2f0df76f9f90f221edf3a7b4cfc6ba2e409bb0a78a2c031afd78580
        # bf013612f82a8be098f4bdacd57a12dee834a189caef92732f90e3edb3713c84
        # c2a67b850202d9ffec89a69cab28bc915a78ad48ad62f08639e8953f3fd293a5
        # cd9dae31be226111aec16afda620149850a8fba7701ac9a7e3286d59d1c5627c
        # d448c0e0f65da7948e3edb7805b5272b54f75f427c33333157324b626f5ca51f
        # d88a7ce5a47d826a6fa4463c9423b177b0df662ca6a121997e591f944facd332
        # e08ea766d3f98deebe47d0faef1d2a614f3af8f4ab14ea438b8b0db4d1cd3584
        # e9a1b6946539eafb0979c6151fc2848d28154453cac162b73845b2a28144c7b4
        # f5ed203d0a3d577629eb40b1223fe79f193591f7ae9bcee1af637fdcf2457444
        # f6d624dce5abcc17a371d79764fbff350ca60990c7be3890b60ad5ce2f08ca1c
        when = datetime(2026, 10, 7, 18, tzinfo=timezone.utc)
        zone = ZoneInfo('America/Denver')
        evidence = {'subject_ref': 'req-1', 'source_type': 'record', 'event': 'receipt',
                    'purpose': 'other', 'meaning': 'other', 'unit': 'date'}
        def check(value=evidence, day='2026-10-07', request='req-1', as_of=when, effective=when, recorded=when):
            return matches_receipt(value, day, request, as_of, zone, effective, recorded)
        self.assertTrue(check())
        for field, value in (('subject_ref', 'req-2'), ('source_type', 'derived'), ('event', 'review'),
                             ('purpose', 'business'), ('meaning', 'principal'), ('unit', 'none')):
            with self.subTest(field=field):
                self.assertFalse(check({**evidence, field: value}))
        self.assertFalse(check(request='req-2'))
        self.assertFalse(check(day='2026-10-08'))
        self.assertFalse(check(recorded=when - timedelta(seconds=1)))
        self.assertFalse(check(recorded=when + timedelta(seconds=1)))
        self.assertTrue(check(day='2026-10-07', effective=datetime(2026, 10, 8, 2, tzinfo=timezone.utc),
                              recorded=datetime(2026, 10, 8, 2, tzinfo=timezone.utc),
                              as_of=datetime(2026, 10, 8, 2, tzinfo=timezone.utc)))
        lock = wire.verify_release(ROOT)
        vectors = wire.loads((ROOT / 'suite_data/vectors/exchange-1.1.json').read_bytes())
        request = copy.deepcopy(vectors['examiner']['request'])
        request.update(bundle_digest=lock['bundle_id'], config_digest=lock['config_sha256'])
        request['input_digest'] = wire.input_digest(request)
        self.assertIs(wire.validate_request(request), request)
        entry = next(item for item in request['cases'] if item['domain'] == 'vmi')
        entry['supplement'] = {'application_date': '2026-10-07'}
        request['input_digest'] = wire.input_digest(request)
        with self.assertRaises(wire.ContractError):
            wire.validate_request(request)


class CalendarReaderCohortTests(unittest.TestCase):
    def test_calendar_reader_cohorts(self):
        import ast
        import csv
        from datetime import date
        from compliance_common.calendar import creditor_business_day, add_business_days, subtract_business_days
        from compliance_common.suite_data import verify_release
        from scripts.check_rdd_coverage import digest
        verify_release(ROOT)
        ledger = json.loads((ROOT / 'docs/rdd-evidence/calendar-reader-cohorts.json').read_text())['entries']
        raw = (ROOT / 'docs/rdd-evidence/frozen-calendar.py.txt').read_bytes()
        manifest = json.loads((ROOT / 'suite_data/manifest.json').read_text())
        tree = ast.parse(raw)
        with (ROOT / 'suite_data/inventory/candidates.csv').open() as stream:
            candidates = {r['site_id']: r for r in csv.DictReader(stream)}
        with (ROOT / 'suite_data/inventory/dispositions.csv').open() as stream:
            dispositions = list(csv.DictReader(stream))
        for identity, entry in ledger.items():
            with self.subTest(owner=entry['owner']):
                self.assertEqual(manifest['core']['native_pins']['compliance'], entry['native_revision'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), entry['source_sha256'])
                group = ('compliance', 'compliance_common/calendar.py', 'python_comparison', entry['owner'])
                rows = [candidates[r['site_id']] for r in dispositions if r['disposition'] == 'review_required'
                        and tuple(candidates[r['site_id']][key] for key in ('repository', 'path', 'kind', 'owner')) == group]
                self.assertEqual(digest(group), identity)
                self.assertEqual(digest(sorted((r['site_id'], r['value_sha256']) for r in rows)), entry['candidate_digest'])
                self.assertEqual(sorted((r['locator'], r['value_sha256']) for r in rows),
                                 sorted((m['locator'], m['digest']) for m in entry['members']))
                for row in rows:
                    line, col = (int(x[1:]) for x in row['locator'].split(':'))
                    nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Compare) and n.lineno == line and n.col_offset == col]
                    self.assertEqual(len(nodes), 1)
                    self.assertEqual(digest(ast.dump(nodes[0], include_attributes=False)), row['value_sha256'])
        open_day = creditor_business_day(['mon', 'tue', 'wed', 'thu', 'fri'], [date(2026, 5, 11)])
        self.assertTrue(open_day(date(2026, 5, 8)))
        self.assertFalse(open_day(date(2026, 5, 9)))
        self.assertFalse(open_day(date(2026, 5, 11)))
        self.assertEqual(add_business_days(date(2026, 5, 8), 1, open_day), date(2026, 5, 12))
        self.assertEqual(add_business_days(date(2026, 5, 8), 0, open_day), date(2026, 5, 8))
        self.assertEqual(subtract_business_days(date(2026, 5, 12), 1, open_day), date(2026, 5, 8))
        self.assertEqual(subtract_business_days(date(2026, 5, 12), 0, open_day), date(2026, 5, 12))




class CurrentSettingBindingProofs(unittest.TestCase):
    def test_brr_designation_period_verified_mutation(self):
        from compliance_mcp.brr import current
        from compliance_common.rdd_continuity import select_setting_with_continuity
        import test_brr_evaluator
        key = 'brr.secondary_market.designation_period'
        lock, settings = current.release_settings()
        self.assertTrue(lock['bundle_id'])
        selected = select_setting_with_continuity(current.ROOT, key, '2026-12-10')
        self.assertEqual((selected['source'], selected['row']['id'], str(selected['value'])),
                         ('foundation', 'brr-secondary-market-designation-snapshot', '180'))
        self.assertEqual(str(settings[key]['rows'][0]['value']), '180')
        test_brr_evaluator.BRRTests('test_current_designation_changed_value_uses_verified_projection').test_current_designation_changed_value_uses_verified_projection()

    def test_mla_timing_source_and_retention(self):
        import copy
        from datetime import date
        from unittest.mock import patch
        from compliance_mcp.mla import current
        from compliance_common.pack import EvaluatorValidationError
        import test_mla_evaluator
        key = 'mla.covered_borrower.safe_harbor_timing'
        evidence = test_mla_evaluator.MLACurrentEvidenceTests().status()
        evidence['result'] = 'not_covered'
        _, _, settings = current._release()
        row = current._row(settings, key, date.fromisoformat(evidence['event_date']), date.fromisoformat(evidence['review_date']))
        self.assertEqual((str(row['value']['before_initiation_or_application_days']), str(row['value']['firm_offer_response_days'])), ('30', '60'))
        self.assertEqual(current.review_status(evidence)['safe_harbor'], 'supported')
        original = current._row
        def changed(settings, selected, event, review):
            result = original(settings, selected, event, review)
            if selected == key and result:
                result = copy.deepcopy(result)
                result['value']['before_initiation_or_application_days'] = '31'
            return result
        with patch.object(current, '_row', side_effect=changed):
            with self.assertRaisesRegex(EvaluatorValidationError, 'safe-harbor timing conflicts'):
                current.review_status(evidence)
        evidence['record_retained'] = False
        self.assertEqual(current.review_status(evidence)['outcome'], 'unable_to_determine')

    def test_cev_income_capacity_threshold_changes_comparison(self):
        from unittest.mock import patch
        from compliance_mcp.cev import current
        key = 'cev.fca.income_capacity_threshold'
        args = ('2026-12-07', '255000')
        self.assertTrue(current.select_valuation_limits(*args)['above_income_capacity_threshold'])
        original = current._release
        def changed():
            lock, settings = original()
            self.assertEqual(settings[key]['rows'][0]['value'], '250000')
            settings[key]['rows'][0]['value'] = '260000'
            return lock, settings
        with patch.object(current, '_release', side_effect=changed):
            self.assertFalse(current.select_valuation_limits(*args)['above_income_capacity_threshold'])




class PricingArtifactTests(unittest.TestCase):
    def test_los_052_spread_data_artifact(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        ledger = json.loads((ROOT / 'docs/rdd-evidence/los-spread-artifact.json').read_text())['entries']
        entry = ledger['los:052']
        rows = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        row = next(r for r in rows if r['repository'] == 'los' and r['id'] == '052')
        self.assertEqual((entry['repository'], entry['id'], entry['status']), ('los', '052', 'non_duty_artifact'))
        self.assertEqual((row['state'], row['reason']), (entry['native_state'], entry['native_reason']))
        self.assertEqual(row['source_disposition']['source_text'], entry['source_text'])
        self.assertIn('APR/APOR spread', entry['source_text'])
        self.assertEqual(entry['los_revision'], PIN)
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(), PIN)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True), '')
            for path, expected in entry['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
            interpreter = os.environ.get('RDD_LOS_PYTHON')
            if interpreter:
                env = dict(os.environ, PYTHONPATH=str(root / 'src'))
                subprocess.run([interpreter, '-m', 'pytest', '-q', *entry['los_tests']], cwd=root, env=env, check=True)
        self.assertIn('does not establish', entry['basis'])


class FrozenDecisionSchemaCohortProof(unittest.TestCase):
    def test_frozen_native_decision_schema_roles(self):
        import copy
        import csv
        import importlib
        from compliance_common import review_wire as wire
        from compliance_common.pack import EvaluatorValidationError, validate_instance
        from compliance_common.suite_data import verify_release
        from scripts.check_rdd_coverage import digest, validate_frozen_cohort_evidence
        lock=verify_release(ROOT)
        manifest=json.loads((ROOT/'suite_data/manifest.json').read_text())
        ledger=json.loads((ROOT/'docs/rdd-evidence/native-decision-schema-cohorts.json').read_text())['entries']
        self.assertEqual({e['domain'] for e in ledger.values()},{'elig','brr','cev','mla','terr'})
        cases=wire.loads((ROOT/'suite_data/vectors/domain-cases.json').read_bytes())['domains']
        with (ROOT/'suite_data/inventory/candidates.csv').open() as f: sites={r['site_id']:r for r in csv.DictReader(f)}
        with (ROOT/'suite_data/inventory/dispositions.csv').open() as f: dispositions=list(csv.DictReader(f))
        def leaves(node,loc='$',parts=()):
            if isinstance(node,dict):
                for k,v in node.items():yield from leaves(v,loc+'/k'+digest(k)[:16],parts+(k,))
            elif isinstance(node,list):
                for i,v in enumerate(node):yield from leaves(v,loc+'/i'+str(i),parts+(str(i),))
            else:yield loc,parts,node
        shared=None
        for identity,entry in ledger.items():
            with self.subTest(domain=entry['domain']):
                self.assertEqual(manifest['core']['native_pins']['compliance'],entry['native_revision'])
                raw=(ROOT/'suite_data/native/compliance'/entry['path']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(),entry['source_sha256'])
                schema=json.loads(raw); domain=entry['domain']; normalized=copy.deepcopy(schema);normalized.pop('title')
                if shared is None:shared=normalized
                else:self.assertEqual(normalized,shared)
                group=('compliance',entry['path'],'structured_leaf','compliance:'+str(Path(entry['path']).parent))
                self.assertEqual(digest(group),identity)
                native=[sites[r['site_id']] for r in dispositions if r['disposition']=='review_required' and tuple(sites[r['site_id']][k] for k in ('repository','path','kind','owner'))==group]
                self.assertEqual(digest(sorted((r['site_id'],r['value_sha256']) for r in native)),entry['candidate_digest'])
                resolved={loc:(parts,value) for loc,parts,value in leaves(schema)}
                for candidate in native:
                    parts,value=resolved[candidate['locator']]
                    self.assertEqual(digest(value),candidate['value_sha256'])
                    self.assertTrue(parts==('title',) or (len(parts)>=2 and (parts[-2]=='enum' or parts[-1]=='pattern')),parts)
                validate_frozen_cohort_evidence(identity,entry,'',True,entry['candidate_digest'])
                module=importlib.import_module('compliance_mcp.'+domain+'.rules')
                self.assertEqual(module._pack().decision_schema,schema)
                case=copy.deepcopy(next(x['complete']['case'] for x in cases if x['domain']==domain))
                result=getattr(module,'evaluate_'+domain)(case)
                validate_instance(result,schema,'decision')
                for field,bad in [('decision_id','not-a-digest'),('final_classification','unsupported'),('determination_status','unsupported'),('compliance_result','unsupported')]:
                    changed=copy.deepcopy(result);changed[field]=bad
                    with self.subTest(field=field),self.assertRaises(EvaluatorValidationError):validate_instance(changed,schema,'decision')
                for field in ('basis','outcome'):
                    changed=copy.deepcopy(result);changed['rule_results'][0][field]='unsupported'
                    with self.subTest(field=field),self.assertRaises(EvaluatorValidationError):validate_instance(changed,schema,'decision')
        self.assertEqual(lock['contract_version'],'1.1')


class EcoaConditionalBindingTests(unittest.TestCase):
    def test_dated_options_change_native_outcomes(self):
        import copy
        from unittest.mock import patch

        from compliance_mcp.ecoa import current
        from test_ecoa_evaluator import FULL, case, outcomes

        setting_key = 'ecoa.notice.conditional_options'
        selected = current.select_setting_with_continuity(current.ROOT, setting_key, '2027-03-01')
        self.assertEqual(selected['source'], 'continuity')
        self.assertEqual((selected['value']['no_inquiry_days'], selected['value']['small_volume_max_applications']), ('30', '150'))
        inquiry = case(application_received_date='2027-03-01', application_complete_date='2027-03-01',
                       decision_date='2027-03-10', review_date='2027-04-02', notice={'sent':False},
                       status_inquiry={'contemplated':True, 'applicant_inquired':False})
        denial = case(application_received_date='2027-03-01', application_complete_date='2027-03-01',
                      decision_date='2027-03-10', review_date='2027-03-31', decision_type='denied',
                      creditor_applications_prior_year=150,
                      notice={'sent':True, 'date':'2027-03-11', 'written':False, 'contents':FULL,
                              'reasons_basis':'statement_of_reasons', 'specific_reasons':True})
        self.assertEqual(outcomes(current.evaluate_ecoa_continuity(inquiry))['ECOA-NOTICE-TIMING'], 'does_not_apply')
        self.assertEqual(outcomes(current.evaluate_ecoa_continuity(denial))['ECOA-NOTICE-CONTENT'], 'satisfied')
        original = current.select_setting_with_continuity
        for field, value, sample, rule, expected in (
            ('no_inquiry_days','40',inquiry,'ECOA-NOTICE-TIMING','unable_to_determine'),
            ('small_volume_max_applications','149',denial,'ECOA-NOTICE-CONTENT','not_satisfied')):
            def mutate(root, key, day):
                result = original(root, key, day)
                if key == setting_key:
                    result = copy.deepcopy(result)
                    result['value'][field] = value
                return result
            with self.subTest(field=field), patch.object(current, 'select_setting_with_continuity', side_effect=mutate):
                self.assertEqual(outcomes(current.evaluate_ecoa_continuity(sample))[rule], expected)


class HvcreAndWithdrawalSettingProof(unittest.TestCase):
    def test_hvcre_risk_weight_value(self):
        from copy import deepcopy
        from unittest.mock import patch

        from compliance_mcp.hvcre import current

        key = 'hvcre.exposure.risk_weight'
        event_date = '2027-03-03'
        select = current.select_setting_with_continuity
        selected = select(current.ROOT, key, event_date)
        self.assertEqual((selected['source'], selected['value']), ('continuity', '150'))
        baseline = current.review_risk_weight(event_date, True)
        self.assertEqual((baseline['outcome'], baseline['risk_weight_percent']), ('applies', '150'))

        def changed(root, name, day):
            result = select(root, name, day)
            if name == key:
                result = deepcopy(result)
                result['value'] = '140'
            return result

        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(current.review_risk_weight(event_date, True)['risk_weight_percent'], '140')
        self.assertEqual(current.review_risk_weight(event_date, False)['outcome'], 'does_not_apply')
        self.assertEqual(current.review_risk_weight(event_date, None)['outcome'], 'review')

    def test_d04_policy_rows_guard_recorded_queue_and_event_order(self):
        from copy import deepcopy
        from unittest.mock import patch

        from compliance_mcp.esign.current_transition import release_transition_settings, review_withdrawal_transition
        from test_esign_current_transition import case

        lock, settings = release_transition_settings()
        record = case()
        baseline = review_withdrawal_transition(record)
        self.assertEqual(baseline['evidence'], 'attested_not_independently_verified')
        self.assertEqual(baseline['queue'], 'no_pending_recorded')
        pending = deepcopy(record)
        pending['queue'][0].update(status='pending', resolved_at=None)
        self.assertEqual(review_withdrawal_transition(pending)['queue'], 'review_required')
        same_time = deepcopy(record)
        same_time['sends'][0]['at'] = record['withdrawal']['received_at']
        self.assertIsNone(review_withdrawal_transition(same_time))

        for key in ('lender.d04.cancel_queued_sends', 'lender.d04.uncertain_order_review'):
            self.assertIn(key, baseline['policy_rows'])
            for change in ('changed', 'missing', 'duplicate'):
                altered = deepcopy(settings)
                rows = altered[key]['rows']
                if change == 'changed':
                    rows[0]['value'] = 'unsupported'
                elif change == 'missing':
                    rows.clear()
                else:
                    rows.append(deepcopy(rows[0]))
                with self.subTest(key=key, change=change), patch(
                    'compliance_mcp.esign.current_transition.release_transition_settings',
                    return_value=(lock, altered),
                ):
                    self.assertIsNone(review_withdrawal_transition(record))


class FloodStructureScopeProof(unittest.TestCase):
    def test_flood_structure_scope_is_not_case_level_pairing(self):
        import csv
        from compliance_common.suite_data import verify_release
        from compliance_mcp.fzd import evaluate_fzd
        import test_fzd_evaluator
        verify_release(ROOT)
        entries = json.loads((ROOT / 'docs/rdd-evidence/duty-flood-structure-scope.json').read_text())['entries']
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        for identity in ('DL-26', 'DL-27'):
            entry = entries['los:' + identity]
            row = next(row for row in catalog if row['repository'] == 'los' and row['id'] == identity)
            self.assertEqual((entry['repository'], entry['id'], entry['status'], entry['los_revision']),
                             ('los', identity, 'different_scope', PIN))
            self.assertEqual(entry['source_text'], row['source_disposition']['source_text'])
            self.assertIn('shared property and event identity', entry['basis'])
            self.assertTrue(entry['los_tests'])
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            los = Path(checkout)
            self.assertEqual(subprocess.check_output(['git', '-C', str(los), 'rev-parse', 'HEAD'], text=True).strip(), PIN)
            self.assertEqual(subprocess.check_output(['git', '-C', str(los), 'status', '--porcelain', '--untracked-files=all'], text=True), '')
            for path, expected in entries['los:DL-26']['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((los / path).read_bytes()).hexdigest(), expected)
            with (los / 'data/reference/deadline_rules/c06-deadlines-conditions.csv').open() as stream:
                rules = list(csv.DictReader(stream))
            for identity in ('DL-26', 'DL-27'):
                self.assertEqual(len([row for row in rules if identity in row.values()]), 1)
        schema = json.loads((ROOT / 'compliance_mcp/fzd/pack/input.schema.json').read_text())
        collateral = schema['properties']['collateral']
        self.assertEqual(collateral['type'], 'object')
        self.assertIn('structure', collateral['properties'])
        self.assertNotIn('structure_id', collateral['properties'])
        sample = test_fzd_evaluator.case()
        positive = test_fzd_evaluator.outcomes(evaluate_fzd(sample))
        self.assertEqual((positive['FZD-DETERMINATION'], positive['FZD-NOTICE']), ('satisfied', 'satisfied'))
        missing = test_fzd_evaluator.case(determination={'completed': True, 'standard_form_used': True, 'retained': True})
        self.assertEqual(test_fzd_evaluator.outcomes(evaluate_fzd(missing))['FZD-DETERMINATION'], 'unable_to_determine')
        late = test_fzd_evaluator.case(notice={**sample['notice'], 'borrower_date': '2024-05-02'})
        self.assertEqual(test_fzd_evaluator.outcomes(evaluate_fzd(late))['FZD-NOTICE'], 'not_satisfied')


class FloodPolicyBindingProof(unittest.TestCase):
    def test_outside_servicer_selected_policy_and_attested_order(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.fzd import current_notice
        import test_fzd_current_notice
        import test_fzd_later_identification
        key = 'lender.d11.outside_servicer_notice'
        data = test_fzd_current_notice.case()
        result = current_notice.evaluate_notice_policy(data)
        self.assertEqual(result['servicer_policy'], 'same_utc_day_as_borrower')
        self.assertEqual(result['legal_reasonableness'], 'not_evaluated')
        later = test_fzd_later_identification.later()
        later['servicer']['later_identification_evidence'] = test_fzd_later_identification.proof()
        later_result = current_notice.evaluate_notice_policy(later)
        self.assertEqual(later_result['later_identification_evidence'], 'same_recorded_second_order_attested')
        self.assertEqual(later_result['servicer_policy'], 'review_required')
        lock, settings = current_notice.release_notice_settings()
        altered = copy.deepcopy(settings)
        altered[key]['rows'][0]['value'] = 'unsupported'
        with patch.object(current_notice, 'release_notice_settings', return_value=(lock, altered)):
            self.assertIsNone(current_notice.evaluate_notice_policy(data))
        later['servicer']['later_identification_evidence']['send_sequence'] = 12
        self.assertEqual(current_notice.evaluate_notice_policy(later)['later_identification_evidence'], 'disputed')

    def test_d12_policy_and_property_evidence_holds(self):
        import copy
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.fzd import current
        import test_fzd_evaluator
        keys = ('lender.d12.fresh_determination', 'lender.d12.building_contents_allocations',
                'lender.d12.disputed_policy_review', 'lender.d12.mandatory_acceptance')
        original = current._release
        def assess(evidence):
            return current.evaluate_current_evidence('2027-03-03', '2027-03-11', evidence)
        evidence = test_fzd_evaluator.FZDCurrentExceptionTests().current_evidence()
        self.assertEqual(assess(evidence)['outcome'], 'supported')
        for key in keys:
            def changed():
                lock, settings = original()
                settings[key]['rows'][0]['value'] = 'unsupported'
                return lock, settings
            with self.subTest(setting=key), patch.object(current, '_release', side_effect=changed):
                with self.assertRaises(EvaluatorValidationError):
                    assess(evidence)
        for change in ('origination', 'allocation', 'acceptance', 'reviewer'):
            item = copy.deepcopy(evidence)
            if change == 'origination': item['determination_origination_id'] = 'other'
            elif change == 'allocation': item['properties'][1].pop('allocation_document_id')
            elif change == 'acceptance': item['mandatory_acceptance_preserved'] = False
            else: item.update(policy_type='private_discretionary', acceptance_disputed=True)
            with self.subTest(evidence=change):
                self.assertEqual(assess(item)['outcome'], 'review_required')


class FoundationalLoanTermEvidenceTests(unittest.TestCase):
    def test_foundational_loan_term_data_artifacts(self):
        from compliance_common.suite_data import verify_release
        verify_release(ROOT)
        ledger = json.loads((ROOT / 'docs/rdd-evidence/los-loan-term-data-ledger.json').read_text())['entries']
        rows = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        self.assertEqual(set(ledger), {'los:010', 'los:011', 'los:024', 'los:047', 'los:048'})
        for identity, entry in ledger.items():
            row = next(r for r in rows if r['repository'] == 'los' and r['id'] == entry['id'])
            self.assertEqual((identity, entry['status'], row['state'], row['reason']),
                             ('los:' + row['id'], 'non_duty_artifact', entry['native_state'], entry['native_reason']))
            self.assertEqual(row['source_disposition']['source_text'], entry['source_text'])
            self.assertTrue(entry['attributes'])
            self.assertIn('downstream', entry['downstream'].lower())
            self.assertEqual(entry['los_revision'], PIN)
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            import csv
            root = Path(checkout)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(), PIN)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True), '')
            for path, expected in ledger['los:010']['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
            with (root / 'data/reference/attributes.csv').open() as stream:
                attrs = list(csv.DictReader(stream))
            for entry in ledger.values():
                expected = [{'entity':a['entity'],'attribute':a['attribute'],'type':a['type'],'obligation_class':a['obligation_class']}
                            for a in attrs if a['spec_id'] == entry['id']]
                self.assertEqual(entry['attributes'], expected)


class DatedMLARESPAScalarProof(unittest.TestCase):
    def test_mla_active_duty_source_guard_and_missing(self):
        from unittest.mock import patch
        from compliance_mcp.mla import current
        import test_mla_evaluator
        key = 'mla.active_duty.order_period'
        data = test_mla_evaluator.good_case()
        data.update(obligation_date='2027-03-03', application_date='2027-03-03', review_date='2027-03-03')
        original = current.select_setting_with_continuity
        selected = original(current.ROOT, key, '2027-03-03')
        self.assertEqual((selected['source'], selected['value']), ('continuity', '30'))
        self.assertIsNotNone(current.evaluate_mla_continuity(data))
        def changed(root, setting, day):
            item = original(root, setting, day)
            return {**item, 'value': '31'} if setting == key and item else item
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            self.assertIsNone(current.evaluate_mla_continuity(data))
        def missing(root, setting, day):
            return None if setting == key else original(root, setting, day)
        with patch.object(current, 'select_setting_with_continuity', side_effect=missing):
            self.assertIsNone(current.evaluate_mla_continuity(data))

    def test_respa_counseling_age_real_source_and_mismatch(self):
        import copy
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.respa import current
        import test_respa_evaluator
        key = 'respa.counseling_list.maximum_age'
        data = test_respa_evaluator.RESPACurrentEvidenceTests().counseling()
        self.assertEqual(current.review_counseling_list(data)['outcome'], 'satisfied')
        lock, pack, settings = current._release()
        altered = copy.deepcopy(settings)
        altered[key]['rows'][0]['value'] = '31'
        with patch.object(current, '_release', return_value=(lock, pack, altered)):
            with self.assertRaisesRegex(EvaluatorValidationError, 'list age conflicts'):
                current.review_counseling_list(data)
        selected = current.select_setting_with_continuity(current.ROOT, key, '2027-03-03')
        self.assertEqual((selected['source'], selected['value']), ('continuity', '30'))
        data['list_obtained_date'] = '2026-11-06'
        self.assertEqual(current.review_counseling_list(data)['outcome'], 'not_satisfied')


class D13QuarterlyBindingTests(unittest.TestCase):
    def test_quarterly_annual_policy_and_timing_holds(self):
        from copy import deepcopy
        from unittest.mock import patch
        from compliance_mcp.hmda.current import review_institution_year, release_settings
        key = 'lender.d13.quarterly_annual_review'
        scope = {'institution_id':'institution-1', 'reporting_year':2026}
        first = '2027-03-03T09:00:00Z'
        value = {**scope, 'review_at':'2027-03-10T12:00:00Z', 'register_id':'register-1',
                 'institution_verified':True, 'scope_record_id':'scope-1', 'scope_verified_at':'2027-03-03T08:00:00Z',
                 'supported_synthetic_scope_verified':True, 'credit_structure':'closed_end', 'partial_exemption_claimed':False,
                 'voluntary_low_volume':False, 'register_state':'draft', 'register_state_verified':True,
                 'synthetic_identifier_marked':True, 'synthetic_identifier_verified':True,
                 'run_history_complete':True, 'job_history_complete':True,
                 'runs':[{**scope,'id':'run-1','at':first,'recorded_at':'2027-03-03T09:01:00Z','verified':True}],
                 'jobs':[{**scope,'id':'job-1','run_id':'run-1','created_at':first,'recorded_at':'2027-03-03T09:01:00Z','effective_date':'2026-12-31','verified':True}],
                 'reviews':[{**scope,'period':p,'register_id':'register-1','performed_at':'2027-03-04T09:00:00Z',
                             'recorded_at':'2027-03-04T09:01:00Z','specialist_id':'specialist-1','independent':True,'verified':True}
                            for p in ('q1','q2','q3','q4','annual')]}
        result = review_institution_year(value)
        self.assertEqual((result['specialist_reviews'], result['filing'], result['real_reporter_eligibility']),
                         ('recorded', 'not_evaluated', 'not_evaluated'))
        lock, settings = release_settings()
        for mode in ('changed', 'missing', 'duplicate'):
            altered = deepcopy(settings); rows = altered[key]['rows']
            if mode == 'changed': rows[0]['value'] = 'unsupported'
            elif mode == 'missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with self.subTest(mode=mode), patch('compliance_mcp.hmda.current.release_settings', return_value=(lock, altered)):
                self.assertEqual(review_institution_year(value)['specialist_reviews'], 'review')
        early = deepcopy(value); early['reviews'][0]['performed_at'] = '2026-03-30T09:00:00Z'
        self.assertEqual(review_institution_year(early)['specialist_reviews'], 'review')


class D13ReporterScopeBindingTests(unittest.TestCase):
    def test_reporter_scope_value_and_synthetic_boundary(self):
        from copy import deepcopy
        from unittest.mock import patch

        from compliance_mcp.hmda.current_evidence import review_institution_year
        from test_hmda_current_evidence import case

        from compliance_mcp.hmda.current_evidence import release_hmda_settings
        key = 'lender.d13.reporter_scope'
        lock, settings = release_hmda_settings()
        result = review_institution_year(case())
        self.assertEqual((result['filing_action'], result['reportability'], result['raw_register']),
                         ('not_performed', 'not_evaluated', 'not_read'))
        for mode in ('changed', 'missing', 'duplicate'):
            altered = deepcopy(settings)
            rows = altered[key]['rows']
            if mode == 'changed': rows[0]['value'] = 'unsupported'
            elif mode == 'missing': rows.clear()
            else: rows.append(deepcopy(rows[0]))
            with self.subTest(mode=mode), patch('compliance_mcp.hmda.current_evidence.release_hmda_settings', return_value=(lock, altered)):
                self.assertIsNone(review_institution_year(case()))
        data = case(); data['synthetic_scope'] = False
        self.assertIsNone(review_institution_year(data))


class D14RemainingBindingTests(unittest.TestCase):
    def test_each_correction_policy_value_and_evidence(self):
        from copy import deepcopy
        from unittest.mock import patch

        from compliance_mcp.hmda.current_originator import release_originator_settings, review_originator_evidence
        from test_hmda_current_originator import case, correction

        keys = ('lender.d14.independent_correction', 'lender.d14.source_reason_lineage', 'lender.d14.locked_amendment')
        lock, settings = release_originator_settings()
        result = review_originator_evidence(correction(case(), locked=True))
        self.assertEqual((result['assignment_review'], result['evidence'], result['register_write']),
                         ('linked_amendment_proposed', 'attested_not_independently_verified', 'not_performed'))
        for key in keys:
            for mode in ('changed', 'missing', 'duplicate'):
                altered = deepcopy(settings)
                rows = altered[key]['rows']
                if mode == 'changed': rows[0]['value'] = 'unsupported'
                elif mode == 'missing': rows.clear()
                else: rows.append(deepcopy(rows[0]))
                with self.subTest(key=key, mode=mode), patch('compliance_mcp.hmda.current_originator.release_originator_settings', return_value=(lock, altered)):
                    self.assertIsNone(review_originator_evidence(correction(case(), locked=True)))
        data = correction(case(), locked=True)
        data['correction']['approved_by'] = data['correction']['requested_by']
        self.assertIsNone(review_originator_evidence(data))
        data = correction(case(), locked=True)
        data['correction']['locked_digest'] = 'b' * 64
        self.assertIsNone(review_originator_evidence(data))


class D05D08D22PolicyBindingProof(unittest.TestCase):
    def test_d05_selected_policies_and_matched_search(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.terr import current
        import test_terr_current_reader
        keys = ('lender.d05.compliance_search_review', 'lender.d05.policy_authorization')
        evidence = test_terr_current_reader.case()
        baseline = current.evaluate_d05_policy(evidence)
        self.assertEqual(baseline['recorded_screen'], 'met')
        self.assertEqual(baseline['legal_territory'], 'not_evaluated')
        lock, settings = current.release_d05_settings()
        for key in keys:
            for action in ('changed', 'missing'):
                altered = copy.deepcopy(settings)
                if action == 'changed': altered[key]['rows'][0]['value'] = 'unsupported'
                else: altered[key]['rows'].clear()
                with self.subTest(key=key, action=action), patch.object(current, 'release_d05_settings', return_value=(lock, altered)):
                    self.assertIsNone(current.evaluate_d05_policy(evidence))
        mismatched = copy.deepcopy(evidence)
        mismatched['search_credit_purpose_ref'] = 'ref-other'
        self.assertIsNone(current.evaluate_d05_policy(mismatched))
        mismatched = copy.deepcopy(evidence)
        mismatched['lender_policy_authorized'] = False
        self.assertIsNone(current.evaluate_d05_policy(mismatched))

    def test_d08_selected_policies_and_independent_lineage(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.cev import current_successor as current
        import test_cev_current_successor
        keys = ('lender.d08.material_review', 'lender.d08.valuation_date_independence')
        evidence = test_cev_current_successor.case()
        baseline = current.review_material_successor(evidence)
        self.assertEqual((baseline['material_change'], baseline['reopening_action']), ('recorded', 'not_performed'))
        self.assertEqual(baseline['legal_sufficiency'], 'not_evaluated')
        lock, settings = current.release_successor_settings()
        for key in keys:
            for action in ('changed', 'missing'):
                altered = copy.deepcopy(settings)
                if action == 'changed': altered[key]['rows'][0]['value'] = 'unsupported'
                else: altered[key]['rows'].clear()
                with self.subTest(key=key, action=action), patch.object(current, 'release_successor_settings', return_value=(lock, altered)):
                    self.assertIsNone(current.review_material_successor(evidence))
        mismatched = copy.deepcopy(evidence)
        mismatched['independent_of_origination'] = False
        self.assertIsNone(current.review_material_successor(mismatched))

    def test_d22_selected_policy_and_missing_holdings(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.stock import current
        import test_stock_current_reader
        key = 'lender.d22.missing_holdings_review'
        evidence = test_stock_current_reader.case()
        baseline = current.reconcile_recorded_costs(evidence)
        self.assertEqual((baseline['reconciliation'], baseline['prior_holdings']), ('met', 'recorded'))
        self.assertEqual(baseline['eir'], 'not_calculated')
        lock, settings = current.release_stock_settings()
        for action in ('changed', 'missing'):
            altered = copy.deepcopy(settings)
            if action == 'changed': altered[key]['rows'][0]['value'] = 'unsupported'
            else: altered[key]['rows'].clear()
            with self.subTest(action=action), patch.object(current, 'release_stock_settings', return_value=(lock, altered)):
                self.assertIsNone(current.reconcile_recorded_costs(evidence))
        mismatched = copy.deepcopy(evidence)
        mismatched['holdings']['complete'] = False
        self.assertIsNone(current.reconcile_recorded_costs(mismatched))


class D16D18PolicyBindingProof(unittest.TestCase):
    def test_d16_selected_policies_and_matched_evidence(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.llim import d16
        import test_llim_evaluator
        keys = ('lender.d16.signed_finance_reconciliation', 'lender.d16.unique_portfolio')
        evidence = test_llim_evaluator.D16ContinuityEvidenceTest().evidence()
        baseline = d16.evaluate_d16_evidence(evidence)
        self.assertEqual((baseline['recorded_portfolio_arithmetic'], baseline['finance_reconciliation']), ('met', 'met'))
        lock, settings = d16.release_settings()
        for key in keys:
            for action in ('changed', 'missing'):
                altered = copy.deepcopy(settings)
                if action == 'changed': altered[key]['rows'][0]['value'] = 'unsupported'
                else: altered[key]['rows'].clear()
                with self.subTest(key=key, action=action), patch.object(d16, 'release_settings', return_value=(lock, altered)):
                    result = d16.evaluate_d16_evidence(evidence)
                target = 'finance_reconciliation' if key.endswith('signed_finance_reconciliation') else 'recorded_portfolio_arithmetic'
                self.assertEqual(result[target], 'review')
                self.assertEqual(result['legal_result'], 'review')
        no_signature = copy.deepcopy(evidence)
        no_signature['finance_signed'] = False
        self.assertEqual(d16.evaluate_d16_evidence(no_signature)['finance_reconciliation'], 'review')
        duplicate = copy.deepcopy(evidence)
        duplicate['obligations'].append(copy.deepcopy(duplicate['obligations'][0]))
        self.assertEqual(d16.evaluate_d16_evidence(duplicate)['recorded_portfolio_arithmetic'], 'review')

    def test_d18_selected_policies_and_explicit_matched_route(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.fcra import current_person_notice as current
        import test_fcra_current_person_notice
        keys = ('lender.d18.no_assumed_proxy', 'lender.d18.other_notice_route')
        evidence = test_fcra_current_person_notice.case()
        evidence['consumers'][0]['route'] = 'ordinary_risk'
        evidence['consumers'][0]['notice'] = test_fcra_current_person_notice.notice('a', 'ordinary_risk')
        result = current.review_person_notice_evidence(evidence)
        self.assertEqual(result['receipt_counts']['actual'], 1)
        self.assertEqual(result['legal_applicability'], 'not_evaluated')
        self.assertEqual(result['notice_action'], 'not_performed')
        lock, settings = current.release_person_notice_settings()
        for key in keys:
            for action in ('changed', 'missing'):
                altered = copy.deepcopy(settings)
                if action == 'changed': altered[key]['rows'][0]['value'] = 'unsupported'
                else: altered[key]['rows'].clear()
                with self.subTest(key=key, action=action), patch.object(current, 'release_person_notice_settings', return_value=(lock, altered)):
                    self.assertIsNone(current.review_person_notice_evidence(evidence))
        mismatch = copy.deepcopy(evidence)
        mismatch['consumers'][0]['notice']['route'] = 'adverse_action'
        self.assertIsNone(current.review_person_notice_evidence(mismatch))
        mismatch = copy.deepcopy(evidence)
        mismatch['consumers'][0]['route'] = None
        self.assertIsNone(current.review_person_notice_evidence(mismatch))


class D02NoticePolicyBindingProof(unittest.TestCase):
    def test_formal_courtesy_scope_and_policy_fail_closed(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.brr import current_notice as current
        import test_brr_current_notice
        keys = ('lender.d02.formal_notice_separate', 'lender.d02.unknown_scope_hold')
        courtesy = test_brr_current_notice.courtesy()
        formal = test_brr_current_notice.formal()
        result = current.evaluate_courtesy_policy(courtesy)
        self.assertEqual((result['courtesy'], result['formal_notice']), ('recorded_for_attested_borrowers', 'not_evaluated'))
        self.assertEqual(current.evaluate_formal_snapshot(formal)['outcome'], 'satisfied')
        unknown = copy.deepcopy(courtesy)
        unknown['tila_scope'] = None
        self.assertIsNone(current.evaluate_courtesy_policy(unknown))
        wrong = copy.deepcopy(courtesy)
        wrong['borrowers'][1]['receipt_recipient'] = 'ref-a'
        self.assertIsNone(current.evaluate_courtesy_policy(wrong))
        wrong = copy.deepcopy(formal)
        wrong['rate_review_notice']['recipients'] = ['b']
        self.assertEqual(current.evaluate_formal_snapshot(wrong)['outcome'], 'not_satisfied')
        lock, settings = current.release_d02_settings()
        for key in keys:
            for action in ('changed', 'missing'):
                altered = copy.deepcopy(settings)
                if action == 'changed': altered[key]['rows'][0]['value'] = 'unsupported'
                else: altered[key]['rows'].clear()
                with self.subTest(key=key, action=action), patch.object(current, 'release_d02_settings', return_value=(lock, altered)):
                    self.assertIsNone(current.evaluate_courtesy_policy(courtesy))


class EligServiceIncomeBindingTests(unittest.TestCase):
    def test_dated_service_income_threshold_controls_native_rule(self):
        from unittest.mock import patch
        from compliance_mcp.elig import current
        from test_elig_evaluator import service, outcomes
        key = 'elig.farm_related_service.income_share'
        selected = current.select_setting_with_continuity(ROOT, key, '2027-03-03')
        self.assertEqual((selected['source'], selected['value']), ('continuity', '50'))
        value = service(transaction_date='2027-03-03', service_financed_activity='other_farm_related_business',
                        farm_service_income_percent=55)
        self.assertEqual(outcomes(current.evaluate_elig_current(value))['ELIG-SERVICE-PURPOSE'], 'satisfied')
        original = current.select_setting_with_continuity
        def mutate(root, chosen, day):
            result = original(root, chosen, day)
            return {**result, 'value':'60'} if chosen == key else result
        with patch.object(current, 'select_setting_with_continuity', side_effect=mutate):
            self.assertEqual(outcomes(current.evaluate_elig_current(value))['ELIG-SERVICE-PURPOSE'], 'not_satisfied')
        def missing(root, chosen, day):
            return None if chosen == key else original(root, chosen, day)
        with patch.object(current, 'select_setting_with_continuity', side_effect=missing):
            self.assertIsNone(current.evaluate_elig_current(value))

class FrozenTridHolidayRegulatoryProof(unittest.TestCase):
    def test_frozen_trid_holiday_record_roles(self):
        import csv
        from datetime import date
        import yaml
        from compliance_common.calendar import holidays,specific_business_day
        from compliance_common.suite_data import verify_release
        from scripts.check_rdd_coverage import digest,validate_frozen_cohort_evidence
        verify_release(ROOT)
        manifest=json.loads((ROOT/'suite_data/manifest.json').read_text())
        ledger=json.loads((ROOT/'docs/rdd-evidence/trid-frozen-holiday-cohort.json').read_text())['entries']
        self.assertEqual(len(ledger),1);identity,entry=next(iter(ledger.items()))
        self.assertEqual(manifest['core']['native_pins']['compliance'],entry['native_revision'])
        raw=(ROOT/'suite_data/native/compliance'/entry['path']).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),entry['source_sha256'])
        self.assertEqual((ROOT/entry['path']).read_bytes(),raw)
        record=yaml.safe_load(raw);self.assertEqual(len(record['holidays']),11)
        def leaves(node,loc='$',parts=()):
            if isinstance(node,dict):
                for k,v in node.items():yield from leaves(v,loc+'/k'+digest(k)[:16],parts+(k,))
            elif isinstance(node,list):
                for n,v in enumerate(node):yield from leaves(v,loc+'/i'+str(n),parts+(str(n),))
            else:yield loc,parts,node
        locations={loc:(parts,value) for loc,parts,value in leaves(record)}
        with (ROOT/'suite_data/inventory/candidates.csv').open() as f:sites={r['site_id']:r for r in csv.DictReader(f)}
        with (ROOT/'suite_data/inventory/regulatory.csv').open() as f:records=list(csv.DictReader(f))
        group=('compliance',entry['path'],'structured_leaf','compliance:'+str(Path(entry['path']).parent))
        self.assertEqual(digest(group),identity)
        selected=[(r,sites[r['site_id']]) for r in records if r['disposition'] in ('unresolved','policy_review') and tuple(sites[r['site_id']][k] for k in ('repository','path','kind','owner'))==group]
        self.assertEqual(len(selected),40)
        self.assertEqual(digest(sorted((r['site_id'],c['value_sha256']) for r,c in selected)),entry['candidate_digest'])
        for _,candidate in selected:
            parts,value=locations[candidate['locator']]
            self.assertEqual(digest(value),candidate['value_sha256'])
            self.assertEqual(parts[0],'holidays')
            self.assertIn(parts[2],('name','month_day','month','weekday','nth','first_year'))
        validate_frozen_cohort_evidence(identity,entry,'',True,entry['candidate_digest'])
        rules=record['holidays'];self.assertNotIn(date(2020,6,19),holidays(2020,rules));self.assertIn(date(2021,6,19),holidays(2021,rules))
        day=specific_business_day(rules)
        self.assertTrue(day(date(2026,7,3)));self.assertFalse(day(date(2026,7,4)));self.assertFalse(day(date(2026,7,5)))
        self.assertIn('Saturday observance',entry['basis'])


class ECOAReasonRevenueEvidenceProof(unittest.TestCase):
    def request(self, day, branch):
        from datetime import date, timedelta
        start = date.fromisoformat(day)
        return {'branch': branch, 'branch_verified': True, 'notice_ref': 'ref-notice',
                'request_ref': 'ref-request', 'request_notice_ref': 'ref-notice', 'recipient_ref': 'ref-person',
                'notice_recipient_ref': 'ref-person', 'request_recipient_ref': 'ref-person',
                'notice_verified': True, 'request_verified': True, 'request_written': True,
                'notice_date': day, 'request_date': (start + timedelta(days=60)).isoformat(),
                'review_date': (start + timedelta(days=61)).isoformat()}



    def revenue(self, day):
        return {'event_date': day, 'business_scope_verified': True, 'business_ref': 'ref-business',
                'revenue_source_ref': 'ref-financials', 'revenue_source_business_ref': 'ref-business', 'revenue_verified': True,
                'preceding_fiscal_period_verified': True, 'current_fiscal_period_verified': True,
                'prior_fiscal_start': f'{int(day[:4]) - 1}-01-01', 'prior_fiscal_end_exclusive': f'{day[:4]}-01-01',
                'current_fiscal_start': f'{day[:4]}-01-01', 'current_fiscal_end_exclusive': f'{int(day[:4]) + 1}-01-01',
                'gross_revenue': '1000000.00'}



    def test_actual_branches_and_independent_threshold_mutations(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        original = current.select_setting_with_continuity
        for day, source in (('2026-10-07', 'foundation'), ('2027-03-03', 'continuity')):
            for branch, key in (('general_disclosure', 'ecoa.reason_notice.request_window'),
                                ('large_business_written', 'ecoa.business_notice.reasons_request_days')):
                data = self.request(day, branch)
                baseline = current.review_reason_request(data)
                self.assertEqual((baseline['window'], baseline['setting']['source']), ('within', source))
                self.assertEqual(baseline['legal_response'], 'not_evaluated')
                def changed(root, setting, event):
                    result = original(root, setting, event)
                    if setting == key:
                        result = copy.deepcopy(result)
                        result['value'] = result['row']['value'] = '59'
                    return result
                with self.subTest(day=day, branch=branch), patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                    self.assertEqual(current.review_reason_request(data)['window'], 'after')
                data['request_date'] = data['review_date']
                self.assertEqual(current.review_reason_request(data)['window'], 'after')

    def test_revenue_boundary_mutation_and_source(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        original = current.select_setting_with_continuity
        key = 'ecoa.business_notice.revenue_boundary'
        for day, source in (('2026-10-07', 'foundation'), ('2027-03-03', 'continuity')):
            data = self.revenue(day)
            result = current.review_business_revenue(data)
            self.assertEqual((result['comparison'], result['setting']['source']), ('at_or_below', source))
            data['gross_revenue'] = '1000000.01'
            self.assertEqual(current.review_business_revenue(data)['comparison'], 'over')
            def changed(root, setting, event):
                result = original(root, setting, event)
                if setting == key:
                    result = copy.deepcopy(result)
                    result['value'] = result['row']['value'] = '1000001'
                return result
            with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                self.assertEqual(current.review_business_revenue(data)['comparison'], 'at_or_below')

    def test_missing_sources_scope_recipients_and_dates_hold(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        original = current.select_setting_with_continuity
        for branch, key in (('general_disclosure', 'ecoa.reason_notice.request_window'),
                            ('large_business_written', 'ecoa.business_notice.reasons_request_days')):
            data = self.request('2027-03-03', branch)
            for field, value in (('branch_verified', False), ('request_notice_ref', 'ref-other'), ('request_recipient_ref', 'ref-other'),
                                 ('request_date', '2027-03-02'), ('notice_verified', False)):
                altered = dict(data, **{field: value})
                self.assertEqual(current.review_reason_request(altered)['window'], 'review')
            if branch == 'large_business_written':
                self.assertEqual(current.review_reason_request(dict(data, request_written=False))['window'], 'review')
            def missing(root, setting, event):
                return None if setting == key else original(root, setting, event)
            with patch.object(current, 'select_setting_with_continuity', side_effect=missing):
                self.assertEqual(current.review_reason_request(data)['window'], 'review')
        data = self.revenue('2027-03-03')
        for field, value in (('preceding_fiscal_period_verified', False), ('revenue_source_ref', ''),
                             ('revenue_source_business_ref', 'ref-other'),
                             ('prior_fiscal_end_exclusive', '2026-01-01'), ('current_fiscal_end_exclusive', '2027-01-01'),
                             ('gross_revenue', '-1')):
            self.assertEqual(current.review_business_revenue(dict(data, **{field: value}))['comparison'], 'review')
        def missing_revenue(root, setting, event):
            return None if setting == 'ecoa.business_notice.revenue_boundary' else original(root, setting, event)
        with patch.object(current, 'select_setting_with_continuity', side_effect=missing_revenue):
            self.assertEqual(current.review_business_revenue(data)['comparison'], 'review')
        def bad_authority(root, setting, event):
            result = copy.deepcopy(original(root, setting, event))
            result['row']['citation'] = 'unsupported'
            return result
        with patch.object(current, 'select_setting_with_continuity', side_effect=bad_authority):
            self.assertEqual(current.review_business_revenue(data)['comparison'], 'review')

    def test_same_day_order_requires_verified_sequence(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        data = self.request('2027-03-03', 'general_disclosure')
        data['request_date'] = data['notice_date']
        self.assertEqual(current.review_reason_request(data)['window'], 'review')
        data.update(sequence_verified=True, sequence_source_ref='ref-sequence', sequence_notice_ref='ref-notice',
                    sequence_request_ref='ref-request', sequence_recipient_ref='ref-person', notice_sequence=10, request_sequence=11)
        self.assertEqual(current.review_reason_request(data)['window'], 'within')
        for field in ('sequence_recipient_ref', 'sequence_notice_ref', 'sequence_request_ref', 'sequence_source_ref'):
            altered = dict(data, **{field: 'invalid'})
            self.assertEqual(current.review_reason_request(altered)['window'], 'review')
        data['request_sequence'] = 10
        self.assertEqual(current.review_reason_request(data)['window'], 'review')
        data['request_sequence'] = True
        self.assertEqual(current.review_reason_request(data)['window'], 'review')

    def test_selected_revenue_threshold_accepts_cents(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        original = current.select_setting_with_continuity
        data = self.revenue('2027-03-03')
        data['gross_revenue'] = '1000000.50'
        def changed(root, key, event):
            selected = copy.deepcopy(original(root, key, event))
            selected['value'] = selected['row']['value'] = '1000000.50'
            return selected
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(current.review_business_revenue(data)['comparison'], 'at_or_below')
            data['gross_revenue'] = '1000000.51'
            self.assertEqual(current.review_business_revenue(data)['comparison'], 'over')

    def test_opt_in_wrapper_keeps_default_and_historical_scope(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.ecoa import current
        import test_ecoa_evaluator
        case = test_ecoa_evaluator.case()
        valuation = test_ecoa_evaluator.ECOAValuationCurrentTests().evidence()
        baseline = current.review_ecoa_current(case, valuation)
        self.assertEqual(set(baseline), {'historical_native_decision', 'valuation_review'})
        selected = current.review_ecoa_current(case, valuation,
                                               reason_evidence=self.request('2027-03-03', 'general_disclosure'),
                                               revenue_evidence=self.revenue('2027-03-03'))
        self.assertEqual(selected['reason_request_review']['window'], 'within')
        self.assertEqual(selected['business_revenue_review']['comparison'], 'at_or_below')
        self.assertEqual({k: v for k, v in baseline['historical_native_decision'].items() if k != 'evaluation_timestamp'},
                         {k: v for k, v in selected['historical_native_decision'].items() if k != 'evaluation_timestamp'})
        self.assertEqual(baseline['valuation_review'], selected['valuation_review'])
        nonbusiness = dict(case, business_credit=False)
        conflict = current.review_ecoa_current(nonbusiness, valuation,
                                              reason_evidence=self.request('2027-03-03', 'large_business_written'),
                                              revenue_evidence=self.revenue('2027-03-03'))
        self.assertEqual(conflict['reason_request_review']['reason'], 'case_scope_conflict')
        self.assertEqual(conflict['business_revenue_review']['reason'], 'case_scope_conflict')
        general = current.review_ecoa_current(nonbusiness, valuation,
                                             reason_evidence=self.request('2027-03-03', 'general_disclosure'))
        self.assertEqual(general['reason_request_review']['window'], 'within')


class FZDSingleBuildingEvidenceProof(unittest.TestCase):
    def evidence(self, day='2026-12-10'):
        from datetime import date, timedelta
        end = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
        return {'event_date': day,
                'property': {'property_ref': 'ref-property', 'classification_source_ref': 'ref-classification',
                             'classification_verified': True, 'classification_date': day, 'structure': 'building',
                             'sfha': True, 'flood_insurance_available': True, 'condition_verified': True,
                             'coverage_kind': 'building', 'property_class': 'single_family'},
                'portfolio': {'property_ref': 'ref-property', 'source_ref': 'ref-portfolio', 'verified': True,
                              'as_of': day, 'inventory_complete': True, 'property_count': 1,
                              'other_property_excluded': True, 'contents_excluded': True, 'outstanding_principal': '300000.00'},
                'insurance': {'property_ref': 'ref-property', 'source_ref': 'ref-insurance', 'verified': True,
                              'as_of': day, 'effective_start': day, 'effective_end_exclusive': end,
                              'effective_verified': True, 'maximum_available_verified': True,
                              'maximum_available': '250000.00', 'coverage': '250000.00'}}

    def test_dated_single_building_amount_and_precision(self):
        from decimal import localcontext
        from compliance_mcp.fzd import current
        key = 'fzd.coverage_minimum'
        for day, source in (('2026-10-07', 'foundation'), ('2027-03-03', 'continuity')):
            evidence = self.evidence(day)
            with localcontext() as context:
                context.prec = 4
                result = current.review_single_building_coverage(evidence)
            self.assertEqual((result['comparison'], result['required_amount'], result['definition']['source']),
                             ('met', '250000.00', source))
            self.assertEqual((result['legal_coverage'], result['premium']), ('not_evaluated', 'not_evaluated'))
            self.assertEqual(result['definition']['row'].get('key', key), key)
            evidence['insurance']['coverage'] = '249999.99'
            self.assertEqual(current.review_single_building_coverage(evidence)['comparison'], 'shortfall')
            evidence['portfolio']['outstanding_principal'] = '200000.00'
            self.assertEqual(current.review_single_building_coverage(evidence)['required_amount'], '200000.00')
        for amount in ('200000', '200000.0', '200000.00'):
            amounts = self.evidence()
            amounts['portfolio']['outstanding_principal'] = amount
            self.assertEqual(current.review_single_building_coverage(amounts)['required_amount'], '200000.00')
        large = self.evidence()
        large['portfolio']['outstanding_principal'] = '123456789012345678901234567890.12'
        self.assertEqual(current.review_single_building_coverage(large)['required_amount'], '250000.00')
        lower = self.evidence()
        lower['insurance'].update(maximum_available='200000.00', coverage='200000.00')
        self.assertEqual(current.review_single_building_coverage(lower)['required_amount'], '200000.00')
        lower['insurance']['maximum_available_verified'] = False
        self.assertEqual(current.review_single_building_coverage(lower)['comparison'], 'review')
        condo = self.evidence()
        condo['property'].update(property_class='residential_condominium_building', unit_count=3)
        condo['portfolio']['outstanding_principal'] = '800000.00'
        condo['insurance'].update(maximum_available='750000.00', coverage='750000.00')
        with localcontext() as context:
            context.prec = 4
            result = current.review_single_building_coverage(condo)
        self.assertEqual((result['comparison'], result['required_amount']), ('met', '750000.00'))

    def test_missing_scope_and_effective_evidence_hold(self):
        from compliance_mcp.fzd import current
        for section, field, value in (('property', 'classification_verified', False),
                ('property', 'property_class', 'unsupported'), ('property', 'sfha', None),
                ('portfolio', 'property_ref', 'ref-other'), ('portfolio', 'inventory_complete', False),
                ('portfolio', 'contents_excluded', False), ('portfolio', 'other_property_excluded', False),
                ('insurance', 'property_ref', 'ref-other'), ('insurance', 'maximum_available_verified', False),
                ('insurance', 'maximum_available', '250001.00'), ('insurance', 'maximum_available', None),
                ('insurance', 'as_of', '2026-12-09'), ('insurance', 'effective_verified', False),
                ('insurance', 'effective_end_exclusive', '2026-12-10'),
                ('insurance', 'coverage', '01.00')):
            evidence = self.evidence()
            evidence[section][field] = value
            with self.subTest(section=section, field=field):
                self.assertEqual(current.review_single_building_coverage(evidence)['comparison'], 'review')

    def test_missing_and_unsupported_sources_hold(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        original = current.select_setting_with_continuity
        for field in ('amount', 'condition', 'missing', 'nfip_missing', 'nfip_smaller'):
            def changed(root, key, day):
                selected = original(root, key, day)
                if key == 'fzd.coverage_minimum' and field in ('amount', 'condition', 'missing'):
                    if field == 'missing': return None
                    selected = copy.deepcopy(selected)
                    selected['value'][field] = 'unsupported'
                if key == 'fzd.nfip.regular_program_maxima' and field == 'nfip_missing': return None
                if key == 'fzd.nfip.regular_program_maxima' and field == 'nfip_smaller':
                    selected = copy.deepcopy(selected)
                    for row in selected['value']:
                        if row['property'] == 'single_family' and row['coverage'] == 'building':
                            row['maximum_usd'] = '240000'
                return selected
            with self.subTest(field=field), patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                self.assertEqual(current.review_single_building_coverage(self.evidence())['comparison'], 'review')

    def test_foundation_source_metadata_holds(self):
        import copy
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        original = current.select_setting_with_continuity
        for field, value in (('type', 'text'), ('unit', 'USD'), ('consumers', ['los'])):
            def changed(root, key, day):
                selected = original(root, key, day)
                if key == 'fzd.coverage_minimum':
                    selected = copy.deepcopy(selected)
                    selected['setting'][field] = value
                return selected
            with self.subTest(field=field), patch.object(current, 'select_setting_with_continuity', side_effect=changed):
                self.assertEqual(current.review_single_building_coverage(self.evidence('2026-10-07'))['comparison'], 'review')

    def test_optional_wrapper_preserves_default_and_guards_case_date(self):
        from compliance_mcp.fzd import current
        import test_fzd_evaluator
        case = test_fzd_evaluator.case(transaction_date='2026-12-10', original_principal_balance=425000,
            insurance={**test_fzd_evaluator.case()['insurance'], 'effective_date': '2026-01-01', 'expiration_date': '2027-01-01'})
        baseline = current.review_fzd_current(case, {})
        self.assertNotIn('coverage_amount_review', baseline)
        selected = current.review_fzd_current(case, {}, coverage_amount_evidence=self.evidence())
        self.assertEqual(selected['coverage_amount_review']['comparison'], 'met')
        self.assertEqual({k: v for k, v in baseline['historical_native_decision'].items() if k != 'evaluation_timestamp'},
                         {k: v for k, v in selected['historical_native_decision'].items() if k != 'evaluation_timestamp'})
        self.assertEqual(baseline['allocation_review'], selected['allocation_review'])
        from datetime import date
        same_date = self.evidence()
        same_date['event_date'] = date(2026, 12, 10)
        self.assertEqual(current.review_fzd_current(case, {}, coverage_amount_evidence=same_date)['coverage_amount_review']['comparison'], 'met')
        mismatch = current.review_fzd_current(case, {}, coverage_amount_evidence=self.evidence('2027-03-03'))
        self.assertEqual(mismatch['coverage_amount_review']['reason'], 'case_date_conflict')
        self.assertEqual(mismatch['coverage_amount_review']['legal_coverage'], 'not_evaluated')

class FrozenECOAIncompleteNoticeProof(unittest.TestCase):
    def test_frozen_ecoa_incomplete_notice_literals(self):
        import ast, csv, re
        from scripts.check_rdd_coverage import digest, validate_frozen_cohort_evidence
        from compliance_common.suite_data import verify_release
        ledger = json.loads((ROOT/'docs/rdd-evidence/ecoa-frozen-incomplete-literals.json').read_text())['entries']
        self.assertEqual(len(ledger), 1)
        identity, entry = next(iter(ledger.items()))
        manifest = json.loads((ROOT/'suite_data/manifest.json').read_text())
        self.assertEqual(manifest['core']['native_pins']['compliance'], entry['native_revision'])
        verify_release(ROOT)
        tree = ast.parse((ROOT/entry['path']).read_text())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_incomplete_notices')
        self.assertEqual(digest(ast.dump(fn, include_attributes=False)), entry['function_ast_sha256'])
        literals = {(n.lineno-fn.lineno+entry['frozen_function_line'],n.col_offset,digest(n.value))
                    for n in ast.walk(fn) if isinstance(n,ast.Constant)}
        with (ROOT/'suite_data/inventory/candidates.csv').open() as f:
            sites = {r['site_id']:r for r in csv.DictReader(f)}
        with (ROOT/'suite_data/inventory/regulatory.csv').open() as f:
            records = list(csv.DictReader(f))
        group = ('compliance',entry['path'],'python_literal','_incomplete_notices')
        self.assertEqual(identity,digest(group))
        selected = [(r,sites[r['site_id']]) for r in records if r['disposition'] in ('unresolved','policy_review')
                    and tuple(sites[r['site_id']][k] for k in ('repository','path','kind','owner')) == group]
        self.assertEqual(len(selected),166)
        self.assertEqual(digest(sorted((r['site_id'],c['value_sha256']) for r,c in selected)),entry['candidate_digest'])
        for _, candidate in selected:
            match = re.fullmatch(r'L(\d+):C(\d+)',candidate['locator'])
            self.assertIsNotNone(match)
            self.assertIn((int(match[1]),int(match[2]),candidate['value_sha256']),literals)
        validate_frozen_cohort_evidence(identity,entry,'',True,entry['candidate_digest'])
        self.assertIn('does not establish legal completeness',entry['basis'])

class FrozenPythonStructuralCohortsProof(unittest.TestCase):
    def test_frozen_python_structural_only_cohorts(self):
        import csv
        from scripts.check_rdd_coverage import digest, python_candidates, structural_python_candidates, validate_frozen_cohort_evidence
        from compliance_common.suite_data import verify_release
        ledger = json.loads((ROOT/'docs/rdd-evidence/frozen-python-structural-cohorts.json').read_text())['entries']
        self.assertEqual(len(ledger),33)
        manifest = json.loads((ROOT/'suite_data/manifest.json').read_text())
        verify_release(ROOT)
        with (ROOT/'suite_data/inventory/candidates.csv').open() as f:
            sites = {r['site_id']:r for r in csv.DictReader(f)}
        with (ROOT/'suite_data/inventory/regulatory.csv').open() as f:
            records = list(csv.DictReader(f))
        cache = {}; total = 0
        for identity, entry in ledger.items():
            path = entry['path']; group = ('compliance',path,entry['kind'],entry['owner'])
            self.assertEqual(identity,digest(group))
            self.assertEqual(manifest['core']['native_pins']['compliance'],entry['native_revision'])
            raw = (ROOT/path).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),entry['source_sha256'])
            if path not in cache:
                text = raw.decode('utf-8')
                cache[path] = (python_candidates(path,text),structural_python_candidates(path,text))
            actual,structural = cache[path]
            selected = [(r,sites[r['site_id']]) for r in records if r['disposition'] in ('unresolved','policy_review')
                        and tuple(sites[r['site_id']][k] for k in ('repository','path','kind','owner')) == group]
            self.assertEqual(digest(sorted((r['site_id'],c['value_sha256']) for r,c in selected)),entry['candidate_digest'])
            self.assertEqual(len(selected),len(entry['members']))
            for _, candidate in selected:
                key = (path,candidate['kind'],candidate['value_sha256'])
                self.assertGreater(actual[key],0)
                self.assertEqual(actual[key],structural[key])
            validate_frozen_cohort_evidence(identity,entry,'',True,entry['candidate_digest'])
            total += len(selected)
        self.assertEqual(total,71)

class RespaReferralRetentionSettingProof(unittest.TestCase):
    def test_dated_retention_threshold_and_missing_source(self):
        import json
        from unittest.mock import patch
        from compliance_common.suite_data import verify_release
        from compliance_mcp.respa import current
        from test_respa_evaluator import good_case, outcomes

        key = 'respa.referral_records.retention'
        verify_release(ROOT)
        settings = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
        registry = [row for row in settings if row['key'] == key]
        self.assertEqual(len(registry), 1)
        self.assertEqual((registry[0]['operator'], registry[0]['minimum'], registry[0]['unit'], registry[0]['reference']),
                         ('ge', '0', 'year', 'ecfr-12-cfr-1024-14-2026-12-07'))
        select = current.select_setting_with_continuity
        selected = select(ROOT, key, '2027-03-03')
        self.assertEqual((selected['source'], selected['value']), ('continuity', '5'))
        from datetime import date
        _, pack, _ = current._release()
        self.assertTrue(current._bound(pack, 'ecfr-12-cfr-1024-14-2026-12-07', date(2027, 3, 3), date(2027, 3, 3)))
        case = good_case()
        case['review_date'] = '2027-03-03'
        case['section_8_documents'] = [{'id': 'd', 'kept': True, 'retention_years': 5}]
        def retention():
            return outcomes(current.evaluate_respa_continuity(case))['RESPA-RECORD-RETENTION']
        self.assertEqual(retention(), 'satisfied')
        case['section_8_documents'][0]['retention_years'] = 4
        self.assertEqual(retention(), 'not_satisfied')
        case['section_8_documents'][0]['retention_years'] = 5
        def changed(root, requested, day):
            result = select(root, requested, day)
            return {**result, 'value': '6'} if requested == key else result
        with patch.object(current, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(retention(), 'not_satisfied')
        with patch.object(current, 'select_setting_with_continuity', side_effect=lambda root, requested, day:
                          None if requested == key else select(root, requested, day)):
            self.assertIsNone(current.evaluate_respa_continuity(case))
            self.assertFalse(current._bound(pack, 'ecfr-12-cfr-1024-14-2026-12-07', date(2027, 3, 3), date(2027, 3, 3)))

class FrozenATRPaymentQMCohortsProof(unittest.TestCase):
    def test_frozen_atr_payment_qm_and_repayment_roles(self):
        import ast, csv, re
        from scripts.check_rdd_coverage import digest, validate_frozen_cohort_evidence
        from compliance_common.suite_data import verify_release
        ledger=json.loads((ROOT/'docs/rdd-evidence/atr-frozen-payment-qm-cohorts.json').read_text())['entries']
        self.assertEqual(len(ledger),4);verify_release(ROOT)
        manifest=json.loads((ROOT/'suite_data/manifest.json').read_text())
        with (ROOT/'suite_data/inventory/candidates.csv').open() as f:sites={r['site_id']:r for r in csv.DictReader(f)}
        with (ROOT/'suite_data/inventory/regulatory.csv').open() as f:records=list(csv.DictReader(f))
        path='compliance_mcp/atr/rules.py';tree=ast.parse((ROOT/path).read_text());total=0
        for identity,entry in ledger.items():
            self.assertEqual(manifest['core']['native_pins']['compliance'],entry['native_revision'])
            group=('compliance',path,entry['kind'],entry['owner']);self.assertEqual(identity,digest(group))
            fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==entry['owner'])
            self.assertEqual(digest(ast.dump(fn,include_attributes=False)),entry['function_ast_sha256'])
            nodes=set()
            for n in ast.walk(fn):
                if entry['kind']=='python_literal' and isinstance(n,ast.Constant):value=digest(n.value)
                elif entry['kind']=='python_comparison' and isinstance(n,ast.Compare):value=digest(ast.dump(n,include_attributes=False))
                else:continue
                nodes.add((n.lineno,n.col_offset,value))
            selected=[(r,sites[r['site_id']]) for r in records if r['disposition'] in ('unresolved','policy_review')
                      and tuple(sites[r['site_id']][k] for k in ('repository','path','kind','owner'))==group]
            self.assertEqual(digest(sorted((r['site_id'],c['value_sha256']) for r,c in selected)),entry['candidate_digest'])
            self.assertEqual(len(selected),len(entry['members']))
            for _,candidate in selected:
                match=re.fullmatch(r'L(\d+):C(\d+)',candidate['locator']);self.assertIsNotNone(match)
                self.assertIn((int(match[1]),int(match[2]),candidate['value_sha256']),nodes)
            validate_frozen_cohort_evidence(identity,entry,'',True,entry['candidate_digest']);total+=len(selected)
        self.assertEqual(total,168)

class ExcludedStockAndCallReportBoundaryTests(unittest.TestCase):
    def test_stock_ledger_and_reporting_extract_boundary(self):
        from compliance_common import review_wire
        ledger = json.loads((ROOT / 'docs/rdd-evidence/excluded-stock-report-duty-ledger.json').read_text())['entries']
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        self.assertEqual(set(ledger), {'los:209', 'los:225'})
        goal = (ROOT / 'plans/archive/rdd-review/goal.md').read_text()
        self.assertIn('filing, servicing, funds pricing, ledger', goal)
        self.assertNotIn('call_report', review_wire.DOMAIN_KEYS)
        for identity, entry in ledger.items():
            row = next(r for r in catalog if r['repository'] == 'los' and r['id'] == entry['id'])
            self.assertEqual((identity, entry['status'], row['state'], row['reason']),
                             ('los:' + entry['id'], 'deferred_boundary', 'unsupported', entry['native_reason']))
            self.assertEqual(entry['los_revision'], PIN)
            self.assertTrue(entry['next_action'])
        checkout = os.environ.get('RDD_LOS_REPO')
        if checkout:
            root = Path(checkout)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(), PIN)
            self.assertEqual(subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--untracked-files=all'], text=True), '')
            for entry in ledger.values():
                for path, expected in entry['los_files_sha256'].items():
                    self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), expected)
            trace = (root / 'docs/traceability.md').read_text()
            self.assertIn('| 209 | Borrower stock accounting treatment | deferred:', trace)
            self.assertIn('| 225 | Accounts and exposures reporting data | deferred:', trace)
            gate = (root / 'src/los/workflow/gates/g05_g07.py').read_text()
            self.assertIn('G05_AT_RISK_DISCLOSURE_MISSING', gate)
            self.assertIn('G07_CALL_REPORT_CATEGORY_MISSING', gate)
            book = (root / 'src/los/operations/loans.py').read_text()
            self.assertIn('"classification": "Object"', book)
            self.assertIn('"ok": True, "loan_id": loan_id, "status"', book)

class AtrSmallCreditorSpreadSettingProof(unittest.TestCase):
    def test_selected_spread_actual_and_explicit_synthetic_paths(self):
        import json
        from unittest.mock import patch
        from compliance_common.suite_data import verify_release
        from compliance_mcp.atr import continuity

        key = 'atr.qm.small_creditor.higher_priced_spread'
        verify_release(ROOT)
        registry = json.loads((ROOT / 'suite_data/config/lending.json').read_bytes())['settings']
        setting = next(item for item in registry if item['key'] == key)
        self.assertEqual((setting['operator'], setting['unit'], setting['reference']),
                         ('ge', 'percentage_point', 'ecfr-12-cfr-1026-43-2026-12-07'))
        select = continuity.select_setting_with_continuity
        selected = select(ROOT, key, '2027-03-03')
        self.assertEqual((selected['source'], selected['value']), ('continuity', '3.5'))
        evidence = {'rate_set_date': '2027-03-03', 'lien': 'first', 'small_creditor_documented': True,
                    'apr': '10.780', 'apr_verified': True, 'apr_record_id': 'ref-apr',
                    'apr_can_change_first_five_years': False, 'apor': '7.280', 'apor_date': '2027-03-03',
                    'apor_source': 'ref-source', 'apor_observation_id': 'ref-obs',
                    'apor_comparison_record_id': 'ref-compare', 'apor_verification_id': 'ref-verify',
                    'apor_independently_verified': True, 'apor_product_comparable': True, 'apor_verified': True}
        def actual():
            return continuity.evaluate_small_creditor_snapshot(evidence)
        def demo():
            return continuity.evaluate_demo_small_creditor_spread('2027-03-03', 'ref-apor-fixed-30-year', '10.78',
                                                                  demo_evidence=True, apr_verified=True)
        self.assertEqual(actual()['comparison'], 'at_or_above')
        self.assertEqual(actual()['apor_observation'], 'case_attested_not_release_verified')
        self.assertEqual(demo()['comparison'], 'at_or_above')
        self.assertEqual(continuity.select_atr_rule_settings('2027-03-03')[key]['value'], '3.5')
        def changed(root, requested, day, **kwargs):
            result = select(root, requested, day, **kwargs)
            if requested == key and result:
                return {**result, 'value': '3.6', 'row': {**result['row'], 'value': '3.6'}}
            return result
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(actual()['comparison'], 'below')
            self.assertEqual(demo()['comparison'], 'below')
        def missing(root, requested, day, **kwargs):
            return None if requested == key else select(root, requested, day, **kwargs)
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=missing):
            self.assertEqual(actual()['comparison'], 'unable_to_determine')
            self.assertEqual(demo()['reason'], 'setting_unavailable')
            self.assertIsNone(continuity.select_atr_rule_settings('2027-03-03'))
        evidence['apor_independently_verified'] = False
        self.assertEqual(actual()['comparison'], 'unable_to_determine')
        self.assertEqual(continuity.evaluate_demo_small_creditor_spread(
            '2027-03-03', 'ref-apor-fixed-30-year', '10.78', apr_verified=True)['reason'], 'evidence_gap')

class ATRLOSDifferentScopeProof(unittest.TestCase):
    def test_atr_recorded_and_los_portfolio_scope(self):
        from compliance_common.suite_data import verify_release
        from test_atr_evaluator import AbilityTests, QualifiedMortgageTests
        verify_release(ROOT)
        ledger=json.loads((ROOT/'docs/rdd-evidence/atr-los-recorded-scope.json').read_text())['entries']
        ids={'ATR-PAYMENT-CALCULATION','ATR-QM-TERM','ATR-QM-PAYMENTS'}
        self.assertEqual(set(ledger),{'compliance:'+item for item in ids})
        catalog=json.loads((ROOT/'suite_data/catalog/mapping.json').read_text())['rows']
        for identity in ids:
            entry=ledger['compliance:'+identity]
            row=next(r for r in catalog if r['repository']=='compliance' and r['id']==identity)
            self.assertEqual((row['state'],row['basis'],entry['status']),('unresolved','regulatory','different_scope'))
            self.assertEqual(row['test_paths'],['tests/test_atr_evaluator.py'])
            self.assertEqual(entry['los_revision'],PIN)
            self.assertIn('matched',entry['basis'])
        checkout=os.environ.get('RDD_LOS_REPO')
        if checkout:
            root=Path(checkout)
            self.assertEqual(subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),PIN)
            self.assertEqual(subprocess.check_output(['git','-C',str(root),'status','--porcelain','--untracked-files=all'],text=True),'')
            for path,expected in next(iter(ledger.values()))['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root/path).read_bytes()).hexdigest(),expected)
        ability=AbilityTests();ability.test_payment_amortizing();ability.test_payment_balloon();ability.test_payment_interest_only_and_negative_amortization()
        qm=QualifiedMortgageTests();qm.test_payments();qm.test_term()

class ATRLOSFactorScopeProof(unittest.TestCase):
    def test_atr_considered_and_los_verified_factors(self):
        from compliance_common.suite_data import verify_release
        from test_atr_evaluator import AbilityTests
        verify_release(ROOT)
        ledger=json.loads((ROOT/'docs/rdd-evidence/atr-los-factor-scope.json').read_text())['entries']
        ids={'ATR-CONSIDER-INCOME','ATR-CONSIDER-EMPLOYMENT','ATR-MORTGAGE-OBLIGATIONS','ATR-CONSIDER-CREDIT-HISTORY'}
        self.assertEqual(set(ledger),{'compliance:'+item for item in ids})
        catalog=json.loads((ROOT/'suite_data/catalog/mapping.json').read_text())['rows']
        probe=ROOT/'docs/rdd-evidence/los-atr-factor-probe.py'
        for identity in ids:
            entry=ledger['compliance:'+identity]
            row=next(r for r in catalog if r['repository']=='compliance' and r['id']==identity)
            self.assertEqual((row['state'],row['basis'],entry['status']),('unresolved','regulatory','different_scope'))
            self.assertEqual(row['test_paths'],['tests/test_atr_evaluator.py'])
            self.assertEqual(hashlib.sha256(probe.read_bytes()).hexdigest(),entry['probe_sha256'])
            self.assertEqual(entry['los_revision'],PIN)
            self.assertIn('duty equivalence',entry['basis'])
        checkout=os.environ.get('RDD_LOS_REPO')
        if checkout:
            root=Path(checkout)
            self.assertEqual(subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),PIN)
            self.assertEqual(subprocess.check_output(['git','-C',str(root),'status','--porcelain','--untracked-files=all'],text=True),'')
            for path,expected in next(iter(ledger.values()))['los_files_sha256'].items():
                self.assertEqual(hashlib.sha256((root/path).read_bytes()).hexdigest(),expected)
        fixture=AbilityTests();fixture.test_income();fixture.test_employment();fixture.test_mortgage_obligations();fixture.test_credit_history()

class FrozenMlaThreeValuedStructuralProof(unittest.TestCase):
    def test_frozen_mla_three_valued_structural(self):
        import ast
        import csv
        import re
        from scripts.check_rdd_coverage import digest, python_candidates, structural_python_candidates, validate_frozen_cohort_evidence
        from compliance_common.suite_data import verify_release
        from compliance_mcp.mla import rules
        verify_release(ROOT)
        ledger = json.loads((ROOT / 'docs/rdd-evidence/frozen-mla-three-valued-cohorts.json').read_text())['entries']
        self.assertEqual({entry['owner'] for entry in ledger.values()}, {'_all', '_any', '_not'})
        self.assertEqual(len(ledger), 3)
        manifest = json.loads((ROOT / 'suite_data/manifest.json').read_text())
        with (ROOT / 'suite_data/inventory/candidates.csv').open() as f:
            sites = {r['site_id']: r for r in csv.DictReader(f)}
        with (ROOT / 'suite_data/inventory/regulatory.csv').open() as f:
            records = list(csv.DictReader(f))
        raw = (ROOT / 'docs/rdd-evidence/frozen-mla-rules-2878a0cb.txt').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), 'c990490ee897e4b53edfc576ebaa8a96a7b1a2fc5cc2adfb09225df27beee5e7')
        self.assertEqual(hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(), 'c112ee7f6b35999ee888bc9599f88f04d5b316b3')
        text = raw.decode('utf-8')
        tree = ast.parse(text)
        nodes = {(n.lineno, n.col_offset): n for n in ast.walk(tree) if isinstance(n, ast.Constant)}
        source_path = 'compliance_mcp/mla/rules.py'
        actual, structural = python_candidates(source_path, text), structural_python_candidates(source_path, text)
        total = 0
        for identity, entry in ledger.items():
            group = ('compliance', source_path, 'python_literal', entry['owner'])
            self.assertEqual((identity, entry['path'], entry['native_revision']),
                             (digest(group), source_path, manifest['core']['native_pins']['compliance']))
            self.assertEqual((entry['source_sha256'], entry['git_blob_sha1']),
                             ('c990490ee897e4b53edfc576ebaa8a96a7b1a2fc5cc2adfb09225df27beee5e7', 'c112ee7f6b35999ee888bc9599f88f04d5b316b3'))
            selected = [(x, sites[x['site_id']]) for x in records if x['disposition'] in ('unresolved', 'policy_review')
                        and tuple(sites[x['site_id']][k] for k in ('repository', 'path', 'kind', 'owner')) == group]
            self.assertEqual(entry['candidate_digest'], digest(sorted((x['site_id'], c['value_sha256']) for x, c in selected)))
            self.assertEqual(entry['members'], [{'site_id': x['site_id'], 'locator': c['locator'], 'value_sha256': c['value_sha256']} for x, c in selected])
            for _, candidate in selected:
                loc = re.fullmatch(r'L(\d+):C(\d+)', candidate['locator'])
                self.assertIsNotNone(loc)
                node = nodes[(int(loc[1]), int(loc[2]))]
                self.assertTrue(node.value is None or isinstance(node.value, bool))
                self.assertEqual(digest(node.value), candidate['value_sha256'])
                key = (source_path, candidate['kind'], candidate['value_sha256'])
                self.assertGreater(actual[key], 0)
                self.assertEqual(actual[key], structural[key])
            validate_frozen_cohort_evidence(identity, entry, '', True, entry['candidate_digest'])
            total += len(selected)
        self.assertEqual(total, 18)
        self.assertIs(rules._all(True, None), None)
        self.assertIs(rules._all(False, None), False)
        self.assertIs(rules._any(False, None), None)
        self.assertIs(rules._any(True, None), True)
        self.assertIs(rules._not(None), None)

class ScopedLOSDutyLedgerTests(unittest.TestCase):
    def check_trace_entries(self, entries, domain_tagged):
        from compliance_common.suite_data import verify_release

        verify_release(ROOT)
        rows = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        indexed = {f"los:{row['id']}": row for row in rows if row['repository'] == 'los'}
        fields = ('domain', 'domain_assignment', 'kind', 'source_disposition', 'duty_facets',
                  'spec', 'test_paths', 'fact_and_timing_text', 'code_or_data')
        for key, entry in entries.items():
            with self.subTest(trace=key):
                row = indexed[key]
                self.assertEqual((entry['repository'], entry['id']), ('los', row['id']))
                self.assertEqual(row['kind'], 'native_trace_row')
                self.assertEqual(row['domain'] is not None, domain_tagged)
                self.assertEqual(entry['catalog'], {field: row[field] for field in fields})
                self.assertIn(entry['status'], {'different_scope', 'non_duty_artifact',
                                                'one_sided', 'deferred_boundary'})
                self.assertIn(f"Pinned trace {row['id']} describes", entry['basis'])

    def test_scoped_los_origination_artifacts(self):
        entries = json.loads((ROOT / 'docs/rdd-evidence/los-origination-artifacts-ledger.json').read_text())['entries']
        self.assertEqual(len(entries), 276)
        self.check_trace_entries(entries, domain_tagged=False)
        self.assertEqual(entries['los:002']['status'], 'non_duty_artifact')
        self.assertEqual(entries['los:057']['status'], 'different_scope')
        self.assertEqual(entries['los:081']['status'], 'deferred_boundary')
        self.assertEqual(entries['los:RR-1']['status'], 'one_sided')
        SettingReaderEvidenceTests('test_nine_hmda_identity_settings_are_los_only_unknown').test_nine_hmda_identity_settings_are_los_only_unknown()

    def test_scoped_los_domain_duties(self):
        from test_ecoa_current_reader import CurrentECOAClockTests

        entries = json.loads((ROOT / 'docs/rdd-evidence/los-domain-duties-ledger.json').read_text())['entries']
        self.assertEqual(len(entries), 64)
        self.check_trace_entries(entries, domain_tagged=True)
        self.assertEqual(entries['los:DL-13']['status'], 'different_scope')
        self.assertEqual(entries['los:AR-05']['status'], 'different_scope')
        CurrentECOAClockTests('test_real_released_row_boundary_and_provenance').test_real_released_row_boundary_and_provenance()


class ScopedComplianceDutyLedgerTests(unittest.TestCase):
    def test_scoped_compliance_duties(self):
        from compliance_common.suite_data import verify_release
        from test_atr_evaluator import AbilityTests
        from test_fzd_evaluator import FZDNoticeEscrowAndMonitoringTests
        verify_release(ROOT)
        catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
        entries = json.loads((ROOT / 'docs/rdd-evidence/compliance-duties-ledger.json').read_text())['entries']
        indexed = {(r['repository'], r['id']): r for r in catalog}
        self.assertEqual(len(entries), 350)
        for key, entry in entries.items():
            with self.subTest(key=key):
                row = indexed['compliance', entry['id']]
                self.assertEqual(key, 'compliance:' + row['id'])
                self.assertEqual(entry['catalog'], row)
                self.assertEqual(row['kind'], 'requirement')
                self.assertTrue(row['spec']['path'].startswith('specs/regimes/'))
                if not row['test_paths']:
                    self.assertIn('no native test path', entry['basis'])
                self.assertTrue(all((ROOT / path).is_file() for path in row['test_paths']))
                peers = sorted(r['id'] for r in catalog if r['repository'] == 'los' and r['domain'] == row['domain'])
                self.assertEqual(entry['los_domain_trace_ids'], peers)
                self.assertTrue(peers)
                self.assertEqual(entry['status'], 'one_sided' if row['id'] == 'FZD-FORCE-PLACEMENT' else 'different_scope')
        AbilityTests('test_determination').test_determination()
        FZDNoticeEscrowAndMonitoringTests('test_force_placement_after_a_lapse').test_force_placement_after_a_lapse()


class ScopedDatedSettingsProof(unittest.TestCase):
    def test_scoped_dated_settings(self):
        from unittest.mock import patch
        from compliance_common.suite_data import verify_release
        from compliance_common.rdd_continuity import select_setting_with_continuity
        from scripts.check_rdd_coverage import readers_for_settings

        verify_release(ROOT)
        keys = (
            'atr.qm.small_creditor.transfer_count',
            'atr.repayment.income_assets_evidence',
            'elig.processing_marketing.direct_extension',
            'elig.processing_marketing.ownership',
            'esign.prior_consent.exception',
            'fcra.multiple_consumers.notice',
            'fcra.risk_pricing.notice_timing',
            'hmda.business_purpose.nonexcluded_purposes',
            'hmda.institution.origination_thresholds',
            'hmda.tract.county_population',
            'hvcre.definition.conditions',
            'hvcre.fca.implementation_guidance',
            'lender.d11.model_content_review',
            'llim.related_borrower.attribution',
            'llim.transition.pre_effective_commitment',
            'mla.compliance_dates',
            'mla.consumer_credit.installments',
            'respa.escrow.calculation_fractions',
            'respa.initial_escrow_statement.timing',
            'respa.temporary_and_vacant.coverage',
            'terr.chartered_territory.conditions',
            'trid.revision.aggregate_changed_circumstance',
            'trid.revision.construction_delay',
        )
        ledger = json.loads((ROOT / "docs/rdd-evidence/scoped-dated-settings-ledger.json").read_text())["entries"]
        readers = readers_for_settings(ROOT, keys)
        self.assertEqual(set(ledger), set(keys))
        for key in keys:
            with self.subTest(key=key):
                entry = ledger[key]
                self.assertEqual((entry['setting'], entry['status']), (key, 'bound'))
                self.assertTrue(entry['counsel_review_required_before_production'])
                self.assertEqual(set(entry['readers']), readers[key])
                self.assertIn(entry['reader'], readers[key])
                if len(readers[key]) > 1:
                    self.assertTrue(entry['duplicate_reader_reason'])
                if key != 'hvcre.fca.implementation_guidance':
                    self.assertIsNotNone(select_setting_with_continuity(ROOT, key, '2027-03-03'))
                self.assertIsNone(select_setting_with_continuity(ROOT, key, '1900-01-01'))
        from compliance_mcp.hvcre import current
        self.assertIsNone(select_setting_with_continuity(ROOT, 'hvcre.fca.implementation_guidance', '2027-03-03'))
        selected = current.review_risk_weight('2027-03-03', True)
        self.assertEqual((selected['outcome'], selected['guidance_row'], selected['guidance_reference']),
                         ('applies', 'hvcre-fca-guidance-2026', 'hvcre-memo'))
        self.assertEqual(current.review_risk_weight('1900-01-01', True),
                         {'outcome': 'review', 'reason': 'source_unavailable'})
        lock, settings = current._release()
        settings = dict(settings)
        settings['hvcre.fca.implementation_guidance'] = dict(settings['hvcre.fca.implementation_guidance'], rows=[])
        with patch.object(current, '_release', return_value=(lock, settings)):
            self.assertEqual(current.review_risk_weight('2027-03-03', True),
                             {'outcome': 'review', 'reason': 'guidance_unavailable'})
        from compliance_mcp.atr import continuity as atr
        from compliance_mcp.elig import current as elig
        from compliance_mcp.esign import current as esign
        from compliance_mcp.hmda import current as hmda
        from compliance_mcp.mla import current as mla
        from compliance_mcp.respa import current as respa
        from test_mla_evaluator import good_case as mla_case
        from test_respa_evaluator import good_case as respa_case
        for key in ('atr.repayment.income_assets_evidence', 'atr.qm.small_creditor.transfer_count'):
            with self.subTest(key=key):
                self.assertIsNotNone(atr.select_atr_rule_settings('2027-03-03')[key])
                self.assertIsNone(atr.select_atr_rule_settings('1900-01-01'))
        for key in ('hmda.institution.origination_thresholds', 'hmda.business_purpose.nonexcluded_purposes', 'hmda.tract.county_population'):
            with self.subTest(key=key):
                self.assertIsNotNone(hmda.continuity_reference('2027-03-03')['settings'][key])
                self.assertIsNone(hmda.continuity_reference('1900-01-01')['settings'][key])
        evidence = {'event_date':'2027-03-03', 'borrowers_complete':True, 'borrowers':[{'id':'b'}]}
        for key in ('elig.processing_marketing.ownership', 'elig.processing_marketing.direct_extension'):
            with self.subTest(key=key):
                self.assertIsNotNone(elig.evaluate_d15_screen(evidence)['legal_settings'][key])
                self.assertIsNone(elig.evaluate_d15_screen(dict(evidence, event_date='1900-01-01'))['legal_settings'][key])
        evidence = {'review_at':'2027-03-03T12:00:00Z', 'document_kind':'ordinary_disclosure', 'delivery_method':'electronic', 'delivery_verified':True, 'delivery_at':'2027-03-03T10:00:00Z', 'consent_at':'2027-03-03T09:00:00Z', 'consent_verified':True, 'withdrawal_history_complete':True}
        self.assertEqual(esign.evaluate_current_trigger(evidence)['delivery'], 'consent_and_delivery_recorded')
        self.assertEqual(esign.evaluate_current_trigger(dict(evidence, review_at='1900-01-01T12:00:00Z'))['disposition'], 'review')
        mcase = mla_case()
        mcase.update(obligation_date='2027-03-03', application_date='2027-03-03', review_date='2027-03-03')
        rcase = respa_case()
        rcase['review_date'] = '2027-03-03'
        for module, case, keys in ((mla, mcase, ('mla.compliance_dates', 'mla.consumer_credit.installments')), (respa, rcase, ('respa.escrow.calculation_fractions', 'respa.initial_escrow_statement.timing', 'respa.temporary_and_vacant.coverage'))):
            evaluate = module.evaluate_mla_continuity if module is mla else module.evaluate_respa_continuity
            self.assertIsNotNone(evaluate(case))
            original = module.select_setting_with_continuity
            for key in keys:
                def missing(root, requested, day):
                    return None if requested == key else original(root, requested, day)
                with self.subTest(key=key), patch.object(module, 'select_setting_with_continuity', side_effect=missing):
                    self.assertIsNone(evaluate(case))
        from compliance_mcp.fcra import current as fcra
        from compliance_mcp.hvcre import current as hvcre
        from compliance_mcp.fzd import current as fzd
        from test_fzd_evaluator import FZDCurrentExceptionTests
        keys = ('fcra.multiple_consumers.notice', 'fcra.risk_pricing.notice_timing')
        current = {'review_at':'2027-03-03T12:00:00Z', 'consumers_complete':True, 'consumers':[]}
        for key in keys:
            with self.subTest(key=key):
                self.assertIsNotNone(fcra.evaluate_current_consumers(current)['settings'][key])
                self.assertIsNone(fcra.evaluate_current_consumers(dict(current, review_at='1900-01-01T12:00:00Z'))['settings'][key])
        result = hvcre.review_transition('2027-03-03', '2027-03-03', False)
        self.assertTrue(result['rows'])
        held = hvcre.review_transition('1900-01-01', '1900-01-01', False)
        self.assertEqual(held['outcome'], 'review_required')
        evidence = FZDCurrentExceptionTests().current_evidence()
        self.assertEqual(fzd.evaluate_current_evidence('2027-03-03', '2027-03-11', evidence)['outcome'], 'supported')
        self.assertEqual(fzd.evaluate_current_evidence('2027-03-02', '2027-03-11', evidence)['outcome'], 'review_required')
        from compliance_mcp.llim import current as llim
        from compliance_mcp.terr import current as terr
        from compliance_mcp.trid import current as trid
        from test_llim_current_reader import CurrentLimitReader
        from test_terr_current_reader import case as terr_case
        from test_trid_evaluator import case as trid_case
        fixture = CurrentLimitReader()
        loan, evidence = fixture.case(), fixture.evidence()
        self.assertEqual(llim.evaluate_llim_current(loan, evidence)['rule']['outcome'], 'satisfied')
        original = llim.select_setting_with_continuity
        for key in ('llim.related_borrower.attribution', 'llim.transition.pre_effective_commitment'):
            def missing(root, requested, day):
                return None if requested == key else original(root, requested, day)
            with self.subTest(key=key), patch.object(llim, 'select_setting_with_continuity', side_effect=missing):
                self.assertIsNone(llim.evaluate_llim_current(loan, evidence))
        evidence = terr_case()
        self.assertEqual(terr.evaluate_d05_policy(evidence)['required_peer_action'], 'written_notice')
        original = terr.select_setting_with_continuity
        def missing_territory(root, requested, day):
            return None if requested == 'terr.chartered_territory.conditions' else original(root, requested, day)
        with patch.object(terr, 'select_setting_with_continuity', side_effect=missing_territory):
            self.assertIsNone(terr.evaluate_d05_policy(evidence))
        loan = trid_case(application_received_date='2027-03-03', consummation_date='2027-04-09')
        for key in ('trid.revision.aggregate_changed_circumstance', 'trid.revision.construction_delay'):
            with self.subTest(key=key):
                self.assertIsNotNone(trid.review_trid_current(loan)['settings'][key])
                original = trid.select_setting_with_continuity
                def missing_trid(root, requested, day):
                    return None if requested == key else original(root, requested, day)
                with patch.object(trid, 'select_setting_with_continuity', side_effect=missing_trid):
                    self.assertIsNone(trid.review_trid_current(loan)['settings'][key])
        from compliance_mcp.atr import continuity as atr_wrapper
        from compliance_mcp.trid import current as trid_wrapper
        from compliance_mcp.elig import current as elig_wrapper
        from compliance_mcp.hmda import current as hmda_wrapper
        from compliance_mcp.hvcre import current as hvcre_wrapper
        from compliance_mcp.fcra import current as fcra_wrapper
        from test_elig_evaluator import rural
        from test_hmda_evaluator import case as hmda_case
        from test_hvcre_evaluator import case as hvcre_case
        from test_fcra_current_person_notice import case as fcra_case, notice
        for module, keys in ((atr_wrapper, ('atr.repayment.income_assets_evidence', 'atr.qm.small_creditor.transfer_count')), (trid_wrapper, ('trid.revision.aggregate_changed_circumstance', 'trid.revision.construction_delay'))):
            _, settings = module.release_settings()
            for key in keys:
                with self.subTest(reader=key):
                    self.assertIsNotNone(module._row(settings, key, '2027-03-03'))
                    self.assertIsNone(module._row(settings, key, '1900-01-01'))
        case = rural(transaction_date='2027-03-03')
        self.assertIsNotNone(elig_wrapper.evaluate_elig_current(case))
        original = elig_wrapper.select_setting_with_continuity
        for key in ('elig.processing_marketing.ownership', 'elig.processing_marketing.direct_extension'):
            def missing(root, requested, day):
                return None if requested == key else original(root, requested, day)
            with self.subTest(reader=key), patch.object(elig_wrapper, 'select_setting_with_continuity', side_effect=missing):
                self.assertIsNone(elig_wrapper.evaluate_elig_current(case))
        case = hmda_case(action_taken_date='2027-03-03', amount=500, prior_year_originations={'closed_end':[499,499]})
        self.assertEqual(hmda_wrapper.evaluate_continuity_case(case)['coverage'], 'Covered')
        original = hmda_wrapper.select_setting_with_continuity
        def missing_hmda(root, requested, day):
            return None if requested == 'hmda.business_purpose.nonexcluded_purposes' else original(root, requested, day)
        with patch.object(hmda_wrapper, 'select_setting_with_continuity', side_effect=missing_hmda):
            self.assertEqual(hmda_wrapper.evaluate_continuity_case(case)['coverage'], 'review')
        case = hvcre_case(loan_date='2027-03-03')
        result = hvcre_wrapper.review_hvcre_current(case, '2027-03-03')
        self.assertTrue(result['transition_review']['rows'])
        case['loan_date'] = '1900-01-01'
        self.assertEqual(hvcre_wrapper.review_hvcre_current(case, '1900-01-01')['transition_review']['outcome'], 'review_required')
        data = fcra_case()
        data['consumers'][1]['notice'] = notice('b', 'residential_score')
        purpose = [{'request_ref':'ref-request','person_ref':p['id'],'purpose':'credit_transaction','verified':True,'source_ref':'ref-purpose','source_version':'ref-v1','report_ref':p['report_ref'],'report_version':p['report_version'],'verified_at':'2027-03-03T07:00:00Z','access_at':'2027-03-03T08:00:00Z'} for p in data['consumers']]
        value = {'notice_evidence':data, 'purpose_records':purpose}
        self.assertEqual(fcra_wrapper.review_authenticated_use(value)['disposition'], 'evidence_recorded')
        import compliance_common.rdd_continuity as selector_module
        original = selector_module.select_setting_with_continuity
        for key in ('fcra.multiple_consumers.notice', 'fcra.risk_pricing.notice_timing'):
            def missing(root, requested, day):
                return None if requested == key else original(root, requested, day)
            with self.subTest(reader=key), patch.object(selector_module, 'select_setting_with_continuity', side_effect=missing):
                result = fcra_wrapper.review_authenticated_use(value)
                self.assertIn('legal_settings', [gap['field'] for gap in result['evidence_gap']])
        from test_fcra_evaluator import CurrentD18Tests
        d18 = CurrentD18Tests()
        self.assertEqual(fcra_wrapper.evaluate_d18_case(d18.evidence('2026-12-07'))['legal_notice_snapshot'], 'fcra-multiple-consumers-snapshot')
        self.assertIsNone(fcra_wrapper.evaluate_d18_case(d18.evidence('2027-03-03'))['legal_notice_snapshot'])
