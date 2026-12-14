"""Prove tracing holds all three native dispatch paths."""
import ast
from collections import Counter
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from compliance_common import review, review_wire
from scripts.check_rdd_coverage import digest
import test_review_engine
import test_ybs_wire

EXPECTED = {
    '0eb4d5323de0dc63a0ce2924b3abfc658a3bd7becb1be723019651b102e1ad45': 3,
    '2ae49f36a4b0af09e8d2c3f6b584429b166d897a9dcf2f1d12cf08ad6dbae78d': 3,
}


class TraceGuardCandidates(unittest.TestCase):
    def test_exact_trace_literals(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'compliance_common/review.py').read_text())
        counts = Counter(digest(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant))
        for identity, count in EXPECTED.items():
            with self.subTest(identity=identity): self.assertEqual(counts[identity], count)

    def test_ybs_hpml_and_march_hold_when_tracing_active(self):
        engine = test_review_engine.EngineTests()
        engine.setUpClass()
        march_request = engine.request()
        ybs = test_ybs_wire.YbsWireTests()
        ybs.setUpClass()
        ybs_request = ybs.request()
        for mode in ("missing", "empty", "active"):
            enabled = mode == "active"
            with self.subTest(mode=mode), patch.dict(os.environ, {}, clear=False):
                if mode == "missing": os.environ.pop("COMPLIANCE_RULE_TRACE", None)
                else: os.environ["COMPLIANCE_RULE_TRACE"] = "1" if enabled else ""
                march_rows = review.dispatch(review_wire.canonical(march_request), march_fixture=True)['domains']
                ybs_row = ybs.evaluate(ybs_request)
            for domain in ('brr', 'hpml'):
                result = next(row for row in march_rows if row['domain'] == domain)
                if enabled:
                    self.assertEqual(result['reason'], 'native_trace_active')
                else:
                    self.assertEqual(result['state'], 'evaluated')
            if enabled:
                self.assertEqual(ybs_row['reason'], 'native_trace_active')
            else:
                self.assertEqual(ybs_row['state'], 'evaluated')
