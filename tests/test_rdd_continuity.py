import unittest
from pathlib import Path
from compliance_common.rdd_continuity import select_setting_with_continuity

ROOT = Path(__file__).resolve().parents[1]


class ContinuityTest(unittest.TestCase):
    def test_bounded_policy_and_foundation_precedence(self):
        march = select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-05-03')
        self.assertEqual(march['value'], '200000000.00')
        self.assertEqual(march['source'], 'continuity')
        self.assertIsNone(select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-08-01'))
        feb = select_setting_with_continuity(ROOT, 'policy.native.lending_limit_base', '2027-03-03')
        self.assertEqual(feb['source'], 'foundation')
