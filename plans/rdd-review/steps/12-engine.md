---
id: 12-engine
status: pending
depends_on: [11a-issues, 15a-poc-offline]
touches:
  - orchestrator/los_review.py
  - compliance_common/review.py
  - compliance_common/review_views.py
  - compliance_mcp/auditor/march_wire.py
  - docs/rdd-mapping.csv
  - docs/rdd-evidence/**
  - tests/test_review_engine.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_review_engine
requirements: [R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Evaluate only the selected loan without external calls

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Accept a bounded JSON document via stdin using the release schema. Call the checked request reader from 04d before evaluation. Reject wrong digests or unsupported types before evaluation. Follow tests/test_auditor_evaluator.py assembled, the registry, existing adapters and evaluate functions. Resolve exact decimals at schema boundaries. Preserve decision IDs and use deterministic_narrative and assemble. Reuse auditor input semantics. Do not call the A2A launcher, any model or the CLI default backend. Pass actual successful siblings and explicit failure records to the auditor. Preserve per-check error reasons without traceback or case leakage. Compare output keys with the frozen directory. Reject duplicate or unexpected domains. A missing input or failed evaluator gets a scoped reason. Do not infer a result from an umbrella or auditor finding.

Extend the verified routes and ordered internal results from
[04f-native-dispatch](04f-native-dispatch.md) when the reconciled native
readers and wire evidence support them. Keep the full engine acceptance.

## Acceptance

Run the real domain registry with network and all model backends set to fail. Verify 18 explicit dispositions plus auditor, partial failure, missing and malformed loan, prior release, same evidence digest across roles, no legacy CLI change. Never turn a failure into a normal negative.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The synthetic March route calls the native evaluators for the cases it can
authenticate. It includes a separate auditor, explicit hold states, and
rejects incomplete, duplicate or unregistered rule results before dispatch
can claim evaluation. The [standalone vector replay](../../../docs/rdd-native-replay.md)
records 36 matching results and 18 withheld inputs. Both evidence paths
leave the release-wide current-reader and strict requirements open.

### Coverage continuity · 2026-12-15

Because `orchestrator/los_review.py` and `compliance_common/review.py` are scanned by `scripts/check_rdd_coverage.py`, after editing either file refresh `docs/rdd-evidence/rdd-structural-plumbing.json` (if changed) and any affected file-level `current_delta_cohort` receipt(s) in `docs/rdd-mapping.csv` / `docs/rdd-evidence/` citing `source_step: "12-engine"` and `test: "tests/test_review_engine.py"`, and confirm `python3 scripts/check_rdd_coverage.py --strict` still exits 0 so `15-offline` stays green.

### Explicit auditor inputs on both existing routes

Pass the shared engine's assembled successful siblings and scoped failure
records through the existing auditor adapter. The decision and booked March
call sites both participate. This adds only their input-assembly paths to
the scope. Keep the installed authority, distinct call-site behavior, safe
projection and exact header gate. Refresh the scanned-file receipts for both
consumers with executable assertions in the engine gate.
