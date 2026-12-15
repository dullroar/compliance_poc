"""Tests of the ESIGN evaluator against specs/regimes/esign.md: one test for each outcome of each requirement."""
import json
import unittest
from unittest.mock import patch
from pathlib import Path

import yaml

from builders.sourcing import normalize
from compliance_common.pack import EvaluatorValidationError
from compliance_common.templates import examiner, loan_officer
from compliance_common.templates.catalog import resolve_field, resolve_rule
from compliance_mcp.esign import evaluate_esign, validate_esign_decision_record, validate_esign_rule_pack
from compliance_mcp.esign.adapter import TOOL, tool_arguments
from compliance_mcp.esign.server import server
from compliance_mcp.esign.current import evaluate_d04_scope, release_settings
from evaluator_contract import contract_tests, outcomes

SAT, NOT, UNABLE, NA = "satisfied", "not_satisfied", "unable_to_determine", "does_not_apply"
APPLIES, REVIEW = "applies", "review_required"
DROP = object()  # A change to this value removes the fact.
SOURCE = Path(__file__).resolve().parents[1] / "compliance_mcp" / "esign" / "pack" / "sources" / "15-usc-7001.htm"
CHANGE = ("ESIGN-CHANGE-REQUIREMENTS-STATEMENT", "ESIGN-CHANGE-WITHDRAWAL-TERMS", "ESIGN-CHANGE-NEW-DEMONSTRATION")
ABOUT_STATEMENT = (
    "TIMING", "CONSPICUOUS", "PAPER-OPTION", "WITHDRAWAL-RIGHT", "CONSENT-SCOPE", "WITHDRAWAL-PROCEDURE",
    "CONTACT-UPDATE", "PAPER-COPY", "PAPER-COPY-FEE")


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


def item(**changes):
    value = {"id": "r1", "date": "2026-03-05", "required_record": True, "electronic_only": True, "form": "document",
             "electronic_form": "pdf", "retainable": True, "required_by_prior_law": False}
    return merge(value, changes)


def case(**changes):
    """A consumer loan with each duty met, no withdrawal and no change of the requirements."""
    base = dict(
        case_id="esign-1", review_date="2026-06-01", recipient_is_individual=True,
        primary_purpose="personal_family_household", writing_required=True,
        electronic_record_used=True, in_interstate_commerce=True, electronic_records=[item()],
        electronic_recipient_count=1,
        consent={"given": True, "affirmative": True, "date": "2026-03-02", "manner": "electronic", "form_used": "pdf",
                 "shows_access": True},
        withdrawal={"withdrew": False}, withdrawal_terms=[{"id": "paper-fee", "kind": "fee"}],
        statement={"provided": True, "date": "2026-03-01", "clear_and_conspicuous": True, "states_paper_option": True,
                   "states_withdrawal_right": True, "withdrawal_terms_stated": ["paper-fee"],
                   "consent_scope": "identified_categories", "categories_identified": True,
                   "describes_withdrawal_procedure": True, "describes_contact_update": True,
                   "states_paper_copy_method": True, "states_paper_copy_fee": True},
        hardware_statement={"provided": True, "date": "2026-03-01", "states_access_requirements": True,
                            "states_retention_requirements": True},
        change={"occurred": False})
    return merge(base, changes)


def joint_case(**changes):
    value = case(electronic_recipient_count=2)
    facts = {key: value.pop(key) for key in ("consent", "statement", "hardware_statement", "withdrawal", "change")}
    value["consumers"] = [dict(facts, id="c1"), dict(facts, id="c2")]
    return merge(value, changes)


def changed(**changes):
    """A change of the requirements after consent, with each duty met."""
    value = {"occurred": True, "date": "2026-03-04",
             "revised_statement": {"provided": True, "date": "2026-03-04", "states_access_requirements": True,
                                   "states_retention_requirements": True, "states_withdrawal_right": True},
             "applied_withdrawal_terms": [],
             "new_confirmation": {"given_electronically": True, "date": "2026-03-05", "shows_access": True,
                                  "before_next_record": True}}
    return case(change=merge(value, changes))


def run(**changes):
    return outcomes(evaluate_esign(case(**changes)))


def run_changed(**changes):
    return outcomes(evaluate_esign(changed(**changes)))


