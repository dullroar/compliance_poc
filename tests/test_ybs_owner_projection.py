"""Repeated native owner rules retain their exact scope and one safe wire result."""

import copy
import unittest

from compliance_common import review_views, review_wire
from compliance_mcp.ybs.wire import project_person_rules

PERSON = "YBS-PERSON-BEGINNING-EXPERIENCE"
ENTITY = "YBS-ENTITY-BEGINNING-ATTRIBUTION"


def decision(second):
    people = [
        {"subject_id": "ref-one", "subject_type": "person"},
        {"subject_id": "ref-two", "subject_type": "person"},
    ]
    for subject, outcome in zip(people, ("eligible", second)):
        subject["rule_results"] = [
            {"rule_id": PERSON, "outcome": outcome, "basis": "institution_policy",
             "message": "The dated experience acts were inspected."}
        ]
    entity = {"rule_id": ENTITY, "outcome": "eligible", "basis": "institution_policy"}
    rules = [row for subject in people for row in subject["rule_results"]]
    return {
        "evaluator": {"name": "ybs", "version": "test"},
        "rule_pack": {"id": "ybs", "version": "test"},
        "decision_id": "a" * 64,
        "compliance_result": "Compliant",
        "rule_results": [*rules, entity],
        "subject_results": people,
    }


class MultiOwnerProjectionTests(unittest.TestCase):
    def test_same_and_different_outcomes_keep_the_native_record_and_visible_hold(self):
        lock = review_wire.verify_release(review_wire.ROOT)
        catalog = review_wire._catalog(lock)
        for second, result in (("eligible", "eligible"), ("not_eligible", "review_required")):
            with self.subTest(second=second):
                original = decision(second)
                before = copy.deepcopy(original)
                view = review_views._native_projection("ybs", original, catalog)
                self.assertEqual(original, before)
                self.assertEqual(view["rules"], [
                    {"rule_id": PERSON, "outcome": result},
                    {"rule_id": ENTITY, "outcome": "eligible"},
                ])
                self.assertEqual(view["state"], "satisfied" if second == "eligible" else "review_required")

    def test_nonperson_mismatch_duplicate_subject_and_unscoped_top_rule_still_fail(self):
        for mode in ("duplicate_subject", "entity_type", "missing_subject_rule", "duplicate_entity_rule"):
            with self.subTest(mode=mode):
                original = decision("eligible")
                if mode == "duplicate_subject":
                    original["subject_results"][1]["subject_id"] = "ref-one"
                elif mode == "entity_type":
                    original["subject_results"][1]["subject_type"] = "entity"
                elif mode == "missing_subject_rule":
                    original["subject_results"][1]["rule_results"].clear()
                else:
                    original["rule_results"].append(copy.deepcopy(original["rule_results"][-1]))
                with self.assertRaises(review_wire.ContractError):
                    project_person_rules(original)
