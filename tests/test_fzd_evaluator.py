import unittest

from compliance_mcp.fzd import evaluate_fzd, validate_fzd_decision_record, validate_fzd_rule_pack
from compliance_mcp.fzd.server import server
from evaluator_contract import contract_tests, outcomes

NOTICE_CONTENTS = {k: True for k in ("warning", "purchase_requirement_description", "nfip_private_availability", "same_coverage_private_statement", "compare_policies_statement", "disaster_relief_statement")}


def case(**changes):
    """A designated residential loan with everything in order."""
    value = dict(transaction_type="make", transaction_date="2024-05-01", credit_purpose="consumer", lien_position="first", loan_balance=425000, term_months=360,
                 collateral={"structure": "building", "residential": True, "personal_property": False},
                 determination={"completed": True, "standard_form_used": True, "retained": True, "date": "2024-03-20"},
                 sfha={"in_sfha": True, "flood_insurance_available": True, "zone": "AE"},
                 insurance={"type": "nfip", "in_force": True, "coverage_amount": 250000, "max_available_coverage": 250000, "effective_date": "2024-04-30", "expiration_date": "2025-04-30"},
                 notice={"borrower_date": "2024-04-20", "servicer_date": "2024-04-22", "borrower_receipt_retained": True, "servicer_receipt_retained": True, "contents": dict(NOTICE_CONTENTS)},
                 escrow={"escrowed": True, "notice_given_with_flood_notice": True},
                 fema_servicer_notice={"given": True})
    value.update(changes)
    return value