class CurrentD04Tests(unittest.TestCase):
    def evidence(self):
        return {"consumer_id": "a", "document_class": "disclosure", "review_at": "2027-03-03T12:00:00Z",
                "consent_history_complete": True, "withdrawal_history_complete": True, "delivery_history_complete": True,
                "queue_inventory_complete": True, "authorization_history_complete": True,
                "consents": [{"id": "c1", "at": "2027-03-03T09:00:00Z", "verified": True, "affirmative": True,
                              "method": "electronic", "access_demonstrated": True}],
                "withdrawals": [{"received_at": "2027-03-03T11:00:00Z", "receipt_verified": True,
                                 "effect_at": "2027-03-03T11:00:00Z", "effect_verified": True, "atomic_effect_recorded": True}],
                "deliveries": [{"event_id": "delivery-1", "id": "document", "version": "v1", "method": "electronic", "sent_at": "2027-03-03T10:00:00Z",
                                "sent_verified": True, "delivered_at": "2027-03-03T10:01:00Z", "delivery_verified": True,
                                "received_at": "2027-03-03T10:02:00Z", "receipt_verified": True}],
                "queues": [{"id": "q1", "document_id": "document", "version": "v1", "created_at": "2027-03-03T10:30:00Z", "status": "cancelled",
                            "status_at": "2027-03-03T11:00:01Z", "status_verified": True, "no_send_confirmed": True}],
                "authorizations": [{"mode": "electronic", "at": "2027-03-03T09:01:00Z", "verified": True},
                                   {"mode": "paper", "at": "2027-03-03T11:00:01Z", "verified": True}]}

    def test_withdrawal_queue_and_fresh_consent(self):
        value = self.evidence()
        found = evaluate_d04_scope(value)
        self.assertEqual(set(found["policy"].values()), {"met"})
        self.assertEqual(found["legal_esign"], "not_evaluated")
        self.assertEqual((found["delivery_evidence"][0]["sent"], found["delivery_evidence"][0]["delivered"],
                          found["delivery_evidence"][0]["received"]), (True, True, True))
        value["deliveries"].append({"event_id": "paper-1", "id": "document", "version": "v1", "method": "paper",
             "sent_at": "2027-03-03T11:02:00Z", "sent_verified": True, "delivered_at": "2027-03-03T11:03:00Z",
             "delivery_verified": True, "received_at": "2027-03-03T11:04:00Z", "receipt_verified": True})
        self.assertEqual(set(evaluate_d04_scope(value)["policy"].values()), {"met"})
        value["deliveries"].pop()
        value["queues"][0].update(status="sent", status_at="2027-03-03T11:01:00Z", no_send_confirmed=False)
        self.assertEqual(evaluate_d04_scope(value)["policy"]["queue_cancellation"], "exception")
        value["queues"][0].update(status="cancelled", status_at="2027-03-03T11:00:01Z", no_send_confirmed=True)
        value["deliveries"].append({"event_id": "delivery-2", "id": "document", "version": "v2", "method": "electronic",
             "sent_at": "2027-03-03T11:01:00Z", "sent_verified": True})
        self.assertEqual(evaluate_d04_scope(value)["policy"]["consent"], "exception")
        value["consents"].append({"id": "c2", "at": "2027-03-03T11:10:00Z", "verified": True,
             "affirmative": True, "method": "paper", "access_demonstrated": True,
             "electronic_confirmation_at": "2027-03-03T11:11:00Z", "confirmation_verified": True})
        value["authorizations"].append({"mode": "electronic", "at": "2027-03-03T11:12:00Z", "verified": True})
        value["deliveries"][1].update(sent_at="2027-03-03T11:13:00Z", delivered_at="2027-03-03T11:14:00Z",
                                      delivery_verified=True, received_at="2027-03-03T11:15:00Z", receipt_verified=True)
        self.assertEqual(set(evaluate_d04_scope(value)["policy"].values()), {"met"})
        value["consents"][1].pop("electronic_confirmation_at")
        self.assertEqual(evaluate_d04_scope(value)["policy"]["consent"], "review")

    def test_missing_order_receipt_and_changed_policy_hold(self):
        value = self.evidence()
        value["withdrawals"][0]["atomic_effect_recorded"] = False
        self.assertEqual(evaluate_d04_scope(value)["policy"]["suppression"], "review")
        value["withdrawals"][0]["atomic_effect_recorded"] = True
        value["deliveries"][0].pop("received_at")
        found = evaluate_d04_scope(value)
        self.assertEqual(found["policy"]["receipt"], "review")
        self.assertEqual((found["delivery_evidence"][0]["sent"], found["delivery_evidence"][0]["delivered"],
                          found["delivery_evidence"][0]["received"]), (True, True, None))
        value["queues"][0]["no_send_confirmed"] = False
        self.assertEqual(evaluate_d04_scope(value)["policy"]["queue_cancellation"], "review")
        lock, settings = release_settings()
        with patch("compliance_mcp.esign.current.release_settings", return_value=(lock, settings)):
            settings["lender.d04.withdrawal_suppression"]["rows"][0]["value"] = "unrecognized alternate"
            self.assertEqual(evaluate_d04_scope(value)["policy"]["suppression"], "review")

    def test_same_time_and_consumer_scope_are_not_guessed(self):
        value = self.evidence()
        value["consents"][0]["at"] = value["deliveries"][0]["sent_at"]
        self.assertEqual(evaluate_d04_scope(value)["policy"]["consent"], "review")
        value["consumer_id"] = "b"
        value["consents"] = []
        self.assertEqual(evaluate_d04_scope(value)["policy"]["consent"], "exception")
        value = self.evidence()
        value["queues"][0].update(status="pending", status_at="2027-03-03T11:01:00Z")
        self.assertEqual(evaluate_d04_scope(value)["policy"]["queue_cancellation"], "exception")
        value = self.evidence()
        value["authorizations"].append({"mode": "electronic", "at": "2027-03-03T11:05:00Z", "verified": True})
        self.assertEqual(evaluate_d04_scope(value)["policy"]["authorization"], "exception")


class RuleTests(unittest.TestCase):
    def check(self, rule_id, expected, **changes):
        self.assertEqual(run(**changes).get(rule_id), expected, changes)

    def check_change(self, rule_id, expected, **changes):
        self.assertEqual(run_changed(**changes).get(rule_id), expected, changes)


