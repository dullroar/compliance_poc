"""Resolve the dated comparison decision from the installed offline release."""
import json
from datetime import date

from compliance_common.pack import REPO_ROOT
from compliance_common.suite_data import verify_release
from compliance_common.rdd_continuity import select_setting_with_continuity


def directory_agents():
    try:
        verify_release(REPO_ROOT)
        directory = json.loads((REPO_ROOT / "suite_data/contracts/directory.json").read_text())
        keys = [item["key"] for item in directory["domains"]]
        if len(keys) != 18 or len(set(keys)) != 18:
            return None
        return keys
    except (TypeError, ValueError, KeyError, OSError):
        return None


def comparison_policy_active(value):
    try:
        selected_date = date.fromisoformat(value)
        verify_release(REPO_ROOT)
        registry = json.loads((REPO_ROOT / "suite_data/config/lending.json").read_text())
        expected = {
            "lender.d20.comparison_identity": "match request and subject",
            "lender.d20.comparison_measure_event_version": "match semantic measure evidence version and event",
            "lender.d20.distinct_states": "hold policy unknown not-run and stage distinct",
            "lender.d20.no_unresolved_pass": "true",
            "lender.d20.auditor_independent": "auditor separate from regulatory vote",
        }
        settings = {s["key"]: s for s in registry["settings"] if s["key"] in expected}
        for key, expected_value in expected.items():
            setting = settings[key]
            rows = [r for r in setting["rows"] if date.fromisoformat(r["start"]) <= selected_date
                    and (r["end"] == "ongoing" or selected_date < date.fromisoformat(r["end"]))]
            if len(rows) != 1 or rows[0]["status"] != "known" or rows[0].get("value") != expected_value:
                return False
        labels = select_setting_with_continuity(REPO_ROOT, "lender.d20.ybs_labels", selected_date.isoformat())
        return bool(labels and labels["value"] == "classified or outside all three; no credit eligibility implication")
    except (TypeError, ValueError, KeyError, OSError):
        return False