class FZDCurrentExceptionTests(unittest.TestCase):
    def current_evidence(self):
        return {"borrower_notice_date": "2027-03-01", "transaction_content_reviewed": True, "model_form_id": "model",
                "similar_notice_search_completed": True, "similar_notice_dates": [], "servicing": "outside",
                "servicer_identified_date": "2027-02-28", "servicer_notice_date": "2027-03-01",
                "origination_id": "o1", "determination_origination_id": "o1", "determination_order_id": "order",
                "determination_document_id": "form", "determination_order_date": "2027-02-25", "determination_date": "2027-02-26",
                "property_inventory_complete": True, "properties": [{"property_id": "b1", "kind": "building", "pledged": True, "allocation_document_id": "building-cover", "allocation_amount": "200000"},
                    {"property_id": "c1", "kind": "contents", "pledged": True, "allocation_document_id": "contents-cover", "allocation_amount": "50000"}],
                "policy_type": "private_compliant", "mandatory_acceptance_preserved": True}

    def test_current_notice_and_property_evidence(self):
        from compliance_mcp.fzd.current import evaluate_current_evidence
        data = self.current_evidence()
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "supported")
        data["borrower_notice_date"] = "2027-03-02"
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "review_required")
        data = self.current_evidence()
        data["properties"][1].pop("allocation_document_id")
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "review_required")
        data = self.current_evidence()
        data["policy_type"] = "private_discretionary"
        data["acceptance_disputed"] = True
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "review_required")
        data.update(reviewer_id="reviewer", reviewer_qualified=True)
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "supported")
        data["servicing"] = "self"
        data["properties"].append({"property_id": "b2", "kind": "building", "pledged": True,
                                   "allocation_document_id": "second-cover", "allocation_amount": "100000"})
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "supported")
        data["properties"][2].pop("allocation_document_id")
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "review_required")
        data["properties"][2]["allocation_document_id"] = "second-cover"
        data["similar_notice_dates"] = ["2027-02-28"]
        self.assertEqual(evaluate_current_evidence("2027-03-03", "2027-03-11", data)["outcome"], "review_required")
        self.assertEqual(evaluate_current_evidence("2027-03-02", "2027-03-11", data)["outcome"], "review_required")

    def test_notice_target_mutation_and_native_schema_gap(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        from compliance_common.pack import EvaluatorValidationError
        original = current._release
        def changed():
            lock, settings = original()
            settings["policy.native.flood_notice_lead_days"]["rows"][0]["value"] = "11"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed):
            self.assertEqual(current.evaluate_current_evidence("2027-03-03", "2027-03-11", self.current_evidence())["outcome"], "review_required")
        with self.assertRaises(EvaluatorValidationError):
            evaluate_fzd(case(determination_order_id="order"))

    def test_current_review_retains_native_failure_and_holds_unknown_exception(self):
        from compliance_mcp.fzd.current import review_fzd_current
        value = case(transaction_date="2027-03-03", insurance={"type": "none"})
        result = review_fzd_current(value, self.current_evidence(), "2027-03-03", 12, "2027-03-11")
        self.assertEqual(result["outcome"], "review_required")
        self.assertEqual(result["exception_review"]["outcome"], "unable_to_determine")
        self.assertEqual(result["policy_review"]["outcome"], "supported")
        self.assertEqual(outcomes(result["historical_native_decision"])["FZD-INSURANCE"], "not_satisfied")

    def test_current_seller_assurance_requires_matching_dated_sale_or_lease(self):
        from compliance_mcp.fzd.current import review_fzd_current
        value = case(transaction_date="2027-03-03")
        value["notice"].pop("borrower_date")
        value["notice"]["seller_assurance"] = {"provided_date": "2027-03-01", "retained": True}
        data = self.current_evidence()
        data.pop("borrower_notice_date")
        seller = {"transaction_kind": "sale", "transaction_id": "sale-1", "assurance_transaction_id": "sale-1",
                  "assurance_document_id": "assurance-1", "provider_role": "seller", "written": True,
                  "transaction_open_date": "2027-02-25", "notice_date": "2027-03-01", "assurance_date": "2027-03-02"}
        def run(item):
            return review_fzd_current(value, data, "2027-03-03", 12, "2027-03-11", item, "2027-03-03")
        result = run(seller)
        self.assertEqual(result["seller_assurance_review"]["outcome"], "documented_for_review")
        self.assertEqual(result["policy_review"]["outcome"], "supported")
        self.assertEqual(result["outcome"], "review_required")
        self.assertEqual(result["seller_assurance_review"]["legal_scope"], "current effective window not established")
        lease = {**seller, "transaction_kind": "lease", "provider_role": "lessor"}
        self.assertEqual(run(lease)["seller_assurance_review"]["outcome"], "documented_for_review")
        for item in (None, {**seller, "transaction_kind": "other"},
                     {**seller, "assurance_transaction_id": "old-sale"},
                     {**seller, "transaction_open_date": "2027-03-02"}):
            with self.subTest(item=item):
                result = run(item)
                self.assertNotEqual(result["seller_assurance_review"]["outcome"], "documented_for_review")
                self.assertEqual(result["policy_review"]["outcome"], "review_required")
                self.assertTrue(any("Borrower notice date" in issue for issue in result["policy_review"]["issues"]))
        value["transaction_type"] = "renew"
        renewal = run({**seller, "transaction_kind": "other"})
        self.assertEqual(renewal["seller_assurance_review"]["outcome"], "does_not_replace")
        self.assertTrue(any("Borrower notice date" in issue for issue in renewal["policy_review"]["issues"]))

    def test_selected_limits_and_independent_conjunction(self):
        from compliance_mcp.fzd.current import evaluate_small_loan_exception as check
        for amount, term, outcome in (("4999.99", 12, "applies"), ("5000", 12, "applies"),
                                      ("5000.01", 12, "does_not_apply"), ("5000", 13, "does_not_apply")):
            with self.subTest(amount=amount, term=term):
                result = check("2026-12-10", amount, term)
                self.assertEqual(result["outcome"], outcome)
                self.assertEqual(result["rows"], ["fzd-amount-snapshot", "fzd-term-snapshot"])
        for day in ("2015-12-31", None):
            self.assertEqual(check(day, "5000", 12)["outcome"], "unable_to_determine")
        self.assertEqual(check("2026-12-10", "5000", None)["outcome"], "unable_to_determine")

    def test_registry_mutation_changes_only_its_bound(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        original = current._release
        def changed():
            lock, settings = original()
            settings["fzd.small_loan.original_principal"]["rows"][0]["value"] = "6000"
            return lock, settings
        with patch.object(current, "_release", side_effect=changed):
            self.assertEqual(current.evaluate_small_loan_exception("2026-12-10", "5500", 12)["outcome"], "applies")
            self.assertEqual(current.evaluate_small_loan_exception("2026-12-10", "5500", 13)["outcome"], "does_not_apply")

    def test_source_drift_fails_closed(self):
        import shutil
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        from compliance_mcp.cev import current as cev_current
        from compliance_mcp.hvcre import current as hvcre_current
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(current.ROOT / "suite_data", root / "suite_data")
            shutil.copy2(current.ROOT / "suite.lock.json", root / "suite.lock.json")
            path = root / "suite_data/config/lending.json"
            path.write_bytes(path.read_bytes() + b" ")
            for module, call in ((current, lambda: current.evaluate_small_loan_exception("2026-12-10", "5000", 12)),
                                 (cev_current, lambda: cev_current.select_valuation_limits("2026-12-07", "250000")),
                                 (hvcre_current, lambda: hvcre_current.select_ltv_limit("2026-02-25", "raw_land", "65"))):
                with self.subTest(module=module.__name__), patch.object(module, "ROOT", root), self.assertRaisesRegex(ValueError, "payload mismatch"):
                    call()


class FZDApplicabilityTests(unittest.TestCase):
    def test_designated_loan_in_good_order_is_compliant(self):
        r = evaluate_fzd(case())
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Flood Insurance Required", "Compliant"))

    def test_not_in_an_sfha_requires_nothing(self):
        r = evaluate_fzd(case(sfha={"in_sfha": False, "flood_insurance_available": True, "zone": "X"}))
        self.assertEqual((r["final_classification"], r["compliance_result"]), ("Flood Insurance Not Required", "Not Applicable"))
        self.assertNotIn("FZD-INSURANCE", outcomes(r))

    def test_no_building_or_mobile_home_means_not_a_designated_loan(self):
        r = evaluate_fzd(case(collateral={"structure": "none"}))
        self.assertEqual(r["final_classification"], "Flood Insurance Not Required")

    def test_sfha_without_available_insurance_still_needs_the_notice(self):
        r = evaluate_fzd(case(sfha={"in_sfha": True, "flood_insurance_available": False}))
        self.assertEqual((r["final_classification"], outcomes(r)["FZD-NOTICE"]), ("Flood Insurance Not Required", "satisfied"))
        self.assertNotIn("FZD-INSURANCE", outcomes(r))
        bare = evaluate_fzd(case(sfha={"in_sfha": True, "flood_insurance_available": False}, notice={}))
        self.assertEqual(outcomes(bare)["FZD-NOTICE"], "unable_to_determine")

    def test_unknown_sfha_status_is_never_assumed(self):
        for sfha in ({"flood_insurance_available": True}, {"in_sfha": None}, {"in_sfha": True}):
            with self.subTest(sfha=sfha):
                r = evaluate_fzd(case(sfha=sfha))
                self.assertEqual(r["final_classification"], "Unable To Determine")
                self.assertTrue(r["missing_facts"])
        self.assertEqual(evaluate_fzd(case(collateral={}))["final_classification"], "Unable To Determine")

    def test_deficient_determination_makes_the_sfha_status_unreliable(self):
        for change in ({"standard_form_used": False}, {"completed": False}):
            with self.subTest(change=change):
                r = evaluate_fzd(case(determination={"completed": True, "standard_form_used": True, "retained": True, "date": "2024-03-20", **change}))
                self.assertEqual((r["final_classification"], outcomes(r)["FZD-DETERMINATION"], r["compliance_result"]), ("Potential Flood Compliance Issue", "not_satisfied", "Non-Compliant"))
        self.assertEqual(evaluate_fzd(case(determination={}))["final_classification"], "Unable To Determine")

    def test_form_retention_gap_does_not_hide_missing_insurance(self):
        form = {"completed": True, "standard_form_used": True, "retained": True, "date": "2024-03-20"}
        probes = {
            "P2a": {**form, "retained": False},
            "P2b": {k: v for k, v in form.items() if k != "retained"},
            "P2c": {k: v for k, v in form.items() if k != "date"},
            "late": {**form, "date": "2024-05-02"},
        }
        for name, det in probes.items():
            with self.subTest(probe=name):
                r = evaluate_fzd(case(determination=det, insurance={"type": "none"}, escrow={"escrowed": False}))
                self.assertEqual(outcomes(r)["FZD-INSURANCE"], "not_satisfied")
                self.assertNotEqual(outcomes(r)["FZD-DETERMINATION"], "satisfied")
                self.assertEqual((r["final_classification"], r["compliance_result"]), ("Flood Insurance Required", "Non-Compliant"))
        # A form that is not retained fails only FZD-DETERMINATION when the insurance is in order.
        ok = evaluate_fzd(case(determination={**form, "retained": False}))
        self.assertEqual((outcomes(ok)["FZD-DETERMINATION"], outcomes(ok)["FZD-INSURANCE"], ok["compliance_result"]), ("not_satisfied", "satisfied", "Non-Compliant"))

    def test_form_dated_on_the_transaction_date_is_satisfied(self):
        r = evaluate_fzd(case(determination={"completed": True, "standard_form_used": True, "retained": True, "date": "2024-05-01"}))
        self.assertEqual((outcomes(r)["FZD-DETERMINATION"], r["compliance_result"]), ("satisfied", "Compliant"))


class FZDInsuranceTests(unittest.TestCase):
    def ins(self, **changes):
        return evaluate_fzd(case(insurance={**case()["insurance"], **changes}))

    def test_required_amount_is_the_lesser_of_balance_and_maximum_available(self):
        self.assertEqual(outcomes(self.ins())["FZD-INSURANCE"], "satisfied")                      # lesser = 250000
        self.assertEqual(outcomes(self.ins(coverage_amount=249999.99))["FZD-INSURANCE"], "not_satisfied")
        small = evaluate_fzd(case(loan_balance=100000, insurance={**case()["insurance"], "coverage_amount": 100000}))
        self.assertEqual((outcomes(small)["FZD-INSURANCE"], small["fzd_evaluation"]["required_coverage"]), ("satisfied", "100000"))
        self.assertEqual(outcomes(evaluate_fzd(case(loan_balance=100000, insurance={**case()["insurance"], "coverage_amount": 99999})))["FZD-INSURANCE"], "not_satisfied")

    def test_no_insurance_or_not_in_force(self):
        self.assertEqual(outcomes(self.ins(type="none"))["FZD-INSURANCE"], "not_satisfied")
        self.assertEqual(outcomes(self.ins(in_force=False))["FZD-INSURANCE"], "not_satisfied")
        self.assertEqual(self.ins(type="none")["compliance_result"], "Non-Compliant")

    def test_in_force_false_with_valid_dates_is_not_satisfied(self):
        r = self.ins(in_force=False, effective_date="2024-04-01", expiration_date="2025-04-01")
        self.assertEqual((outcomes(r)["FZD-INSURANCE"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))

    def test_no_insurance_record_lists_the_missing_type(self):
        value = case()
        del value["insurance"]
        r = evaluate_fzd(value)
        self.assertEqual((outcomes(r)["FZD-INSURANCE"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))
        self.assertIn("insurance.type", [m["field"] for m in r["missing_facts"]])

    def test_small_loan_and_state_property_are_exempt(self):
        def run(**changes):
            return evaluate_fzd(case(insurance={"type": "none"}, **changes))

        for balance, term in ((5000, 12), (4000, 6)):
            with self.subTest(balance=balance, term=term):
                r = run(original_principal_balance=balance, term_months=term)
                got = outcomes(r)
                self.assertEqual((got["FZD-INSURANCE"], got["FZD-ESCROW"], got["FZD-FORCE-PLACEMENT"]), ("does_not_apply",) * 3)
                self.assertEqual(got["FZD-DETERMINATION"], "satisfied")
                self.assertEqual(got["FZD-NOTICE"], "satisfied")
                self.assertEqual(r["compliance_result"], "Compliant")
        for balance, term in ((5000.01, 12), (5000, 13)):
            with self.subTest(balance=balance, term=term):
                r = run(original_principal_balance=balance, term_months=term)
                self.assertEqual((outcomes(r)["FZD-INSURANCE"], r["compliance_result"]), ("not_satisfied", "Non-Compliant"))
        unknown = run(term_months=12)
        self.assertEqual(outcomes(unknown)["FZD-INSURANCE"], "unable_to_determine")
        self.assertIn("original_principal_balance", [m["field"] for m in unknown["missing_facts"]])
        state = run(collateral={"structure": "building", "residential": True, "personal_property": False, "state_owned_self_insured": True})
        self.assertEqual((outcomes(state)["FZD-INSURANCE"], state["compliance_result"]), ("does_not_apply", "Compliant"))
        absent = run(collateral={"structure": "building", "residential": True, "personal_property": False, "state_owned_self_insured": False})
        self.assertEqual(outcomes(absent)["FZD-INSURANCE"], "not_satisfied")

    def test_policy_term_must_cover_the_transaction_date(self):
        self.assertEqual(outcomes(self.ins(effective_date="2024-05-01"))["FZD-INSURANCE"], "satisfied")
        self.assertEqual(outcomes(self.ins(expiration_date="2024-05-01"))["FZD-INSURANCE"], "satisfied")   # P11b: ends on the transaction date
        self.assertEqual(outcomes(self.ins(effective_date="2024-05-02"))["FZD-INSURANCE"], "not_satisfied")
        self.assertEqual(outcomes(self.ins(expiration_date="2024-04-30"))["FZD-INSURANCE"], "not_satisfied")

    def test_private_and_mutual_aid_policies_need_their_conditions(self):
        parties = {"insurer_approved": True, "loss_payees_include_mortgagor_and_mortgagee": True}
        written = {"discretionary_sufficiency_documented": True}
        aid = {"mutual_aid_fca_determination": True, "mutual_aid_sufficiency_documented": True, "loss_payees_include_mortgagor_and_mortgagee": True}
        self.assertEqual(outcomes(self.ins(type="private_compliant"))["FZD-INSURANCE"], "satisfied")
        self.assertEqual(outcomes(self.ins(type="private_discretionary"))["FZD-INSURANCE"], "not_satisfied")
        self.assertEqual(outcomes(self.ins(type="private_discretionary", **written, **parties))["FZD-INSURANCE"], "satisfied")
        self.assertEqual(outcomes(self.ins(type="mutual_aid"))["FZD-INSURANCE"], "not_satisfied")
        self.assertEqual(outcomes(self.ins(type="mutual_aid", **aid))["FZD-INSURANCE"], "satisfied")
        for key in parties:
            with self.subTest(private=key):
                self.assertEqual(outcomes(self.ins(type="private_discretionary", **written, **{**parties, key: False}))["FZD-INSURANCE"], "not_satisfied")
                absent = {k: v for k, v in parties.items() if k != key}
                r = self.ins(type="private_discretionary", **written, **absent)
                self.assertEqual(outcomes(r)["FZD-INSURANCE"], "unable_to_determine")
                self.assertIn(f"insurance.{key}", [m["field"] for m in r["missing_facts"]])
        for key in aid:
            with self.subTest(mutual_aid=key):
                self.assertEqual(outcomes(self.ins(type="mutual_aid", **{**aid, key: False}))["FZD-INSURANCE"], "not_satisfied")
        group = self.ins(type="private_discretionary", **written, insurer_approved=True, condo_master_policy=True)
        self.assertEqual(outcomes(group)["FZD-INSURANCE"], "satisfied")

    def test_personal_property_that_secures_the_loan_needs_cover(self):
        def run(personal, **cover):
            return evaluate_fzd(case(collateral={"structure": "building", "residential": True, "personal_property": personal},
                                     insurance={**case()["insurance"], **cover}))

        cover = {"personal_property_coverage_amount": 100000, "personal_property_max_available_coverage": 100000}
        self.assertEqual(outcomes(run(True, **cover))["FZD-INSURANCE"], "satisfied")
        # One required amount: lesser of the balance 425000 and the sum of the maximums 350000. Total cover 349999 is short.
        self.assertEqual(outcomes(run(True, **{**cover, "personal_property_coverage_amount": 99999}))["FZD-INSURANCE"], "not_satisfied")
        self.assertEqual(outcomes(run(True))["FZD-INSURANCE"], "unable_to_determine")
        # P5: balance 200000, building 150000 of 150000, contents 50000 of 100000. The total meets the balance.
        p5 = evaluate_fzd(case(loan_balance=200000, collateral={"structure": "building", "residential": True, "personal_property": True},
                               insurance={**case()["insurance"], "coverage_amount": 150000, "max_available_coverage": 150000,
                                          "personal_property_coverage_amount": 50000, "personal_property_max_available_coverage": 100000}))
        self.assertEqual((outcomes(p5)["FZD-INSURANCE"], p5["fzd_evaluation"]["required_coverage"]), ("satisfied", "200000"))
        # P5b: balance 100000, building 100000, contents 60000. The total is more than the balance.
        p5b = evaluate_fzd(case(loan_balance=100000, collateral={"structure": "building", "residential": True, "personal_property": True},
                                insurance={**case()["insurance"], "coverage_amount": 100000, "max_available_coverage": 500000,
                                           "personal_property_coverage_amount": 60000, "personal_property_max_available_coverage": 500000}))
        self.assertEqual(outcomes(p5b)["FZD-INSURANCE"], "satisfied")
        # Each cover must be more than zero.
        zero = run(True, **{**cover, "personal_property_coverage_amount": 0, "coverage_amount": 250000})
        self.assertEqual((outcomes(zero)["FZD-INSURANCE"], zero["compliance_result"]), ("not_satisfied", "Non-Compliant"))
        no_building = run(True, **{**cover, "coverage_amount": 0, "personal_property_coverage_amount": 350000, "personal_property_max_available_coverage": 350000})
        self.assertEqual(outcomes(no_building)["FZD-INSURANCE"], "not_satisfied")
        silent = evaluate_fzd(case(collateral={"structure": "building", "residential": True}))
        self.assertEqual((outcomes(silent)["FZD-INSURANCE"], silent["compliance_result"]), ("unable_to_determine", "Potential Issue"))

    def test_missing_amount_facts_are_unable_to_determine(self):
        value = case()
        del value["insurance"]["max_available_coverage"]
        r = evaluate_fzd(value)
        self.assertEqual((outcomes(r)["FZD-INSURANCE"], r["compliance_result"]), ("unable_to_determine", "Potential Issue"))


class FZDNoticeEscrowAndMonitoringTests(unittest.TestCase):
    def notice(self, **changes):
        n = {**case()["notice"], **changes}
        return outcomes(evaluate_fzd(case(notice=n)))["FZD-NOTICE"]

    def test_notice_timing_and_record(self):
        self.assertEqual(self.notice(), "satisfied")
        self.assertEqual(self.notice(borrower_date="2024-05-01"), "review_required")        # same day: reasonable-time judgment
        self.assertEqual(self.notice(borrower_date="2024-05-02"), "not_satisfied")
        for field in ("borrower_receipt_retained", "servicer_receipt_retained"):
            with self.subTest(field=field):
                self.assertEqual(self.notice(**{field: False}), "not_satisfied")
                self.assertEqual(self.notice(**{field: None}), "unable_to_determine")
        n = dict(case()["notice"])
        del n["servicer_date"]
        self.assertEqual(outcomes(evaluate_fzd(case(notice=n)))["FZD-NOTICE"], "unable_to_determine")

    def test_every_notice_element_is_required(self):
        for key in NOTICE_CONTENTS:
            with self.subTest(key=key):
                self.assertEqual(self.notice(contents={**NOTICE_CONTENTS, key: False}), "not_satisfied")

    def test_b3_statement_only_where_insurance_is_available(self):
        """P3: element (b)(3) is due "where applicable", that is where insurance is available."""
        def run(available, b3):
            sfha = {"in_sfha": True, "zone": "AE"}
            if available is not None:
                sfha["flood_insurance_available"] = available
            contents = {**NOTICE_CONTENTS, "nfip_private_availability": b3}
            return evaluate_fzd(case(sfha=sfha, notice={**case()["notice"], "contents": contents}))

        for b3 in (False, None):
            with self.subTest(available=False, b3=b3):
                r = run(False, b3)
                self.assertEqual(outcomes(r)["FZD-NOTICE"], "satisfied")
                self.assertNotIn("notice.contents.nfip_private_availability", [m["field"] for m in r["missing_facts"]])
        self.assertEqual(outcomes(run(True, False))["FZD-NOTICE"], "not_satisfied")
        self.assertEqual(outcomes(run(True, None))["FZD-NOTICE"], "unable_to_determine")
        # Availability not recorded: the element stays necessary.
        self.assertEqual(outcomes(run(None, False))["FZD-NOTICE"], "not_satisfied")
        self.assertEqual(outcomes(run(None, None))["FZD-NOTICE"], "unable_to_determine")
        # The other five elements stay necessary where insurance is not available.
        other = {**NOTICE_CONTENTS, "warning": False}
        r = evaluate_fzd(case(sfha={"in_sfha": True, "flood_insurance_available": False}, notice={**case()["notice"], "contents": other}))
        self.assertEqual(outcomes(r)["FZD-NOTICE"], "not_satisfied")

    def test_notice_days_before_the_transaction(self):
        """P10: the pack value (10 days) sets "a reasonable time". The transaction date is 2024-05-01."""
        for date, expected in (("2024-04-21", "satisfied"), ("2024-04-20", "satisfied"), ("2024-04-22", "review_required"),
                               ("2024-04-30", "review_required"), ("2024-05-01", "review_required"), ("2024-05-02", "not_satisfied")):
            with self.subTest(borrower_date=date):
                self.assertEqual(self.notice(borrower_date=date), expected)
        # A retained assurance follows the same number of days.
        n = {k: v for k, v in case()["notice"].items() if k not in ("borrower_date", "borrower_receipt_retained")}
        for date, expected in (("2024-04-21", "satisfied"), ("2024-04-30", "review_required")):
            with self.subTest(assurance=date):
                r = evaluate_fzd(case(notice={**n, "seller_assurance": {"provided_date": date, "retained": True}}))
                self.assertEqual(outcomes(r)["FZD-NOTICE"], expected)

    def escrow(self, **changes):
        return outcomes(evaluate_fzd(case(**changes)))["FZD-ESCROW"]

    def test_escrow_requirement_and_exceptions(self):
        self.assertEqual(self.escrow(), "satisfied")
        self.assertEqual(self.escrow(escrow={"escrowed": False}), "not_satisfied")
        self.assertEqual(self.escrow(escrow={}), "unable_to_determine")
        for change in ({"credit_purpose": "agricultural"}, {"credit_purpose": "business"}, {"heloc": True}, {"nonperforming_90_days": True}, {"term_months": 12},
                       {"lien_position": "subordinate", "senior_lien_flood_insured": True}, {"escrow": {"escrowed": False, "small_lender_exception": True}}):
            with self.subTest(change=change):
                self.assertEqual(self.escrow(**{"escrow": {"escrowed": False}, **change}), "does_not_apply")
        self.assertEqual(self.escrow(term_months=13, escrow={"escrowed": False}), "not_satisfied")
        non_resi = evaluate_fzd(case(collateral={"structure": "building", "residential": False}))
        self.assertEqual(outcomes(non_resi)["FZD-ESCROW"], "does_not_apply")

    def test_unrecorded_escrow_exception_fact_is_not_a_failure(self):
        off = {"escrowed": False}
        # P6a: no term. P6c: no lien position. P6b: subordinate lien, senior cover not recorded.
        def without(key, **changes):
            value = case(**{"escrow": off, **changes})
            value.pop(key, None)
            return value

        for label, value, field in (("P6a", without("term_months"), "term_months"), ("P6c", without("lien_position"), "lien_position"),
                                    ("P6b", without("senior_lien_flood_insured", lien_position="subordinate"), "senior_lien_flood_insured")):
            with self.subTest(probe=label):
                r = evaluate_fzd(value)
                self.assertEqual(outcomes(r)["FZD-ESCROW"], "unable_to_determine")
                self.assertIn(field, [m["field"] for m in r["missing_facts"]])
                self.assertNotEqual(r["compliance_result"], "Non-Compliant")
        # Escrow that is recorded stays satisfied; a recorded subordinate lien without senior cover still fails.
        recorded = without("term_months", escrow={"escrowed": True})
        self.assertEqual(outcomes(evaluate_fzd(recorded))["FZD-ESCROW"], "satisfied")
        self.assertEqual(self.escrow(escrow=off, lien_position="subordinate", senior_lien_flood_insured=False), "not_satisfied")

    def test_transaction_before_the_pack_start_is_not_judged(self):
        record = evaluate_fzd(case())["threshold_record"]
        self.assertEqual(record["effective_start"], "2019-07-01")
        self.assertIn("FZD-NOTICE", outcomes(evaluate_fzd(case(transaction_date="2019-07-01"))))   # the start date itself is judged
        for label, date in (("P12", "2015-07-20"), ("P12 day before", "2019-06-30"), ("P12 old date", "2015-12-31")):
            with self.subTest(probe=label):
                r = evaluate_fzd(case(transaction_date=date))
                self.assertEqual((r["final_classification"], r["compliance_result"]), ("Unable To Determine", "Unable To Determine"))
                self.assertEqual(list(outcomes(r)), ["FZD-APPLICABILITY"])
                self.assertIn("transaction_date", [m["field"] for m in r["missing_facts"]])
        # P12b: a private discretionary policy of 2018 is not judged under 614.4930(c)(3)(iv).
        r = evaluate_fzd(case(transaction_date="2018-05-01", insurance={**case()["insurance"], "type": "private_discretionary"}))
        self.assertNotIn("FZD-INSURANCE", outcomes(r))
        self.assertEqual(r["compliance_result"], "Unable To Determine")

    def test_notice_is_due_when_the_designation_is_open(self):
        open_availability = evaluate_fzd(case(sfha={"in_sfha": True}))
        self.assertEqual((outcomes(open_availability)["FZD-NOTICE"], open_availability["compliance_result"]), ("satisfied", "Unable To Determine"))
        late = {**case()["notice"], "borrower_date": "2024-05-02"}
        broken = evaluate_fzd(case(sfha={"in_sfha": True}, notice=late))
        self.assertEqual((outcomes(broken)["FZD-NOTICE"], broken["compliance_result"]), ("not_satisfied", "Non-Compliant"))
        for determination in ({}, {"completed": False}):
            with self.subTest(determination=determination):
                self.assertIn("FZD-NOTICE", outcomes(evaluate_fzd(case(determination=determination))))

    def test_seller_assurance_replaces_only_the_borrower_notice(self):
        def run(date="2024-04-10", retained=True, **changes):
            n = {k: v for k, v in case()["notice"].items() if k != "borrower_date"}
            n.update(seller_assurance={"provided_date": date, "retained": retained}, **changes)
            return outcomes(evaluate_fzd(case(notice=n)))["FZD-NOTICE"]

        self.assertEqual(run(), "satisfied")
        self.assertEqual(run(date="2024-05-01"), "review_required")
        self.assertEqual(run(date="2024-05-02"), "not_satisfied")
        self.assertEqual(run(retained=False), "unable_to_determine")
        self.assertEqual(run(retained=None), "unable_to_determine")
        self.assertEqual(run(servicer_receipt_retained=False), "not_satisfied")
        self.assertEqual(run(servicer_receipt_retained=None), "unable_to_determine")
        self.assertEqual(run(servicer_date="2024-04-22", contents={}), "unable_to_determine")

    def test_assurance_needs_no_borrower_receipt(self):
        """P4: a retained assurance and a retained servicer record are enough. No record of receipt by the borrower exists."""
        base = {k: v for k, v in case()["notice"].items() if k not in ("borrower_date", "borrower_receipt_retained")}
        for borrower_receipt in ({}, {"borrower_receipt_retained": False}, {"borrower_receipt_retained": None}):
            with self.subTest(borrower_receipt=borrower_receipt):
                n = {**base, **borrower_receipt, "seller_assurance": {"provided_date": "2024-04-10", "retained": True}}
                self.assertEqual(outcomes(evaluate_fzd(case(notice=n)))["FZD-NOTICE"], "satisfied")
        # A notice of the institution together with an assurance: the borrower record is necessary again.
        both = {**case()["notice"], "seller_assurance": {"provided_date": "2024-04-10", "retained": True}}
        self.assertEqual(outcomes(evaluate_fzd(case(notice=both)))["FZD-NOTICE"], "satisfied")
        for value, expected in ((False, "not_satisfied"), (None, "unable_to_determine")):
            with self.subTest(value=value):
                n = {**both, "borrower_receipt_retained": value}
                self.assertEqual(outcomes(evaluate_fzd(case(notice=n)))["FZD-NOTICE"], expected)

    def test_assurance_not_retained_gives_a_message_about_the_assurance(self):
        """P16: the message names the assurance, not a missing borrower notice date."""
        n = {k: v for k, v in case()["notice"].items() if k != "borrower_date"}
        for retained in (False, None):
            with self.subTest(retained=retained):
                r = evaluate_fzd(case(notice={**n, "seller_assurance": {"provided_date": "2024-04-10", "retained": retained}}))
                rule_ = next(x for x in r["rule_results"] if x["rule_id"] == "FZD-NOTICE")
                self.assertEqual(rule_["outcome"], "unable_to_determine")
                self.assertIn("assurance", rule_["message"])
                self.assertNotIn("No borrower notice date", rule_["message"])

    def test_escrow_for_a_mobile_home_and_an_unknown_residential_status(self):
        mobile = {"structure": "mobile_home", "residential": False, "personal_property": False}
        self.assertEqual(self.escrow(collateral=mobile, escrow={"escrowed": False}), "not_satisfied")
        self.assertEqual(self.escrow(collateral={"structure": "building", "personal_property": False}), "unable_to_determine")
        self.assertEqual(self.escrow(collateral={"structure": "building"}, credit_purpose="business"), "does_not_apply")

    def test_association_policy_exception_needs_a_policy_that_meets_the_flood_rule(self):
        group = {**case()["insurance"], "condo_master_policy": True}
        self.assertEqual(self.escrow(insurance=group, escrow={"escrowed": False}), "does_not_apply")
        self.assertEqual(self.escrow(insurance={**group, "coverage_amount": 1}, escrow={"escrowed": False}), "not_satisfied")
        unknown = {k: v for k, v in group.items() if k != "max_available_coverage"}
        self.assertEqual(self.escrow(insurance=unknown, escrow={"escrowed": False}), "unable_to_determine")

    def test_escrow_notice(self):
        def run(**changes):
            return outcomes(evaluate_fzd(case(**changes)))["FZD-ESCROW-NOTICE"]

        self.assertEqual(run(), "satisfied")
        self.assertEqual(run(escrow={"escrowed": True, "notice_given_with_flood_notice": False}), "not_satisfied")
        self.assertEqual(run(escrow={"escrowed": True}), "unable_to_determine")
        # An exception of 614.4935(a)(2) does not remove the notice. The small lender exception does.
        self.assertEqual(run(credit_purpose="business", escrow={"notice_given_with_flood_notice": False}), "not_satisfied")
        self.assertEqual(run(escrow={"small_lender_exception": True}), "does_not_apply")
        self.assertEqual(run(collateral={"structure": "building", "residential": False}), "does_not_apply")
        self.assertEqual(run(collateral={"structure": "building"}), "unable_to_determine")

    def test_force_placement_after_a_lapse(self):
        lapse = lambda **k: outcomes(evaluate_fzd(case(monitoring={"lapse_or_shortfall_detected": True, "borrower_notified_date": "2024-06-01", **k})))["FZD-FORCE-PLACEMENT"]  # noqa: E731
        self.assertEqual(lapse(review_date="2024-07-16"), "satisfied")                      # day 45: period not expired
        self.assertEqual(lapse(review_date="2024-07-17"), "not_satisfied")                  # day 46, no cure, no force placement
        self.assertEqual(lapse(review_date="2024-07-17", force_placed_date="2024-07-17"), "satisfied")
        self.assertEqual(lapse(review_date="2024-07-17", coverage_restored_date="2024-07-16"), "satisfied")
        self.assertEqual(lapse(), "unable_to_determine")
        self.assertEqual(outcomes(evaluate_fzd(case()))["FZD-FORCE-PLACEMENT"], "does_not_apply")
        # P11d: cover restored on day 46 is too late.
        self.assertEqual(lapse(review_date="2024-07-17", coverage_restored_date="2024-07-17"), "not_satisfied")
        # P11e: a force placement date before the notification goes to review.
        self.assertEqual(lapse(review_date="2024-08-01", force_placed_date="2024-01-01"), "review_required")
        self.assertEqual(lapse(review_date="2024-08-01", force_placed_date="2024-06-01"), "satisfied")   # on the notification date

    def test_own_servicer_needs_no_servicer_date(self):
        def notice(drop_date=True, **changes):
            n = {k: v for k, v in case()["notice"].items() if not (drop_date and k == "servicer_date")}
            n.update(changes)
            r = evaluate_fzd(case(notice=n))
            return outcomes(r)["FZD-NOTICE"], r

        self.assertEqual(notice(institution_is_servicer=True)[0], "satisfied")
        self.assertEqual(notice(institution_is_servicer=True, servicer_receipt_retained=False)[0], "not_satisfied")
        self.assertEqual(notice(institution_is_servicer=True, servicer_receipt_retained=None)[0], "unable_to_determine")
        # P15: not recorded, or false, with no servicer date.
        for value in ({}, {"institution_is_servicer": None}, {"institution_is_servicer": False}):
            with self.subTest(value=value):
                outcome, r = notice(**value)
                self.assertEqual(outcome, "unable_to_determine")
                fields = [m["field"] for m in r["missing_facts"]]
                self.assertIn("notice.servicer_date", fields)
                self.assertIn("notice.institution_is_servicer", fields)

    def test_own_servicer_with_an_nfip_policy_is_the_notice_to_fema(self):
        no_given = {}
        private = {**case()["insurance"], "type": "private_discretionary"}

        def run(own=True, **changes):
            n = {**case()["notice"], "institution_is_servicer": own}
            return evaluate_fzd(case(notice=n, **changes))

        r = run(fema_servicer_notice=no_given)
        self.assertEqual(outcomes(r)["FZD-SERVICER-IDENTITY"], "satisfied")
        self.assertNotIn("fema_servicer_notice.given", [m["field"] for m in r["missing_facts"]])
        # A private policy is not the notice to FEMA.
        self.assertEqual(outcomes(run(fema_servicer_notice=no_given, insurance=private))["FZD-SERVICER-IDENTITY"], "unable_to_determine")
        self.assertEqual(outcomes(run(fema_servicer_notice={"given": True}, insurance=private))["FZD-SERVICER-IDENTITY"], "satisfied")
        # Another servicer: the fact is necessary.
        self.assertEqual(outcomes(run(own=False, fema_servicer_notice=no_given))["FZD-SERVICER-IDENTITY"], "unable_to_determine")
        self.assertEqual(outcomes(run(own=None, fema_servicer_notice={"given": False}))["FZD-SERVICER-IDENTITY"], "not_satisfied")

    def test_recorded_failure_with_open_coverage_is_a_potential_issue(self):
        """S-1: a failed form retention with unrecorded availability is not a violation, because the duty is not shown."""
        form = {"completed": True, "standard_form_used": True, "retained": False, "date": "2024-03-20"}
        r = evaluate_fzd(case(determination=form, sfha={"in_sfha": True}))
        self.assertEqual(outcomes(r)["FZD-DETERMINATION"], "not_satisfied")
        self.assertEqual(outcomes(r)["FZD-APPLICABILITY"], "unable_to_determine")
        self.assertEqual((r["determination_status"], r["compliance_result"]), ("Unable To Determine", "Potential Issue"))

    def test_notice_of_the_servicer_to_fema(self):
        def run(**changes):
            return outcomes(evaluate_fzd(case(**changes)))

        self.assertEqual(run()["FZD-SERVICER-IDENTITY"], "satisfied")
        self.assertEqual(run(fema_servicer_notice={"given": False})["FZD-SERVICER-IDENTITY"], "not_satisfied")
        for absent in ({}, {"given": None}):
            r = evaluate_fzd(case(fema_servicer_notice=absent))
            self.assertEqual(outcomes(r)["FZD-SERVICER-IDENTITY"], "unable_to_determine")
            self.assertIn("fema_servicer_notice.given", [m["field"] for m in r["missing_facts"]])
        no_record = case()
        del no_record["fema_servicer_notice"]
        self.assertEqual(outcomes(evaluate_fzd(no_record))["FZD-SERVICER-IDENTITY"], "unable_to_determine")
        # Due when the property is in an SFHA, also where insurance is not available.
        self.assertEqual(run(sfha={"in_sfha": True, "flood_insurance_available": False}, fema_servicer_notice={"given": False})["FZD-SERVICER-IDENTITY"], "not_satisfied")
        self.assertEqual(evaluate_fzd(case(fema_servicer_notice={"given": False}))["compliance_result"], "Non-Compliant")
        # Not due outside an SFHA.
        self.assertNotIn("FZD-SERVICER-IDENTITY", run(sfha={"in_sfha": False}))


Contract = contract_tests("fzd", evaluate_fzd, validate_fzd_rule_pack, validate_fzd_decision_record, server, case,
                          ["at least equal to the lesser of the outstanding principal balance of the designated loan or the maximum limit of coverage available",
                           "within 45 days after notification", "A warning, in a form approved by the Administrator of FEMA",
                           "Designated loan means a loan secured by a building or mobile home that is located or to be located in a special flood hazard area",
                           "A System institution shall use the standard flood hazard determination form"])

if __name__ == "__main__":
    unittest.main()

class FZDContinuityEvidenceTests(unittest.TestCase):
    def test_march_legal_scope_and_d12_are_separate(self):
        from compliance_mcp.fzd.current import review_fzd_current
        for day, d12 in [('2027-03-01', 'not_yet_effective'), ('2027-03-03', 'applies')]:
            result = review_fzd_current(case(transaction_date=day), {}, day, 12, day)
            self.assertEqual(result['legal_coverage']['outcome'], 'applies')
            self.assertEqual(result['d12'], d12)
            self.assertEqual(result['escrow_profile_review']['outcome'], 'not_small_lender_exempt')
            self.assertTrue(result['escrow_profile_review']['provenance']['counsel_review_required_before_production'])
            if d12 == 'not_yet_effective':
                self.assertFalse(any('lender.d12.' in issue for issue in result['policy_review']['issues']))
            self.assertEqual(result['allocation_review']['reason'], 'evidence_gap')

    def test_coverage_allocations_reconcile_to_the_cent(self):
        from compliance_mcp.fzd.current import review_flood_allocation
        buildings = [{'id':'a','sfha':True,'allocated_principal':'100.00','insured_value':'80.00','nfip_maximum':'90.00','coverage':'80.00'},
                     {'id':'b','sfha':True,'allocated_principal':'100.00','insured_value':'150.00','nfip_maximum':'120.00','coverage':'100.00'}]
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='allocated')['outcome'], 'met')
        buildings[0]['coverage'] = '79.99'
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='allocated')['outcome'], 'shortfall')
        buildings[0]['coverage'] = '80.00'
        buildings[1]['allocated_principal'] = '99.99'
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='allocated')['reason'], 'allocation_not_reconciled')
        buildings[0].pop('insured_value')
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='allocated')['reason'], 'evidence_gap')

    def test_unallocated_full_principal_and_mixed_evidence(self):
        from compliance_mcp.fzd.current import review_flood_allocation
        buildings = [{'id':'a', 'sfha':True, 'insured_value':'150.00', 'nfip_maximum':'180.00', 'coverage':'150.00'},
                     {'id':'b', 'sfha':True, 'insured_value':'250.00', 'nfip_maximum':'175.00', 'coverage':'175.00'}]
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='unallocated')['outcome'], 'met')
        buildings[0]['allocated_principal'] = '100.00'
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='unallocated')['reason'], 'evidence_gap')
        self.assertEqual(review_flood_allocation('200.00', buildings, allocation_mode='allocated')['reason'], 'evidence_gap')

