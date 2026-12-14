"""YBS typed-evidence dispatch guard regression."""
import ast
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review_wire as wire
from scripts.check_rdd_coverage import digest
from tests import test_review_dispatch as fixtures

GUARDS = {
    "ybs_domain": "7aa21f6623098bcc7a926ef24653b5f52da06045cbbfde45866d83116564d2b1",
    "wire_version": "759ad446b5d18dd6583008a5dd6423dd361a532f31d37115515491dedbf5b6ed",
    "typed_supplement": "ffea2bfd537afcf5f5b90410135964bdccd06783051248006db05fdebe3a7fcf",
}


class YbsCandidateTests(unittest.TestCase):
    def test_guard_identity_and_missing_typed_evidence(self):
        source = Path(__file__).resolve().parents[1] / "compliance_common/review.py"
        hashes = [digest(ast.dump(n, include_attributes=False)) for n in ast.walk(ast.parse(source.read_text()))
                  if isinstance(n, ast.Compare)]
        for value in GUARDS.values():
            self.assertEqual(hashes.count(value), 1)
        fixture = fixtures.DispatchTests()
        fixture.setUpClass()
        request = fixture.request()
        ybs = next(e for e in request["cases"] if e["domain"] == "ybs")
        ybs.clear()
        ybs.update(domain="ybs", state="ready", case={"evaluation_date": "2026-06-01",
                                                     "subjects": [{"id": "ref-person", "type": "person"}]})
        for field in wire._leaves(ybs["case"]):
            request["evidence"].append(dict(request["evidence"][0], domain="ybs", field=field))
        for version in ("1.0", "1.1"):
            request["version"] = version
            request["input_digest"] = wire.input_digest(request)
            with self.subTest(version=version), patch("compliance_mcp.ybs.wire.evaluate_wire") as native:
                result = fixture.run_request(request)
                self.assertEqual(fixture.domain(result, "ybs")["reason"], "typed_ybs_evidence_unavailable")
                native.assert_not_called()