class ResultTests(unittest.TestCase):
    def test_a_loan_with_each_duty_met_is_compliant(self):
        record = evaluate_esign(case())
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Compliant"))
        self.assertEqual(record["missing_facts"], [])

    def test_a_loan_with_a_change_and_each_duty_met_is_compliant(self):
        self.assertEqual(evaluate_esign(changed())["compliance_result"], "Compliant")

    def test_a_loan_that_is_not_covered_is_not_applicable(self):
        record = evaluate_esign(case(recipient_is_individual=False))
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))
        self.assertEqual(list(outcomes(record)), ["ESIGN-COVERAGE"])

    def test_an_empty_case_never_passes(self):
        record = evaluate_esign({"review_date": "2026-06-01"})
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertNotIn(SAT, outcomes(record).values())
        self.assertIn("recipient_is_individual", [m["field"] for m in record["missing_facts"]])
        self.assertIn("primary_purpose", [m["field"] for m in record["missing_facts"]])

    def test_a_failure_and_a_review_give_the_results(self):
        record = evaluate_esign(case(consent={"form_used": "html"}))
        self.assertEqual((record["compliance_result"], record["determination_status"]), ("Potential Issue", "Review Required"))
        record = evaluate_esign(case(consent={"form_used": "html", "affirmative": False}))
        self.assertEqual((record["compliance_result"], record["determination_status"]), ("Non-Compliant", "Determined"))

    def test_a_failure_with_unknown_coverage_is_a_potential_issue(self):
        # Probe P7. The record does not establish coverage, and it records a failure.
        record = evaluate_esign(case(recipient_is_individual=DROP, consent={"affirmative": False}))
        self.assertEqual(outcomes(record)["ESIGN-COVERAGE"], UNABLE)
        self.assertEqual(outcomes(record)["ESIGN-CONSENT-AFFIRMATIVE"], NOT)
        self.assertEqual((record["final_classification"], record["determination_status"], record["compliance_result"]),
                         ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_the_pack_date_is_in_the_pinned_text(self):
        self.assertIn("shall be effective on October 1, 2000", normalize(SOURCE.read_bytes()))

    def test_the_adapter_reads_the_esign_case(self):
        self.assertEqual(TOOL, "esign_evaluate")
        self.assertEqual(tool_arguments({"esign_case": case()})[0], {"case": case()})
        self.assertIsNone(tool_arguments({})[0])


class CoverageTests(RuleTests):
    ID = "ESIGN-COVERAGE"

    def test_applies(self):
        self.check(self.ID, APPLIES)
        self.check(self.ID, APPLIES, in_interstate_commerce=DROP)
        self.check(self.ID, APPLIES, prior_consent={"date": "2000-10-01", "permitted_by_law": True})
        self.check(self.ID, APPLIES, prior_consent={"date": "1999-01-04"})

    def test_does_not_apply(self):
        for changes in ({"recipient_is_individual": False}, {"primary_purpose": "agricultural"},
                        {"primary_purpose": "business"}, {"writing_required": False}, {"electronic_record_used": False},
                        {"in_interstate_commerce": False},
                        {"prior_consent": {"date": "2000-09-30", "permitted_by_law": True}}):
            self.check(self.ID, NA, **changes)

    def test_unable(self):
        for name in ("recipient_is_individual", "primary_purpose", "writing_required", "electronic_record_used"):
            result = run(**{name: DROP})
            self.assertEqual(result[self.ID], UNABLE)
            self.assertIn("ESIGN-CONSENT-AFFIRMATIVE", result)

    def test_an_agricultural_loan_to_an_individual_is_not_covered(self):
        record = evaluate_esign(case(primary_purpose="agricultural"))
        self.assertEqual(outcomes(record), {self.ID: NA})
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Not Covered", "Not Applicable"))

    def test_a_business_purpose_is_not_covered(self):
        record = evaluate_esign(case(primary_purpose="business"))
        self.assertEqual(outcomes(record), {self.ID: NA})
        self.assertEqual(record["compliance_result"], "Not Applicable")

    def test_no_recorded_purpose_is_unable(self):
        record = evaluate_esign(case(primary_purpose=DROP))
        self.assertEqual(outcomes(record)[self.ID], UNABLE)
        self.assertEqual(record["compliance_result"], "Unable To Determine")
        self.assertIn("primary_purpose", [m["field"] for m in record["missing_facts"]])


class ConsentTests(RuleTests):
    ID = "ESIGN-CONSENT-AFFIRMATIVE"

    def test_satisfied(self):
        self.check(self.ID, SAT)
        # A consent on the date of the record is in time only with a recorded order.
        self.check(self.ID, SAT, consent={"date": "2026-03-05", "given_before_record": True})
        self.check(self.ID, SAT, consent={"date": "2026-03-05", "time": "09:00"}, electronic_records=[item(time="10:00")])

    def test_same_day_consent_is_unable(self):
        self.check(self.ID, UNABLE, consent={"date": "2026-03-05"})
        # Probe P1b: a consent time with no time on the record does not record the order.
        self.check(self.ID, UNABLE, consent={"date": "2026-03-05", "time": "23:30"})
        self.check(self.ID, UNABLE, consent={"date": "2026-03-05", "time": "10:00"}, electronic_records=[item(time="10:00")])

    def test_not_satisfied(self):
        self.check(self.ID, NOT, consent={"affirmative": False})
        self.check(self.ID, NOT, consent={"date": "2026-03-06"})
        self.check(self.ID, NOT, consent={"date": "2026-03-05", "given_before_record": False})
        self.check(self.ID, NOT, consent={"date": "2026-03-05", "time": "11:00"}, electronic_records=[item(time="10:00")])

    def test_an_exempt_record_before_consent_does_not_fail(self):
        early = item(id="appraisal-notice", date="2026-02-20")
        self.check(self.ID, NOT, electronic_records=[early, item()])
        exempt = merge(early, {"consent_exemption_cite": "12 CFR 1002.4(d)(2)"})
        self.check(self.ID, SAT, electronic_records=[exempt, item()])

    def test_consent_uses_the_earliest_required_electronic_only_record(self):
        records = [item(), item(id="r2", date="2026-03-03"),
                   item(id="r3", date="2026-02-27", electronic_only=False)]
        self.check(self.ID, SAT, electronic_records=records)
        self.check(self.ID, NOT, electronic_records=records, consent={"date": "2026-03-04"})

    def test_late_consent_message_names_both_dates_and_the_first_record(self):
        records = [item(), item(id="disclosure", date="2026-03-03")]
        record = evaluate_esign(case(electronic_records=records, consent={"date": "2026-03-06"}))
        result = next(rule for rule in record["rule_results"] if rule["rule_id"] == self.ID)
        self.assertEqual(result["outcome"], NOT)
        for fact in ("2026-03-06", "2026-03-03", "disclosure"):
            self.assertIn(fact, result["message"])

    def test_the_only_record_is_exempt(self):
        exempt = item(id="appraisal-notice", consent_exemption_cite="12 CFR 1002.4(d)(2)")
        self.check(self.ID, NA, electronic_records=[exempt], consent={"given": False})

    def test_each_required_record_was_also_given_on_paper(self):
        # Probe P5.
        paper = [item(electronic_only=False), item(id="r2", electronic_only=False)]
        record = evaluate_esign(case(electronic_records=paper))
        self.assertEqual(outcomes(record)[self.ID], NA)
        self.assertEqual(record["missing_facts"], [])
        self.assertEqual(record["compliance_result"], "Compliant")

    def test_no_consent_removes_the_rules_that_need_it(self):
        # Probe P6.
        record = evaluate_esign(merge(changed(), {"consent": {"given": False, "date": DROP}}))
        without = outcomes(record)
        self.assertEqual(without[self.ID], NOT)
        for rule_id in ("ESIGN-CONSENT-NOT-WITHDRAWN", "ESIGN-ACCESS-DEMONSTRATION") + CHANGE:
            self.assertNotIn(rule_id, without)
        self.assertEqual(without["ESIGN-STATEMENT-TIMING"], UNABLE)
        self.assertEqual(without["ESIGN-HARDWARE-SOFTWARE-STATEMENT"], UNABLE)
        self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["consent.given"])

    def test_no_consent_preserves_recorded_statement_failures(self):
        for hardware in ({"provided": False}, {"states_access_requirements": False}, {"states_retention_requirements": False}):
            result = run(consent={"given": False}, statement={"provided": False}, hardware_statement=hardware)
            self.assertEqual(result["ESIGN-STATEMENT-TIMING"], NOT)
            self.assertEqual(result["ESIGN-HARDWARE-SOFTWARE-STATEMENT"], NOT)

    def test_unable(self):
        for name in ("given", "affirmative", "date"):
            self.check(self.ID, UNABLE, consent={name: DROP})
        self.check(self.ID, UNABLE, electronic_records=DROP)
        self.check(self.ID, UNABLE, electronic_records=[item(date=DROP)])
        self.check(self.ID, UNABLE, electronic_records=[item(date="2026-03-01", required_record=DROP)])