class FZDCurrentForcePlacementTests(unittest.TestCase):
    def test_dated_period_drives_wrapper_and_preserves_replay(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        value = case(monitoring={"lapse_or_shortfall_detected": True,
                                 "borrower_notified_date": "2026-10-07",
                                 "review_date": "2026-11-22"})
        original = current.select_setting_with_continuity
        def run():
            return current.review_fzd_current(value, {}, "2026-10-07", 360, "2026-10-07")
        baseline = run()
        self.assertEqual(baseline["force_placement_review"]["outcome"], "not_satisfied")
        self.assertEqual(outcomes(baseline["historical_native_decision"])["FZD-FORCE-PLACEMENT"], "not_satisfied")
        def changed(root, key, day, **kwargs):
            selected = original(root, key, day, **kwargs)
            if key == "fzd.force_placement.notice_period" and selected:
                return {**selected, "value": "46"}
            return selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            mutated = run()
        self.assertEqual(mutated["force_placement_review"]["outcome"], "satisfied")
        self.assertEqual({k: v for k, v in mutated["historical_native_decision"].items() if k != "evaluation_timestamp"},
                         {k: v for k, v in baseline["historical_native_decision"].items() if k != "evaluation_timestamp"})
        value["monitoring"]["borrower_notified_date"] = "1900-01-01"
        self.assertEqual(run()["force_placement_review"]["outcome"], "unable_to_determine")

    def test_unresolved_insurance_holds(self):
        from compliance_mcp.fzd.current import review_force_placement_current
        value = case(monitoring={"lapse_or_shortfall_detected": True,
                                 "borrower_notified_date": "2026-10-07", "review_date": "2026-11-22"})
        native = {"rule_results": [{"rule_id": "FZD-INSURANCE", "outcome": "unable_to_determine"}]}
        self.assertEqual(review_force_placement_current(value, native)["outcome"], "review_required")

class FZDCurrentNativeNoticeTests(unittest.TestCase):
    def test_reference_mutation_is_separate_from_policy_and_replay(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        value = case()
        original = current.select_setting_with_continuity
        def run(day="2026-12-13"):
            return current.review_fzd_current(value, {}, "2024-05-01", 360, "2024-05-01", as_of_date="2026-12-15", recorded_date=day)
        baseline = run()
        self.assertEqual(baseline["native_notice_review"]["outcome"], "satisfied")
        def changed(root, key, day, **kwargs):
            selected = original(root, key, day, **kwargs)
            if key == "reference.fzd.native_notice_lead_days" and selected:
                return {**selected, "value": "12"}
            return selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            mutated = run()
        self.assertEqual(mutated["native_notice_review"]["outcome"], "review_required")
        self.assertEqual(mutated["policy_review"], baseline["policy_review"])
        self.assertEqual({k: v for k, v in mutated["historical_native_decision"].items() if k != "evaluation_timestamp"},
                         {k: v for k, v in baseline["historical_native_decision"].items() if k != "evaluation_timestamp"})
        self.assertEqual(run("1900-01-01")["native_notice_review"]["outcome"], "review_required")

class FZDCurrentNFIPTests(unittest.TestCase):
    def test_classification_required_and_table_mutation_changes_maximum(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        self.assertEqual(current.review_nfip_maximum_current("2026-12-10", {"nfip_maximum": "250000"})["outcome"], "review_required")
        evidence = {"property_class": "single_family", "coverage_kind": "building"}
        self.assertEqual(current.review_nfip_maximum_current("2026-12-10", evidence)["maximum_usd"], "250000")
        original = current.select_setting_with_continuity
        def changed(root, key, day, **kwargs):
            selected = original(root, key, day, **kwargs)
            if key == "fzd.nfip.regular_program_maxima" and selected:
                rows = [dict(r) for r in selected["value"]]
                rows[0]["maximum_usd"] = "240000"
                return {**selected, "value": rows}
            return selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            self.assertEqual(current.review_nfip_maximum_current("2026-12-10", evidence)["maximum_usd"], "240000")
        self.assertEqual(current.review_nfip_maximum_current("1900-01-01", evidence)["outcome"], "review_required")
        condo = {"property_class": "residential_condominium_building", "coverage_kind": "building"}
        self.assertEqual(current.review_nfip_maximum_current("2026-12-10", condo)["outcome"], "review_required")

class FZDCurrentEscrowTests(unittest.TestCase):
    def test_dated_scope_and_assets(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        evidence = {"activity": "made", "residential_or_mobile": True,
                    "prior_year_end_assets": {"2024": "1000000000", "2025": "1000000000"}}
        original = current.select_setting_with_continuity
        baseline = current.review_escrow_current("2026-10-07", evidence)
        self.assertFalse(baseline["asset_test_met"])
        def changed(root, key, day, **kwargs):
            selected = original(root, key, day, **kwargs)
            if key == "fzd.flood_escrow.small_institution_assets" and selected:
                return {**selected, "value": "1000000001"}
            if key == "fzd.flood_escrow.applicability" and selected:
                return {**selected, "value": {**selected["value"], "activity_on_or_after": "2027-01-01"}}
            return selected
        with patch.object(current, "select_setting_with_continuity", side_effect=changed):
            self.assertEqual(current.review_escrow_current("2026-10-07", evidence)["outcome"], "outside_scope")
            evidence["prior_year_end_assets"] = {"2025": "1000000000", "2026": "1000000000"}
            self.assertTrue(current.review_escrow_current("2027-03-03", evidence)["asset_test_met"])
        self.assertEqual(current.review_escrow_current("1900-01-01", evidence)["reason"], "no effective escrow setting")
        self.assertEqual(current.review_escrow_current("2026-10-07", {})["outcome"], "review_required")

class FZDRecordedDateTests(unittest.TestCase):
    def test_cutoff_is_not_recorded_date(self):
        from compliance_common.pack import EvaluatorValidationError
        from compliance_mcp.fzd.current import review_fzd_current
        args = (case(), {}, "2024-05-01", 360, "2024-05-01")
        result = review_fzd_current(*args, as_of_date="2026-12-15")
        self.assertEqual(result["native_notice_review"]["reason"], "recorded or transaction date missing")
        with self.assertRaises(EvaluatorValidationError):
            review_fzd_current(*args, as_of_date="2026-12-15", recorded_date="2026-12-16")

    def test_malformed_nfip_table_holds(self):
        from unittest.mock import patch
        from compliance_mcp.fzd import current
        evidence = {"property_class": "single_family", "coverage_kind": "building"}
        for table in ({}, [None], [{"property": "single_family", "coverage": "building", "maximum_usd": "NaN"}],
                      [{"property": "single_family", "coverage": "building", "maximum_usd": "0"}]):
            with self.subTest(table=table), patch.object(current, "select_setting_with_continuity", return_value={"value": table, "row": {}}):
                self.assertEqual(current.review_nfip_maximum_current("2026-12-10", evidence)["outcome"], "review_required")
