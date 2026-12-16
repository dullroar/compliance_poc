"""Native P-5 Young threshold: dated selection and changed-value behavior."""
import copy
import unittest
from unittest.mock import patch
from compliance_mcp.ybs import current
from tests import test_ybs_evaluator as fixtures

KEY = 'policy.native.ybs_young_max_age'


class YbsYoungSetting(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.YBSCurrentEvidenceTests()
        self.case = self.fixture.current_case()
        self.evidence = self.fixture.evidence()

    def test_changed_young_threshold_changes_native_result(self):
        baseline = self.fixture.evaluate(self.case, self.evidence)['decision']
        self.assertEqual(next(r for r in baseline['rule_results'] if r['rule_id'] == 'YBS-CASE-YOUNG-OBLIGORS')['outcome'], 'eligible')
        selected = current._selected
        def changed(settings, key, day):
            value = selected(settings, key, day)
            if key == KEY and value is not None:
                setting, row = copy.deepcopy(value)
                row['value'] = '34'
                return setting, row
            return value
        with patch.object(current, '_selected', side_effect=changed):
            result = self.fixture.evaluate(self.case, self.evidence)['decision']
        self.assertEqual(next(r for r in result['rule_results'] if r['rule_id'] == 'YBS-CASE-YOUNG-OBLIGORS')['outcome'], 'not_eligible')

    def test_missing_and_ambiguous_threshold_are_rejected(self):
        selected = current._selected
        for mode in ('missing', 'ambiguous'):
            def changed(settings, key, day):
                if key != KEY:
                    return selected(settings, key, day)
                if mode == 'missing':
                    return None
                copied = copy.deepcopy(settings)
                copied[key]['rows'].append(copy.deepcopy(copied[key]['rows'][0]))
                return selected(copied, key, day)
            with self.subTest(mode=mode), patch.object(current, '_selected', side_effect=changed):
                with self.assertRaises(current.EvaluatorValidationError):
                    self.fixture.evaluate(self.case, self.evidence)
