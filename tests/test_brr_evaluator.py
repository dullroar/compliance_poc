"""Tests of the BRR evaluator against specs/regimes/brr.md: one test for each outcome of each requirement."""
import json
import hashlib
import shutil
import tempfile
import unittest
from datetime import date, timedelta
from unittest.mock import patch
from pathlib import Path

from compliance_common.pack import EvaluatorValidationError
from compliance_common import suite_data
from compliance_common.templates.examiner import not_recorded, render
from compliance_mcp.brr import evaluate_brr, validate_brr_decision_record, validate_brr_rule_pack
from compliance_mcp.brr.adapter import TOOL, tool_arguments
from compliance_mcp.brr.server import server
from compliance_mcp.brr.current import evaluate_brr_current, release_settings
from evaluator_contract import contract_tests, outcomes

SAT, NOT, UNABLE, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES, REVIEW = "applies", "review_required"
DROP = object()  # A change to this value removes the fact.
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "regimes" / "brr.json"
FORM = ("clear_and_conspicuous", "in_writing", "easy_to_read", "keepable", "not_combined_with_unrelated")
CRC_IDS = ("BRR-CRC-MEMBERS", "BRR-CRC-MEETING-NOTICE", "BRR-CRC-APPEARANCE", "BRR-CRC-COPIES", "BRR-CRC-EVALUATION",
           "BRR-CRC-CONSIDERATION", "BRR-CRC-DECISION", "BRR-CRC-RECORD")


def merge(base, changes):
    """Change a case. A dict value changes the named keys of that part only."""
    value = dict(base)
    for key, change in changes.items():
        if change is DROP:
            value.pop(key, None)
        elif isinstance(change, dict) and isinstance(value.get(key), dict):
            value[key] = merge(value[key], change)
        else:
            value[key] = change
    return value


def case(**changes):
    """A new loan that closed, with each duty met and no waiver and no review."""
    disclosure = {name: True for name in FORM}
    disclosure.update(
        provided=True, date="2026-03-01", recipients=["a"], states_interest_rate=True, states_effective_interest_rate=True,
        states_stock_amount=True, states_origination_charges=True, stock_risk_statement="complete",
        loan_options_explained=True, adjustment_circumstances=True, adjustment_limits=True, adjustment_frequency=True,
        adjustment_amount_or_frequency_limitations=True, adjustment_factors=True, index_information_source=True,
        index_notice_timing=True)
    base = dict(
        case_id="brr-1", application_date="2026-02-01", review_date="2026-06-01", lender_kind="system_institution",
        borrower_farmer_rancher_or_aquatic=True, subject_to_tila=False, decision="approved", decision_date="2026-02-20",
        requested_amount=100000, approved_amount=100000, loan_closed=True, closing_date="2026-03-05",
        existing_borrower=False, borrower_count=2, recipient_designation={"in_writing_by_all_borrowers": False},
        primarily_liable_borrowers=["a"], stock_purchase_required=True, origination_charges_exist=True,
        rate_can_change=True, tied_to_external_index=True, eir_disclosure=disclosure,
        eir_calculation={"method": "discounted_cash_flow", "includes_principal_and_interest": True,
                         "includes_stock_cost": True, "includes_origination_charges": True},
        more_than_one_rate_offered=True,
        rate_review_notice={"provided": True, "date": "2026-03-05", "in_writing": True, "clear_and_conspicuous": True,
                            "easy_to_read": True, "keepable": True, "recipients": ["a"]},
        waiver_obtained=False, electronic_delivery_used=True, electronic_delivery_agreed=True, primary_applicants=["a", "b"],
        decision_notice={"sent": True, "date": "2026-02-20", "in_writing": True, "recipients": ["a", "b"]})
    return merge(base, changes)


def denied(**changes):
    """A refused application with a full notice and a review that met each duty."""
    base = case(
        decision="denied", approved_amount=DROP, loan_closed=False, closing_date=DROP, review_requested=True,
        decision_notice={"reasons": "specific", "states_review_right": True, "states_written_request_period": True,
                         "review_request_days": 30, "explains_process": True, "explains_collateral_review": True,
                         "names_contact": True, "explains_right_to_appear": True},
        crc={"farmer_elected_board_member_served": True, "loan_officer_served": False, "meeting_date": "2026-04-01",
             "applicant_informed": True, "applicant_informed_date": "2026-03-17", "appearance_refused": False,
             "representative_refused": False, "evaluation_used_by_lender": True, "evaluation_copy_requested": True,
             "evaluation_copy_refused": False, "evaluation_copy_provided": True, "collateral_evaluation_requested": True,
             "evaluation_request_date": "2026-03-10", "evaluator_list_date": "2026-04-09", "evaluator_count": 3,
             "part_614_subpart_f_copy_provided": True, "evaluation_delivered": True,
             "evaluation_delivery_date": "2026-04-20", "evaluation_conforms": True, "committee_considered_evaluation": True,
             "decision_date": "2026-05-01", "notice_sent": True,
             "notice_date": "2026-05-01", "notice_in_writing": True, "notice_has_reasons": True, "request_in_file": True,
             "minutes_in_file": True, "disposition_in_file": True})
    return merge(base, changes)


def syndication(**changes):
    value = {"with_non_system_lenders": True, "each_lender_direct_contract": True,
             "created_to_avoid_borrower_rights": False, "act_otherwise_requires_borrower_rights": False}
    value.update(changes)
    return value


def waiver(**changes):
    value = {"rights_waived": ["credit_review"], "relies_on_loan_sale": False, "voluntary": True, "in_writing": True,
             "clearly_explains_rights": True, "states_legal_counsel": True}
    return merge(value, changes)


def sale(**changes):
    """A waiver of the three rights in connection with a loan sale that met each condition of 12 CFR 617.7015(c)."""
    value = waiver(relies_on_loan_sale=True, signed_consent_states_waiver=True, loan_conditioned_on_consent=False,
                   sale_disclosure={"in_writing_before_consent": True, "describes_rights_waived": True,
                                    "states_term_changes_if_not_sold": True, "states_waiver_not_effective_unless_sold": True,
                                    "states_rights_return_on_repurchase": True})
    return merge(value, changes)


def designated(**changes):
    """A loan that was made in part, designated for sale when it was made, with a review of the adverse decision."""
    base = {"decision": "approved", "requested_amount": 100000, "approved_amount": 50000, "loan_closed": True,
            "closing_date": "2026-03-05", "secondary_market": {"designated_when_made": True, "designation_date": "2026-03-05"}}
    return denied(**merge(base, changes))


def existing(**changes):
    value = {"advance_under_future_advance_contract": False, "new_note": True, "new_note_date": "2026-03-02",
             "new_stock_purchase": False, "added_origination_charge": False}
    value.update(changes)
    return value


