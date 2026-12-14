"""Offline request contract proofs against the installed Foundation release."""
import copy
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from compliance_common import review_wire as wire
from compliance_common import suite_data as suite
from compliance_common import review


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
            for name in ("contracts/request.schema.json", "contracts/response.schema.json", "contracts/directory.json", "contracts/native/elig.json"):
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


class Version11WireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle_path = os.environ.get("RDD_REVIEW_V11_BUNDLE")
        revision = os.environ.get("RDD_REVIEW_V11_REVISION")
        lock_sha = os.environ.get("RDD_REVIEW_V11_LOCK_SHA256")
        if bundle_path and (revision is None or lock_sha is None):
            raise ValueError("the supplied 1.1 bundle needs its independent revision and lock digest")
        if (revision is None) != (lock_sha is None):
            raise ValueError("revision and lock digest must be supplied together")
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        if bundle_path:
            bundle = Path(bundle_path)
        else:
            installed = wire.ROOT
            if lock_sha is None:
                lock_sha = sha256((installed / "suite.lock.json").read_bytes()).hexdigest()
            checked = suite.verify_release(installed, expected_revision=revision, expected_lock_sha256=lock_sha)
            if checked["contract_version"] != "1.1":
                raise unittest.SkipTest("a trusted 1.1 release is required")
            revision = checked["foundation_revision"]
            bundle = Path(cls.temp.name) / "export"
            bundle.mkdir()
            shutil.copyfile(installed / "suite.lock.json", bundle / "suite.lock.json")
            shutil.copytree(installed / "suite_data", bundle / "suite_data", symlinks=True)
            suite.verify_release(bundle, expected_revision=revision, expected_lock_sha256=lock_sha)
        cls.root = Path(cls.temp.name) / "installed"
        cls.root.mkdir()
        suite.install_release(cls.root, bundle, revision, lock_sha)
        cls.lock = suite.verify_release(cls.root, expected_revision=revision, expected_lock_sha256=lock_sha)
        cls.data = cls.root / "suite_data"
        cls.vectors = wire.loads((cls.data / "vectors/exchange-1.1.json").read_bytes())

    def scoped(self):
        return patch.multiple(wire, ROOT=self.root, DATA=self.data)

    def request(self, role="examiner"):
        result = copy.deepcopy(self.vectors[role]["request"])
        result.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
        result["input_digest"] = wire.input_digest(result)
        return result

    def response(self, request):
        result = copy.deepcopy(self.vectors[request["role"]]["response"])
        for field in ("bundle_digest", "config_digest", "input_digest"):
            result[field] = request[field]
        result["decision_digest"] = wire.decision_digest(result)
        return result

    def test_verified_bundle_golden_roles_and_legacy_replay(self):
        with self.scoped():
            for role in ("examiner", "loan_officer"):
                request = self.request(role)
                wire.validate_request(request)
                wire.validate_response(self.response(request), request)
            old = wire.loads((self.data / "vectors/exchange.json").read_bytes())["examiner"]["request"]
            old.update(bundle_digest=self.lock["bundle_id"], config_digest=self.lock["config_sha256"])
            old["input_digest"] = wire.input_digest(old)
            wire.validate_request(old)
            old_response = wire.loads((self.data / "vectors/exchange.json").read_bytes())["examiner"]["response"]
            for field in ("bundle_digest", "config_digest", "input_digest"):
                old_response[field] = old[field]
            old_response["decision_digest"] = wire.decision_digest(old_response)
            wire.validate_response(old_response, old)
            self.assertEqual(wire.validate_request(self.request())["cases"][5]["supplement"]["income"][0]["sources"][0]["amount"], Decimal("349999.99"))
            legacy = next(d for d in review.dispatch(wire.canonical(old))["domains"] if d["domain"] == "ybs")
            self.assertEqual(legacy, {"domain": "ybs", "state": "not_run", "reason": "not_built"})
            ready = copy.deepcopy(old)
            entry = next(e for e in ready["cases"] if e["domain"] == "ybs")
            entry.clear()
            entry.update(domain="ybs", state="ready", case={"evaluation_date": "2026-06-01", "subjects": [
                {"id": "ref-person", "type": "person"}]})
            for field in wire._leaves(entry["case"]):
                ready["evidence"].append(dict(ready["evidence"][0], domain="ybs", field=field))
            ready["input_digest"] = wire.input_digest(ready)
            held = next(d for d in review.dispatch(wire.canonical(ready))["domains"] if d["domain"] == "ybs")
            self.assertEqual(held["reason"], "typed_ybs_evidence_unavailable")
            domain = next(d for d in review.dispatch(wire.canonical(self.request()))["domains"] if d["domain"] == "ybs")
            self.assertEqual(domain["state"], "evaluated")
            self.assertEqual(domain["decision"]["current_policy"]["bundle_id"], self.lock["bundle_id"])
            self.assertEqual(domain["decision"]["evaluator"]["name"], "ybs")
            self.assertIn("Young evidence is not transferred in this review.", domain["limitations"])

    def test_ybs_provenance_and_chronology_mutations(self):
        mutations = [
            lambda r: r["cases"][5]["supplement"]["income"][0].update(date_of_birth="2000-01-01"),
            lambda r: r["cases"][5]["supplement"]["entities"][0]["owners"][0].update(subject_ref="ref-unknown"),
            lambda r: r["cases"][5]["supplement"]["entities"][0]["owners"][0].update(votes=101),
            lambda r: r["cases"][5]["supplement"]["income"][0].update(records_through="2027-12-31"),
            lambda r: next(e for e in r["evidence"] if e["field"].startswith("/supplement/")).update(subject_ref="ref-other"),
            lambda r: next(e for e in r["evidence"] if e["field"].endswith("/amount")).update(unit="none"),
            lambda r: next(e for e in r["evidence"] if e["field"].endswith("/amount")).update(source_ref="ref-other"),
            lambda r: next(e for e in r["evidence"] if e["field"].endswith("/amount")).update(recorded_at="2027-03-01T12:00:00Z"),
            lambda r: next(e for e in r["evidence"] if e["field"].endswith("/records_through")).update(effective_at="2026-01-01T12:00:00Z"),
            lambda r: r["evidence"].append(copy.deepcopy(r["evidence"][-1])),
            lambda r: r["evidence"].pop(),
        ]
        with self.scoped():
            for mutate in mutations:
                request = self.request()
                mutate(request)
                request["input_digest"] = wire.input_digest(request)
                with self.subTest(mutation=mutate), self.assertRaises(wire.ContractError):
                    wire.validate_request(request)
            old = self.request()
            old["version"] = "1.0"
            old["input_digest"] = wire.input_digest(old)
            with self.assertRaises(wire.ContractError):
                wire.validate_request(old)
            request = self.request()
            request["cases"][5]["supplement"]["income"][0]["sources"][0]["amount"] = Decimal("350000.00")
            self.assertNotEqual(wire.input_digest(request), request["input_digest"])
            with self.assertRaises(wire.ContractError):
                wire.validate_request(request)

    def test_lock_version_and_schema_bytes_are_required(self):
        request = self.request()
        with self.scoped():
            validators = wire._wire_contract("1.1")
            with self.assertRaises(wire.ContractError):
                wire._validate_request(request, self.lock["bundle_id"], self.lock["config_sha256"], validators, "1.0")
            for path in wire.WIRE_11_HASHES:
                original = (self.data / path).read_bytes()
                try:
                    (self.data / path).write_bytes(original + b" ")
                    with self.assertRaises(wire.ContractError):
                        wire._wire_contract("1.1")
                finally:
                    (self.data / path).write_bytes(original)

    def test_examiner_finding_binds_supplement_evidence(self):
        request = self.request()
        result = self.response(request)
        field = "/supplement/entities/0/owners/0/active_producer"
        evidence = next(e for e in request["evidence"] if e["field"] == field)
        result["domains"][5].update(state="unable_to_determine", reason="not_built")
        result["view"]["findings"] = [{"domain": "ybs", "rule_id": "YBS-PERSON-*-PRODUCER",
            "outcome": "unable_to_determine", "fact": {"field": field, "value": True},
            "citation": "12 CFR 614.4165(b)(1)(i)", "basis": "regulatory",
            "source_version": evidence["source_version"], "evidence_ref": evidence["source_ref"]}]
        result["decision_digest"] = wire.decision_digest(result)
        with self.scoped():
            wire.validate_response(result, request)
            result["view"]["findings"][0]["fact"]["value"] = False
            with self.assertRaises(wire.ContractError):
                wire.validate_response(result, request)

    def test_real_hpml_dispatch_uses_installed_11_release(self):
        from compliance_mcp.hpml import current
        request = self.request()
        cases = wire.loads((self.data / "vectors/domain-cases.json").read_bytes())["domains"]
        case = copy.deepcopy(next(v["complete"]["case"] for v in cases if v["domain"] == "hpml"))
        case["consumer_purpose"] = False
        slot = next(e for e in request["cases"] if e["domain"] == "hpml")
        slot.clear()
        slot.update(domain="hpml", state="ready", case=case)
        prototype = request["evidence"][0]
        for field in wire._leaves(case):
            meaning, unit = wire.COMPARABLE_FIELDS.get(("hpml", field), ("other", "none"))
            event = wire.EVENT_FIELDS.get(field.rsplit("/", 1)[-1], prototype["event"])
            request["evidence"].append(dict(prototype, domain="hpml", field=field, meaning=meaning, unit=unit, event=event))
        request["input_digest"] = wire.input_digest(request)
        with self.scoped(), patch.object(current, "ROOT", self.root):
            result = review.dispatch(wire.canonical(request))
        hpml = next(d for d in result["domains"] if d["domain"] == "hpml")
        self.assertEqual(hpml["state"], "evaluated")
        self.assertEqual(hpml["decision"]["final_classification"], "Not Covered")
        self.assertIn({"field": "foundation_bundle_id", "value": self.lock["bundle_id"]}, hpml["decision"]["facts_used"])

    def test_ybs_owner_totals_use_exact_arithmetic(self):
        request = self.request()
        slot = request["cases"][5]
        case, supplement = slot["case"], slot["supplement"]
        case["subjects"].append({"id": "ref-other-person", "type": "person"})
        owners = supplement["entities"][0]["owners"]
        owners[0].update(votes=99, beneficial_ownership=99)
        owners.append({"subject_ref": "ref-other-person", "votes": 1, "beneficial_ownership": 1, "active_producer": True})
        with self.scoped():
            validators = wire._wire_contract("1.1")
            args = (case, supplement, wire._instant(request["as_of"]), wire.ZoneInfo(request["time_zone"]), validators)
            wire._ybs_evidence(*args)
            for field in ("votes", "beneficial_ownership"):
                owners[1][field] = Decimal("1.00000000000000000000000000001")
                with self.subTest(field=field), self.assertRaises(wire.ContractError):
                    wire._ybs_evidence(*args)
                owners[1][field] = 1