class ConsumerTests(unittest.TestCase):
    def consent_result(self, record):
        return next(rule for rule in record["rule_results"] if rule["rule_id"] == ConsentTests.ID)

    def test_one_of_two_consumers_without_consent_fails(self):
        sample = joint_case()
        sample["consumers"][1]["consent"] = {"given": False}
        for count in (2, 3, DROP):
            with self.subTest(count=count):
                record = evaluate_esign(merge(sample, {"electronic_recipient_count": count}))
                result = self.consent_result(record)
                self.assertEqual((result["outcome"], result["consumer_ids"]), (NOT, ["c2"]))
                self.assertIn("consumer c2", result["message"])
                self.assertEqual(record["compliance_result"], "Non-Compliant")
                withdrawal = next(rule for rule in record["rule_results"] if rule["rule_id"] == WithdrawalTests.ID)
                self.assertEqual(withdrawal["consumer_ids"], ["c1"])

    def test_two_consumers_who_consented_pass(self):
        record = evaluate_esign(joint_case())
        result = self.consent_result(record)
        self.assertEqual((result["outcome"], result["consumer_ids"]), (SAT, ["c1", "c2"]))
        self.assertEqual(record["compliance_result"], "Compliant")
        self.assertEqual(record["missing_facts"], [])

    def test_no_recipient_count_is_unable(self):
        for sample in (case(), joint_case()):
            record = evaluate_esign(merge(sample, {"electronic_recipient_count": DROP}))
            self.assertEqual(outcomes(record)[ConsentTests.ID], UNABLE)
            self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["electronic_recipient_count"])

    def test_fewer_consumers_than_the_count_is_unable(self):
        for sample in (case(electronic_recipient_count=2), joint_case(electronic_recipient_count=3),
                       joint_case(consumers=[])):
            record = evaluate_esign(sample)
            self.assertEqual(outcomes(record)[ConsentTests.ID], UNABLE)
            self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["electronic_recipient_count"])

    def test_zero_recipients_with_paper_delivery_needs_no_consent(self):
        sample = joint_case(consumers=[], electronic_recipient_count=0,
                            electronic_records=[item(electronic_only=False)])
        record = evaluate_esign(sample)
        self.assertEqual(outcomes(record)[ConsentTests.ID], NA)
        self.assertEqual(record["missing_facts"], [])

    def test_single_consumer_objects_support_a_named_recipient(self):
        record = evaluate_esign(case(electronic_records=[item(recipients=["c1"])]))
        self.assertEqual(outcomes(record)[ConsentTests.ID], SAT)

    def test_a_consumer_reads_only_the_records_they_received(self):
        sample = joint_case(electronic_records=[item(recipients=["c1"]),
                                                item(id="r2", recipients=["c2"], date="2026-03-07",
                                                     electronic_form="html")])
        sample["consumers"][1]["consent"] = merge(sample["consumers"][1]["consent"],
                                                  {"date": "2026-03-06", "form_used": "html"})
        record = evaluate_esign(sample)
        self.assertEqual(outcomes(record)[ConsentTests.ID], SAT)
        self.assertEqual(outcomes(record)[AccessTests.ID], SAT)
        sample["electronic_records"][1].pop("date")
        record = evaluate_esign(sample)
        self.assertEqual(self.consent_result(record)["consumer_ids"], ["c2"])
        self.assertIn("electronic_records.1.date", [fact["field"] for fact in record["missing_facts"]])

    def test_the_worst_withdrawal_outcome_wins_and_missing_facts_name_the_consumer(self):
        sample = joint_case()
        sample["consumers"][0]["withdrawal"] = {"withdrew": True, "received_date": "2026-03-04"}
        sample["consumers"][1]["withdrawal"] = {}
        sample["consumers"][1]["consent"] = merge(sample["consumers"][1]["consent"], {"date": DROP})
        record = evaluate_esign(sample)
        withdrawal = next(rule for rule in record["rule_results"] if rule["rule_id"] == WithdrawalTests.ID)
        self.assertEqual((withdrawal["outcome"], withdrawal["consumer_ids"]), (REVIEW, ["c1"]))
        fields = [fact["field"] for fact in record["missing_facts"]]
        self.assertEqual(fields, ["consumers.1.consent.date", "consumers.1.withdrawal.withdrew"])
        self.assertTrue(all(not resolve_field("esign", field).generic for field in fields))
        examiner.render(record, "esign")

    def test_count_is_unresolved_when_recipient_ids_disagree(self):
        sample = joint_case(electronic_records=[item(recipients=["c1", "c2", "c3"])])
        for candidate in (sample, joint_case(consumers=[sample["consumers"][0]] * 2)):
            record = evaluate_esign(candidate)
            self.assertEqual(outcomes(record)[ConsentTests.ID], UNABLE)
            self.assertIn("electronic_recipient_count", [fact["field"] for fact in record["missing_facts"]])


