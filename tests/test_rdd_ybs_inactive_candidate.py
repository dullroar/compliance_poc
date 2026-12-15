"""Exact and behavioral proof for the inactive YBS dispatch branch."""
import ast
from pathlib import Path
import unittest

from compliance_common import review_wire as wire
from scripts.check_rdd_coverage import digest
import test_ybs_wire

MISSING_PROOF = '24bdca559272d1eeeac66edf1b0b9c43df0b6605adff1d9ed3218298570bc4e1'
INACTIVE_REASON = '707a6e3bca07f72ff474fa83975056a4133995e9cba72c25b41af58e9399ba5f'
DOMAIN = '1e675a9b956227e7390dc017200ffbca27b7caaab6a86e8368a3f1fe4d425ee0'
SUPPLEMENT = '047817f9220ce52cebd8094f14e4603d20129c6f371695d14c9f0af7443c3736'
GUARD = '84748384959d26810e1fc129a674d46843b80e527c496708af02642abc804cc4'


class InactiveYbsCandidateTests(unittest.TestCase):
    def test_exact_guard(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        found = [digest(ast.dump(node, include_attributes=False)) for node in ast.walk(tree)
                 if isinstance(node, ast.Compare)]
        self.assertEqual(found.count(GUARD), 1)
        literals = [digest(node.value) for node in ast.walk(tree) if isinstance(node, ast.Constant)]
        self.assertEqual(literals.count(SUPPLEMENT), 2)
        self.assertEqual(literals.count(DOMAIN), 1)
        self.assertEqual(literals.count(MISSING_PROOF), 2)
        self.assertEqual(literals.count(INACTIVE_REASON), 1)

    def test_active_and_pre_adoption_route(self):
        test_ybs_wire.YbsWireTests.setUpClass()
        fixture = test_ybs_wire.YbsWireTests()
        request = fixture.request()
        self.assertEqual(fixture.evaluate(request)['state'], 'evaluated')
        request['cases'][5]['case']['loan_origination_date'] = '2027-03-01'
        request['input_digest'] = wire.input_digest(request)
        held = fixture.evaluate(request)
        self.assertEqual((held['state'], held['reason']), ('missing_proof', 'typed_ybs_policy_not_active'))
        request['cases'][5]['case']['loan_origination_date'] = '2027-03-03'
        request['input_digest'] = wire.input_digest(request)
        self.assertEqual(fixture.evaluate(request)['state'], 'evaluated')

    def test_absent_supplement_is_held(self):
        test_ybs_wire.YbsWireTests.setUpClass()
        fixture = test_ybs_wire.YbsWireTests()
        request = fixture.request()
        del request["cases"][5]["supplement"]
        request["evidence"] = [row for row in request["evidence"] if not (row["domain"] == "ybs" and row["field"].startswith("/supplement/"))]
        request["input_digest"] = wire.input_digest(request)
        held = fixture.evaluate(request)
        self.assertEqual((held["state"], held["reason"]), ("missing_proof", "typed_ybs_evidence_unavailable"))

    def test_other_ready_domain_keeps_its_own_route(self):
        import test_review_dispatch
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        result = fixture.run_request(fixture.request())
        self.assertEqual(fixture.domain(result, "hpml")["state"], "evaluated")
        self.assertEqual(fixture.domain(result, "elig")["reason"], "current_route_unproved")
