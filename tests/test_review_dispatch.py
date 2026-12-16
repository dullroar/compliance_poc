"""Offline dispatch proofs using the checked Foundation request and case vectors."""
import copy
from decimal import Decimal
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from compliance_common import review, review_views, review_wire as wire
from compliance_mcp.hpml.rules import evaluate_hpml_current


class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exchange = wire.loads((wire.DATA / "vectors/exchange.json").read_bytes())
        cls.cases = wire.loads((wire.DATA / "vectors/domain-cases.json").read_bytes())["domains"]
        cls.lock = wire.verify_release(wire.ROOT)

    def request(self, **changes):
        request = copy.deepcopy(self.exchange["examiner"]["request"])
        request.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        request["as_of"] = "2026-08-01T12:00:00Z"
        hpml = copy.deepcopy(next(v["complete"]["case"] for v in self.cases if v["domain"] == "hpml"))
        hpml.update(changes)
        entry = next(e for e in request["cases"] if e["domain"] == "hpml")
        entry.clear()
        entry.update(domain="hpml", state="ready", case=hpml)
        template = request["evidence"][0]
        for field in wire._leaves(hpml):
            meaning, unit = wire.COMPARABLE_FIELDS.get(("hpml", field), ("other", "none"))
            event = wire.EVENT_FIELDS.get(field.rsplit("/", 1)[-1], template["event"])
            request["evidence"].append(dict(template, domain="hpml", field=field, meaning=meaning, unit=unit, event=event))
        request["input_digest"] = wire.input_digest(request)
        return request

    def run_request(self, request):
        return review.dispatch(wire.canonical(request))

    @staticmethod
    def domain(result, name):
        return next(d for d in result["domains"] if d["domain"] == name)

    def test_current_hpml_scoped_and_missing_proof(self):
        request = self.request(consumer_purpose=False, principal_obligation=Decimal("400000.01"),
                               apr=Decimal("7.24000001"), apor=Decimal("5.75"))
        with patch("compliance_mcp.hpml.rules.evaluate_hpml_current", wraps=evaluate_hpml_current) as native:
            result = self.run_request(request)
        passed = native.call_args.args[0]
        self.assertEqual(passed["apr"], Decimal("7.24000001"))
        self.assertEqual(passed["principal_obligation"], Decimal("400000.01"))
        self.assertIsInstance(passed["apor"], Decimal)
        hpml = self.domain(result, "hpml")
        self.assertEqual(hpml["state"], "evaluated")
        decision = hpml["decision"]
        self.assertEqual(decision["final_classification"], "Not Covered")
        self.assertEqual(decision["evaluator"]["name"], "hpml")
        self.assertEqual(decision["rule_pack"]["id"], "hpml")
        self.assertEqual(len(decision["decision_id"]), 64)
        self.assertEqual(result["bundle_digest"], self.lock["bundle_id"])
        self.assertEqual(result["config_digest"], self.lock["config_sha256"])
        self.assertEqual(result["input_digest"], request["input_digest"])
        self.assertEqual([d["domain"] for d in result["domains"]], list(wire.DOMAIN_KEYS))
        missing = self.domain(self.run_request(self.request()), "hpml")["decision"]
        self.assertEqual(missing["determination_status"], "Unable To Determine")
        self.assertIn("pricing_product", {f["field"] for f in missing["missing_facts"]})
        self.assertEqual(self.domain(result, "elig")["reason"], "current_route_unproved")
        self.assertEqual(self.domain(result, "ybs")["state"], "not_run")

    def test_missing_typed_ybs_and_other_input_states(self):
        request = self.request()
        ybs = next(e for e in request["cases"] if e["domain"] == "ybs")
        ybs.clear()
        ybs.update(domain="ybs", state="ready", case={"evaluation_date": "2026-06-01", "subjects": [
            {"id": "ref-person", "type": "person"}]})
        for field in wire._leaves(ybs["case"]):
            request["evidence"].append(dict(request["evidence"][0], domain="ybs", field=field))
        request["input_digest"] = wire.input_digest(request)
        result = self.run_request(request)
        self.assertEqual(self.domain(result, "ybs")["reason"], "typed_ybs_evidence_unavailable")
        self.assertEqual(self.domain(result, "terr"), {"domain": "terr", "state": "not_run", "reason": "not_built"})
        self.assertEqual(self.domain(result, "hpml")["state"], "evaluated")

    def test_unproved_fractional_path_is_held(self):
        request = self.request(applicable_conforming_limit=Decimal("832750.01"))
        result = self.run_request(request)
        self.assertEqual(self.domain(result, "hpml")["reason"], "fractional_path_unproved")

    def test_march_forecast_requires_opt_in_booked_stage_and_matching_provenance(self):
        day = "2027-03-01"
        instant = day + "T12:00:00Z"
        anchor = "ref-fixture-apor"
        request = self.request(
            rate_set_date=day, consumer_purpose=True, closed_end=True, secured_by_principal_dwelling=True,
            lien_position="first", units=1, principal_obligation=250000,
            apr=Decimal("6.375"), apor=Decimal("7.280"), amortization_type="fixed", apor_term_years=30,
            apor_reference={"table_date": day, "product": "ref-apor-fixed-30-year", "source": anchor},
        )
        request.update(stage="booked", as_of="2027-03-08T12:00:00Z")
        for item in request["evidence"]:
            if item["domain"] == "hpml" and item["field"] == "/rate_set_date":
                item["recorded_at"] = item["effective_at"] = instant
            if item["domain"] == "hpml" and (item["field"] == "/apor" or item["field"].startswith("/apor_reference/")):
                item.update(source_type="derived", source_ref=anchor, source_version="ref-assumption",
                            effective_at=instant, recorded_at=instant)

        def evaluate_fixture(data, enabled):
            data["input_digest"] = wire.input_digest(data)
            return self.domain(review.dispatch(wire.canonical(data), march_fixture=enabled), "hpml")

        self.assertEqual(evaluate_fixture(request, False)["state"], "unavailable")
        assumed = evaluate_fixture(request, True)["decision"]
        self.assertIn(("HPML-SPREAD", "does_not_apply"),
                      [(r["rule_id"], r["outcome"]) for r in assumed["rule_results"]])
        margin = next(f["value"] for f in assumed["facts_used"] if f["field"] == "hpml.rate_spread_thresholds")
        self.assertEqual(margin["row"], "march-synthetic-hpml-spreads-snapshot")
        response, decisions, proofs = review_views.assemble(wire.canonical(request), march_fixture=True)
        self.assertEqual(decisions["auditor"]["rules"], [{"rule_id": "AUD-AGENTS", "outcome": "unable_to_determine"}])
        self.assertEqual(response["auditor"]["state"], decisions["auditor"]["state"])
        self.assertEqual(proofs, [])

        request["stage"] = "application"
        self.assertEqual(evaluate_fixture(request, True)["state"], "unavailable")
        request["stage"] = "booked"
        next(e for e in request["evidence"] if e["domain"] == "hpml" and e["field"] == "/apor")["source_type"] = "authority"
        self.assertEqual(evaluate_fixture(request, True)["state"], "unavailable")

    def test_equivalent_fractional_spelling_keeps_native_decision_id(self):
        encoded = wire.canonical(self.request())
        self.assertIn(b'"apr":7.24', encoded)
        alternate = encoded.replace(b'"apr":7.24', b'"apr":7.2400')
        first = self.domain(review.dispatch(encoded), "hpml")["decision"]
        second = self.domain(review.dispatch(alternate), "hpml")["decision"]
        self.assertEqual(first["decision_id"], second["decision_id"])
        self.assertEqual(first["missing_facts"], second["missing_facts"])

    def test_native_release_marker_must_match_exactly_once(self):
        request = self.request()
        for mode in ("changed", "missing", "duplicate"):
            def repinned(case):
                decision = evaluate_hpml_current(case)
                facts = decision["facts_used"]
                marker = next(f for f in facts if f["field"] == "foundation_bundle_id")
                if mode == "changed":
                    marker["value"] = "a" * 64
                elif mode == "missing":
                    facts.remove(marker)
                else:
                    facts.append(copy.deepcopy(marker))
                return decision
            with self.subTest(mode=mode), patch("compliance_mcp.hpml.rules.evaluate_hpml_current", side_effect=repinned):
                hpml = self.domain(self.run_request(request), "hpml")
                self.assertEqual(hpml, {"domain": "hpml", "state": "unavailable", "reason": "native_release_mismatch"})

    def test_invalid_directory_and_registry_rejected_before_evaluation(self):
        for name in ("duplicate", "unknown"):
            request = self.request()
            request["cases"][1]["domain"] = "elig" if name == "duplicate" else "ref-unknown"
            request["input_digest"] = wire.input_digest(request)
            with self.assertRaises(wire.ContractError):
                self.run_request(request)
        with patch.object(review.regimes, "keys", return_value=("hpml", "auditor")):
            with self.assertRaisesRegex(review.DispatchError, "native registry mismatch"):
                self.run_request(self.request())

    def test_failure_and_trace_are_redacted_and_scoped(self):
        request = self.request()
        with patch("compliance_mcp.hpml.rules.evaluate_hpml_current", side_effect=ValueError("secret case data")):
            result = self.run_request(request)
        self.assertEqual(self.domain(result, "hpml")["reason"], "native_evaluation_failed")
        self.assertNotIn("secret", repr(result))
        self.assertEqual(self.domain(result, "elig")["reason"], "current_route_unproved")
        with tempfile.TemporaryDirectory() as temp:
            trace = Path(temp) / "trace"
            with patch.dict(os.environ, {"COMPLIANCE_RULE_TRACE": str(trace)}):
                result = self.run_request(request)
            self.assertEqual(self.domain(result, "hpml")["reason"], "native_trace_active")
            self.assertFalse(trace.exists())


if __name__ == "__main__":
    unittest.main()
