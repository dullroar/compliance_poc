"""Offline request contract proofs against the installed Foundation release."""
import copy
from decimal import Decimal
from hashlib import sha256
import unittest
from unittest.mock import patch

from compliance_common import review_wire as wire


class RequestWireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = wire.loads((wire.DATA / "vectors/exchange.json").read_bytes())
        cls.digests = wire.loads((wire.DATA / "vectors/digests.json").read_bytes())
        cls.lock = wire.verify_release(wire.ROOT)

    def request(self, role="examiner"):
        request = copy.deepcopy(self.vectors[role]["request"])
        request["bundle_digest"] = self.lock["bundle_id"]
        request["config_digest"] = self.lock["config_sha256"]
        return self.sign(request)

    @staticmethod
    def sign(request):
        request["input_digest"] = wire.input_digest(request)
        return request

    def reject(self, request, *, sign=True):
        if sign:
            self.sign(request)
        with self.assertRaises(wire.ContractError):
            wire.validate_request(request)

    def test_released_vectors_and_role_exclusions(self):
        data = self.digests
        encoded = wire.canonical(data["canonical_example"])
        self.assertEqual(encoded.decode(), data["canonical_utf8"])
        self.assertEqual(sha256(encoded).hexdigest(), data["sha256"])
        for role in ("examiner", "loan_officer"):
            original = self.vectors[role]["request"]
            self.assertEqual(wire.input_digest(original), data["input_digest"])
            wire._validate_request(original, "a" * 64, "b" * 64)
            wire.validate_request(self.request(role))
        for invalid in self.vectors["invalid"]:
            if invalid["kind"] == "request":
                with self.assertRaises(wire.ContractError):
                    wire._validate_request(invalid["value"], "a" * 64, "b" * 64)
        request = self.request()
        digest = wire.input_digest(request)
        request.update(role="loan_officer", correlation="ref-other")
        self.assertEqual(wire.input_digest(request), digest)
        wire.validate_request(request)

    def test_digest_release_directory_and_version(self):
        for field, value in (("bundle_digest", "a" * 64), ("config_digest", "b" * 64), ("version", "2.0")):
            request = self.request()
            request[field] = value
            self.reject(request)
        request = self.request()
        request["input_digest"] = "0" * 64
        self.reject(request, sign=False)
        request = self.request()
        request["cases"][0], request["cases"][1] = request["cases"][1], request["cases"][0]
        self.reject(request)
        request = self.request()
        request["cases"][1]["domain"] = "elig"
        self.reject(request)
        fake = dict(self.lock, bundle_id="0" * 64)
        with patch.object(wire, "verify_release", return_value=fake), self.assertRaises(wire.ContractError):
            wire.validate_request(self.request())

    def test_evidence_scope_dates_and_completeness(self):
        for change in ({"request_ref": "ref-other"}, {"field": "/absent"}, {"recorded_at": "2026-06-04T00:00:00Z"},
                       {"effective_at": "2026-02-30T00:00:00Z"}, {"meaning": "principal", "unit": "USD"}):
            request = self.request()
            request["evidence"][0].update(change)
            self.reject(request)
        request = self.request()
        request["evidence"].append(copy.deepcopy(request["evidence"][0]))
        self.reject(request)
        request = self.request()
        request["evidence"] = []
        self.reject(request)
        request = self.request()
        request["time_zone"] = "Invalid/Zone"
        self.reject(request)

    def test_event_and_comparable_binding(self):
        request = self.request()
        entry = next(e for e in request["cases"] if e["domain"] == "brr")
        entry.clear()
        entry.update(domain="brr", state="ready", case={"application_date": "2026-06-01", "review_date": "2026-06-02",
                                                       "requested_amount": Decimal("350000.01"), "decision_date": "2026-06-02"})
        template = request["evidence"][0]
        for field in entry["case"]:
            ev = dict(template, domain="brr", field="/" + field, meaning="other", unit="none")
            if field == "requested_amount":
                ev.update(meaning="requested_amount", unit="USD")
            if field == "decision_date":
                ev["event"] = "decision"
            request["evidence"].append(ev)
        wire.validate_request(self.sign(request))
        for field, update in (("/requested_amount", {"unit": "percent"}), ("/decision_date", {"event": "receipt"})):
            bad = copy.deepcopy(request)
            next(e for e in bad["evidence"] if e["domain"] == "brr" and e["field"] == field).update(update)
            self.reject(bad)
        bad = copy.deepcopy(request)
        next(e for e in bad["cases"] if e["domain"] == "brr")["case"]["decision_date"] = "2026-06-04"
        self.reject(bad)

    def test_privacy_unknown_nested_fields_and_error_redaction(self):
        for case in ({"transaction_date": "2026-06-01", "date_of_birth": "1990-01-01"},
                     {"transaction_date": "2026-06-01", "case_id": "Private Person"},
                     {"transaction_date": "2026-06-01", "unknown-secret-value": {"other": 1}}):
            request = self.request()
            request["cases"][0]["case"] = case
            self.sign(request)
            with self.assertRaises(wire.ContractError) as caught:
                wire.validate_request(request)
            self.assertNotIn("Private Person", str(caught.exception))
            self.assertNotIn("unknown-secret-value", str(caught.exception))
        request = self.request()
        entry = next(item for item in request["cases"] if item["domain"] == "ybs")
        entry.clear()
        entry.update(domain="ybs", state="ready", case={"evaluation_date": "2026-06-01", "subjects": [
            {"id": "ref-person", "type": "person", "date_of_birth": "1990-01-01"}]})
        self.reject(request)
        entry["case"]["subjects"][0].pop("date_of_birth")
        entry["case"]["subjects"][0]["unapproved"] = "ref-unknown"
        self.reject(request)

    def test_bounds_decimal_duplicates_and_safe_schema(self):
        self.assertEqual(wire.canonical(wire.loads('{"n":350000.0100,"z":-0.0}')), b'{"n":350000.01,"z":0}')
        for data in ('{"x":1,"x":2}', '{"x":NaN}', '[' * 26 + '0' + ']' * 26, '"' + 'x' * 262145 + '"', b'\xff', b'\xff\xfe{\x00}\x00'):
            with self.assertRaises(wire.ContractError):
                wire.loads(data)
        for value in (1.0, Decimal("1e21"), {"x": object()}):
            with self.assertRaises(wire.ContractError):
                wire.canonical(value)
        for schema in ({"$ref": "https://example.invalid/schema"}, {"$dynamicRef": "#/$defs/x"}, {"$id": "urn:other"}):
            with self.assertRaises(wire.ContractError):
                wire._schema_safe(schema, native=True)


if __name__ == "__main__":
    unittest.main()
