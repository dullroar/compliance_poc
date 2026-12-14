"""Offline synthetic routes and their isolation from ordinary reviews."""
import copy
import unittest
from unittest.mock import patch

from compliance_common import review, review_views, review_wire as wire
import test_review_dispatch


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_dispatch.DispatchTests.setUpClass()
        cls.fixture = test_review_dispatch.DispatchTests()

    def request(self):
        request = self.fixture.request()
        request.update(stage="booked", as_of="2027-03-08T12:00:00Z")
        for domain in ("brr", "trid", "ecoa"):
            case = copy.deepcopy(next(v["complete"]["case"] for v in self.fixture.cases if v["domain"] == domain))
            entry = next(e for e in request["cases"] if e["domain"] == domain)
            entry.clear()
            entry.update(domain=domain, state="ready", case=case)
            for field in wire._leaves(case):
                meaning, unit = wire.COMPARABLE_FIELDS.get((domain, field), ("other", "none"))
                event = wire.EVENT_FIELDS.get(field.rsplit("/", 1)[-1], request["evidence"][0]["event"])
                request["evidence"].append(dict(request["evidence"][0], domain=domain, field=field,
                                                meaning=meaning, unit=unit, event=event))
        request["input_digest"] = wire.input_digest(request)
        return request

    def test_diagnostics_are_opt_in_and_keep_native_identities(self):
        request = self.request()
        raw = wire.canonical(request)
        ordinary = review.dispatch(raw)
        diagnostic = review.dispatch(raw, march_fixture=True)
        self.assertEqual(len(diagnostic["domains"]), 18)
        for domain in ("brr", "trid", "ecoa"):
            before = next(row for row in ordinary["domains"] if row["domain"] == domain)
            after = next(row for row in diagnostic["domains"] if row["domain"] == domain)
            self.assertEqual(before["reason"], "current_route_unproved")
            self.assertEqual(after["state"], "evaluated")
            self.assertEqual(after["decision"]["evaluator"]["name"], domain)
            self.assertEqual(after["limitations"], ["synthetic_march_legacy_pack_diagnostic"])
        response, decisions, _ = review_views.project(request, diagnostic, march_fixture=True)
        self.assertTrue({"brr", "trid", "ecoa"}.issubset(decisions))
        self.assertEqual(len(response["domains"]), 18)

    def test_receipt_proof_requires_matching_evidence_scope(self):
        request = self.request()
        response, _, proofs = review_views.assemble(wire.canonical(request), march_fixture=True)
        self.assertEqual({p["domain"] for p in proofs}, {"trid", "ecoa"})
        self.assertTrue(all(p["proof"]["status"] == "conflict" for p in proofs))
        self.assertEqual(response["view"]["comparisons"], proofs)
        ecoa = next(e for e in request["evidence"] if e["domain"] == "ecoa" and e["field"] == "/application_received_date")
        ecoa["source_ref"] = "ref-other-document"
        request["input_digest"] = wire.input_digest(request)
        examiner, _, proofs = review_views.assemble(wire.canonical(request), march_fixture=True)
        self.assertEqual({p["domain"] for p in proofs}, {"trid", "ecoa"})
        self.assertTrue(all(p["proof"]["status"] == p["proof"]["reason"] == "different_scope" for p in proofs))
        request["role"] = "loan_officer"
        officer, _, hidden = review_views.assemble(wire.canonical(request), march_fixture=True)
        self.assertEqual(proofs, hidden)
        self.assertEqual(examiner["comparison_digest"], officer["comparison_digest"])
        self.assertNotIn("comparisons", officer["view"])
        self.assertNotIn("ref-other-document", repr(officer))

    def test_decision_stage_allows_brr_and_ecoa_only(self):
        request = self.request()
        request["stage"] = "decision"
        request["input_digest"] = wire.input_digest(request)
        rows = review.dispatch(wire.canonical(request), march_fixture=True)["domains"]
        self.assertEqual(next(r for r in rows if r["domain"] == "brr")["state"], "evaluated")
        self.assertEqual(next(r for r in rows if r["domain"] == "ecoa")["state"], "evaluated")
        self.assertEqual(next(r for r in rows if r["domain"] == "trid")["state"], "unavailable")

    def test_vmi_catalog_families_accept_only_concrete_native_suffixes(self):
        catalog = wire._catalog(wire.verify_release(wire.ROOT))
        for rule in ("VMI-REQUEST-AGE", "VMI-REQUEST-MARITAL-STATUS", "VMI-OBSERVATION-RACE"):
            self.assertEqual(wire.catalog_rule(catalog, "vmi", rule)["domain"], "vmi")
        for rule in ("VMI-REQUEST-*", "VMI-OBSERVATION-AGE", "VMI-REQUEST-UNKNOWN"):
            with self.subTest(rule=rule), self.assertRaises(wire.ContractError):
                wire.catalog_rule(catalog, "vmi", rule)

    def test_all_diagnostic_native_routes_against_released_cases(self):
        request = self.request()
        for domain in sorted(review._MARCH_DIAGNOSTIC_ROUTES):
            with self.subTest(domain=domain):
                case = copy.deepcopy(next(v["complete"]["case"] for v in self.fixture.cases if v["domain"] == domain))
                if review._has_decimal(case, domain=domain):
                    with self.assertRaisesRegex(review.DispatchError, "fractional path unproved"):
                        review._march_diagnostic(domain, case, request)
                    continue
                decision = review._march_diagnostic(domain, case, request)
                self.assertEqual(decision["evaluator"]["name"], domain)
                self.assertEqual(decision["rule_pack"]["id"], domain)
                self.assertTrue(decision["rule_results"])

    def test_hmda_spread_retains_exact_fractional_values(self):
        from decimal import Decimal
        request = self.request()
        case = copy.deepcopy(next(v["complete"]["case"] for v in self.fixture.cases if v["domain"] == "hmda"))
        case.update(apr=Decimal("8.12"), apor=Decimal("6.86"), reported_rate_spread=Decimal("1.26000001"))
        decision = review._march_diagnostic("hmda", case, request)
        rule = next(r for r in decision["rule_results"] if r["rule_id"] == "HMDA-RATE-SPREAD")
        self.assertEqual(rule["outcome"], "not_satisfied")
        self.assertEqual(rule["value"], "1.26000001")

    def test_auditor_receives_actual_siblings_and_failure(self):
        request = self.request()
        request["stage"] = "decision"
        request["input_digest"] = wire.input_digest(request)
        with patch("compliance_mcp.ecoa.evaluate_ecoa", side_effect=ValueError("private case")):
            dispatched = review.dispatch(wire.canonical(request), march_fixture=True)
        audit = review_views._decision_audit(request, dispatched)
        self.assertIn("brr", audit["auditor_evaluation"]["agents_reviewed"])
        self.assertIn("ecoa", audit["auditor_evaluation"]["agents_missing"])
        self.assertNotIn("private case", repr(audit))
        response, decisions, _ = review_views.project(request, dispatched, march_fixture=True)
        self.assertIn("auditor", decisions)
        self.assertEqual({r["rule_id"] for r in decisions["auditor"]["rules"]},
                         {r["rule_id"] for r in audit["rule_results"]})
        self.assertNotEqual(response["auditor"]["state"], "not_run")

    def test_other_dates_do_not_enable_diagnostic_routes(self):
        request = self.request()
        request["as_of"] = "2027-04-08T12:00:00Z"
        request["input_digest"] = wire.input_digest(request)
        rows = review.dispatch(wire.canonical(request), march_fixture=True)["domains"]
        self.assertTrue(all(next(r for r in rows if r["domain"] == d)["state"] == "unavailable"
                            for d in ("brr", "trid", "ecoa")))
