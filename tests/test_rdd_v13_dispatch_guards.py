"""Exact optional-version dispatch comparisons and real scoped routes."""
import ast
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from compliance_mcp.vmi import wire as vmi_wire
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch, test_rdd_vmi_dispatch_candidates

GUARDS = {
    "3abe63e394224430a1e043ed00eaa9226774b68b4f013f8e961dcaec65360c48": "YBS accepts the 1.3 version",
    "c734dfdb5ba6e0ee55173d2e1fc076583065f5a6a1f84f4d1a0117f62ec0b8e1": "YBS accepts the 1.2 version",
    "8f04988ad9a0de302e9f23d968ae4b5b394f9e3a73676ecb00f6f21228286ccc": "VMI accepts the 1.3 version",
}


class DispatchVersionGuards(unittest.TestCase):
    def test_exact_comparison_candidates(self):
        source = Path(review.__file__).read_text()
        identities = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(ast.parse(source))
                      if isinstance(n, ast.Compare)]
        for identity in GUARDS:
            with self.subTest(identity=identity):
                self.assertEqual(identities.count(identity), 1)

    def test_exact_version_selector_literal(self):
        tree = ast.parse(Path(review.__file__).read_text())
        identities = [digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant)]
        self.assertEqual(identities.count('43ccc4d00da648961a13d8f529f828b1b97e9ce5508188741a25fbc40b461404'), 5)

    def test_10_vmi_and_untyped_ybs_are_held(self):
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        request = fixture.request()
        vmi = next(e for e in request['cases'] if e['domain'] == 'vmi')
        vmi.clear()
        vmi.update(domain='vmi', state='ready', case={'evaluation_date': '2026-06-01'})
        request['evidence'].append(dict(request['evidence'][0], domain='vmi', field='/evaluation_date'))
        request['input_digest'] = wire.input_digest(request)
        with patch.object(vmi_wire, 'dispatch_wire') as typed:
            result = review.dispatch(wire.canonical(request))
        typed.assert_not_called()
        self.assertEqual(next(r for r in result['domains'] if r['domain'] == 'vmi')['reason'], 'current_route_unproved')
        fixture.test_missing_typed_ybs_and_other_input_states()

    def test_default_11_keeps_vmi_hold_and_existing_ybs(self):
        test_rdd_vmi_dispatch_candidates.VMIDispatchCandidates().test_v11_vmi_does_not_enter_typed_reader()
        fixture = test_review_dispatch.DispatchTests()
        fixture.setUpClass()
        fixture.test_missing_typed_ybs_and_other_input_states()

    def test_opted_in_12_and_13_reach_ybs_and_vmi(self):
        lock = wire.verify_release(wire.ROOT)
        if lock["contract_version"] != "1.3":
            self.skipTest("requires separately staged and verified 1.3 bundle")
        def vector(version):
            return wire.loads((wire.DATA / f"vectors/exchange-{version}.json").read_bytes())["examiner"]["request"]
        source_ybs, source_vmi = vector("1.1"), vector("1.2")
        for version in ("1.2", "1.3"):
            request = copy.deepcopy(vector(version))
            for domain, source in (("ybs", source_ybs), ("vmi", source_vmi)):
                index = wire.DOMAIN_KEYS.index(domain)
                request["cases"][index] = copy.deepcopy(source["cases"][index])
                request["evidence"] = [e for e in request["evidence"] if e["domain"] != domain]
                request["evidence"].extend(copy.deepcopy(e) for e in source["evidence"] if e["domain"] == domain)
            request.update(bundle_digest=lock["bundle_id"], config_digest=lock["config_sha256"])
            request["input_digest"] = wire.input_digest(request)
            with self.subTest(version=version), patch.object(vmi_wire, "dispatch_wire", wraps=vmi_wire.dispatch_wire) as vmi:
                result = review.dispatch(wire.canonical(request))
            vmi.assert_called_once()
            domains = {item["domain"]: item for item in result["domains"]}
            self.assertEqual(domains["vmi"]["state"], "evaluated")
            self.assertEqual(domains["ybs"]["state"], "evaluated")

    def test_13_ready_ybs_missing_typed_proof_is_held(self):
        lock = wire.verify_release(wire.ROOT)
        if lock["contract_version"] != "1.3":
            self.skipTest("requires separately staged and verified 1.3 bundle")
        request = wire.loads((wire.DATA / "vectors/exchange-1.1.json").read_bytes())["examiner"]["request"]
        request.update(version="1.3", bundle_digest=lock["bundle_id"], config_digest=lock["config_sha256"])
        entry = next(item for item in request["cases"] if item["domain"] == "ybs")
        entry.pop("supplement")
        request["evidence"] = [e for e in request["evidence"]
                               if not (e["domain"] == "ybs" and e["field"].startswith("/supplement/"))]
        request["input_digest"] = wire.input_digest(request)
        result = review.dispatch(wire.canonical(request))
        ybs = next(item for item in result["domains"] if item["domain"] == "ybs")
        self.assertEqual((ybs["state"], ybs["reason"]), ("missing_proof", "typed_ybs_evidence_unavailable"))
