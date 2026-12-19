"""Offline synthetic routes and their isolation from ordinary reviews."""
import copy
import unittest
from unittest.mock import patch

from compliance_common import review, review_views, review_wire as wire
from compliance_mcp.auditor.march_wire import prepare_auditor_inputs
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


class EngineVMIFailureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_dispatch.DispatchTests.setUpClass()

    def test_vmi_helper_exception_is_scoped_and_redacted(self):
        # This checkout has Foundation 1.1. A validated request is injected at
        # the dispatch boundary to exercise the 1.2-only branch without claiming
        # that 1.2 is installed or bypassing validation in production.
        request = test_review_dispatch.DispatchTests().request(consumer_purpose=False)
        request['version'] = '1.2'
        item = next(entry for entry in request['cases'] if entry['domain'] == 'vmi')
        item.clear()
        item.update(domain='vmi', state='ready', case={'evaluation_date': '2026-08-01'})
        request['input_digest'] = wire.input_digest(request)
        with patch.object(wire, 'validate_request', return_value=request), \
             patch('compliance_mcp.vmi.wire.dispatch_wire', side_effect=ValueError('private case detail')):
            result = review.dispatch(wire.canonical(request))
        self.assertEqual([row['domain'] for row in result['domains']], list(wire.DOMAIN_KEYS))
        failure = next(row for row in result['domains'] if row['domain'] == 'vmi')
        self.assertEqual(failure, {'domain': 'vmi', 'state': 'unavailable', 'reason': 'native_evaluation_failed'})
        hpml = next(row for row in result['domains'] if row['domain'] == 'hpml')
        self.assertEqual(hpml['state'], 'evaluated')
        self.assertNotIn('private case detail', repr(result))
        self.assertTrue((wire.ROOT / 'compliance_common/review.py').is_file())


class AuditorPreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_dispatch.DispatchTests.setUpClass()

    def test_scoped_failures_reach_adapter_and_preserve_siblings(self):
        request = test_review_dispatch.DispatchTests().request(consumer_purpose=False)
        dispatch = review.dispatch(wire.canonical(request))
        prepared = prepare_auditor_inputs(request, dispatch)
        arguments = prepared['arguments']['case']
        self.assertIn('hpml', arguments['results'])
        self.assertNotIn('elig', arguments['failed_agents'])
        self.assertIn('elig', arguments['expected_agents'])
        self.assertEqual(len(prepared['dispositions']), 18)
        eligibility = next(row for row in prepared['dispositions'] if row['domain'] == 'elig')
        self.assertEqual(eligibility['reason'], 'current_route_unproved')
        self.assertEqual(arguments['results']['hpml']['decision_id'],
                         next(row['decision']['decision_id'] for row in dispatch['domains'] if row['domain'] == 'hpml'))
        self.assertTrue((wire.ROOT / 'compliance_common/review.py').is_file())

    def test_actual_evaluator_failure_reaches_adapter(self):
        request = test_review_dispatch.DispatchTests().request(consumer_purpose=False)
        with patch('compliance_mcp.hpml.rules.evaluate_hpml_current', side_effect=ValueError('private case detail')):
            dispatch = review.dispatch(wire.canonical(request))
        prepared = prepare_auditor_inputs(request, dispatch)
        self.assertIn('hpml', prepared['arguments']['case']['failed_agents'])
        self.assertEqual(next(x for x in prepared['dispositions'] if x['domain'] == 'hpml')['reason'],
                         'native_evaluation_failed')
        self.assertNotIn('private case detail', repr(prepared))

    def test_assembly_failure_is_scoped_and_does_not_leak(self):
        request = test_review_dispatch.DispatchTests().request(consumer_purpose=False)
        dispatch = review.dispatch(wire.canonical(request))
        with patch('compliance_common.assemble.assemble', side_effect=ValueError('private customer detail')):
            prepared = prepare_auditor_inputs(request, dispatch)
        hpml = next(row for row in prepared['dispositions'] if row['domain'] == 'hpml')
        self.assertEqual(hpml, {'domain': 'hpml', 'state': 'unavailable', 'reason': 'assembly_failed'})
        self.assertIn('hpml', prepared['arguments']['case']['failed_agents'])
        self.assertNotIn('private customer detail', repr(prepared))

    def test_wrong_identity_and_directory_fail_before_audit(self):
        request = test_review_dispatch.DispatchTests().request(consumer_purpose=False)
        dispatch = review.dispatch(wire.canonical(request))
        invalid = copy.deepcopy(dispatch)
        invalid['input_digest'] = 'wrong'
        with self.assertRaisesRegex(review.DispatchError, 'identity'):
            prepare_auditor_inputs(request, invalid)
        invalid = copy.deepcopy(dispatch)
        invalid['domains'][0]['domain'] = invalid['domains'][1]['domain']
        with self.assertRaisesRegex(review.DispatchError, 'directory'):
            prepare_auditor_inputs(request, invalid)


class AuditorConsumerFailureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_review_dispatch.DispatchTests.setUpClass()
        EngineTests.setUpClass()

    def test_decision_and_booked_consumers_receive_explicit_failure(self):
        from compliance_mcp.auditor import adapter
        for stage in ('decision', 'booked'):
            request = EngineTests().request()
            request['stage'] = stage
            request['input_digest'] = wire.input_digest(request)
            with self.subTest(stage=stage), \
                 patch('compliance_mcp.ecoa.evaluate_ecoa', side_effect=ValueError('private applicant detail')), \
                 patch.object(adapter, 'tool_arguments', wraps=adapter.tool_arguments) as prepare:
                dispatched = review.dispatch(wire.canonical(request), march_fixture=True)
                response, decisions, _ = review_views.project(request, dispatched, march_fixture=True)
            self.assertEqual(prepare.call_count, 1)
            payload = prepare.call_args.args[0]
            self.assertEqual(payload['agent_results']['ecoa'],
                             {'state': 'unavailable', 'reason': 'native_evaluation_failed'})
            self.assertIn('domain_determination', payload['agent_results']['brr'])
            self.assertIn('auditor', decisions)
            self.assertNotEqual(response['auditor']['state'], 'not_run')
            self.assertNotIn('private applicant detail', repr(response))
            self.assertNotIn('private applicant detail', repr(payload))
        for path in ('compliance_common/review.py', 'compliance_common/review_views.py',
                     'compliance_mcp/auditor/march_wire.py'):
            self.assertTrue((wire.ROOT / path).is_file())

class OfflineBoundaryAndVettingTests(unittest.TestCase):
    setUpClass = classmethod(EngineTests.setUpClass.__func__)
    request = EngineTests.request
    def test_full_registry_offline_boundaries_and_role_routes(self):
        # compliance_common/review.py and compliance_common/review_views.py
        # must evaluate locally without model, A2A, DNS, or socket boundaries.
        from contextlib import ExitStack
        paths = ('socket.getaddrinfo', 'socket.gethostbyname', 'socket.gethostbyname_ex',
                 'socket.gethostbyaddr', 'socket.create_connection', 'socket.socket.connect', 'socket.socket.connect_ex',
                 'agents.backends.Backend.complete', 'agents.backends.Backend.complete_with_tool',
                 'agents.backends.Backend.complete_seeded', 'agents.backends.Backend._make_client',
                 'orchestrator.launcher.spawn_local', 'orchestrator.launcher.serve_one')
        with ExitStack() as stack:
            forbidden = [stack.enter_context(patch(path, side_effect=AssertionError('external boundary'))) for path in paths]
            # Split the complete fixture into two bounded requests: all 18 case
            # entries together exceed the immutable transport byte limit.
            for offset in (0, 9):
                request = self.request()
                template = request['evidence'][0]
                request['evidence'] = []
                for index, entry in enumerate(request['cases']):
                    domain = entry['domain']
                    if not offset <= index < offset + 9:
                        entry.clear()
                        entry.update(domain=domain, state='missing', reason='not_recorded')
                        continue
                    case = copy.deepcopy(next(v['complete']['case'] for v in self.fixture.cases if v['domain'] == domain))
                    entry.clear()
                    entry.update(domain=domain, state='ready', case=case)
                    for field in wire._leaves(case):
                        meaning, unit = wire.COMPARABLE_FIELDS.get((domain, field), ('other', 'none'))
                        event = wire.EVENT_FIELDS.get(field.rsplit('/', 1)[-1], template['event'])
                        request['evidence'].append(dict(template, domain=domain, field=field, meaning=meaning, unit=unit, event=event))
                request['input_digest'] = wire.input_digest(request)
                for march in (False, True):
                    outputs = []
                    for role in ('examiner', 'loan_officer'):
                        item = copy.deepcopy(request)
                        item['role'] = role
                        response, decisions, proofs = review_views.assemble(wire.canonical(item), march_fixture=march)
                        self.assertEqual([row['domain'] for row in response['domains']], list(wire.DOMAIN_KEYS))
                        self.assertEqual(response['view']['kind'], role)
                        if not march:
                            self.assertEqual(response['auditor']['state'], 'not_run')
                        else:
                            self.assertIn('auditor', decisions)
                            self.assertNotIn(response['auditor']['state'], ('not_run', 'unavailable'))
                        outputs.append((response, decisions, proofs))
                    self.assertEqual(outputs[0][0]['decisions_digest'], outputs[1][0]['decisions_digest'])
                    self.assertEqual(outputs[0][0]['comparison_digest'], outputs[1][0]['comparison_digest'])
                    self.assertEqual(outputs[0][1], outputs[1][1])
            for boundary in forbidden:
                boundary.assert_not_called()

    def test_invalid_native_catalog_rule_is_held_before_decision_audit(self):
        # compliance_common/review_views.py must not pass failed projections to the auditor.
        request = self.request()
        request['stage'] = 'decision'
        request['input_digest'] = wire.input_digest(request)
        dispatched = review.dispatch(wire.canonical(request), march_fixture=True)
        tampered = next(item for item in dispatched['domains'] if item['domain'] == 'ecoa')
        self.assertEqual(tampered['state'], 'evaluated')
        tampered['decision']['rule_results'][0]['rule_id'] = 'ECOA-NOT-A-CATALOG-RULE'
        original = review_views._decision_audit
        with patch.object(review_views, '_decision_audit', wraps=original) as audit:
            response, decisions, _ = review_views.project(request, dispatched, march_fixture=True)
        sent = next(item for item in audit.call_args.args[1]['domains'] if item['domain'] == 'ecoa')
        self.assertEqual(sent, {'domain': 'ecoa', 'state': 'unavailable', 'reason': 'unsupported'})
        self.assertNotIn('ecoa', decisions)
        self.assertEqual(next(row for row in response['domains'] if row['domain'] == 'ecoa')['state'], 'unavailable')
        self.assertIn('auditor', decisions)
