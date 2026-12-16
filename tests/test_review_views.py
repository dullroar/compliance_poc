"""Projection checks using actual offline native records."""
import copy
import unittest

from compliance_common import review_views, review_wire as wire
import test_review_engine


class ViewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_engine.EngineTests.setUpClass()

    def test_roles_share_commitments_without_exposing_native_records(self):
        request = test_review_engine.EngineTests().request()
        examiner, decisions, proofs = review_views.assemble(wire.canonical(request), march_fixture=True)
        officer_request = copy.deepcopy(request)
        officer_request["role"] = "loan_officer"
        officer, officer_decisions, officer_proofs = review_views.assemble(wire.canonical(officer_request), march_fixture=True)
        self.assertEqual(decisions, officer_decisions)
        self.assertEqual(proofs, officer_proofs)
        self.assertEqual(examiner["decisions_digest"], officer["decisions_digest"])
        self.assertEqual(examiner["comparison_digest"], officer["comparison_digest"])
        self.assertNotIn("findings", officer["view"])
        self.assertNotIn("decision_id", repr(officer))
        self.assertEqual(examiner["view"]["comparisons"], proofs)

    def test_bounded_summaries_and_deduplicated_role_actions(self):
        # compliance_common/review_views.py: no raw details enter the officer projection.
        domains = [{'domain':'hpml', 'state':'not_satisfied', 'comparison':'not_run'},
                   {'domain':'vmi', 'state':'unavailable', 'comparison':'not_run', 'reason':'restricted'}]
        findings = [{'domain':'hpml'}, {'domain':'hpml'}, {'domain':'vmi'}]
        self.assertTrue((wire.ROOT / 'compliance_common/review_views.py').is_file())
        self.assertEqual(review_views._role_summary(domains, findings), 'Review needs attention.')
        actions = review_views._officer_actions(domains, findings)
        self.assertEqual(actions, [{'category':'with_others', 'actor':'specialist',
                                    'text':'Ask a specialist to review.', 'link_id':'hpml'}])
        self.assertNotIn('vmi', repr(actions))
        domains[0]['state'] = 'satisfied'
        self.assertEqual(review_views._role_summary(domains, []), 'Review is limited.')
        for row in domains:
            row.update(state='satisfied', comparison='match')
        self.assertEqual(review_views._role_summary(domains, []), 'Review is available.')
        domains[0]['comparison'] = 'conflict'
        self.assertEqual(review_views._role_summary(domains, []), 'Review needs attention.')

    def test_standalone_directory_is_ordered_scoped_and_has_primary_authority(self):
        # compliance_common/templates/report.py uses the sealed directory and requested subset.
        from compliance_common.templates import report
        self.assertTrue((wire.ROOT / 'compliance_common/templates/report.py').is_file())
        results = {'hpml': None, 'elig': None, 'auditor': None}
        text = report.build_report(results, include_directory=True)
        self.assertLess(text.index('<summary>ELIG:'), text.index('<summary>HPML:'))
        self.assertNotIn('<summary>TRID:', text)
        self.assertIn('No result was returned for this review.', text)
        self.assertIn('https://www.ecfr.gov/current/title-12/part-613', text)
        self.assertIn('### Separate policy auditor', text)
        self.assertIn('audit-policy.yaml', text)
        self.assertEqual(text.count('<details>'), 2)

    def test_standalone_directory_preserves_findings_and_discloses_overflow(self):
        # compliance_common/templates/report.py uses regime_view without repeating findings.
        from compliance_common.templates import report
        findings = [{'text': 'Unique recorded finding. ' + 'detail ' * 2000, 'rule_ids': ['REF-1']}]
        item = {'domain_determination': {'classification': 'Review'},
                'determination_status': {'result': 'Unable To Determine'},
                'response_templates': {'examiner': findings, 'loan_officer': {}}}
        text = report.build_report({'hpml': item, 'auditor': None}, include_directory=True)
        self.assertIn('The review result is Unable To Determine. The classification is Review.', text)
        self.assertIn('Finding overflow is present.', text)
        self.assertEqual(text.count('Unique recorded finding.'), 1)
        self.assertIn('https://www.ecfr.gov/current/title-12/', text)
        self.assertIn('### Separate policy auditor', text)
