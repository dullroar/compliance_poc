"""Project verified native decisions into the bounded, role-specific wire response.

The wire has no general native-classification field. Domain states describe the
native compliance result, while coverage remains unknown until its meaning is
proved for that domain. No comparison or citation is invented from a rule.
"""
from hashlib import sha256
import json

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry

from . import review_wire as wire


_STATES = {
    "Compliant": "satisfied", "Non-Compliant": "not_satisfied",
    "Potential Issue": "review_required", "Not Applicable": "not_applicable",
    "Unable To Determine": "unable_to_determine",
}
_OUTCOMES = {"eligible", "not_eligible", "unable_to_determine", "review_required",
             "applies", "does_not_apply", "satisfied", "not_satisfied"}
_REASONS = {"not_recorded", "restricted", "stale", "ambiguous", "unsupported", "not_built", "pending_event", "different_scope"}


def _ref(value):
    return "ref-" + sha256(value.encode("utf-8")).hexdigest()[:56]


def _native_projection(domain, decision, catalog):
    state = _STATES.get(decision.get("compliance_result"))
    if state is None or decision.get("evaluator", {}).get("name") != domain:
        raise wire.ContractError("unsupported native decision")
    identifier = decision.get("decision_id")
    if not isinstance(identifier, str) or len(identifier) != 64 or any(c not in "0123456789abcdef" for c in identifier):
        raise wire.ContractError("invalid native decision identity")
    evaluator = decision["evaluator"]
    pack = decision.get("rule_pack", {})
    if not all(isinstance(x, str) and x for x in (evaluator.get("version"), pack.get("id"), pack.get("version"))):
        raise wire.ContractError("missing native version")
    native_rules = decision.get("rule_results", [])
    if domain == "ybs":
        from compliance_mcp.ybs.wire import project_person_rules

        native_rules, different_outcomes = project_person_rules(decision)
        if different_outcomes and state in {"satisfied", "not_applicable"}:
            state = "review_required"
    rows, seen = [], set()
    for rule in native_rules:
        name, outcome = rule.get("rule_id"), rule.get("outcome")
        if not isinstance(name, str) or name in seen or outcome not in _OUTCOMES:
            raise wire.ContractError("invalid native rule outcome")
        wire.catalog_rule(catalog, domain, name)
        seen.add(name)
        rows.append({"rule_id": name, "outcome": outcome})
    if not rows or len(rows) > 256:
        raise wire.ContractError("missing or oversized native rules")
    return {"decision_ref": _ref(identifier), "evaluator_ref": _ref(domain + ":" + evaluator["version"]),
            "pack_ref": _ref(pack["id"] + ":" + pack["version"]), "coverage": "unknown", "state": state,
            "rules": rows}


def _hpml_escrow_finding(request, item, catalog):
    """Bind the native recorded escrow failure to its exact scoped input evidence."""
    decision = item["decision"]
    if decision.get("final_classification") != "HPML":
        return None
    rules = [r for r in decision.get("rule_results", [])
             if r.get("rule_id") == "HPML-ESCROW" and r.get("outcome") == "not_satisfied"
             and r.get("basis") == "regulatory"]
    if len(rules) != 1 or not any(f.get("field") == "escrow_established_before_consummation" and f.get("value") is False
                                  for f in decision.get("facts_used", [])):
        return None
    entry = next(c for c in request["cases"] if c["domain"] == "hpml")
    path = "/escrow_established_before_consummation"
    if entry["case"].get("escrow_established_before_consummation") is not False:
        return None
    evidence = [e for e in request["evidence"] if e["domain"] == "hpml" and e["field"] == path]
    if len(evidence) != 1:
        return None
    row = wire.catalog_rule(catalog, "hpml", "HPML-ESCROW")
    citations = row.get("citations", "").split("; ")
    if row.get("basis") != "regulatory" or not citations[0]:
        return None
    return {"domain": "hpml", "rule_id": "HPML-ESCROW", "outcome": "not_satisfied",
            "fact": {"field": path, "value": False}, "citation": citations[0], "basis": "regulatory",
            "source_version": evidence[0]["source_version"], "evidence_ref": evidence[0]["source_ref"]}


