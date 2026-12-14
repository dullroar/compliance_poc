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
