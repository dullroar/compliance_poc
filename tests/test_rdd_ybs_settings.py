"""Independent mutation checks for selected YBS P-5 registry inputs."""
import copy
import unittest
from unittest.mock import patch

from compliance_mcp.ybs import current
from tests import test_ybs_evaluator as fixtures


class YbsSettingTests(unittest.TestCase):
    def test_selected_p5_changes_beginning_and_small_results(self):
        fixture = fixtures.YBSCurrentEvidenceTests()
        case, evidence = fixture.current_case(), fixture.evidence()
        baseline = fixture.evaluate(case, evidence)
        self.assertEqual(baseline["decision"]["final_classification"], "Young + Beginning + Small")
        original = current._selected
        for key, value, rule_id in (
            ("policy.native.ybs_beginning_max_years", "6", "YBS-CASE-BEGINNING-OBLIGORS"),
            ("policy.native.ybs_small_max_income", "100000", "YBS-CASE-SMALL-OBLIGORS"),
        ):
            def changed(settings, selected_key, day):
                selected = original(settings, selected_key, day)
                if selected_key != key or selected is None:
                    return selected
                setting, row = copy.deepcopy(selected)
                row["value"] = value
                return setting, row
            with self.subTest(key=key), patch.object(current, "_selected", side_effect=changed):
                decision = fixture.evaluate(case, evidence)["decision"]
            entry = next(r for r in decision["rule_results"] if r["rule_id"] == rule_id)
            self.assertEqual(entry["outcome"], "not_eligible")