def _decision_audit(request, dispatched):
    """Audit the actual assembled siblings and explicitly mark failed siblings."""
    from importlib import import_module
    from agent_prompts import AGENTS
    from .assemble import assemble
    from .narrative import deterministic_narrative
    from compliance_mcp.auditor.adapter import tool_arguments
    from compliance_mcp.auditor.rules import evaluate_auditor

    results, loan = {}, {"case_information": {"review_date": request["as_of"][:10]},
                         "evidence": request["evidence"]}
    for entry, item in zip(request["cases"], dispatched["domains"]):
        domain = entry["domain"]
        if item["state"] != "evaluated":
            results[domain] = None
            continue
        decision = item["decision"]
        adapter = import_module("compliance_mcp." + domain + ".adapter")
        narrative = deterministic_narrative(decision, domain)
        results[domain] = assemble(AGENTS[domain], decision, {"narrative": narrative},
                                   adapter.extras(decision), case=entry["case"], narrative_source="deterministic")
        loan[domain + "_case"] = entry["case"]
    if not any(value is not None for value in results.values()):
        return None
    arguments, _ = tool_arguments({"loan_data": loan, "agent_results": results})
    if not arguments:
        raise ValueError("auditor inputs unavailable")
    return evaluate_auditor(arguments["case"])


def _receipt_comparisons(request, decisions):
    """Describe the source relationship between two evaluated receipt observations."""
    domains = ("trid", "ecoa")
    if any(domain not in decisions for domain in domains):
        return []
    observations = []
    for domain in domains:
        field = "/application_received_date"
        records = [e for e in request["evidence"] if e["domain"] == domain and e["field"] == field]
        case = next(e["case"] for e in request["cases"] if e["domain"] == domain)
        value = case.get("application_received_date")
        if len(records) != 1 or not isinstance(value, str):
            return []
        evidence = records[0]
        pairs = {"request_ref": "request_ref", "subject_ref": "subject_ref", "document_ref": "source_ref",
                 "source_version": "source_version", "purpose": "purpose", "event": "event",
                 "at": "effective_at", "meaning": "meaning", "unit": "unit"}
        observation = {key: evidence[source] for key, source in pairs.items()}
        observation.update(domain=domain, field=field, value=value)
        observations.append(observation)
    left, right = observations
    same = all(left[key] == right[key] for key in left if key not in ("domain", "field", "value"))
    proof = {"left": left, "right": right}
    if same:
        proof["status"] = "match" if left["value"] == right["value"] else "conflict"
    else:
        proof.update(status="different_scope", reason="different_scope")
    return [{"domain": domain, "proof": proof} for domain in domains]


