#!/usr/bin/env python3
# Run me when: replaying released synthetic domain cases and scoped auditor probes offline.
"""Replay released standalone vectors. This is not a joined loan review."""
from __future__ import annotations

import copy
from hashlib import sha256
import importlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compliance_common import review_wire as wire
from compliance_common.suite_data import verify_release


def released_file(lock, relative):
    """Authenticate the bytes read after release verification."""
    manifest_raw = (ROOT / "suite_data/manifest.json").read_bytes()
    if sha256(manifest_raw).hexdigest() != lock["manifest_sha256"]:
        raise ValueError("release manifest changed")
    manifest = json.loads(manifest_raw, object_pairs_hook=wire._pairs)
    entries = [entry for entry in manifest["core"]["files"] if entry["path"] == relative]
    if len(entries) != 1:
        raise ValueError("release file is missing or duplicated")
    raw = (ROOT / "suite_data" / relative).read_bytes()
    if len(raw) != entries[0]["bytes"] or sha256(raw).hexdigest() != entries[0]["sha256"]:
        raise ValueError("release file changed")
    return raw


def _target(decision, target):
    if target in ("final_classification", "compliance_result"):
        return decision.get(target)
    outcomes = [row["outcome"] for row in decision.get("rule_results", []) if row.get("rule_id") == target]
    if len(outcomes) != 1:
        raise ValueError("target rule is absent or ambiguous")
    return outcomes[0]


def _evaluate(key, variant):
    result = {"target": variant["target"], "expected": variant["expected"]}
    try:
        module = importlib.import_module("compliance_mcp." + key)
        decision = getattr(module, "evaluate_" + key)(copy.deepcopy(variant["case"]))
        observed = _target(decision, variant["target"])
        result.update(status="match" if observed == variant["expected"] else "mismatch", observed=observed,
                      classification=decision["final_classification"], compliance_result=decision["compliance_result"],
                      determination=decision["determination_status"], decision_id=decision["decision_id"],
                      evaluator=decision["evaluator"], rule_pack=decision["rule_pack"])
    except Exception as exc:
        result.update(status="error", error_type=type(exc).__name__)
    return result


def _insufficient(entry, template, lock, validators):
    """Check the released missing slot without evaluating its partial case."""
    variant = entry["insufficient"]
    result = {"expected": variant["expected"], "state": variant["state"], "reason": variant["reason"],
              "native_execution": "not_run"}
    try:
        request = copy.deepcopy(template)
        request.update(bundle_digest=lock["bundle_id"], config_digest=lock["config_sha256"])
        key = entry["domain"]
        slot = next(row for row in request["cases"] if row["domain"] == key)
        slot.clear()
        slot.update(domain=key, state=variant["state"], reason=variant["reason"])
        request["evidence"] = [e for e in request["evidence"] if e["domain"] != key]
        request["input_digest"] = wire.input_digest(request)
        wire._validate_request(request, lock["bundle_id"], lock["config_sha256"], validators, lock["contract_version"])
        result["status"] = "match" if variant["expected"] == "not_run" and variant["state"] == "missing" else "mismatch"
        result["wire_validated"] = True
    except Exception as exc:
        result.update(status="error", wire_validated=False, error_type=type(exc).__name__)
    return result


def _audit_evidence(domain, field, meaning, event):
    return {"domain": domain, "field": "/" + field, "subject_ref": "ref-subject", "request_ref": "ref-request",
            "source_type": "record", "source_ref": "ref-source", "source_version": "ref-v1",
            "effective_at": "2027-03-03T12:00:00Z", "recorded_at": "2027-03-03T12:00:00Z",
            "event": event, "purpose": "business", "meaning": meaning, "unit": "USD"}


