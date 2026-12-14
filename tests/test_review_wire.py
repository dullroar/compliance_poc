"""Offline request contract proofs against the installed Foundation release."""
import copy
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from compliance_common import review_wire as wire
from compliance_common import suite_data as suite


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
            wire._validate_request(original, "a" * 64, "b" * 64, wire._wire_contract())
            wire.validate_request(self.request(role))
        for invalid in self.vectors["invalid"]:
            if invalid["kind"] == "request":
                with self.assertRaises(wire.ContractError):
                    wire._validate_request(invalid["value"], "a" * 64, "b" * 64, wire._wire_contract())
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

    def test_policy_repin_and_wire_drift(self):
        # This is a synthetic, lock-compatible repin, not a Foundation approval.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(wire.DATA, root / "suite_data")
            shutil.copyfile(wire.ROOT / "suite.lock.json", root / "suite.lock.json")
            payload = root / "suite_data"
            yaml = payload / "config/lending.yaml"
            original = yaml.read_text()
            old = "value: '350000.00'"
            self.assertEqual(original.count(old), 1)
            yaml.write_text(original.replace(old, "value: '350001.00'"))
            projection = payload / "config/lending.json"
            data = json.loads(projection.read_bytes())
            setting = next(item for item in data["settings"] if item["key"] == "policy.native.ybs_small_max_income")
            setting["rows"][0]["value"] = "350001.00"
            projection.write_bytes(suite._canonical(data))

            def repin(paths):
                manifest = json.loads((payload / "manifest.json").read_bytes())
                for entry in manifest["core"]["files"]:
                    if entry["path"] in paths:
                        raw = (payload / entry["path"]).read_bytes()
                        entry.update(bytes=len(raw), sha256=sha256(raw).hexdigest())
                manifest["bundle_id"] = sha256(suite._canonical(manifest["core"])).hexdigest()
                raw = suite._canonical(manifest)
                (payload / "manifest.json").write_bytes(raw)
                lock = json.loads((root / "suite.lock.json").read_bytes())
                lock.update(bundle_id=manifest["bundle_id"], manifest_sha256=sha256(raw).hexdigest(),
                            config_sha256=sha256(yaml.read_bytes()).hexdigest())
                (root / "suite.lock.json").write_bytes(suite._canonical(lock))
                return suite.verify_release(root)

            lock = repin({"config/lending.yaml", "config/lending.json"})
            self.assertNotEqual(lock["bundle_id"], self.lock["bundle_id"])
            request = self.request()
            with patch.object(wire, "ROOT", root), patch.object(wire, "DATA", payload):
                with self.assertRaises(wire.ContractError):
                    wire.validate_request(request)
                request.update(bundle_digest=lock["bundle_id"], config_digest=lock["config_sha256"])
                wire.validate_request(self.sign(request))
                # A repinned same-version schema must still fail compatibility.
                schema = payload / "contracts/native/elig.json"
                schema.write_bytes(schema.read_bytes() + b" ")
                lock = repin({"contracts/native/elig.json"})
                request.update(bundle_digest=lock["bundle_id"], config_digest=lock["config_sha256"])
                with self.assertRaises(wire.ContractError):
                    wire.validate_request(self.sign(request))

    def test_post_verify_schema_and_directory_tamper(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(wire.DATA, root / "suite_data")
            shutil.copyfile(wire.ROOT / "suite.lock.json", root / "suite.lock.json")
            payload = root / "suite_data"
            verify = wire.verify_release
            for name in ("contracts/request.schema.json", "contracts/directory.json", "contracts/native/elig.json"):
                path = payload / name
                original = path.read_bytes()

                def mutate_after_verification(root_arg):
                    lock = verify(root_arg)
                    path.write_bytes(original + b" ")
                    return lock

                with patch.object(wire, "ROOT", root), patch.object(wire, "DATA", payload), \
                     patch.object(wire, "verify_release", side_effect=mutate_after_verification):
                    with self.assertRaises(wire.ContractError):
                        wire.validate_request(self.request())
                path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
