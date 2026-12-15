import unittest

from compliance_mcp.vmi import evaluate_vmi, validate_vmi_decision_record, validate_vmi_rule_pack
from compliance_mcp.vmi.server import server
from evaluator_contract import contract_tests, outcomes

PROVIDED = {"requested": True, "provided": True}
ITEMS = {k: dict(PROVIDED) for k in ("ethnicity", "race", "sex", "marital_status", "age")}
ITEMS["marital_status"]["terms_valid"] = True
FIREWALL = {"underwriting_access_restricted": True, "decision_makers_without_access": True, "audit_logging": True}


def case(**changes):
    value = dict(evaluation_date="2024-05-01", written_application=True, applicant_natural_person=True, primarily_purchase_or_refinance=True, principal_residence=True, secured_by_dwelling=True, dwelling_units=1,
                 hmda_reportable=True, application_channel="face_to_face", monitoring={"disclosure_given": True, "items": {k: dict(v) for k, v in ITEMS.items()}},
                 data_use={"used_in_underwriting": False}, firewall=dict(FIREWALL))
    value.update(changes)
    return value


def with_item(name, **item):
    c = case()
    c["monitoring"]["items"][name] = item
    return c


class VMIRequirementTests(unittest.TestCase):
    def test_fully_collected_is_proper(self):
        r = evaluate_vmi(case())
        self.assertEqual((r["final_classification"], r["compliance_result"], r["vmi_evaluation"]["collection_required"]), ("VMI Collected Properly", "Compliant", True))

    def test_required_only_for_purchase_or_refinance_of_a_1_to_4_unit_principal_residence_secured_by_it(self):
        for field, value in (("primarily_purchase_or_refinance", False), ("principal_residence", False), ("secured_by_dwelling", False), ("dwelling_units", 5)):
            with self.subTest(field=field):
                self.assertFalse(evaluate_vmi(case(**{field: value}))["vmi_evaluation"]["collection_required"])
        self.assertTrue(evaluate_vmi(case(dwelling_units=4))["vmi_evaluation"]["collection_required"])

    def test_not_required_is_permitted_when_hmda_reportable_else_not_required(self):
        self.assertEqual(evaluate_vmi(case(principal_residence=False))["final_classification"], "VMI Permitted")
        r = evaluate_vmi(case(principal_residence=False, hmda_reportable=False, monitoring={}))
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("VMI Not Required", "Not Applicable"))

    def test_marital_status_for_individual_unsecured_credit_is_prohibited(self):
        r = evaluate_vmi(case(principal_residence=False, individual_unsecured=True, community_property=False))
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Prohibited Information Request", "Non-Compliant"))
        self.assertEqual(evaluate_vmi(case(principal_residence=False, individual_unsecured=True, community_property=True))["final_classification"], "VMI Permitted")

    def test_a_permitted_collection_with_no_other_tested_duty_is_not_applicable(self):
        r = evaluate_vmi(case(principal_residence=False, monitoring={}))
        self.assertEqual((outcomes(r)["VMI-PERMITTED"], r["final_classification"], r["compliance_result"]), ("applies", "VMI Permitted", "Not Applicable"))

    def test_a_failed_rule_gives_one_of_three_classifications(self):
        prohibited = evaluate_vmi(not_required(monitoring={"items": {"sex": dict(PROVIDED)}}))
        self.assertEqual((prohibited["final_classification"], prohibited["determination_status"], prohibited["compliance_result"]), ("Prohibited Information Request", "Determined", "Non-Compliant"))
        deficiency = evaluate_vmi(with_item("age", requested=False))
        self.assertEqual((deficiency["final_classification"], deficiency["determination_status"], deficiency["compliance_result"]), ("VMI Collection Deficiency", "Determined", "Non-Compliant"))
        policy = evaluate_vmi(case(firewall={**FIREWALL, "audit_logging": False}))
        self.assertEqual((outcomes(policy)["VMI-FIREWALL"], policy["final_classification"], policy["determination_status"], policy["compliance_result"]), ("not_satisfied", "Policy Exception", "Determined", "Potential Issue"))
        both = evaluate_vmi(case(data_use={"used_in_underwriting": True}, monitoring={**case()["monitoring"], "items": {**case()["monitoring"]["items"], "age": {"requested": False}}}))
        self.assertEqual(both["final_classification"], "VMI Collection Deficiency")

    def test_a_failed_rule_with_coverage_not_determined_is_potential_issue_and_unable_to_determine(self):
        value = case(firewall={**FIREWALL, "audit_logging": False})
        del value["principal_residence"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-COVERAGE"], outcomes(r)["VMI-FIREWALL"]), ("unable_to_determine", "not_satisfied"))
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_a_conflict_in_an_item_has_its_own_missing_field(self):
        r = evaluate_vmi(with_item("race", requested=True, provided=True, declined=True, declination_noted=True))
        self.assertIn("monitoring.items.race.answer_or_declination", [m["field"] for m in r["missing_facts"]])
        self.assertNotIn("monitoring.items.race", [m["field"] for m in r["missing_facts"]])

    def test_a_coverage_that_does_not_apply_asks_for_no_coverage_fact(self):
        value = case(dwelling_units=5)
        del value["primarily_purchase_or_refinance"]
        r = evaluate_vmi(value)
        self.assertEqual(outcomes(r)["VMI-COVERAGE"], "does_not_apply")
        self.assertEqual([m["field"] for m in r["missing_facts"] if m["field"] in ("primarily_purchase_or_refinance", "principal_residence")], [])

    def test_an_applicant_that_is_not_a_natural_person_has_no_duty_to_request(self):
        r = evaluate_vmi(case(applicant_natural_person=False, monitoring={"items": {"marital_status": {"requested": False}}}))
        self.assertEqual((outcomes(r)["VMI-COVERAGE"], r["vmi_evaluation"]["collection_required"]), ("does_not_apply", False))
        self.assertNotIn("VMI-REQUEST-MARITAL-STATUS", outcomes(r))
        self.assertNotEqual(r["compliance_result"], "Non-Compliant")

    def test_written_application_has_three_outcomes(self):
        self.assertEqual(outcomes(evaluate_vmi(case()))["VMI-WRITTEN-APPLICATION"], "satisfied")
        r = evaluate_vmi(case(written_application=False))
        self.assertEqual((outcomes(r)["VMI-WRITTEN-APPLICATION"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))
        value = case()
        del value["written_application"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-WRITTEN-APPLICATION"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("written_application", [m["field"] for m in r["missing_facts"]])

    def test_written_application_is_not_tested_when_collection_is_not_required(self):
        self.assertNotIn("VMI-WRITTEN-APPLICATION", outcomes(evaluate_vmi(case(principal_residence=False, written_application=False))))

    def test_a_joint_application_with_no_co_applicant_record_is_unable_to_determine(self):
        r = evaluate_vmi(case(co_applicant_present=True))
        self.assertEqual((outcomes(r)["VMI-CO-APPLICANT"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("co_applicant_monitoring", [m["field"] for m in r["missing_facts"]])
        for value in (False, None):
            with self.subTest(co_applicant_present=value):
                r = evaluate_vmi(case(co_applicant_present=value) if value is not None else case())
                self.assertNotIn("VMI-CO-APPLICANT", outcomes(r))
                self.assertEqual(r["compliance_result"], "Compliant")

    def test_an_unrecorded_natural_person_fact_is_unable_to_determine(self):
        value = case()
        del value["applicant_natural_person"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-COVERAGE"], r["final_classification"]), ("unable_to_determine", "Unable To Determine"))
        self.assertIn("applicant_natural_person", [m["field"] for m in r["missing_facts"]])

    def test_a_claimed_exception_to_the_duty_to_request_is_reviewed_not_assumed(self):
        for claim in ("same_creditor_refinancing", "loan_shopping_service"):
            with self.subTest(claim=claim):
                r = evaluate_vmi(case(monitoring={"items": {"marital_status": {"requested": False}}}, **{claim: True}))
                self.assertEqual(outcomes(r)["VMI-REQUEST-EXCEPTION"], "review_required")
                self.assertFalse({k for k in outcomes(r) if k.startswith(("VMI-REQUEST-M", "VMI-DISCLOSURE", "VMI-OBSERVATION"))})
                self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("VMI Required", "Review Required", "Potential Issue"))
        self.assertNotIn("VMI-REQUEST-EXCEPTION", outcomes(evaluate_vmi(case(same_creditor_refinancing=False))))

    def test_missing_coverage_facts_are_unable_to_determine(self):
        value = case()
        del value["principal_residence"]
        r = evaluate_vmi(value)
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))


class VMIItemTests(unittest.TestCase):
    def test_any_item_not_requested_is_a_deficiency(self):
        for name in ("ethnicity", "race", "sex", "marital_status", "age"):
            with self.subTest(name=name):
                r = evaluate_vmi(with_item(name, requested=False))
                self.assertEqual((outcomes(r)[f"VMI-REQUEST-{name.upper().replace('_', '-')}"], r["final_classification"], r["compliance_result"]), ("not_satisfied", "VMI Collection Deficiency", "Non-Compliant"))

    def test_the_samples_marital_status_gap_is_a_deficiency(self):
        r = evaluate_vmi(with_item("marital_status", requested=False))
        self.assertIn("marital status", [x["message"] for x in r["rule_results"] if x["outcome"] == "not_satisfied"][0].lower())

    def test_declination_must_be_noted_on_the_form(self):
        noted = evaluate_vmi(with_item("age", requested=True, declined=True, declination_noted=True))
        self.assertEqual(outcomes(noted)["VMI-REQUEST-AGE"], "satisfied")
        self.assertEqual(outcomes(evaluate_vmi(with_item("age", requested=True, declined=True, declination_noted=False)))["VMI-REQUEST-AGE"], "not_satisfied")
        self.assertEqual(outcomes(evaluate_vmi(with_item("age", requested=True, declined=True)))["VMI-REQUEST-AGE"], "unable_to_determine")
        self.assertEqual(outcomes(evaluate_vmi(with_item("age", requested=True)))["VMI-REQUEST-AGE"], "unable_to_determine")

    def test_declined_ethnicity_race_sex_need_observation_or_surname(self):
        base = dict(requested=True, declined=True, declination_noted=True)
        self.assertEqual(outcomes(evaluate_vmi(with_item("race", observation_or_surname_noted=True, **base)))["VMI-OBSERVATION-RACE"], "satisfied")
        self.assertEqual(outcomes(evaluate_vmi(with_item("race", observation_or_surname_noted=False, **base)))["VMI-OBSERVATION-RACE"], "not_satisfied")
        phone = with_item("race", observation_or_surname_noted=False, **base)
        phone["application_channel"] = "telephone"
        self.assertEqual(outcomes(evaluate_vmi(phone))["VMI-OBSERVATION-RACE"], "review_required")
        self.assertNotIn("VMI-OBSERVATION-AGE", outcomes(evaluate_vmi(with_item("age", **base))))

    def test_a_blank_item_by_mail_or_online_needs_no_special_request(self):
        for channel in ("mail", "online"):
            with self.subTest(channel=channel):
                value = with_item("ethnicity", requested=True)
                value["application_channel"] = channel
                r = evaluate_vmi(value)
                self.assertEqual(outcomes(r)["VMI-REQUEST-ETHNICITY"], "satisfied")
                self.assertNotIn("monitoring.items.ethnicity", [m["field"] for m in r["missing_facts"]])

    def test_a_blank_item_in_person_by_telephone_by_video_or_with_no_channel_stays_open(self):
        for channel in ("face_to_face", "telephone", "online_video", None):
            with self.subTest(channel=channel):
                value = with_item("ethnicity", requested=True)
                if channel is None:
                    del value["application_channel"]
                else:
                    value["application_channel"] = channel
                self.assertEqual(outcomes(evaluate_vmi(value))["VMI-REQUEST-ETHNICITY"], "unable_to_determine")

    def test_a_video_application_counts_as_face_to_face_for_the_note(self):
        value = with_item("sex", requested=True, declined=True, declination_noted=True, observation_or_surname_noted=False)
        for channel, expected in (("online_video", "not_satisfied"), ("online", "review_required"), ("mail", "review_required")):
            with self.subTest(channel=channel):
                value["application_channel"] = channel
                self.assertEqual(outcomes(evaluate_vmi(value))["VMI-OBSERVATION-SEX"], expected)

    def test_an_unrecorded_channel_gives_unable_to_determine_with_the_missing_channel(self):
        value = with_item("sex", requested=True, declined=True, declination_noted=True, observation_or_surname_noted=False)
        del value["application_channel"]
        r = evaluate_vmi(value)
        self.assertEqual(outcomes(r)["VMI-OBSERVATION-SEX"], "unable_to_determine")
        self.assertIn("application_channel", [m["field"] for m in r["missing_facts"]])

    def test_marital_terms_and_disclosure(self):
        self.assertEqual(outcomes(evaluate_vmi(with_item("marital_status", requested=True, provided=True, terms_valid=False)))["VMI-MARITAL-TERMS"], "not_satisfied")
        no_disclosure = case()
        no_disclosure["monitoring"]["disclosure_given"] = False
        self.assertEqual(outcomes(evaluate_vmi(no_disclosure))["VMI-DISCLOSURE"], "not_satisfied")
        unknown = case()
        del unknown["monitoring"]["disclosure_given"]
        self.assertEqual(evaluate_vmi(unknown)["final_classification"], "Potential Issue")

    def test_no_record_of_a_request_is_a_potential_issue(self):
        value = case()
        del value["monitoring"]
        r = evaluate_vmi(value)
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("VMI Required", "Potential Issue"))

    def test_substitute_monitoring_program_is_reviewed_not_assumed(self):
        r = evaluate_vmi(case(substitute_monitoring_program=True))
        self.assertEqual((r["final_classification"], r["determination_status"]), ("VMI Required", "Review Required"))


class VMIOpenCaseTests(unittest.TestCase):
    def test_an_absent_item_object_is_unable_to_determine_with_its_missing_field(self):
        value = case()
        del value["monitoring"]["items"]["age"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-REQUEST-AGE"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("monitoring.items.age", [m["field"] for m in r["missing_facts"]])

    def test_a_requested_value_of_null_is_unable_to_determine_with_its_missing_field(self):
        r = evaluate_vmi(with_item("sex", requested=None, provided=True))
        self.assertEqual((outcomes(r)["VMI-REQUEST-SEX"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("monitoring.items.sex.requested", [m["field"] for m in r["missing_facts"]])
        self.assertNotIn("VMI-OBSERVATION-SEX", outcomes(r))

    def test_coverage_with_only_the_dwelling_units_absent_is_unable_to_determine(self):
        value = case()
        del value["dwelling_units"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-COVERAGE"], r["vmi_evaluation"]["collection_required"]), ("unable_to_determine", None))
        self.assertEqual([m["field"] for m in r["missing_facts"] if m["field"] in ("dwelling_units", "principal_residence", "secured_by_dwelling")], ["dwelling_units"])
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine", "Unable To Determine"))

    def test_each_classification_has_its_determination_status(self):
        no_record = case()
        del no_record["monitoring"]
        unknown = case()
        del unknown["monitoring"]["disclosure_given"]
        expected = (
            (case(), ("VMI Collected Properly", "Determined", "Compliant")),
            (case(principal_residence=False), ("VMI Permitted", "Determined", "Compliant")),
            (case(principal_residence=False, monitoring={}), ("VMI Permitted", "Determined", "Not Applicable")),
            (not_required(monitoring={}), ("VMI Not Required", "Determined", "Not Applicable")),
            (case(substitute_monitoring_program=True), ("VMI Required", "Review Required", "Potential Issue")),
            (no_record, ("VMI Required", "Determined", "Potential Issue")),
            (unknown, ("Potential Issue", "Determined", "Potential Issue")),
            (with_item("age", requested=False), ("VMI Collection Deficiency", "Determined", "Non-Compliant")),
            (not_required(monitoring={"items": {"sex": dict(PROVIDED)}}), ("Prohibited Information Request", "Determined", "Non-Compliant")),
            (case(data_use={"used_in_underwriting": True}), ("Policy Exception", "Determined", "Potential Issue")),
        )
        for value, result in expected:
            with self.subTest(result=result):
                r = evaluate_vmi(value)
                self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), result)
        missing = case()
        del missing["principal_residence"]
        r = evaluate_vmi(missing)
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Unable To Determine",) * 3)

    def test_marital_terms_are_tested_when_coverage_is_unknown_and_the_credit_is_secured(self):
        value = with_item("marital_status", requested=True, provided=True, terms_valid=False)
        del value["principal_residence"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-COVERAGE"], outcomes(r)["VMI-MARITAL-TERMS"]), ("unable_to_determine", "not_satisfied"))
        self.assertEqual((r["final_classification"], r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine", "Potential Issue"))

    def test_marital_terms_are_not_tested_when_coverage_and_unsecured_credit_are_both_unknown(self):
        value = only_marital()
        del value["principal_residence"], value["secured_by_dwelling"]
        r = evaluate_vmi(value)
        self.assertEqual(outcomes(r)["VMI-COVERAGE"], "unable_to_determine")
        self.assertNotIn("VMI-MARITAL-TERMS", outcomes(r))


class VMIPolicyRuleTests(unittest.TestCase):
    def test_use_in_underwriting_and_firewall_are_policy_rules(self):
        used = case(data_use={"used_in_underwriting": True})
        r = evaluate_vmi(used)
        self.assertEqual((outcomes(r)["VMI-USE"], r["final_classification"]), ("not_satisfied", "Policy Exception"))
        self.assertEqual({x["basis"] for x in r["rule_results"] if x["rule_id"] in ("VMI-USE", "VMI-FIREWALL")}, {"institution_policy"})
        for key in FIREWALL:
            broken = case(firewall={**FIREWALL, key: False})
            self.assertEqual(outcomes(evaluate_vmi(broken))["VMI-FIREWALL"], "not_satisfied", key)
        unknown = case(firewall={"underwriting_access_restricted": True})
        self.assertEqual(outcomes(evaluate_vmi(unknown))["VMI-FIREWALL"], "unable_to_determine")


def not_required(**changes):
    changes.setdefault("principal_residence", False)
    changes.setdefault("hmda_reportable", False)
    return case(**changes)


def only_marital(**changes):
    return not_required(monitoring={"items": {"marital_status": {"requested": True, "terms_valid": True}}}, **changes)


class VMILimitTests(unittest.TestCase):
    def test_ethnicity_race_or_sex_without_a_permission_is_a_deficiency(self):
        for name in ("ethnicity", "race", "sex"):
            with self.subTest(name=name):
                r = evaluate_vmi(not_required(monitoring={"items": {name: dict(PROVIDED)}}))
                self.assertEqual((outcomes(r)["VMI-INQUIRY-LIMIT"], r["final_classification"], r["compliance_result"]), ("not_satisfied", "Prohibited Information Request", "Non-Compliant"))
        self.assertNotIn("VMI-INQUIRY-LIMIT", outcomes(evaluate_vmi(not_required(monitoring={"items": {"age": dict(PROVIDED)}}))))

    def test_another_permission_needs_a_reviewer(self):
        for key in ("self_test", "special_purpose_credit_program", "court_or_agency_requirement", "excluded_transaction_permission"):
            with self.subTest(key=key):
                r = evaluate_vmi(not_required(inquiry_permissions={key: True}))
                self.assertEqual((outcomes(r)["VMI-INQUIRY-LIMIT"], r["final_classification"]), ("review_required", "Potential Issue"))

    def test_unrecorded_reportability_is_unable_to_determine(self):
        value = not_required()
        del value["hmda_reportable"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-INQUIRY-LIMIT"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("hmda_reportable", [m["field"] for m in r["missing_facts"]])

    def test_unrecorded_unsecured_credit_is_unable_to_determine_and_other_rules_still_apply(self):
        value = only_marital(hmda_reportable=True)
        del value["secured_by_dwelling"]
        r = evaluate_vmi(value)
        self.assertEqual((outcomes(r)["VMI-PROHIBITED"], outcomes(r)["VMI-PERMITTED"], r["final_classification"]), ("unable_to_determine", "applies", "Potential Issue"))
        self.assertNotIn("VMI-MARITAL-TERMS", outcomes(r))

    def test_unrecorded_community_property_is_unable_to_determine(self):
        r = evaluate_vmi(only_marital(secured_by_dwelling=False, individual_unsecured=True))
        self.assertEqual((outcomes(r)["VMI-PROHIBITED"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))
        self.assertIn("community_property", [m["field"] for m in r["missing_facts"]])
        self.assertNotIn("VMI-MARITAL-TERMS", outcomes(r))

    def test_recorded_no_community_property_is_a_violation(self):
        r = evaluate_vmi(only_marital(secured_by_dwelling=False, individual_unsecured=True, community_property=False))
        self.assertEqual((outcomes(r)["VMI-PROHIBITED"], r["final_classification"], r["compliance_result"]), ("not_satisfied", "Prohibited Information Request", "Non-Compliant"))
        self.assertNotIn("community_property", [m["field"] for m in r["missing_facts"]])

    def test_recorded_community_property_permits_the_inquiry(self):
        r = evaluate_vmi(only_marital(secured_by_dwelling=False, individual_unsecured=True, community_property=True))
        self.assertNotIn("VMI-PROHIBITED", outcomes(r))
        self.assertNotIn("community_property", [m["field"] for m in r["missing_facts"]])

    def test_a_prohibited_request_does_not_stop_the_other_rules(self):
        r = evaluate_vmi(not_required(individual_unsecured=True))
        self.assertEqual({"VMI-PROHIBITED", "VMI-INQUIRY-LIMIT", "VMI-USE", "VMI-FIREWALL"} - set(outcomes(r)), set())

    def test_marital_terms_apply_to_each_request_for_other_than_unsecured_credit(self):
        for value in (with_item("marital_status", **{**PROVIDED, "terms_valid": True}), only_marital()):
            self.assertEqual(outcomes(evaluate_vmi(value))["VMI-MARITAL-TERMS"], "satisfied")
        self.assertEqual(outcomes(evaluate_vmi(with_item("marital_status", requested=True, declined=True, declination_noted=True, terms_valid=False)))["VMI-MARITAL-TERMS"], "not_satisfied")
        r = evaluate_vmi(with_item("marital_status", **PROVIDED))
        self.assertEqual((outcomes(r)["VMI-MARITAL-TERMS"], r["final_classification"]), ("unable_to_determine", "Potential Issue"))
        self.assertNotIn("VMI-MARITAL-TERMS", outcomes(evaluate_vmi(only_marital(individual_unsecured=True))))

    def test_self_test_disclosure_has_an_outcome_for_true_false_and_not_recorded(self):
        for given, expected in ((True, "satisfied"), (False, "not_satisfied"), (None, "unable_to_determine")):
            with self.subTest(given=given):
                permissions = {"self_test": True} if given is None else {"self_test": True, "self_test_disclosure_given": given}
                r = evaluate_vmi(not_required(inquiry_permissions=permissions))
                self.assertEqual((outcomes(r)["VMI-INQUIRY-LIMIT"], outcomes(r)["VMI-SELF-TEST-DISCLOSURE"]), ("review_required", expected))
                self.assertEqual("inquiry_permissions.self_test_disclosure_given" in [m["field"] for m in r["missing_facts"]], given is None)
        failed = evaluate_vmi(not_required(inquiry_permissions={"self_test": True, "self_test_disclosure_given": False}))
        self.assertEqual(failed["compliance_result"], "Non-Compliant")

    def test_no_self_test_disclosure_result_without_a_self_test(self):
        for permissions in ({}, {"self_test": False, "self_test_disclosure_given": False}, {"special_purpose_credit_program": True}):
            with self.subTest(permissions=permissions):
                self.assertNotIn("VMI-SELF-TEST-DISCLOSURE", outcomes(evaluate_vmi(not_required(inquiry_permissions=permissions))))
        self.assertNotIn("VMI-SELF-TEST-DISCLOSURE", outcomes(evaluate_vmi(not_required())))

    def test_marital_terms_apply_under_the_community_property_exception(self):
        def unsecured(valid):
            item = {"requested": True} if valid is None else {"requested": True, "terms_valid": valid}
            return not_required(monitoring={"items": {"marital_status": item}}, secured_by_dwelling=False, individual_unsecured=True, community_property=True)
        for valid, expected in ((True, "satisfied"), (False, "not_satisfied"), (None, "unable_to_determine")):
            with self.subTest(valid=valid):
                r = evaluate_vmi(unsecured(valid))
                self.assertEqual(outcomes(r)["VMI-MARITAL-TERMS"], expected)
                self.assertNotIn("VMI-PROHIBITED", outcomes(r))
                self.assertEqual("monitoring.items.marital_status.terms_valid" in [m["field"] for m in r["missing_facts"]], valid is None)

    def test_no_marital_terms_result_when_community_property_is_false_or_not_recorded(self):
        for changes in ({"community_property": False}, {}):
            with self.subTest(changes=changes):
                r = evaluate_vmi(only_marital(secured_by_dwelling=False, individual_unsecured=True, **changes))
                self.assertNotIn("VMI-MARITAL-TERMS", outcomes(r))
                self.assertIn("VMI-PROHIBITED", outcomes(r))

    def test_both_an_answer_and_a_declination_are_unable_to_determine(self):
        r = evaluate_vmi(with_item("age", requested=True, provided=True, declined=True, declination_noted=True))
        self.assertEqual(outcomes(r)["VMI-REQUEST-AGE"], "unable_to_determine")

    def test_unrecorded_observation_is_unable_to_determine(self):
        r = evaluate_vmi(with_item("race", requested=True, declined=True, declination_noted=True))
        self.assertEqual(outcomes(r)["VMI-OBSERVATION-RACE"], "unable_to_determine")

    def test_policy_rules_apply_with_a_substitute_program_without_a_record_or_after_a_request(self):
        used = {"used_in_underwriting": True}
        no_coverage = case(data_use=used)
        del no_coverage["principal_residence"]
        values = (case(substitute_monitoring_program=True, data_use=used), case(monitoring={}, data_use=used), not_required(data_use=used), no_coverage)
        for value in values:
            r = evaluate_vmi(value)
            self.assertEqual(outcomes(r)["VMI-USE"], "not_satisfied")
            expected = "Unable To Determine" if value is no_coverage else "Prohibited Information Request" if value is values[2] else "Policy Exception"
            self.assertEqual(r["final_classification"], expected)
        unknown = evaluate_vmi(case(data_use={}))
        self.assertEqual((outcomes(unknown)["VMI-USE"], unknown["final_classification"]), ("unable_to_determine", "Potential Issue"))

    def test_the_record_carries_the_authorities_and_the_hash_of_their_file(self):
        r = evaluate_vmi(case())
        self.assertIn("authorities", r["rule_pack"]["file_sha256"])
        self.assertTrue(r["authorities"])
        self.assertTrue(all(x["authority"] for x in r["rule_results"]))


Contract = contract_tests("vmi", evaluate_vmi, validate_vmi_rule_pack, validate_vmi_decision_record, server, case,
                          ["shall request as part of the application the following information", "Marital status, using the categories married, unmarried, and separated",
                           "that fact shall be noted on the form", "visual observation or surname", "contains one to four units"])

if __name__ == "__main__":
    unittest.main()


class VMICurrentContextTests(unittest.TestCase):
    def evidence(self):
        return {"event_date": "2027-03-03", "inventory_complete": True, "expected_applicants": 1,
                "authorized_route": True, "access_logged": True, "monitoring_required": True,
                "applicants": [{"applicant_ref": "p1", "channel": "video", "present": True,
                                "request_recorded": True, "response_status": "declined", "source_kind": "inquiry_record",
                                "source_id": "inquiry-1", "source_date": "2027-03-03", "voluntary": True, "individual_unsecured": True,
                                "marital_inquiry": False}]}

    def test_video_presence_declination_and_access_log(self):
        from compliance_mcp.vmi.current import review_inquiry_context
        data = self.evidence()
        self.assertEqual(review_inquiry_context(data)["outcome"], "supported")
        data["applicants"][0]["source_kind"] = "access_log"
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")
        data["applicants"][0].update(source_kind="inquiry_record", request_recorded=False)
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")
        data["applicants"][0].update(request_recorded=True, channel=None)
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")
        data["applicants"][0].update(channel="video", response_status="unknown")
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")
        data["event_date"] = "2027-03-02"
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")

    def test_each_applicant_and_lawful_marital_basis(self):
        from compliance_mcp.vmi.current import review_inquiry_context
        data = self.evidence()
        data["expected_applicants"] = 2
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")
        data["applicants"].append({**data["applicants"][0], "applicant_ref": "p2", "present": False})
        self.assertEqual(review_inquiry_context(data)["outcome"], "supported")
        data["applicants"][1].update(marital_inquiry=True, terms_offered=["married", "unmarried", "separated"])
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")
        data["applicants"][1].update(lawful_basis_id="basis", lawful_basis_reviewed=True)
        self.assertEqual(review_inquiry_context(data)["outcome"], "supported")
        data["applicants"][1]["terms_offered"] = ["married", "single"]
        self.assertEqual(review_inquiry_context(data)["outcome"], "review_required")

    def test_protected_answer_rejected_and_policy_drift_fails_closed(self):
        from unittest.mock import patch
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.vmi import current
        data = self.evidence()
        data["applicants"][0]["race"] = "synthetic-answer"
        with self.assertRaises(EvaluatorValidationError):
            current.review_inquiry_context(data)
        data = self.evidence()
        original = current._release
        def changed():
            lock, settings = original()
            settings["lender.d23.no_narrative_answers"]["rows"][0]["value"] = "false"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed), self.assertRaisesRegex(EvaluatorValidationError, "unsupported policy"):
            current.review_inquiry_context(data)




class VMICurrentContinuityTest(unittest.TestCase):
    def test_selected_limit_and_protected_answer_exclusion(self):
        from compliance_mcp.vmi import current
        from unittest.mock import patch
        value = case(evaluation_date='2027-03-03', dwelling_units=4)
        value['monitoring'] = {'items': {'race': {'answer': 'private-answer'}}}
        result = current.evaluate_vmi_current(value, '2027-03-03')
        self.assertNotIn('private-answer', str(result))
        self.assertEqual(outcomes(result)['VMI-COVERAGE'], 'applies')
        select = current.select_setting_with_continuity if hasattr(current, 'select_setting_with_continuity') else None
        self.assertIsNone(select)
        import compliance_common.rdd_continuity as continuity
        original = continuity.select_setting_with_continuity
        def changed(root, key, day):
            return dict(original(root, key, day), value='3')
        with patch.object(continuity, 'select_setting_with_continuity', side_effect=changed):
            self.assertEqual(outcomes(current.evaluate_vmi_current(value, '2027-03-03'))['VMI-COVERAGE'], 'does_not_apply')
