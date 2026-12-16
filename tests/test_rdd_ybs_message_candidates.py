"""Exact YBS validation-message sites and representative rejection behavior."""
import ast
from collections import Counter
from decimal import Decimal
from pathlib import Path
import unittest
from compliance_mcp.ybs import current
from scripts.check_rdd_coverage import digest
import test_ybs_wire

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    '0451520e0c1dcb45a0a553dd436679b9aa03677dbe09a419fed14db7758f80ab': 1,
    '063d393ae4b632bd3f7e2c6ba62c31f12afe6c31db77dc809c3be406d4893c95': 1,
    '1f0ae2bdc73b7b97038a2102354da26d06efce67ce66d740d16317c0f579e4b3': 1,
    '21f99e89742da10c79d3da7a377180dd6267c4fe1dfca163f92277998d37fc7c': 1,
    '308fc641ade63f16c46253ac4a9854d19b4d90fe362705d4691f76bd515c8645': 1,
    '3c88f9b1820f1970b2e087d66bf3390f7d3a2a2470b3fab07b846f9306607125': 1,
    '630f456e5946a68ef84320d1696d98610ad3140d4007dd7e0447f604bb693dcc': 1,
    '6b1eb469d7397514b2a57094bb450163995a3a0e703076e2548abff5b60d89ec': 1,
    'a0cf81ac2a844e1a86de8c079b63f6f716c261365418e6fb80113ce00114b814': 1,
    'b533ab894940414a99598d207d95a6a904f03464313450e22d13eadb5742c529': 1,
    'b9b8064142fdad57e6e72cb2ad9249951a554a3d3338087eb06530d5efea6242': 1,
    'c52c275ff0c5b5c17fbcc4cf45eaa4eee06e2d31cbf59d3132522e0df5d2d157': 1,
    'ce80559c1415abc0ed869288cfac1bad96c6dbd5d204129d4c3880e7dc0ba037': 1,
    'cec81869cd5056a4b9de25d0a99645e0e0f083b48f82261e2d4ab98895f709ee': 1,
    'e5db56744e9fcfd485f0a1e76e1e06b156084b563777e2091bc48bdf590b7644': 1,
    'e896398c97341b3f43858d84269639713a9df61978a28e3b7d96493b20d45c12': 1,
}

def verify(text, expected=EXPECTED):
    tree = ast.parse(text)
    literals = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
    messages = Counter()
    for n in ast.walk(tree):
        if (isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and isinstance(n.exc.func, ast.Name)
                and n.exc.func.id == "EvaluatorValidationError" and len(n.exc.args) == 1 and not n.exc.keywords
                and isinstance(n.exc.args[0], ast.Constant) and isinstance(n.exc.args[0].value, str)):
            messages[digest(n.exc.args[0].value)] += 1
    for identity, count in expected.items():
        if literals[identity] != count or messages[identity] != count:
            raise ValueError("changed, missing or non-diagnostic occurrence: " + identity)

class YbsMessageCandidates(unittest.TestCase):
    def test_exact_message_sites(self):
        verify((ROOT / "compliance_mcp/ybs/current.py").read_text())

    def test_changed_missing_and_non_error_use(self):
        identity = digest("bad input")
        verify('raise EvaluatorValidationError("bad input")\n', {identity: 1})
        for source in ('raise EvaluatorValidationError("changed")\n', "", 'value = "bad input"\n'):
            with self.subTest(source=source), self.assertRaises(ValueError): verify(source, {identity: 1})

    def test_native_acceptance_and_invalid_input(self):
        fixture = test_ybs_wire.YbsWireTests()
        fixture.setUpClass()
        self.assertEqual(fixture.evaluate(fixture.request())["state"], "evaluated")
        self.assertEqual(current._json_number(Decimal("0.1")), 0.1)
        with self.assertRaisesRegex(current.EvaluatorValidationError, "without loss"):
            current._json_number(Decimal("0.1000000000000000000001"))
        with self.assertRaisesRegex(current.EvaluatorValidationError, "case must be an object"):
            current.evaluate_ybs_current(None, {})