class BRRTests(unittest.TestCase):
    def test_current_designation_snapshot_and_unresolved_edges(self):
        review = date(2026, 12, 10)
        def current(elapsed, **market):
            designation = (review - timedelta(days=elapsed)).isoformat()
            return designated(review_date=review.isoformat(), closing_date=designation,
                              secondary_market={"designation_date": designation, "sold": False, **market})
        def effect(value):
            return evaluate_brr_current(value, {})["designation"]
        self.assertEqual(effect(current(30))["reason"], "within_designation_period")
        self.assertEqual(effect(current(181))["reason"], "after_designation_period")
        self.assertEqual(effect(current(179))["reason"], "within_designation_period")
        self.assertEqual(effect(current(180))["reason"], "after_designation_period")
        self.assertEqual(effect(current(181, sold=True, sale_date="2026-12-10"))["reason"], "actual_sale")
        for value in (
                current(30, sold=DROP), current(30, sold=True),
                current(30, sold=False, sale_date="2026-12-01"),
                current(30, sold=True, sale_date="2026-12-11"),
                current(30, designation_date="2026-10-01"),
                current(30, designated_when_made=DROP),
                merge(current(30), {"loan_closed": DROP}),
                merge(current(30), {"loan_closed": False}),
                merge(current(30), {"closing_date": DROP}),
        ):
            self.assertEqual(effect(value)["effect"], UNABLE)
        self.assertEqual(effect(merge(current(30), {"review_date": "2026-12-11"}))["reason"], "within_designation_period")
        self.assertEqual(effect(current(30))["row"], "brr-secondary-market-designation-snapshot")

    def test_current_designation_rejects_post_verify_mutation(self):
        from compliance_mcp.brr import current
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(current.ROOT / "suite_data", root / "suite_data")
            shutil.copyfile(current.ROOT / "suite.lock.json", root / "suite.lock.json")
            real_verify = suite_data.verify_release
            for name in ("projections/compliance.json", "config/lending.json"):
                path = root / "suite_data" / name
                original = path.read_bytes()
                def mutate_after_verify(selected):
                    lock = real_verify(selected)
                    path.write_bytes(original + b" ")
                    return lock
                try:
                    with self.subTest(name=name), patch.object(current, "ROOT", root), patch.object(current, "verify_release", side_effect=mutate_after_verify):
                        with self.assertRaisesRegex(ValueError, "release entry changed"):
                            current.release_settings()
                finally:
                    path.write_bytes(original)

    def test_current_designation_changed_value_uses_verified_projection(self):
        from compliance_mcp.brr import current
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(current.ROOT / "suite_data", root / "suite_data")
            shutil.copyfile(current.ROOT / "suite.lock.json", root / "suite.lock.json")
            (root / "docs").mkdir()
            shutil.copyfile(current.ROOT / "docs/rdd-continuity-decisions.json", root / "docs/rdd-continuity-decisions.json")
            payload = root / "suite_data"
            for name in ("config/lending.json", "projections/compliance.json"):
                path = payload / name
                data = json.loads(path.read_bytes())
                item = next(x for x in data["settings"] if x["key"] == current.DESIGNATION_KEY)
                item["rows"][0]["value"] = "100"
                path.write_bytes(suite_data._canonical(data))
            manifest_path = payload / "manifest.json"
            manifest = json.loads(manifest_path.read_bytes())
            for entry in manifest["core"]["files"]:
                if entry["path"] in ("config/lending.json", "projections/compliance.json"):
                    raw = (payload / entry["path"]).read_bytes()
                    entry.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            manifest["bundle_id"] = hashlib.sha256(suite_data._canonical(manifest["core"])).hexdigest()
            raw = suite_data._canonical(manifest)
            manifest_path.write_bytes(raw)
            lock_path = root / "suite.lock.json"
            lock = json.loads(lock_path.read_bytes())
            lock.update(bundle_id=manifest["bundle_id"], manifest_sha256=hashlib.sha256(raw).hexdigest())
            lock_path.write_bytes(suite_data._canonical(lock))
            suite_data.verify_release(root)
            loan = designated(review_date="2026-12-10", closing_date="2026-08-12",
                              secondary_market={"designation_date": "2026-08-12", "sold": False})
            self.assertEqual(evaluate_brr_current(loan, {})["designation"]["reason"], "within_designation_period")
            with patch.object(current, "ROOT", root):
                changed = evaluate_brr_current(loan, {})["designation"]
            self.assertEqual(changed["reason"], "after_designation_period")
    def test_current_formal_and_courtesy_are_separate(self):
        current = case(application_date="2027-03-05", decision_date="2027-03-20", closing_date="2027-03-25",
                       review_date="2027-04-05", borrower_count=1,
                       decision_notice={"date": "2027-03-20"},
                       rate_review_notice={"date": "2027-03-25", "recipients": ["a"]})
        evidence = {"complete_date": "2027-03-05", "borrowers": ["a"],
                    "formal_receipts": [{"borrower": "a", "date": "2027-03-25"}],
                    "courtesy_receipts": [{"borrower": "a", "date": "2027-03-25", "in_writing": True}]}
        found = evaluate_brr_current(current, evidence)
        self.assertEqual(found["formal_rate_review"], SAT)
        self.assertEqual(found["policy"]["rate_review_courtesy"], "met")
        self.assertEqual(found["policy"]["decision_target"], "met")
        self.assertEqual(found["policy"]["outer_control"], "met")
        self.assertEqual(found["policy"]["decision_dispatch"], "met")
        self.assertEqual(evaluate_brr_current(merge(current, {"subject_to_tila": True}), evidence)["formal_rate_review"], NA)
        self.assertEqual(evaluate_brr_current(merge(current, {"subject_to_tila": DROP}), evidence)["formal_rate_review"], UNABLE)
        self.assertEqual(evaluate_brr_current(current, merge(evidence, {"formal_receipts": []}))["formal_rate_review"], UNABLE)
        nobody = merge(current, {"rate_review_notice": {"recipients": []}})
        self.assertEqual(evaluate_brr_current(nobody, merge(evidence, {"formal_receipts": []}))["formal_rate_review"], NOT)
        late_receipt = [{"borrower": "a", "date": "2027-03-26"}]
        self.assertEqual(evaluate_brr_current(current, merge(evidence, {"formal_receipts": late_receipt}))["formal_rate_review"], NOT)
        self.assertEqual(evaluate_brr_current(current, merge(evidence, {"courtesy_receipts": []}))["policy"]["rate_review_courtesy"], "exception")
        self.assertEqual(evaluate_brr_current(current, merge(evidence, {"courtesy_receipts": DROP}))["policy"]["rate_review_courtesy"], UNABLE)

        joint = merge(current, {"borrower_count": 2})
        joint_evidence = merge(evidence, {"borrowers": ["a", "b"]})
        self.assertEqual(evaluate_brr_current(joint, joint_evidence)["formal_rate_review"], SAT)
        self.assertEqual(evaluate_brr_current(joint, joint_evidence)["policy"]["rate_review_courtesy"], "exception")
        conflict = [{"borrower": "a", "date": "2027-03-24"}]
        self.assertEqual(evaluate_brr_current(current, merge(evidence, {"formal_receipts": conflict}))["formal_rate_review"], UNABLE)

    def test_current_policy_changes_use_release_value(self):
        current = case(application_date="2027-03-05", decision_date="2027-03-21", closing_date="2027-03-25",
                       review_date="2027-04-05", decision_notice={"date": "2027-03-22"},
                       rate_review_notice={"date": "2027-03-25"})
        evidence = {"complete_date": "2027-03-05"}
        lock, settings = release_settings()
        with patch("compliance_mcp.brr.current.release_settings", return_value=(lock, settings)):
            found = evaluate_brr_current(current, evidence)["policy"]
            self.assertEqual((found["decision_target"], found["outer_control"], found["decision_dispatch"]),
                             ("exception", "met", "exception"))
            settings["lender.d01.decision_target_days"]["rows"][0]["value"] = "16"
            self.assertEqual(evaluate_brr_current(current, evidence)["policy"]["decision_target"], "met")
            settings["lender.d01.outer_control_days"]["rows"][0]["value"] = "15"
            self.assertEqual(evaluate_brr_current(current, evidence)["policy"]["outer_control"], "exception")
        self.assertEqual(evaluate_brr_current(current, {"complete_date": "2027-03-22"})["policy"]["decision_target"], UNABLE)

    def test_current_release_verification_is_required(self):
        with patch("compliance_mcp.brr.current.verify_release", side_effect=ValueError("release drift")):
            with self.assertRaisesRegex(ValueError, "release drift"):
                evaluate_brr_current(case(), {})

    def test_current_outer_control_and_actual_committee_event(self):
        current = denied(application_date="2027-03-05", decision_date="2027-04-04", review_date="2027-05-10",
                         decision_notice={"date": "2027-04-04"}, crc={"meeting_date": "2027-04-05",
                         "decision_date": "2027-04-30", "notice_date": "2027-05-01"})
        evidence = {"complete_date": "2027-03-05"}
        found = evaluate_brr_current(current, evidence)["policy"]
        self.assertEqual((found["outer_control"], found["committee_dispatch"]), ("met", "exception"))
        late = merge(current, {"decision_date": "2027-04-05", "decision_notice": {"date": "2027-04-05"}})
        self.assertEqual(evaluate_brr_current(late, evidence)["policy"]["outer_control"], "exception")
        future = merge(current, {"crc": {"meeting_date": "2027-05-11"}})
        self.assertEqual(evaluate_brr_current(future, evidence)["policy"]["committee_dispatch"], UNABLE)

    def check(self, rule_id, rows, build=case):
        for changes, expected in rows:
            with self.subTest(rule=rule_id, changes=changes):
                self.assertEqual(outcomes(evaluate_brr(build(**changes))).get(rule_id), expected)

    def test_good_cases_are_compliant(self):
        for value in (case(), denied()):
            record = evaluate_brr(value)
            self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Compliant"))
            self.assertEqual(record["missing_facts"], [])
            self.assertTrue(record["authorities"])

    def test_empty_file_is_never_compliance(self):
        record = evaluate_brr({"application_date": "2026-02-01", "review_date": "2026-06-01"})
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertTrue(record["missing_facts"])
        self.assertNotIn(SAT, outcomes(record).values())

    def test_a_covered_loan_with_no_other_fact_has_no_pass(self):
        record = evaluate_brr({"application_date": "2026-02-01", "review_date": "2026-06-01",
                               "lender_kind": "system_institution", "borrower_farmer_rancher_or_aquatic": True})
        self.assertEqual(record["compliance_result"], "Potential Issue")
        self.assertNotIn(SAT, outcomes(record).values())

    def test_coverage(self):
        ofi = "other_financing_institution"
        self.check("BRR-COVERAGE", [
            ({}, APPLIES),
            ({"lender_kind": ofi, "discounted_or_pledged_under_1_7_b_1": True}, APPLIES),
            ({"lender_kind": ofi, "discounted_or_pledged_under_1_7_b_1": False}, NA),
            ({"lender_kind": "bank_for_cooperatives"}, NA),
            ({"lender_kind": "not_qualified_lender"}, NA),
            ({"borrower_farmer_rancher_or_aquatic": False, "lender_kind": DROP}, NA),
            ({"lender_kind": ofi}, UNABLE),
            ({"borrower_farmer_rancher_or_aquatic": DROP}, UNABLE),
        ])
        record = evaluate_brr(case(lender_kind="bank_for_cooperatives"))
        self.assertEqual((record["compliance_result"], list(outcomes(record))), ("Not Applicable", ["BRR-COVERAGE"]))
        record = evaluate_brr(case(lender_kind=DROP))
        self.assertEqual(record["final_classification"], "Unable To Determine")
        self.assertIn("BRR-EIR-TIMING", outcomes(record))

    def test_eir_coverage(self):
        self.check("BRR-EIR-COVERAGE", [({}, APPLIES), ({"subject_to_tila": True}, NA), ({"subject_to_tila": DROP}, UNABLE)])
        self.assertNotIn("BRR-EIR-TIMING", outcomes(evaluate_brr(case(subject_to_tila=True))))
        self.assertIn("BRR-EIR-TIMING", outcomes(evaluate_brr(case(subject_to_tila=DROP))))
        self.assertNotIn("BRR-EIR-TIMING", outcomes(evaluate_brr(denied())))

    def test_eir_timing(self):
        advance = existing(advance_under_future_advance_contract=True, new_note=False)
        old = {"existing_borrower": True}
        self.check("BRR-EIR-TIMING", [
            ({}, SAT),
            ({"eir_disclosure": {"date": "2026-03-05"}}, SAT),
            ({"eir_disclosure": {"date": "2026-03-06"}}, NOT),
            ({"eir_disclosure": {"in_writing": False}}, NOT),
            ({"eir_disclosure": {"provided": False}}, NOT),
            ({"eir_disclosure": {"date": DROP}}, UNABLE),
            ({"closing_date": DROP}, UNABLE),
            ({"existing_borrower": DROP}, UNABLE),
            ({**old, "transaction": existing()}, SAT),
            ({**old, "transaction": existing(new_note_date="2026-02-28")}, NOT),
            ({**old, "transaction": existing(new_stock_purchase=True, new_stock_purchase_date="2026-02-27")}, NOT),
            ({**old, "transaction": existing(added_origination_charge=True)}, UNABLE),
            ({**old, "transaction": existing(new_note=False)}, SAT),
            # Probe P13: closing 2026-03-05, new note 2026-03-10, disclosure 2026-03-08.
            ({**old, "transaction": existing(new_note_date="2026-03-10"), "eir_disclosure": {"date": "2026-03-08"}}, NOT),
            ({**old, "transaction": existing(new_note_date="2026-03-10"), "eir_disclosure": {"date": "2026-03-05"}}, SAT),
            # A closed loan with an event date and no closing date: the closing date can be earlier.
            ({**old, "transaction": existing(new_note_date="2026-03-10"), "closing_date": DROP}, UNABLE),
            ({**old, "transaction": existing(new_note_date="2026-02-28"), "closing_date": DROP}, NOT),
            ({**old, "transaction": advance}, NA),
            ({**old, "transaction": DROP}, UNABLE),
        ])
        found = outcomes(evaluate_brr(case(existing_borrower=True, transaction=advance)))
        self.assertEqual([i for i in found if i.startswith("BRR-EIR-")], ["BRR-EIR-COVERAGE", "BRR-EIR-TIMING"])

    def test_closed_with_no_disclosure(self):
        found = outcomes(evaluate_brr(case(eir_disclosure={"provided": False})))
        for name in ("TIMING", "RECIPIENT", "FORM", "CONTENT", "STOCK-RISK", "LOAN-OPTIONS", "ADJUSTABLE"):
            self.assertEqual(found[f"BRR-EIR-{name}"], NOT, name)

    def test_closed_with_no_disclosure_and_an_unrecorded_fact(self):
        # Probe P8: the facts that decide whether the rule applies are not recorded.
        found = outcomes(evaluate_brr(case(eir_disclosure={"provided": False}, borrower_count=DROP, rate_can_change=DROP,
                                           stock_purchase_required=DROP)))
        for name in ("RECIPIENT", "STOCK-RISK", "ADJUSTABLE"):
            self.assertEqual(found[f"BRR-EIR-{name}"], UNABLE, name)
        for name in ("TIMING", "FORM", "CONTENT", "LOAN-OPTIONS"):
            self.assertEqual(found[f"BRR-EIR-{name}"], NOT, name)
        # Probe P18: an unrecorded rate type with an item recorded as absent.
        self.check("BRR-EIR-ADJUSTABLE", [({"rate_can_change": DROP, "eir_disclosure": {"adjustment_limits": False}}, UNABLE)])
        self.check("BRR-EIR-STOCK-RISK", [
            ({"stock_purchase_required": DROP, "eir_disclosure": {"stock_risk_statement": "absent"}}, UNABLE)])

    def test_approved_loan_recorded_as_not_closed(self):
        # Probe P9: the loan is approved, the case records it as not closed and the disclosure as not provided.
        found = outcomes(evaluate_brr(case(loan_closed=False, closing_date=DROP, eir_disclosure={"provided": False})))
        self.assertEqual(found["BRR-EIR-TIMING"], UNABLE)
        self.assertNotIn(NOT, [v for k, v in found.items() if k.startswith("BRR-EIR-")])

    def test_pending_application_has_no_failure(self):
        # Probe P6: no decision and no notice sent.
        record = evaluate_brr(case(decision=DROP, decision_date=DROP, loan_closed=False, closing_date=DROP,
                                   decision_notice={"sent": False, "date": DROP, "in_writing": DROP, "recipients": DROP}))
        found = outcomes(record)
        for name in ("BRR-DECISION-NOTICE", "BRR-DECISION-RECIPIENT", "BRR-ADVERSE-REASONS", "BRR-ADVERSE-REVIEW-RIGHT",
                     "BRR-ADVERSE-REVIEW-PROCESS"):
            self.assertEqual(found[name], UNABLE, name)
        self.assertNotIn(NOT, found.values())

    def test_eir_recipient(self):
        named = {"in_writing_by_all_borrowers": True, "person": "b"}
        self.check("BRR-EIR-RECIPIENT", [
            ({}, SAT),
            ({"borrower_count": 1}, NA),
            ({"recipient_designation": named, "eir_disclosure": {"recipients": ["b"]}}, SAT),
            ({"recipient_designation": named}, NOT),
            ({"eir_disclosure": {"recipients": ["c"]}}, NOT),
            ({"borrower_count": DROP}, UNABLE),
            ({"eir_disclosure": {"recipients": DROP}}, UNABLE),
            ({"recipient_designation": DROP}, UNABLE),
        ])

    def test_eir_form(self):
        self.check("BRR-EIR-FORM", [
            ({}, SAT), ({"eir_disclosure": {"keepable": False}}, NOT), ({"eir_disclosure": {"easy_to_read": DROP}}, UNABLE)])

    def test_eir_content(self):
        self.check("BRR-EIR-CONTENT", [
            ({}, SAT),
            ({"stock_purchase_required": False, "eir_disclosure": {"states_stock_amount": DROP}}, SAT),
            ({"eir_disclosure": {"states_effective_interest_rate": False}}, NOT),
            ({"eir_disclosure": {"states_interest_rate": DROP}}, UNABLE),
        ])

    def test_eir_stock_risk(self):
        self.check("BRR-EIR-STOCK-RISK", [
            ({}, SAT),
            ({"stock_purchase_required": False, "borrower_holds_stock": False}, NA),
            # Probe P10: no new purchase, an absent statement and a borrower who holds stock.
            ({"stock_purchase_required": False, "borrower_holds_stock": True,
              "eir_disclosure": {"stock_risk_statement": "absent"}}, NOT),
            ({"stock_purchase_required": False, "borrower_holds_stock": True}, SAT),
            ({"stock_purchase_required": False, "eir_disclosure": {"stock_risk_statement": "absent"}}, UNABLE),
            ({"stock_purchase_required": False}, UNABLE),
            ({"stock_purchase_required": DROP, "borrower_holds_stock": True,
              "eir_disclosure": {"stock_risk_statement": "absent"}}, NOT),
            ({"eir_disclosure": {"stock_risk_statement": "incomplete"}}, NOT),
            ({"eir_disclosure": {"stock_risk_statement": "absent"}}, NOT),
            ({"eir_disclosure": {"stock_risk_statement": DROP}}, UNABLE),
            ({"stock_purchase_required": DROP}, UNABLE),
        ])

    def test_eir_loan_options(self):
        self.check("BRR-EIR-LOAN-OPTIONS", [
            ({}, SAT), ({"eir_disclosure": {"loan_options_explained": False}}, NOT),
            ({"eir_disclosure": {"loan_options_explained": DROP}}, UNABLE)])

    def test_eir_adjustable(self):
        self.check("BRR-EIR-ADJUSTABLE", [
            ({}, SAT),
            ({"rate_can_change": False}, NA),
            ({"tied_to_external_index": False, "eir_disclosure": {"index_notice_timing": False}}, SAT),
            ({"eir_disclosure": {"index_notice_timing": False}}, NOT),
            ({"eir_disclosure": {"adjustment_limits": False}}, NOT),
            ({"rate_can_change": DROP}, UNABLE),
            ({"tied_to_external_index": DROP}, UNABLE),
            ({"eir_disclosure": {"adjustment_factors": DROP}}, UNABLE),
        ])

    def test_eir_calculation(self):
        later = {"existing_borrower": True, "transaction": existing()}
        left_out = {"eir_calculation": {"includes_stock_cost": False}}
        self.check("BRR-EIR-CALCULATION", [
            ({}, SAT),
            ({**later, **left_out}, SAT),
            (left_out, NOT),
            ({"eir_calculation": {"method": "other"}}, NOT),
            ({"origination_charges_exist": False, "eir_calculation": {"includes_origination_charges": DROP}}, SAT),
            ({"eir_calculation": {"method": DROP}}, UNABLE),
            ({"eir_calculation": {"includes_principal_and_interest": DROP}}, UNABLE),
        ])

    def test_rate_review_notice(self):
        self.check("BRR-RATE-REVIEW-NOTICE", [
            ({}, SAT),
            # Probe P11: a loan subject to the Truth in Lending Act has no notice duty (12 CFR 617.7100(a)).
            ({"subject_to_tila": True}, NA),
            ({"subject_to_tila": True, "rate_review_notice": DROP}, NA),
            ({"subject_to_tila": DROP}, SAT),
            ({"more_than_one_rate_offered": False}, NA),
            ({"rate_review_notice": {"date": "2026-03-06"}}, NOT),
            ({"rate_review_notice": {"provided": False}}, NOT),
            ({"more_than_one_rate_offered": DROP}, UNABLE),
            ({"rate_review_notice": DROP}, UNABLE),
            ({"closing_date": DROP}, UNABLE),
            # The written form (BRR-F03; probes P3 and P3b).
            ({"rate_review_notice": {"in_writing": False}}, NOT),
            ({"rate_review_notice": {"clear_and_conspicuous": False}}, NOT),
            ({"rate_review_notice": {"easy_to_read": False}}, NOT),
            ({"rate_review_notice": {"keepable": False}}, NOT),
            ({"rate_review_notice": {"keepable": False, "easy_to_read": DROP}}, NOT),
            ({"rate_review_notice": {"keepable": DROP}}, UNABLE),
            ({"rate_review_notice": {"in_writing": DROP, "clear_and_conspicuous": DROP}}, UNABLE),
        ])

    def test_rate_review_notice_recipients(self):
        # BRR-F08 item 2, probe P21: one notice for one loan with more than one borrower.
        named = {"in_writing_by_all_borrowers": True, "person": "b"}
        notice = lambda *people: {"rate_review_notice": {"recipients": list(people)}}
        self.check("BRR-RATE-REVIEW-NOTICE", [
            ({}, SAT),  # No designation: the primarily liable borrower "a" got the notice.
            ({"recipient_designation": named, **notice("b")}, SAT),
            ({"recipient_designation": named, **notice("a", "b")}, SAT),
            ({"recipient_designation": named, **notice("a")}, NOT),
            ({**notice("b")}, NOT),
            ({**notice("c")}, NOT),
            ({"borrower_count": 1, **notice("c")}, SAT),
            ({"borrower_count": 1, "rate_review_notice": {"recipients": DROP}}, SAT),
            ({"rate_review_notice": {"recipients": DROP}}, UNABLE),
            ({"borrower_count": DROP}, UNABLE),
            ({"borrower_count": DROP, **notice("c")}, UNABLE),
            ({"recipient_designation": DROP}, UNABLE),
            ({"recipient_designation": {"in_writing_by_all_borrowers": True, "person": DROP}}, UNABLE),
            ({"primarily_liable_borrowers": DROP}, UNABLE),
            # A failure of another fact wins over an unrecorded recipient.
            ({"rate_review_notice": {"recipients": DROP, "keepable": False}}, NOT),
        ])

    def test_waiver_permitted(self):
        obtained = {"waiver_obtained": True, "waiver": waiver(), "syndication": {"with_non_system_lenders": False},
                    "sba_guaranteed": False}
        every = {"waiver": waiver(rights_waived=["other"])}
        self.check("BRR-WAIVER-PERMITTED", [
            ({}, NA),
            ({**obtained, **every, "syndication": syndication()}, SAT),
            ({**obtained, "sba_guaranteed": True}, SAT),
            ({**obtained, "waiver": sale()}, SAT),
            # The loan sale path is closed by a recorded fact.
            ({**obtained, "waiver": sale(loan_conditioned_on_consent=True)}, NOT),
            ({**obtained, "waiver": sale(signed_consent_states_waiver=False)}, NOT),
            ({**obtained, "waiver": sale(sale_disclosure={"states_rights_return_on_repurchase": False})}, NOT),
            ({**obtained, "waiver": sale(sale_disclosure={"in_writing_before_consent": False})}, NOT),
            ({**obtained, "waiver": sale(rights_waived=["other"])}, NOT),
            # The path is open while a fact is not recorded.
            ({**obtained, "waiver": sale(loan_conditioned_on_consent=DROP)}, UNABLE),
            ({**obtained, "waiver": sale(signed_consent_states_waiver=DROP)}, UNABLE),
            ({**obtained, "waiver": sale(sale_disclosure=DROP)}, UNABLE),
            # A met path wins over a closed path, and a closed loan sale path does not close the SBA path.
            ({**obtained, "sba_guaranteed": True, "waiver": sale(loan_conditioned_on_consent=True)}, SAT),
            (obtained, NOT),
            ({**obtained, **every, "sba_guaranteed": True}, NOT),
            ({**obtained, **every, "syndication": syndication(created_to_avoid_borrower_rights=True)}, NOT),
            ({"waiver_obtained": DROP}, UNABLE),
            ({**obtained, "sba_guaranteed": DROP}, UNABLE),
        ])
        # The rule no longer gives review_required for a loan sale.
        record = evaluate_brr(case(**{**obtained, "waiver": sale()}))
        self.assertNotIn(REVIEW, outcomes(record).values())
        self.assertEqual(outcomes(record)["BRR-WAIVER-PERMITTED"], SAT)

    def test_waiver_form(self):
        plain = {"waiver_obtained": True, "syndication": {"with_non_system_lenders": False}}
        syndicated = {"waiver_obtained": True, "sba_guaranteed": False, "syndication": syndication()}
        self.check("BRR-WAIVER-FORM", [
            # The paragraph of the waiver is not recorded: no SBA fact, so the counsel statement is not decided.
            ({"waiver_obtained": True, "sba_guaranteed": DROP, "syndication": syndication(),
              "waiver": waiver(states_legal_counsel=False)}, UNABLE),
            ({}, NA),
            ({**plain, "waiver": waiver(states_legal_counsel=DROP)}, SAT),
            ({**syndicated, "waiver": waiver()}, SAT),
            ({**plain, "waiver": waiver(voluntary=False)}, NOT),
            ({**syndicated, "waiver": waiver(states_legal_counsel=False)}, NOT),
            ({**syndicated, "waiver": waiver(states_legal_counsel=DROP)}, UNABLE),
            ({**plain, "waiver": waiver(in_writing=DROP)}, UNABLE),
            ({"waiver_obtained": DROP}, UNABLE),
            # P2b: an SBA waiver rests on paragraph (b); the syndication path is closed. No counsel statement.
            ({"waiver_obtained": True, "sba_guaranteed": True,
              "syndication": syndication(created_to_avoid_borrower_rights=True),
              "waiver": waiver(states_legal_counsel=False)}, SAT),
            # P2: both paragraphs are open. An absent counsel statement is not decided.
            ({**syndicated, "sba_guaranteed": True, "waiver": waiver(states_legal_counsel=False)}, UNABLE),
            ({**syndicated, "sba_guaranteed": True, "waiver": waiver(states_legal_counsel=True)}, SAT),
            # Another required item that fails still fails on a paragraph (b) waiver.
            ({"waiver_obtained": True, "sba_guaranteed": True,
              "syndication": syndication(created_to_avoid_borrower_rights=True),
              "waiver": waiver(voluntary=False, states_legal_counsel=False)}, NOT),
        ])

    def test_electronic_delivery(self):
        self.check("BRR-ELECTRONIC-DELIVERY", [
            ({}, SAT),
            ({"electronic_delivery_used": False}, NA),
            ({"electronic_delivery_agreed": False}, NOT),
            ({"electronic_delivery_agreed": DROP}, UNABLE),
            ({"electronic_delivery_used": DROP}, UNABLE),
        ])

    def test_adverse_decision(self):
        self.check("BRR-ADVERSE-DECISION", [
            ({"decision": "denied"}, APPLIES),
            ({"approved_amount": 90000}, APPLIES),
            ({}, NA),
            ({"decision": "withdrawn_before_decision"}, NA),
            ({"decision": DROP}, UNABLE),
            ({"requested_amount": DROP}, UNABLE),
        ])
        self.assertNotIn("BRR-ADVERSE-REASONS", outcomes(evaluate_brr(case())))
        self.assertIn("BRR-CRC-MEMBERS", outcomes(evaluate_brr(case(decision=DROP))))

    def test_decision_notice(self):
        self.check("BRR-DECISION-NOTICE", [
            ({}, SAT),
            ({"decision": "withdrawn_before_decision"}, NA),
            ({"decision_notice": {"date": "2026-02-25"}}, REVIEW),
            ({"decision_notice": {"date": "2026-02-10"}}, UNABLE),
            ({"decision_notice": {"sent": False}}, NOT),
            ({"decision_notice": {"in_writing": False}}, NOT),
            ({"decision_date": DROP}, UNABLE),
            ({"decision_notice": {"date": DROP}}, UNABLE),
            ({"decision": DROP, "decision_date": DROP, "decision_notice": {"sent": False}}, UNABLE),
            ({"decision": DROP, "decision_notice": {"sent": False}}, NOT),
            ({"decision_date": DROP, "decision_notice": {"sent": False}}, NOT),
        ])
        found = evaluate_brr(case(decision=DROP, decision_date=DROP, decision_notice={"sent": False}))
        self.assertIn({"field": "decision", "reason": "needed by this rule and not recorded"}, found["missing_facts"])

    def test_decision_recipient(self):
        self.check("BRR-DECISION-RECIPIENT", [
            ({}, SAT),
            ({"decision": "withdrawn_before_decision"}, NA),
            ({"decision_notice": {"recipients": ["a"]}}, NOT),
            ({"decision_notice": {"sent": False}}, NOT),
            ({"decision": DROP, "decision_date": DROP, "decision_notice": {"sent": False}}, UNABLE),
            ({"primary_applicants": DROP}, UNABLE),
            ({"decision_notice": {"recipients": DROP}}, UNABLE),
        ])

    def test_adverse_reasons(self):
        self.check("BRR-ADVERSE-REASONS", [
            ({}, SAT),
            ({"decision_notice": {"reasons": "none"}}, NOT),
            ({"decision_notice": {"reasons": "not_specific"}}, NOT),
            ({"decision_notice": {"sent": False}}, NOT),
            ({"decision_notice": {"reasons": DROP}}, UNABLE),
            ({"decision": DROP, "decision_date": DROP, "decision_notice": {"sent": False}}, UNABLE),
            ({"decision": "approved", "requested_amount": DROP, "approved_amount": 1, "decision_notice": {"sent": False}}, UNABLE),
        ], denied)

    def test_adverse_review_right(self):
        self.check("BRR-ADVERSE-REVIEW-RIGHT", [
            ({}, SAT),
            ({"decision_notice": {"states_review_right": False}}, NOT),
            ({"decision_notice": {"review_request_days": 15}}, NOT),
            ({"decision_notice": {"sent": False}}, NOT),
            ({"decision_notice": {"review_request_days": DROP}}, UNABLE),
            ({"decision_notice": {"states_written_request_period": DROP}}, UNABLE),
            ({"decision": DROP, "decision_date": DROP, "decision_notice": {"sent": False}}, UNABLE),
            ({"decision": "approved", "requested_amount": DROP, "approved_amount": 1, "decision_notice": {"sent": False}}, UNABLE),
        ], denied)

    def test_adverse_review_process(self):
        self.check("BRR-ADVERSE-REVIEW-PROCESS", [
            ({}, SAT),
            ({"decision_notice": {"names_contact": False}}, NOT),
            ({"decision_notice": {"sent": False}}, NOT),
            ({"decision_notice": {"explains_process": DROP}}, UNABLE),
            ({"decision": DROP, "decision_date": DROP, "decision_notice": {"sent": False}}, UNABLE),
            ({"decision": "approved", "requested_amount": DROP, "approved_amount": 1, "decision_notice": {"sent": False}}, UNABLE),
        ], denied)

    def test_no_review_requested(self):
        found = outcomes(evaluate_brr(denied(review_requested=False, crc=DROP)))
        self.assertEqual([found[i] for i in CRC_IDS], [NA] * len(CRC_IDS))

    def test_secondary_market_designation(self):
        # The designation date is 2026-03-05. The 180 days end on 2026-09-01. The review date is 2026-06-01.
        removed = [
            {},  # Inside the 180 days, not sold.
            {"review_date": "2026-09-01"},
            {"secondary_market": {"sold": True, "sale_date": "2026-04-01"}},
            {"review_date": "2026-12-01", "secondary_market": {"sold": True, "sale_date": "2026-12-01"}},
            {"review_date": "2026-09-02", "secondary_market": {"sold": True, "sale_date": "2026-09-02"}},
            # A sale after the review date, inside the 180 days.
            {"secondary_market": {"sold": True, "sale_date": "2026-07-01"}},
            # The loan was made, but no review was requested.
            {"review_requested": False},
        ]
        kept = [
            {"review_date": "2026-09-02"},  # After the 180 days with no sale.
            {"review_date": "2026-09-02", "secondary_market": {"sold": False}},
            {"review_date": "2026-09-02", "secondary_market": {"sold": True, "sale_date": "2026-10-01"}},
            {"decision": "denied", "approved_amount": DROP, "loan_closed": False, "closing_date": DROP},  # No loan made.
            {"secondary_market": DROP},  # No recorded designation.
            {"secondary_market": {"designated_when_made": False}},
            {"secondary_market": {"designated_when_made": DROP}},
        ]
        unknown = [
            {"secondary_market": {"designation_date": DROP}},
            {"review_date": "2026-09-02", "secondary_market": {"sold": True}},
        ]
        for changes in removed:
            with self.subTest(changes=changes):
                found = outcomes(evaluate_brr(designated(**changes)))
                expected = NA
                self.assertEqual([found[i] for i in CRC_IDS], [expected] * len(CRC_IDS))
        for changes in kept:
            with self.subTest(changes=changes):
                found = outcomes(evaluate_brr(designated(**changes)))
                self.assertEqual(found["BRR-CRC-MEMBERS"], SAT)
                self.assertNotIn(NA, [found[i] for i in CRC_IDS])
        for changes in unknown:
            with self.subTest(changes=changes):
                found = outcomes(evaluate_brr(designated(**changes)))
                self.assertEqual([found[i] for i in CRC_IDS], [UNABLE] * len(CRC_IDS))

    def test_designation_removes_no_other_rule(self):
        found = outcomes(evaluate_brr(designated()))
        for rule_id in ("BRR-EIR-TIMING", "BRR-DECISION-NOTICE", "BRR-ADVERSE-REVIEW-RIGHT"):
            self.assertIn(rule_id, found)
            self.assertNotEqual(found[rule_id], NA)

    def test_crc_members(self):
        self.check("BRR-CRC-MEMBERS", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"farmer_elected_board_member_served": False}}, NOT),
            ({"crc": {"loan_officer_served": True}}, NOT),
            ({"crc": {"loan_officer_served": DROP}}, UNABLE),
            ({"review_requested": DROP}, UNABLE),
        ], denied)

    def test_crc_meeting_notice(self):
        self.check("BRR-CRC-MEETING-NOTICE", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"applicant_informed_date": "2026-03-18"}}, NOT),
            ({"crc": {"applicant_informed": False}}, NOT),
            ({"crc": {"applicant_informed_date": DROP}}, UNABLE),
            ({"crc": {"meeting_date": DROP}}, UNABLE),
        ], denied)

    def test_crc_appearance(self):
        self.check("BRR-CRC-APPEARANCE", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"appearance_refused": True}}, NOT),
            ({"crc": {"representative_refused": True}}, NOT),
            ({"crc": {"appearance_refused": True, "meeting_date": DROP}}, NOT),
            ({"crc": {"appearance_refused": DROP}}, UNABLE),
            ({"crc": {"representative_refused": DROP}}, UNABLE),
            ({"crc": {"meeting_date": DROP, "decision_date": DROP}}, UNABLE),
            ({"crc": {"meeting_date": "2026-07-01", "decision_date": DROP}}, UNABLE),
            ({"review_requested": DROP}, UNABLE),
        ], denied)

    def test_crc_appearance_of_a_designated_loan(self):
        self.assertEqual(outcomes(evaluate_brr(designated()))["BRR-CRC-APPEARANCE"], NA)
        self.assertEqual(outcomes(evaluate_brr(designated(crc={"appearance_refused": True})))["BRR-CRC-APPEARANCE"], NA)

    def test_crc_copies(self):
        self.check("BRR-CRC-COPIES", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"evaluation_used_by_lender": False}}, NA),
            ({"crc": {"evaluation_copy_requested": False}}, NA),
            ({"crc": {"evaluation_copy_requested": False, "evaluation_copy_provided": False}}, NA),
            ({"crc": {"evaluation_copy_refused": True}}, NOT),
            ({"crc": {"evaluation_copy_provided": False}}, NOT),
            ({"crc": {"evaluation_copy_refused": True, "decision_date": DROP}}, NOT),
            # A request with no decision yet is not a failure.
            ({"crc": {"evaluation_copy_provided": False, "decision_date": DROP}}, UNABLE),
            ({"crc": {"evaluation_copy_provided": DROP}}, UNABLE),
            ({"crc": {"evaluation_used_by_lender": DROP}}, UNABLE),
            ({"crc": {"evaluation_copy_requested": DROP}}, UNABLE),
            ({"review_requested": DROP}, UNABLE),
        ], denied)

    def test_crc_copies_missing_facts(self):
        record = evaluate_brr(denied(crc={"evaluation_copy_provided": False, "decision_date": DROP}))
        self.assertIn("crc.decision_date", {m["field"] for m in record["missing_facts"]})

    def test_crc_evaluation(self):
        open_list = {"evaluator_list_date": DROP}
        self.check("BRR-CRC-EVALUATION", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"collateral_evaluation_requested": False}}, NA),
            ({"crc": {"evaluator_list_date": "2026-04-10"}}, NOT),
            ({"crc": {"evaluator_count": 2}}, NOT),
            ({"crc": {"evaluation_request_refused": True}}, NOT),
            ({"crc": {"collateral_evaluation_requested": False, "evaluation_request_refused": True}}, NOT),
            ({"crc": {"part_614_subpart_f_copy_provided": False}}, NOT),
            ({"crc": open_list}, NOT),
            ({"crc": open_list, "review_date": "2026-04-01"}, UNABLE),
            ({"crc": {"collateral_evaluation_requested": DROP}}, UNABLE),
        ], denied)

    def test_crc_consideration(self):
        self.check("BRR-CRC-CONSIDERATION", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"collateral_evaluation_requested": False}}, NA),
            ({"crc": {"evaluation_request_refused": True}}, NA),
            ({"crc": {"evaluation_conforms": False}}, NA),
            ({"crc": {"evaluation_conforms": False, "committee_considered_evaluation": False}}, NA),
            ({"crc": {"committee_considered_evaluation": False}}, NOT),
            ({"crc": {"committee_considered_evaluation": False, "evaluation_delivery_date": DROP}}, NOT),
            ({"crc": {"evaluation_delivery_date": "2026-05-10"}}, REVIEW),
            ({"crc": {"evaluation_delivered": False, "evaluation_delivery_date": DROP}}, REVIEW),
            ({"crc": {"evaluation_conforms": DROP}}, UNABLE),
            ({"crc": {"evaluation_conforms": DROP, "committee_considered_evaluation": False}}, UNABLE),
            ({"crc": {"committee_considered_evaluation": DROP}}, UNABLE),
            ({"crc": {"evaluation_delivered": DROP}}, UNABLE),
            ({"crc": {"evaluation_delivery_date": DROP}}, UNABLE),
            ({"crc": {"decision_date": DROP, "notice_date": DROP, "notice_sent": DROP}}, UNABLE),
            ({"crc": {"decision_date": DROP, "notice_date": DROP, "notice_sent": DROP, "committee_considered_evaluation": False}}, UNABLE),
            ({"crc": {"collateral_evaluation_requested": DROP}}, UNABLE),
            ({"review_requested": DROP}, UNABLE),
        ], denied)

    def test_crc_consideration_of_a_designated_loan(self):
        for changes in ({}, {"crc": {"committee_considered_evaluation": False}}):
            self.assertEqual(outcomes(evaluate_brr(designated(**changes)))["BRR-CRC-CONSIDERATION"], NA)

    def test_crc_decision(self):
        none_yet = {"decision_date": DROP, "notice_date": DROP, "notice_sent": DROP}
        self.check("BRR-CRC-DECISION", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": {"notice_date": "2026-05-04"}}, REVIEW),
            ({"crc": {"decision_date": "2026-05-02", "notice_date": "2026-05-02"}}, NOT),
            ({"crc": none_yet}, NOT),
            ({"crc": {"decision_date": DROP, "notice_date": DROP, "notice_sent": False}, "review_date": "2026-04-15"}, UNABLE),
            ({"crc": {"decision_date": DROP, "notice_date": DROP, "notice_sent": False}, "review_date": "2026-03-20"}, UNABLE),
            ({"crc": {"decision_date": DROP, "notice_date": DROP, "notice_in_writing": False}, "review_date": "2026-04-15"}, UNABLE),
            ({"crc": {"notice_has_reasons": False}}, NOT),
            ({"crc": {"notice_in_writing": False}}, NOT),
            ({"crc": {"notice_sent": False}}, NOT),
            ({"crc": none_yet, "review_date": "2026-04-15"}, UNABLE),
            ({"crc": {"notice_date": "2026-04-30"}}, UNABLE),
            ({"crc": {"decision_date": "2026-03-25", "notice_date": "2026-03-25"}}, UNABLE),
            ({"crc": {"meeting_date": DROP}}, UNABLE),
        ], denied)

    def test_crc_record(self):
        before = {"minutes_in_file": DROP, "disposition_in_file": DROP, "decision_date": DROP}
        self.check("BRR-CRC-RECORD", [
            ({}, SAT),
            ({"review_requested": False}, NA),
            ({"crc": before, "review_date": "2026-03-20"}, SAT),
            ({"crc": {"minutes_in_file": False}}, NOT),
            ({"crc": {"disposition_in_file": False}}, NOT),
            ({"crc": {"request_in_file": DROP}}, UNABLE),
            ({"crc": {"decision_date": DROP}}, UNABLE),
            ({"review_requested": DROP}, UNABLE),
        ], denied)

    def test_a_date_before_the_pack_window_gives_no_pass_for_a_day_count(self):
        record = evaluate_brr(denied(application_date="2009-01-01"))
        for rule_id in ("BRR-ADVERSE-REVIEW-RIGHT", "BRR-CRC-MEETING-NOTICE", "BRR-CRC-EVALUATION", "BRR-CRC-DECISION"):
            self.assertEqual(outcomes(record)[rule_id], UNABLE, rule_id)
        self.assertIn("application_date", {m["field"] for m in record["missing_facts"]})

    def test_the_edge_of_the_pack_window(self):
        # Probes P12 and P12b. The window starts on 2009-12-22.
        day_counts = ("BRR-ADVERSE-REVIEW-RIGHT", "BRR-CRC-MEETING-NOTICE", "BRR-CRC-EVALUATION", "BRR-CRC-DECISION")
        before = evaluate_brr(denied(application_date="2009-12-21"))
        for rule_id in day_counts:
            self.assertEqual(outcomes(before)[rule_id], UNABLE, rule_id)
        # The date is recorded. It is reported once, with the reason that no threshold record covers it.
        entries = [m for m in before["missing_facts"] if m["field"] == "application_date"]
        self.assertEqual(entries, [{"field": "application_date", "reason": "no threshold record of the pack covers this date"}])
        on = evaluate_brr(denied(application_date="2009-12-22"))
        for rule_id in day_counts:
            self.assertEqual(outcomes(on)[rule_id], SAT, rule_id)
        self.assertNotIn("application_date", {m["field"] for m in on["missing_facts"]})

    def test_an_approved_amount_above_the_requested_amount(self):
        # Probe P24: no adverse credit decision, so the rules of an adverse decision do not apply.
        found = outcomes(evaluate_brr(case(approved_amount=150000)))
        self.assertEqual(found["BRR-ADVERSE-DECISION"], NA)
        self.assertNotIn("BRR-ADVERSE-REASONS", found)

    def test_a_list_of_more_than_three_evaluators(self):
        # Probe P23: the list holds at least three independent evaluators.
        self.check("BRR-CRC-EVALUATION", [({"crc": {"evaluator_count": 4}}, SAT), ({"crc": {"evaluator_count": 3}}, SAT)], denied)

    def test_a_notice_that_states_more_than_30_days(self):
        # Probe P17: the applicant has 30 days. A longer period is a different statement.
        self.check("BRR-ADVERSE-REVIEW-RIGHT", [
            ({"decision_notice": {"review_request_days": 31}}, NOT),
            ({"decision_notice": {"review_request_days": 30}}, SAT),
        ], denied)

    def test_a_failure_with_coverage_not_determined_is_a_potential_issue(self):
        # Suite convention S-1 and probe P15: the failure stays on the record. It is not Non-Compliant.
        record = evaluate_brr(case(lender_kind=DROP, eir_disclosure={"provided": False}))
        self.assertEqual(outcomes(record)["BRR-COVERAGE"], UNABLE)
        self.assertEqual(outcomes(record)["BRR-EIR-TIMING"], NOT)
        self.assertEqual((record["final_classification"], record["determination_status"], record["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine", "Potential Issue"))
        record = evaluate_brr(case(lender_kind=DROP))
        self.assertEqual((record["determination_status"], record["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine"))

    def test_a_failure_with_the_deciding_fact_not_determined_is_a_potential_issue(self):
        # Suite convention S-1: the result of BRR-EIR-COVERAGE or BRR-ADVERSE-DECISION is not determined.
        record = evaluate_brr(case(subject_to_tila=DROP, eir_disclosure={"provided": False}))
        self.assertEqual(outcomes(record)["BRR-EIR-COVERAGE"], UNABLE)
        self.assertEqual(outcomes(record)["BRR-EIR-TIMING"], NOT)
        self.assertEqual((record["final_classification"], record["determination_status"], record["compliance_result"]),
                         ("Covered", "Unable To Determine", "Potential Issue"))
        # A failure of a rule that does not depend on the deciding fact is still Non-Compliant.
        record = evaluate_brr(case(subject_to_tila=DROP, eir_disclosure={"provided": False}, electronic_delivery_agreed=False))
        self.assertEqual(outcomes(record)["BRR-ELECTRONIC-DELIVERY"], NOT)
        self.assertEqual(record["compliance_result"], "Non-Compliant")

    def test_two_event_dates_with_one_flag_not_recorded(self):
        old = {"existing_borrower": True}
        events = existing(new_note_date="2026-03-10", new_stock_purchase=True, new_stock_purchase_date="2026-03-12")
        del events["added_origination_charge"]
        later = {"closing_date": "2026-03-20"}
        self.check("BRR-EIR-TIMING", [
            # The disclosure is before each known date, and the third event is not recorded: the duty is not shown as met.
            ({**old, "transaction": events, **later}, UNABLE),
            # A disclosure after the earliest known date fails, also when a flag is not recorded.
            ({**old, "transaction": events, **later, "eir_disclosure": {"date": "2026-03-11"}}, NOT),
        ])
        record = evaluate_brr(case(**old, transaction=events, **later))
        self.assertIn("transaction.added_origination_charge", {m["field"] for m in record["missing_facts"]})

    def test_adapter_reads_brr_case(self):
        self.assertEqual(TOOL, "brr_evaluate")
        self.assertEqual(tool_arguments({"brr_case": case()})[0], {"case": case()})
        self.assertIsNone(tool_arguments({})[0])

    def test_sample_cases_of_the_agent(self):
        cases = json.loads(FIXTURE.read_text(encoding="utf-8"))
        record = evaluate_brr(cases["fails"])
        validate_brr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        # Each requirement that can fail does fail in this case. The other three only say what applies.
        found = outcomes(record)
        applies = {"BRR-COVERAGE", "BRR-EIR-COVERAGE", "BRR-ADVERSE-DECISION"}
        self.assertEqual({found.pop(i) for i in applies}, {APPLIES})
        self.assertEqual(len(found), 25)
        self.assertEqual({k: v for k, v in found.items() if v not in (NOT, UNABLE, REVIEW)}, {})
        record = evaluate_brr(cases["not_applicable"])
        validate_brr_decision_record(record)
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))
        self.assertEqual((list(outcomes(record)), record["missing_facts"]), (["BRR-COVERAGE"], []))

    def test_rate_review_finding_names_the_missing_closing_date(self):
        # BRR-F11: the closing date belongs to BRR-RATE-REVIEW-NOTICE as well as to BRR-EIR-TIMING.
        record = evaluate_brr(case(closing_date=DROP))
        finding = next(r for r in record["rule_results"] if r["rule_id"] == "BRR-RATE-REVIEW-NOTICE")
        self.assertIn(finding["outcome"], (UNABLE, REVIEW, NOT))
        self.assertIn("closing_date", [f["field"] for f in record["missing_facts"]])
        self.assertIn("the closing date", not_recorded(finding, record, "brr"))
        paragraph = next(r for r in render(record, "brr") if r["rule_id"] == "BRR-RATE-REVIEW-NOTICE")
        self.assertIn("12 CFR 617.7200", paragraph["text"])

    def test_input_must_be_an_object(self):
        with self.assertRaises(EvaluatorValidationError):
            evaluate_brr([])


