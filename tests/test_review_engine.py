"""Offline synthetic routes and their isolation from ordinary reviews."""
import copy
import unittest

from compliance_common import review, review_views, review_wire as wire
from test_review_dispatch import DispatchTests


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DispatchTests.setUpClass()
        cls.fixture = DispatchTests()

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

    def test_other_dates_do_not_enable_diagnostic_routes(self):
        request = self.request()
        request["as_of"] = "2027-04-08T12:00:00Z"
        request["input_digest"] = wire.input_digest(request)
        rows = review.dispatch(wire.canonical(request), march_fixture=True)["domains"]
        self.assertTrue(all(next(r for r in rows if r["domain"] == d)["state"] == "unavailable"
                            for d in ("brr", "trid", "ecoa")))