class WithdrawalTests(RuleTests):
    ID = "ESIGN-CONSENT-NOT-WITHDRAWN"

    def test_satisfied(self):
        self.check(self.ID, SAT)
        self.check(self.ID, SAT, withdrawal={"withdrew": True, "received_date": "2026-03-06"})
        self.check(self.ID, SAT, withdrawal={"withdrew": True, "received_date": "2026-03-04"},
                   electronic_records=[item(electronic_only=False)])

    def test_not_satisfied(self):
        self.check(self.ID, NOT, withdrawal={"withdrew": True, "received_date": "2026-03-03",
                                             "effective_date": "2026-03-05"})

    def test_effective_date_without_receipt_date(self):
        withdrawal = {"withdrew": True, "effective_date": "2026-03-04"}
        self.check(self.ID, NOT, withdrawal=withdrawal)
        record = evaluate_esign(case(withdrawal=withdrawal, electronic_records=[item(date="2026-03-03")]))
        self.assertEqual(outcomes(record)[self.ID], UNABLE)
        self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["withdrawal.received_date"])

    def test_an_exempt_record_after_withdrawal_does_not_fail(self):
        withdrawal = {"withdrew": True, "received_date": "2026-03-06", "effective_date": "2026-03-07"}
        exempt = item(id="appraisal-notice", date="2026-03-08", consent_exemption_cite="12 CFR 1002.4(d)(2)")
        self.check(self.ID, SAT, withdrawal=withdrawal, electronic_records=[item(), exempt])

    def test_review_required(self):
        self.check(self.ID, REVIEW, withdrawal={"withdrew": True, "received_date": "2026-03-04"})
        self.check(self.ID, REVIEW, withdrawal={"withdrew": True, "received_date": "2026-03-05",
                                                "effective_date": "2026-03-10"})
        self.check(self.ID, REVIEW, withdrawal={"withdrew": False, "elected_after_change_failure": True,
                                                "received_date": "2026-03-04"})

    def test_election_after_change_failure_with_withdrawal_recorded(self):
        sample = changed(revised_statement={"states_access_requirements": False})
        sample["withdrawal"] = {"withdrew": True, "elected_after_change_failure": True, "received_date": "2026-03-04"}
        result = outcomes(evaluate_esign(sample))
        self.assertEqual(result["ESIGN-CHANGE-REQUIREMENTS-STATEMENT"], NOT)
        self.assertEqual(result[self.ID], REVIEW)

    def test_unable(self):
        self.check(self.ID, UNABLE, withdrawal=DROP)
        self.check(self.ID, UNABLE, withdrawal={"withdrew": True})
        received = {"withdrew": True, "received_date": "2026-03-04"}
        self.check(self.ID, UNABLE, withdrawal=received, electronic_records=DROP)
        self.check(self.ID, UNABLE, withdrawal=received, electronic_records=[item(date=DROP)])

    def test_an_empty_record_list_does_not_establish_delivery_before_withdrawal(self):
        # Probe P4.
        received = {"withdrew": True, "received_date": "2026-03-04"}
        record = evaluate_esign(case(withdrawal=received, electronic_records=[]))
        result = outcomes(record)
        for rule_id in (self.ID, ConsentTests.ID, AccessTests.ID, ReceiptTests.ID, OralTests.ID, RetainableTests.ID):
            self.assertEqual(result[rule_id], UNABLE, rule_id)
        self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["electronic_records"])


class StatementTests(RuleTests):
    def test_each_rule_is_satisfied_with_the_full_statement(self):
        result = run()
        for name in ABOUT_STATEMENT:
            self.assertEqual(result[f"ESIGN-STATEMENT-{name}"], SAT, name)

    def test_no_statement_fails_each_rule(self):
        result = run(statement={"provided": False})
        for name in ABOUT_STATEMENT:
            self.assertEqual(result[f"ESIGN-STATEMENT-{name}"], NOT, name)
        self.assertEqual(result["ESIGN-HARDWARE-SOFTWARE-STATEMENT"], SAT)

    def test_hardware_rule_reads_only_its_own_statement(self):
        self.check("ESIGN-HARDWARE-SOFTWARE-STATEMENT", NOT, hardware_statement={"provided": False})
        self.check("ESIGN-HARDWARE-SOFTWARE-STATEMENT", SAT, statement={"provided": False})

    def test_an_unrecorded_statement_meets_no_rule(self):
        result = run(statement=DROP)
        for name in ABOUT_STATEMENT:
            self.assertEqual(result[f"ESIGN-STATEMENT-{name}"], UNABLE, name)

    def test_timing(self):
        rule_id = "ESIGN-STATEMENT-TIMING"
        self.check(rule_id, NOT, statement={"date": "2026-03-03"})
        self.check(rule_id, NOT, statement={"given_before_consent": False})
        self.check(rule_id, UNABLE, statement={"date": "2026-03-02"})
        self.check(rule_id, UNABLE, statement={"date": DROP})
        self.check(rule_id, SAT, statement={"date": "2026-03-02", "given_before_consent": True})
        self.check(rule_id, SAT, statement={"date": "2026-03-02", "time": "09:00"}, consent={"time": "10:00"})
        self.check(rule_id, NOT, statement={"date": "2026-03-02", "time": "11:00"}, consent={"time": "10:00"})

    def test_content_flags(self):
        for name, field in (("CONSPICUOUS", "clear_and_conspicuous"), ("PAPER-OPTION", "states_paper_option"),
                            ("WITHDRAWAL-PROCEDURE", "describes_withdrawal_procedure"),
                            ("CONTACT-UPDATE", "describes_contact_update"), ("PAPER-COPY", "states_paper_copy_method"),
                            ("PAPER-COPY-FEE", "states_paper_copy_fee")):
            rule_id = f"ESIGN-STATEMENT-{name}"
            self.check(rule_id, NOT, statement={field: False})
            self.check(rule_id, UNABLE, statement={field: DROP})

    def test_withdrawal_right(self):
        rule_id = "ESIGN-STATEMENT-WITHDRAWAL-RIGHT"
        self.check(rule_id, SAT, withdrawal_terms=[], statement={"withdrawal_terms_stated": DROP})
        self.check(rule_id, NOT, statement={"states_withdrawal_right": False})
        self.check(rule_id, NOT, statement={"withdrawal_terms_stated": []})
        self.check(rule_id, UNABLE, statement={"states_withdrawal_right": DROP})
        self.check(rule_id, UNABLE, statement={"withdrawal_terms_stated": DROP})
        self.check(rule_id, UNABLE, withdrawal_terms=DROP)

    def test_consent_scope(self):
        rule_id = "ESIGN-STATEMENT-CONSENT-SCOPE"
        self.check(rule_id, SAT, statement={"consent_scope": "one_transaction", "categories_identified": DROP})
        self.check(rule_id, NOT, statement={"consent_scope": "not_stated"})
        self.check(rule_id, NOT, statement={"categories_identified": False})
        self.check(rule_id, UNABLE, statement={"consent_scope": DROP})
        self.check(rule_id, UNABLE, statement={"categories_identified": DROP})


class HardwareStatementTests(RuleTests):
    ID = "ESIGN-HARDWARE-SOFTWARE-STATEMENT"

    def test_satisfied(self):
        self.check(self.ID, SAT)

    def test_same_day_requirements_statement_uses_the_recorded_times(self):
        for shown_at, expected in (("09:00", SAT), ("10:00", UNABLE), ("11:00", NOT)):
            with self.subTest(shown_at=shown_at):
                self.check(self.ID, expected, hardware_statement={"date": "2026-03-02", "time": shown_at},
                           consent={"time": "10:00"})

    def test_not_satisfied(self):
        for changes in ({"provided": False}, {"date": "2026-03-03"}, {"states_access_requirements": False},
                        {"states_retention_requirements": False}):
            self.check(self.ID, NOT, hardware_statement=changes)

    def test_unable(self):
        for changes in ({"provided": DROP}, {"date": "2026-03-02"}, {"date": DROP},
                        {"states_access_requirements": DROP}):
            self.check(self.ID, UNABLE, hardware_statement=changes)


