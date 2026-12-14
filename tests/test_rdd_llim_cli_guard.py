"""Exact opt-in and trace guard for the bounded LLIM process."""
import ast
from collections import Counter
from pathlib import Path
import unittest

from scripts.check_rdd_coverage import digest
from test_llim_current_reader import CurrentLimitProcessTests

PATH = Path(__file__).resolve().parents[1] / 'compliance_mcp/llim/current_cli.py'
EXPECTED = {
    ('python_comparison', '549f2166bc988b6880a7ad4b9ad982abf064e1e60012e464167bf73d403562d8'): 1,
    ('python_literal', 'a1d0a2d584834d6f7daaac68c92656775912a3bcf11064d099d47c0107b0b3fb'): 1,
    ('python_literal', '2ae49f36a4b0af09e8d2c3f6b584429b166d897a9dcf2f1d12cf08ad6dbae78d'): 1,
}
GUARD = "sys.argv[1:] != ['--current-limit'] or os.environ.get('COMPLIANCE_RULE_TRACE')"


def verify(text):
    tree = ast.parse(text)
    counts = Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant): counts['python_literal', digest(node.value)] += 1
        if isinstance(node, ast.Compare): counts['python_comparison', digest(ast.dump(node, include_attributes=False))] += 1
    if any(counts[key] != count for key, count in EXPECTED.items()):
        raise ValueError('changed candidate')
    test = ast.dump(ast.parse(GUARD, mode='eval').body, include_attributes=False)
    guards = [node for node in ast.walk(tree) if isinstance(node, ast.If)
              and ast.dump(node.test, include_attributes=False) == test]
    if len(guards) != 1 or not guards[0].body or not isinstance(guards[0].body[0], ast.Raise):
        raise ValueError('guard moved or removed')


class LlimCliGuardProof(unittest.TestCase):
    def test_exact_guard_and_mutations(self):
        text = PATH.read_text()
        verify(text)
        for changed in (text.replace('--current-limit', '--other'),
                        text.replace('COMPLIANCE_RULE_TRACE', 'OTHER_TRACE'),
                        text.replace(' or os.environ.get(', ' and os.environ.get(')):
            with self.subTest(changed=changed), self.assertRaises(ValueError): verify(changed)

    def test_process_guard_and_success(self):
        fixture = CurrentLimitProcessTests()
        fixture.test_opt_in_source_window_and_privacy()
        fixture.test_missing_opt_in_and_trace_fail_closed()