class ResponseWireTests(unittest.TestCase):
    setUpClass = RequestWireTests.__dict__["setUpClass"]
    request = RequestWireTests.request
    sign = staticmethod(RequestWireTests.sign)

    def response(self, request, role="examiner"):
        result = copy.deepcopy(self.vectors[role]["response"])
        for key in ("bundle_digest", "config_digest", "input_digest"):
            result[key] = request[key]
        return self.sign_response(result)

    @staticmethod
    def sign_response(response):
        response["decision_digest"] = wire.decision_digest(response)
        return response

    def test_golden_responses_both_roles_and_invalid_vectors(self):
        validators = wire._wire_contract()
        for role in ("loan_officer", "examiner"):
            original = self.vectors[role]
            self.assertEqual(wire.decision_digest(original["response"]), self.digests["decision_digest"])
            wire._validate_response(original["response"], original["request"], validators, self.lock)
            request = self.request(role)
            wire.validate_response(self.response(request, role), request)
        for item in self.vectors["invalid"]:
            if item["kind"] == "response":
                request = self.vectors["loan_officer"]["request"]
                with self.assertRaises(wire.ContractError):
                    wire._validate_response(item["value"], request, validators, self.lock)
        officer = self.response(self.request("loan_officer"), "loan_officer")
        examiner = self.response(self.request("examiner"), "examiner")
        self.assertEqual(officer["decision_digest"], examiner["decision_digest"])

    def test_identity_role_order_digest_and_limited_states(self):
        request = self.request()
        for field, value in (("role", "loan_officer"), ("request_ref", "ref-other"),
                             ("bundle_digest", "0" * 64), ("input_digest", "0" * 64)):
            response = self.response(request)
            response[field] = value
            with self.assertRaises(wire.ContractError):
                wire.validate_response(self.sign_response(response), request)
        response = self.response(request)
        response["decision_digest"] = "0" * 64
        with self.assertRaises(wire.ContractError):
            wire.validate_response(response, request)
        response = self.response(request)
        response["domains"][0], response["domains"][1] = response["domains"][1], response["domains"][0]
        with self.assertRaises(wire.ContractError):
            wire.validate_response(self.sign_response(response), request)
        response = self.response(request)
        response["domains"][1].update(state="satisfied", coverage="triggered")
        with self.assertRaises(wire.ContractError):
            wire.validate_response(self.sign_response(response), request)
        response = self.response(request)
        response.update(overflow=True, operational_state="hold")
        response["domains"][0].update(state="unavailable", reason="not_built")
        wire.validate_response(self.sign_response(response), request)
        response["auditor"]["state"] = "satisfied"
        with self.assertRaises(wire.ContractError):
            wire.validate_response(self.sign_response(response), request)

    def test_examiner_finding_must_match_catalog_and_case_evidence(self):
        request = self.request()
        response = self.response(request)
        response["domains"][0].update(state="review_required", coverage="triggered")
        finding = {"domain": "elig", "rule_id": "ELIG-COVERAGE", "outcome": "review_required",
                   "fact": {"field": "/transaction_date", "value": "2026-06-01"}, "citation": "12 CFR 613.3000(b)",
                   "basis": "regulatory", "source_version": "ref-v1", "evidence_ref": "ref-evidence"}
        response["view"]["findings"] = [finding]
        wire.validate_response(self.sign_response(response), request)
        no_result = copy.deepcopy(response)
        no_result["domains"][0]["state"] = "not_run"
        with self.assertRaises(wire.ContractError):
            wire.validate_response(self.sign_response(no_result), request)
        for update in ({"evidence_ref": "ref-other"}, {"source_version": "ref-other"},
                       {"citation": "12 CFR 999.1"}, {"domain": "terr"},
                       {"fact": {"field": "/transaction_date", "value": "2026-06-02"}},
                       {"fact": {"field": "/other", "value": "2026-06-01"}}):
            bad = copy.deepcopy(response)
            bad["view"]["findings"][0].update(update)
            with self.assertRaises(wire.ContractError):
                wire.validate_response(self.sign_response(bad), request)

    def test_comparison_proof_scope_and_officer_hidden_digest(self):
        request = self.request()
        entry = next(e for e in request["cases"] if e["domain"] == "brr")
        entry.clear()
        entry.update(domain="brr", state="ready", case={"application_date": "2026-06-01", "review_date": "2026-06-02",
                                                       "requested_amount": Decimal("100.00")})
        template = request["evidence"][0]
        for field in entry["case"]:
            ev = dict(template, domain="brr", field="/" + field, meaning="other", unit="none")
            if field == "requested_amount":
                ev.update(meaning="requested_amount", unit="USD")
            request["evidence"].append(ev)
        self.sign(request)
        obs = {"domain": "brr", "field": "/requested_amount", "request_ref": "ref-request", "subject_ref": "ref-subject",
               "document_ref": "ref-evidence", "source_version": "ref-v1", "purpose": "business", "event": "decision",
               "at": "2026-06-01T00:00:00Z", "meaning": "requested_amount", "unit": "USD", "value": "100.00"}
        proofs = [{"domain": "brr", "proof": {"status": "match", "left": obs, "right": copy.deepcopy(obs)}}]
        response = self.response(request)
        next(d for d in response["domains"] if d["domain"] == "brr").update(state="review_required", coverage="triggered", comparison="match")
        response["view"]["comparisons"] = proofs
        response["comparison_digest"] = wire.comparison_digest(proofs)
        wire.validate_response(self.sign_response(response), request)
        for update in ({"subject_ref": "ref-other"}, {"field": "/approved_amount"}, {"value": "100.01"},
                       {"source_version": "ref-other"}, {"unit": "date"}):
            bad = copy.deepcopy(response)
            bad["view"]["comparisons"][0]["proof"]["left"].update(update)
            bad["comparison_digest"] = wire.comparison_digest(bad["view"]["comparisons"])
            with self.assertRaises(wire.ContractError):
                wire.validate_response(self.sign_response(bad), request)
        bad = copy.deepcopy(response)
        bad["comparison_digest"] = "0" * 64
        with self.assertRaises(wire.ContractError):
            wire.validate_response(self.sign_response(bad), request)
        request["role"] = "loan_officer"
        officer = self.response(request, "loan_officer")
        officer["domains"] = copy.deepcopy(response["domains"])
        officer["comparison_digest"] = wire.comparison_digest(proofs)
        self.sign_response(officer)
        with self.assertRaises(wire.ContractError):
            wire.validate_response(officer, request)
        wire.validate_response(officer, request, comparison_proofs=proofs)

    def test_authenticated_catalog_is_checked_when_read(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "catalog").mkdir()
            shutil.copyfile(wire.DATA / "manifest.json", root / "manifest.json")
            catalog = root / "catalog/mapping.json"
            shutil.copyfile(wire.DATA / "catalog/mapping.json", catalog)
            with patch.object(wire, "DATA", root):
                self.assertIn(("elig", "ELIG-COVERAGE"), wire._catalog(self.lock))
                catalog.write_bytes(catalog.read_bytes() + b" ")
                with self.assertRaises(wire.ContractError):
                    wire._catalog(self.lock)

    def test_extra_output_and_unsafe_action_are_rejected(self):
        request = self.request("loan_officer")
        for mutation in (lambda r: r["view"].update(findings=[]), lambda r: r.update(unexpected="private"),
                         lambda r: r["view"]["actions"][0].update(link_id="https://example.invalid")):
            response = self.response(request, "loan_officer")
            mutation(response)
            with self.assertRaises(wire.ContractError):
                wire.validate_response(self.sign_response(response), request)


if __name__ == "__main__":
    unittest.main()