class AccessTests(RuleTests):
    ID = "ESIGN-ACCESS-DEMONSTRATION"
    PAPER = {"manner": "paper", "electronic_confirmation": True, "confirmation_date": "2026-03-03"}

    def test_satisfied(self):
        self.check(self.ID, SAT)
        self.check(self.ID, SAT, consent=self.PAPER)

    def test_not_satisfied(self):
        self.check(self.ID, NOT, consent={"manner": "paper", "electronic_confirmation": False})
        self.check(self.ID, NOT, consent={"manner": "oral", "electronic_confirmation": False})
        self.check(self.ID, NOT, consent={"shows_access": False})

    def test_review_required(self):
        self.check(self.ID, REVIEW, consent={"form_used": "web-portal"})
        self.check(self.ID, REVIEW, consent={"form_used": "web-portal", "shows_access": DROP})
        self.check(self.ID, REVIEW, consent=merge(self.PAPER, {"confirmation_date": "2026-03-06"}))

    def test_equal_forms_without_an_access_result_are_unable(self):
        # Probe P9.
        record = evaluate_esign(case(consent={"shows_access": DROP}))
        self.assertEqual(outcomes(record)[self.ID], UNABLE)
        self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["consent.shows_access"])
        self.assertEqual((record["compliance_result"], record["determination_status"]), ("Potential Issue", "Determined"))

    def test_access_ignores_the_date_and_form_of_an_exempt_record(self):
        early = item(id="appraisal-notice", date="2026-03-01", electronic_form="html")
        self.check(self.ID, REVIEW, consent=self.PAPER, electronic_records=[early, item()])
        exempt = merge(early, {"consent_exemption_cite": "12 CFR 1002.4(d)(2)"})
        self.check(self.ID, SAT, consent=self.PAPER, electronic_records=[exempt, item()])
        self.assertNotIn(self.ID, run(electronic_records=[exempt]))

    def test_unable(self):
        self.check(self.ID, UNABLE, consent={"manner": DROP})
        self.check(self.ID, UNABLE, consent={"form_used": DROP})
        self.check(self.ID, UNABLE, consent={"given": DROP})
        self.check(self.ID, UNABLE, consent={"manner": "paper"})
        self.check(self.ID, UNABLE, consent=merge(self.PAPER, {"confirmation_date": DROP}))
        # Probe P12: a confirmation on the date of the first record, with no recorded order.
        self.check(self.ID, UNABLE, consent=merge(self.PAPER, {"confirmation_date": "2026-03-05"}))
        self.check(self.ID, SAT, consent=merge(self.PAPER, {"confirmation_date": "2026-03-05", "confirmation_before_record": True}))
        self.check(self.ID, REVIEW, consent=merge(self.PAPER, {"confirmation_date": "2026-03-05", "confirmation_before_record": False}))
        self.check(self.ID, UNABLE, electronic_records=[item(electronic_form=DROP)])
        self.check(self.ID, UNABLE, electronic_records=[])


class ChangeTests(RuleTests):
    def test_does_not_apply(self):
        result = run()
        for rule_id in CHANGE:
            self.assertEqual(result[rule_id], NA)

    def test_unable_when_the_change_is_not_recorded(self):
        result = run(change=DROP)
        for rule_id in CHANGE:
            self.assertEqual(result[rule_id], UNABLE)

    def test_satisfied(self):
        result = run_changed()
        for rule_id in CHANGE:
            self.assertEqual(result[rule_id], SAT)

    def test_an_empty_record_list_leaves_the_change_timing_unknown(self):
        # Probe P4b.
        record = evaluate_esign(merge(changed(), {"electronic_records": []}))
        result = outcomes(record)
        self.assertEqual(result[CHANGE[0]], UNABLE)
        self.assertEqual(result[CHANGE[1]], SAT)
        self.assertEqual(result[CHANGE[2]], UNABLE)
        self.assertEqual([fact["field"] for fact in record["missing_facts"]], ["electronic_records"])

    def test_requirements_statement(self):
        rule_id = CHANGE[0]
        for changes in ({"provided": False}, {"states_access_requirements": False}, {"date": "2026-03-06"}):
            self.check_change(rule_id, NOT, revised_statement=changes)
        for changes in ({"provided": DROP}, {"date": DROP}, {"states_retention_requirements": DROP}):
            self.check_change(rule_id, UNABLE, revised_statement=changes)
        self.check_change(rule_id, UNABLE, date=DROP)

    def test_revised_statement_on_the_date_of_the_next_record(self):
        # Probe P16: the same date with no recorded order is not compliance.
        same_day = {"date": "2026-03-05"}
        self.check_change(CHANGE[0], UNABLE, revised_statement=same_day)
        self.check_change(CHANGE[0], SAT, revised_statement=merge(same_day, {"given_before_next_record": True}))
        self.check_change(CHANGE[0], NOT, revised_statement=merge(same_day, {"given_before_next_record": False}))

    def test_confirmation_before_the_change_fails(self):
        # Probe P3b: the confirmation is before the change.
        self.check_change(CHANGE[2], NOT, date="2026-03-04", new_confirmation={"date": "2026-03-02"})
        self.check_change(CHANGE[2], NOT, date="2026-03-04", new_confirmation={"date": "2026-03-04", "after_change": False})

    def test_confirmation_before_the_revised_statement_fails(self):
        # Probe P3: the confirmation is two days before the revised statement.
        self.check_change(CHANGE[2], NOT, date="2026-03-02",
                          revised_statement={"date": "2026-03-04"}, new_confirmation={"date": "2026-03-02"})
        self.check_change(CHANGE[2], NOT, new_confirmation={"date": "2026-03-04", "after_revised_statement": False})

    def test_confirmation_on_the_date_of_the_change_or_statement_is_unable(self):
        # Probe P16: the same date with no recorded order is not compliance.
        self.check_change(CHANGE[2], UNABLE, new_confirmation={"date": "2026-03-04"})
        self.check_change(CHANGE[2], SAT, new_confirmation={"date": "2026-03-04", "after_change": True,
                                                            "after_revised_statement": True, "before_next_record": True})
        self.check_change(CHANGE[2], UNABLE, new_confirmation={"before_next_record": DROP})
        self.check_change(CHANGE[2], NOT, new_confirmation={"before_next_record": False})
        self.check_change(CHANGE[2], SAT, time="09:00", revised_statement={"time": "09:30"},
                          new_confirmation={"date": "2026-03-04", "time": "10:00"})

    def test_withdrawal_terms(self):
        rule_id = CHANGE[1]
        self.check_change(rule_id, SAT, applied_withdrawal_terms=[{"id": "paper-fee", "kind": "condition"}])
        self.check_change(rule_id, NOT, revised_statement={"states_withdrawal_right": False})
        self.check_change(rule_id, NOT, applied_withdrawal_terms=[{"id": "paper-fee", "kind": "fee"}])
        self.check_change(rule_id, NOT, applied_withdrawal_terms=[{"id": "new", "kind": "consequence"}])
        self.check_change(rule_id, UNABLE, revised_statement={"states_withdrawal_right": DROP})
        self.check_change(rule_id, UNABLE, applied_withdrawal_terms=DROP)

    def test_new_demonstration(self):
        rule_id = CHANGE[2]
        for changes in ({"given_electronically": False}, {"shows_access": False}, {"date": "2026-03-06"}):
            self.check_change(rule_id, NOT, new_confirmation=changes)
        for changes in ({"given_electronically": DROP}, {"shows_access": DROP}, {"date": DROP}):
            self.check_change(rule_id, UNABLE, new_confirmation=changes)


