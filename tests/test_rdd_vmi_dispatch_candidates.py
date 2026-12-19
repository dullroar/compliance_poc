"""Behavioral evidence for the VMI domain and version dispatch boundaries."""

import ast
from pathlib import Path
import unittest
from unittest.mock import patch

from compliance_common import review, review_wire as wire
from scripts.check_rdd_coverage import digest


VMI_GUARDS = (
    "27a82ad3e5934823d5acb0717420f89f6c82a89d755440e99c2fb456a9021df0",
    "723b48fe529cec3f90592ba8bc8253771336e1bfba82648301579ab102ceb209",
)


class VMIDispatchCandidates(unittest.TestCase):
    def test_exact_guards_exist(self):
        source = Path(review.__file__).read_text()
        comparisons = [digest(ast.dump(node, include_attributes=False)) for node in ast.walk(ast.parse(source))
                       if isinstance(node, ast.Compare)]
        for guard in VMI_GUARDS:
            self.assertEqual(comparisons.count(guard), 1)

    def test_v11_vmi_does_not_enter_typed_reader(self):
        request = self._request("exchange-1.1.json")
        self._entry(request).update(state="ready", case={"evaluation_date": "2027-03-03"})
        self._entry(request).pop("reason")
        request["evidence"].append(dict(request["evidence"][0], domain="vmi", field="/evaluation_date"))
        request["input_digest"] = wire.input_digest(request)
        with patch("compliance_mcp.vmi.wire.dispatch_wire") as typed:
            native = review.dispatch(wire.canonical(request))
        typed.assert_not_called()
        self.assertEqual(self._result(native)["reason"], "current_route_unproved")

    def test_v12_enters_typed_reader_for_vmi_only(self):
        if wire.verify_release(wire.ROOT)["contract_version"] != "1.2":
            self.skipTest("requires independently verified Foundation 1.2")
        request = self._request("exchange-1.2.json")
        from compliance_mcp.vmi import wire as evaluator
        with patch.object(evaluator, "dispatch_wire", wraps=evaluator.dispatch_wire) as typed:
            native = review.dispatch(wire.canonical(request))
        typed.assert_called_once()
        self.assertEqual(typed.call_args.args[0]["domain"], "vmi")
        self.assertEqual(self._result(native)["state"], "evaluated")
        ybs = next(item for item in native["domains"] if item["domain"] == "ybs")
        self.assertEqual(ybs["state"], "evaluated")

    @staticmethod
    def _request(filename):
        request = wire.loads((wire.DATA / "vectors" / filename).read_bytes())["examiner"]["request"]
        lock = wire.verify_release(wire.ROOT)
        request.update(bundle_digest=lock["bundle_id"], config_digest=lock["config_sha256"])
        request["input_digest"] = wire.input_digest(request)
        return request

    @staticmethod
    def _entry(request):
        return next(entry for entry in request["cases"] if entry["domain"] == "vmi")

    @staticmethod
    def _result(dispatch):
        return next(result for result in dispatch["domains"] if result["domain"] == "vmi")