def project(request, dispatched, *, march_fixture=False):
    """Return a role-only response and internal decisions for assembly verification."""
    lock = wire.verify_release(wire.ROOT)
    for field in ("bundle_digest", "config_digest", "input_digest"):
        if dispatched.get(field) != request[field]:
            raise wire.ContractError("native dispatch identity mismatch")
    catalog = wire._catalog(lock)
    items = dispatched["domains"]
    if [r["domain"] for r in items] != list(wire.DOMAIN_KEYS):
        raise wire.ContractError("native directory mismatch")
    decisions, domains, findings = {}, [], []
    for item in items:
        key = item["domain"]
        if item["state"] == "evaluated":
            try:
                decision = _native_projection(key, item["decision"], catalog)
            except (KeyError, TypeError, wire.ContractError):
                row = {"domain": key, "coverage": "unknown", "state": "unavailable", "comparison": "not_run", "reason": "unsupported"}
            else:
                decisions[key] = decision
                row = {"domain": key, "coverage": decision["coverage"], "state": decision["state"], "comparison": "not_run", "reason": "not_built"}
                if key == "vmi" and "monitoring_records_restricted" in item.get("limitations", []):
                    row["reason"] = "restricted"
                if key == "hpml":
                    finding = _hpml_escrow_finding(request, item, catalog)
                    if finding:
                        findings.append(finding)
        else:
            state = "not_run" if item["state"] == "not_run" else "unavailable"
            reason = item.get("reason")
            row = {"domain": key, "coverage": "unknown", "state": state, "comparison": "not_run", "reason": reason if reason in _REASONS else "unsupported"}
        domains.append(row)
    auditor = {"state": "not_run"}
    if march_fixture and request["stage"] == "booked":
        from compliance_mcp.auditor.march_wire import audit_booked_march

        try:
            # A native record that failed release/catalog projection is held;
            # it must not become an auditor success or a comparison input.
            vetted = dict(dispatched, domains=[
                (dict(domain=item["domain"], state="unavailable", reason="unsupported")
                 if item["state"] == "evaluated" and item["domain"] not in decisions else item)
                for item in items
            ])
            audit = audit_booked_march(request, vetted)
            if audit["state"] != "not_run":
                decision = _native_projection("auditor", audit["decision"], catalog)
                decisions["auditor"] = decision
                auditor = {"state": decision["state"]}
        except (KeyError, TypeError, ValueError):
            auditor = {"state": "unavailable"}
    if march_fixture and request["stage"] == "decision" and "2027-03-01" <= request["as_of"][:10] < "2027-04-01":
        try:
            record = _decision_audit(request, dispatched)
            if record is not None:
                decision = _native_projection("auditor", record, catalog)
                decisions["auditor"] = decision
                auditor = {"state": decision["state"]}
        except Exception:
            auditor = {"state": "unavailable"}
    proofs = _receipt_comparisons(request, decisions)
    for proof in proofs:
        row = next(row for row in domains if row["domain"] == proof["domain"])
        row["comparison"] = proof["proof"]["status"]
        if row["comparison"] == "different_scope":
            row["reason"] = "different_scope"
    manifest_raw = (wire.DATA / "manifest.json").read_bytes()
    if sha256(manifest_raw).hexdigest() != lock["manifest_sha256"]:
        raise wire.ContractError("release manifest changed")
    manifest = json.loads(manifest_raw, object_pairs_hook=wire._pairs)
    entries = [e for e in manifest["core"]["files"] if e["path"] == "contracts/decisions.schema.json"]
    raw = (wire.DATA / "contracts/decisions.schema.json").read_bytes()
    if len(entries) != 1 or len(raw) != entries[0]["bytes"] or sha256(raw).hexdigest() != entries[0]["sha256"]:
        raise wire.ContractError("native decision schema changed")
    schema = wire.loads(raw)
    wire._schema_safe(schema)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, registry=Registry(), format_checker=FormatChecker())
    if list(validator.iter_errors(decisions)):
        raise wire.ContractError("invalid native decision projection")
    response = {key: request[key] for key in ("version", "role", "application_ref", "request_ref", "as_of", "bundle_digest", "config_digest", "input_digest")}
    response.update(decisions_digest=sha256(wire.canonical(decisions)).hexdigest(),
                    comparison_digest=wire.comparison_digest(proofs), domains=domains,
                    auditor=auditor, operational_state="unknown", overflow=False)
    if request["role"] == "examiner":
        response["view"] = {"kind": "examiner", "summary": "Review is limited.", "findings": findings, "comparisons": proofs}
    else:
        actions = ([{"category": "with_others", "actor": "specialist", "text": "Ask a specialist to review.", "link_id": "hpml"}]
                   if findings else [])
        response["view"] = {"kind": "loan_officer", "summary": "Review is limited.", "actions": actions}
    response["decision_digest"] = wire.decision_digest(response)
    wire.validate_response(response, request, proofs)
    return response, decisions, proofs


def assemble(data, *, march_fixture=False):
    """Produce the response and internal commitments without exposing native records."""
    from . import review
    request = wire.validate_request(wire.loads(data))
    return project(request, review.dispatch(wire.canonical(request), march_fixture=march_fixture), march_fixture=march_fixture)