BRRContractTests = contract_tests(
    "brr", evaluate_brr, validate_brr_rule_pack, validate_brr_decision_record, server, case,
    ("within 30 days after the applicant receives", "15 days in advance of the CRC meeting",
     "list of three independent evaluators", "within 30 days of the request for an independent collateral evaluation",
     "not later than 30 days after the meeting"))


if __name__ == "__main__":
    unittest.main()

class BRRContinuityTests(unittest.TestCase):
    def test_designation_boundaries_and_sale_on_demo_date(self):
        review = date(2027, 3, 3)
        for elapsed, expected in [(179, 'within_designation_period'), (180, 'after_designation_period')]:
            day = (review - timedelta(days=elapsed)).isoformat()
            loan = designated(review_date=review.isoformat(), closing_date=day,
                              secondary_market={'designation_date': day, 'sold': False})
            result = evaluate_brr_current(loan, {})['designation']
            self.assertEqual(result['reason'], expected)
            self.assertTrue(result['provenance']['counsel_review_required_before_production'])
        sold = designated(review_date=review.isoformat(), closing_date='2026-08-01',
                          secondary_market={'designation_date': '2026-08-01', 'sold': True, 'sale_date': '2027-03-01'})
        self.assertEqual(evaluate_brr_current(sold, {})['designation']['reason'], 'actual_sale')

    def test_crc_is_per_borrower_and_uses_pack_limit(self):
        from compliance_mcp.brr import current
        loan = denied(review_date='2027-03-20', borrower_count=2)
        evidence = {'borrowers': ['a', 'b'], 'crc_requests': [
            {'borrower': 'a', 'notice_received': '2027-02-01', 'request_date': '2027-03-03'},
            {'borrower': 'b', 'notice_received': '2027-02-01', 'request_date': '2027-03-04'}]}
        found = current.evaluate_brr_current(loan, evidence)['crc_requests']
        self.assertEqual([r['disposition'] for r in found], ['mandatory', 'discretionary'])
        original = current.evaluate_brr
        def altered(value):
            result = original(value)
            result['threshold_record']['review_request_days'] = 29
            return result
        with patch.object(current, 'evaluate_brr', side_effect=altered):
            self.assertEqual(current.evaluate_brr_current(loan, evidence)['crc_requests'][0]['disposition'], 'discretionary')

    def test_wire_missing_parties_and_d02_source_mutation_hold(self):
        from compliance_mcp.brr import current
        loan = case(application_date='2027-03-01', decision_date='2027-03-02', closing_date='2027-03-03', review_date='2027-03-03')
        result = current.evaluate_brr_wire_case(loan)
        self.assertEqual(result['party_evidence'], {'status': 'review', 'reason': 'evidence_gap'})
        self.assertEqual(result['d02']['formal_notice_on_non_tila'], True)
        lock, settings = current.release_settings()
        settings['lender.d02.formal_notice_separate']['rows'][0]['value'] = 'different choice'
        with patch.object(current, 'release_settings', return_value=(lock, settings)):
            result = current.evaluate_brr_wire_case(loan)
            self.assertIsNone(result['d02']['formal_notice_on_non_tila'])
            failing = merge(loan, {'rate_review_notice': {'provided': False, 'date': DROP, 'recipients': []}, 'borrower_count': 1})
            evidence = {'borrowers': ['a'], 'formal_receipts': []}
            self.assertEqual(current.evaluate_brr_current(failing, evidence)['formal_rate_review'], NOT)

    def test_validated_wire_case_keeps_missing_party_evidence(self):
        from compliance_common import review_wire as wire
        from compliance_mcp.brr.current import evaluate_brr_wire_case
        request = wire.loads((wire.DATA / 'vectors/exchange-1.1.json').read_bytes())['examiner']['request']
        entry = next(item for item in request['cases'] if item['domain'] == 'brr')
        entry.clear()
        entry.update(domain='brr', state='ready', case={'application_date': '2026-03-01', 'review_date': '2026-05-01'})
        for field in ('application_date', 'review_date'):
            evidence = dict(request['evidence'][0], domain='brr', field='/' + field)
            request['evidence'].append(evidence)
        lock = wire.verify_release(wire.ROOT)
        request['bundle_digest'] = lock['bundle_id']
        request['config_digest'] = lock['config_sha256']
        request['input_digest'] = wire.input_digest(request)
        validated = wire.validate_request(request)
        selected = next(item for item in validated['cases'] if item['domain'] == 'brr')
        self.assertEqual(evaluate_brr_wire_case(selected['case'])['party_evidence'], {'status': 'review', 'reason': 'evidence_gap'})

    def test_evaluator_minimum_uses_continuity(self):
        for count, outcome in [(2, 'below_minimum'), (3, 'met')]:
            result = evaluate_brr_current(denied(review_date='2027-03-03', crc={'evaluator_count': count}), {})['evaluator_minimum']
            self.assertEqual(result['outcome'], outcome)
            self.assertEqual(result['minimum'], 3)
            self.assertTrue(result['provenance']['counsel_review_required_before_production'])

    def test_crc_uncovered_cannot_be_mandatory(self):
        loan = denied(review_date='2027-03-20', borrower_count=1, lender_kind='not_qualified_lender')
        evidence = {'borrowers': ['a'], 'crc_requests': [{'borrower': 'a', 'notice_received': '2027-02-01', 'request_date': '2027-02-15'}]}
        self.assertEqual(evaluate_brr_current(loan, evidence)['crc_requests'][0]['disposition'], 'review')