def audit_matrix():
    """Run the existing D20 auditor on synthetic same-scope amount cases."""
    from compliance_mcp.auditor import evaluate_auditor
    base = {key: {"classification": "Covered", "compliance_result": "Compliant", "rules": []} for key in wire.DOMAIN_KEYS}
    cases = {"brr_case": {"requested_amount": 425000, "approved_amount": 400000, "decision": "approved"},
             "hmda_case": {"amount": 400000, "action_taken": "originated"}}
    evidence = [_audit_evidence("brr", "requested_amount", "requested_amount", "receipt"),
                _audit_evidence("brr", "approved_amount", "approved_amount", "decision"),
                _audit_evidence("hmda", "amount", "approved_amount", "decision")]
    output = []
    for name, expected in (("same_scope_match", "satisfied"), ("same_scope_conflict", "not_satisfied"),
                           ("different_source_version", "not_run"), ("missing_evidence", "not_run")):
        actual_cases, actual_evidence = copy.deepcopy(cases), copy.deepcopy(evidence)
        if name in ("same_scope_conflict", "different_source_version"):
            actual_cases["hmda_case"]["amount"] = 399000
        if name == "different_source_version":
            actual_evidence[-1]["source_version"] = "ref-v2"
        if name == "missing_evidence":
            actual_evidence.pop()
        row = {"scenario": name, "target": "AUD-AMOUNT", "expected": expected}
        try:
            record = evaluate_auditor({"results": base, "cases": actual_cases, "review_date": "2027-03-03",
                                       "comparison_evidence": actual_evidence})
            rules = [r["outcome"] for r in record["rule_results"] if r["rule_id"] == "AUD-AMOUNT"]
            skipped = [r for r in record["auditor_evaluation"]["checks_not_run"] if r["check"] == "AUD-AMOUNT"]
            observed = rules[0] if len(rules) == 1 else "not_run" if not rules and skipped else "ambiguous"
            row.update(status="match" if observed == expected else "mismatch", observed=observed,
                       checks_not_run=bool(skipped),
                       decision_id=record["decision_id"], evaluator=record["evaluator"], rule_pack=record["rule_pack"])
        except Exception as exc:
            row.update(status="error", error_type=type(exc).__name__)
        output.append(row)
    return output


def replay():
    if os.environ.get("COMPLIANCE_RULE_TRACE"):
        raise ValueError("native trace is active")
    lock = verify_release(ROOT)
    raw = released_file(lock, "vectors/domain-cases.json")
    # Legacy standalone evaluators historically receive Python's JSON numbers.
    # This does not claim exact-decimal or current-release legal coverage.
    document = json.loads(raw, object_pairs_hook=wire._pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid number")))
    domains = document["domains"]
    if [row["domain"] for row in domains] != list(wire.DOMAIN_KEYS):
        raise ValueError("domain vector directory mismatch")
    exchange = wire.loads(released_file(lock, "vectors/exchange.json"))
    validators = wire._wire_contract(lock["contract_version"])
    results = []
    for entry in domains:
        key = entry["domain"]
        results.append({"domain": key, "basis": entry["basis"], "catalog_id": entry["catalog_id"],
                        "complete": _evaluate(key, entry["complete"]), "changed": _evaluate(key, entry["changed"]),
                        "insufficient": _insufficient(entry, exchange["examiner"]["request"], lock, validators)})
    return {"kind": "synthetic_standalone_native_replay", "bundle_id": lock["bundle_id"],
            "contract_version": lock["contract_version"], "vector_sha256": sha256(raw).hexdigest(),
            "number_semantics": "legacy Python JSON numbers; not exact-decimal proof",
            "limitation": "Historical native evaluator behavior; not current legal coverage or paired HTTP review.",
            "domains": results, "auditor": {"kind": "synthetic_d20_native_probes", "scenarios": audit_matrix()}}


def main():
    try:
        result = replay()
        print(json.dumps(result, sort_keys=True, separators=(",", ":")))
        failures = [v for domain in result["domains"] for k, v in domain.items()
                    if k in ("complete", "changed", "insufficient") and v["status"] != "match"]
        failures += [v for v in result["auditor"]["scenarios"] if v["status"] != "match"]
        return 1 if failures else 0
    except Exception as exc:
        print(json.dumps({"kind": "synthetic_standalone_native_replay", "status": "error", "error_type": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