class ReceiptTests(RuleTests):
    ID = "ESIGN-RECEIPT-ACKNOWLEDGMENT"

    def test_outcomes(self):
        no_requirement = item(id="r2")
        confirmed = item(required_by_prior_law=True, method_provided_it=True)
        self.check(self.ID, NA, electronic_records=[item(), no_requirement])
        self.check(self.ID, SAT, electronic_records=[confirmed, no_requirement])
        failed = item(id="r2", required_by_prior_law=True, method_provided_it=False)
        self.check(self.ID, NOT, electronic_records=[confirmed, failed])
        unknown = item(id="r3", required_by_prior_law=DROP)
        self.check(self.ID, NOT, electronic_records=[confirmed, unknown, failed])
        self.check(self.ID, UNABLE, electronic_records=DROP)
        self.check(self.ID, UNABLE, electronic_records=[])

    def test_missing_facts_name_the_record_and_the_fact(self):
        unknown = item(required_by_prior_law=DROP)
        needed = item(id="r2", required_by_prior_law=True)
        record = evaluate_esign(case(electronic_records=[unknown, needed]))
        self.assertEqual(outcomes(record)[self.ID], UNABLE)
        self.assertEqual([entry["field"] for entry in record["missing_facts"]],
                         ["electronic_records.0.required_by_prior_law", "electronic_records.1.method_provided_it"])


class OralTests(RuleTests):
    ID = "ESIGN-ORAL-COMMUNICATION"

    def test_satisfied(self):
        self.check(self.ID, SAT)
        self.check(self.ID, SAT, electronic_records=[item(form="oral_recording", electronic_only=False)])

    def test_not_satisfied_and_review(self):
        oral = item(form="oral_recording", oral_permitted_by_other_law=False)
        self.check(self.ID, NOT, electronic_records=[oral])
        self.check(self.ID, REVIEW, electronic_records=[merge(oral, {"oral_permitted_by_other_law": True})])

    def test_unable(self):
        self.check(self.ID, UNABLE, electronic_records=DROP)
        self.check(self.ID, UNABLE, electronic_records=[item(form=DROP)])
        self.check(self.ID, UNABLE, electronic_records=[item(form="oral_communication")])
        self.check(self.ID, UNABLE, electronic_records=[
            item(form="oral_communication", required_record=DROP, oral_permitted_by_other_law=False)])


class RetainableTests(RuleTests):
    ID = "ESIGN-RECORD-RETAINABLE"

    def test_outcomes(self):
        self.check(self.ID, SAT)
        self.check(self.ID, REVIEW, electronic_records=[item(retainable=False)])
        self.check(self.ID, REVIEW, electronic_records=[item(retainable=DROP), item(id="r2", retainable=False)])
        self.check(self.ID, UNABLE, electronic_records=[item(retainable=DROP)])
        self.check(self.ID, UNABLE, electronic_records=[item(retainable=False, required_record=DROP)])
        self.check(self.ID, UNABLE, electronic_records=DROP)

    def test_a_record_that_is_not_retainable_needs_review(self):
        record = evaluate_esign(case(electronic_records=[item(), item(id="portal-disclosure", retainable=False)]))
        result = next(rule for rule in record["rule_results"] if rule["rule_id"] == self.ID)
        self.assertEqual(result["outcome"], REVIEW)
        self.assertIn("portal-disclosure", result["message"])
        self.assertEqual((record["compliance_result"], record["determination_status"]), ("Potential Issue", "Review Required"))


class SampleCaseTests(unittest.TestCase):
    """The sample cases of the fixture. The shared loan files get them in a later step."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((Path(__file__).parent / "fixtures" / "regimes" / "esign.json").read_text(encoding="utf-8"))

    def test_the_failing_case(self):
        record = evaluate_esign(self.cases["fails"])
        self.assertEqual((record["final_classification"], record["compliance_result"]), ("Covered", "Non-Compliant"))
        found = outcomes(record)
        self.assertEqual(found.pop("ESIGN-COVERAGE"), APPLIES)
        self.assertEqual(len(found), 19)  # Each requirement other than the coverage rule.
        self.assertEqual(found.pop(RetainableTests.ID), REVIEW)
        self.assertEqual({rule_id: o for rule_id, o in found.items() if o not in (NOT, UNABLE)}, {})
        self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("esign", m["field"]).generic], [])
        self.assertEqual([r for r in outcomes(record) if resolve_rule(r).generic], [])
        lines = examiner.render(record, "esign")
        self.assertEqual({rule_id for line in lines for rule_id in line["rule_ids"]},
                         set(found) | {RetainableTests.ID})
        self.assertTrue(all(line["form"] == "line" and line["words"] <= 60 for line in lines))
        self.assertFalse(examiner.over_page([line["text"] for line in lines], len(found) + 1))
        sheet = loan_officer.render(record)
        self.assertEqual(sheet["needed_from_customer"], [])
        self.assertEqual({rule_id for item in sheet["refer_to_compliance"] for rule_id in item["rule_ids"]},
                         set(found) | {RetainableTests.ID})
        sheet_lines = loan_officer.sheet_lines("E-SIGN", sheet)
        self.assertIn("With others:", sheet_lines)
        self.assertTrue(all(len(line.split()) <= 30 for line in sheet_lines))

    def test_the_case_that_is_not_covered(self):
        for name in ("not_applicable", "agricultural_individual"):
            with self.subTest(name=name):
                record = evaluate_esign(self.cases[name])
                self.assertEqual((record["final_classification"], record["compliance_result"]),
                                 ("Not Covered", "Not Applicable"))

    def test_each_missing_fact_has_words(self):
        """A case with the parts present and their facts absent reports the facts. Each has a catalog entry."""
        empty_parts = {"review_date": "2026-06-01", "electronic_records": [{}], "consent": {"manner": "paper"},
                       "withdrawal": {"withdrew": True}, "change": {"occurred": True}}
        for sample in ({"review_date": "2026-06-01"}, empty_parts):
            record = evaluate_esign(sample)
            self.assertEqual([m["field"] for m in record["missing_facts"] if resolve_field("esign", m["field"]).generic], [])
            examiner.render(record, "esign")

    def test_shared_missing_facts_have_labels_for_each_rule(self):
        joint = joint_case()
        joint["consumers"][1]["consent"] = merge(joint["consumers"][1]["consent"], {"date": DROP, "shows_access": DROP})
        samples = (
            (case(consent={"given": DROP}), "consent.given", (ConsentTests.ID, AccessTests.ID)),
            (case(consent={"given": False}), "consent.given", ("ESIGN-STATEMENT-TIMING", HardwareStatementTests.ID)),
            (case(electronic_records=[item(required_record=DROP, retainable=False)]),
             "electronic_records.0.required_record", (RetainableTests.ID,)),
            (merge(changed(), {"electronic_records": []}), "electronic_records", (CHANGE[0], CHANGE[2])),
            (joint, "consumers.1.consent.date", (ConsentTests.ID, "ESIGN-STATEMENT-TIMING", HardwareStatementTests.ID)),
            (joint, "consumers.1.consent.shows_access", (AccessTests.ID,)),
            (case(electronic_records=[item(required_by_prior_law=True)]),
             "electronic_records.0.method_provided_it", (ReceiptTests.ID,)),
        )
        for sample, field, rule_ids in samples:
            record = evaluate_esign(sample)
            entry = resolve_field("esign", field)
            self.assertFalse(entry.generic, field)
            self.assertEqual(entry.route, "refer")
            self.assertTrue(entry.source, field)
            findings = {finding["rule_id"]: finding for finding in examiner.findings(record)}
            for rule_id in rule_ids:
                with self.subTest(field=field, rule_id=rule_id):
                    finding = findings[rule_id]
                    self.assertEqual(finding["outcome"], UNABLE)
                    self.assertIn(entry.label, examiner.not_recorded(finding, record, "esign"))

    def test_each_catalog_cite_is_the_citations_of_the_requirement(self):
        spec = (Path(__file__).parents[1] / "specs" / "regimes" / "esign.md").read_text(encoding="utf-8")
        for section in spec.split("\n### ")[1:]:
            rule_id = section.split("\n", 1)[0]
            block = yaml.safe_load(section.split("```yaml\n", 1)[1].split("```", 1)[0])
            self.assertEqual(resolve_rule(rule_id).cite, "; ".join(a["cite"] for a in block["authority"]), rule_id)


class SchemaTests(unittest.TestCase):
    def test_an_unknown_value_is_rejected(self):
        with self.assertRaises(EvaluatorValidationError):
            evaluate_esign(case(consent={"manner": "silence"}))

    def test_an_unpinned_exemption_is_rejected(self):
        with self.assertRaises(EvaluatorValidationError):
            evaluate_esign(case(electronic_records=[item(consent_exemption_cite="12 CFR 1026.17(a)(1)")]))

    def test_consumer_list_and_single_consumer_objects_cannot_mix(self):
        for field in ("consent", "statement", "hardware_statement", "withdrawal", "change"):
            with self.subTest(field=field), self.assertRaises(EvaluatorValidationError):
                evaluate_esign(joint_case(**{field: {}}))


ContractTests = contract_tests("esign", evaluate_esign, validate_esign_rule_pack, validate_esign_decision_record,
                               server, case, [])

if __name__ == "__main__":
    unittest.main()

class CurrentContinuityESignTests(unittest.TestCase):
    def test_consent_withdrawal_and_paper_trigger(self):
        from compliance_mcp.esign.current import evaluate_current_trigger
        evidence = {'review_at': '2027-03-03T12:00:00Z', 'document_kind': 'ordinary_disclosure',
                    'delivery_method': 'electronic', 'delivery_verified': True,
                    'delivery_at': '2027-03-03T10:00:00Z', 'consent_at': '2027-03-03T09:00:00Z',
                    'consent_verified': True, 'withdrawal_history_complete': True}
        self.assertEqual(evaluate_current_trigger(evidence)['delivery'], 'consent_and_delivery_recorded')
        evidence['withdrawal_received_at'] = '2027-03-03T09:30:00Z'
        self.assertEqual(evaluate_current_trigger(evidence)['disposition'], 'review')
        evidence.update(document_kind='primary_residence_foreclosure', delivery_method='paper')
        self.assertEqual(evaluate_current_trigger(evidence)['delivery'], 'paper_recorded')
        evidence['delivery_verified'] = False
        self.assertEqual(evaluate_current_trigger(evidence)['disposition'], 'review')
        with patch('compliance_common.rdd_continuity.select_setting_with_continuity', return_value=None):
            self.assertEqual(evaluate_current_trigger(evidence)['disposition'], 'review')

    def test_authenticated_agreement_and_transition_lineage(self):
        from compliance_mcp.esign.current import review_authenticated_transition
        from test_esign_current_transition import case
        event = case()
        agreement = {'request_ref': 'ref-request', 'person_ref': 'ref-consumer', 'document_class_ref': 'ref-class',
                     'consent_ref': 'ref-consent', 'agreement_ref': 'ref-agreement', 'agreement_version': 'ref-v1',
                     'demonstration_ref': 'ref-demonstration', 'receipt_ref': 'ref-receipt', 'affirmative': True,
                     'reasonable_demonstration_verified': True, 'receipt_verified': True,
                     'agreement_at': '2027-03-03T07:00:00Z', 'demonstration_at': '2027-03-03T07:10:00Z',
                     'receipt_at': '2027-03-03T07:20:00Z'}
        value = {'transition': event, 'agreement': agreement}
        self.assertEqual(review_authenticated_transition(value)['disposition'], 'evidence_recorded')
        agreement['person_ref'] = 'ref-other'
        self.assertEqual(review_authenticated_transition(value)['disposition'], 'review')
        self.assertEqual(review_authenticated_transition({})['disposition'], 'review')
