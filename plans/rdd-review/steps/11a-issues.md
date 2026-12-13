---
id: 11a-issues
status: pending
depends_on: [11-reconcile]
touches:
  - docs/rdd-issues.csv
  - docs/rdd-issues.md
  - docs/kickoff.md
  - scripts/check_rdd_issues.py
  - scripts/AGENTS.md
  - specs/regimes/issues/*.md
  - tests/test_rdd_issues.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_issues && python3 scripts/check_rdd_issues.py && python3 scripts/check_regime_spec.py --all --current
requirements: [R5]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Reconcile all 323 Compliance issues against actual behavior

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Use the imported inventory and schema. Publish docs/rdd-issues.csv and a brief before/after by domain in docs/rdd-issues.md. Recount actual statuses from native sources. Match by frozen ID and locator, never by row number after edits. Keep new items separate. Correct proved stale entries under native conventions. Cite tests, policy key or authority and effective dates. Preserve the old rationale. Track unsupported authority, missing acts and deliberate product boundaries separately with owner and next proof. A decision does not supply missing evidence. Update the scripts index. Join the six owner fragments. Start from 173 open and 150 deferred. Use the four named probes and require separate outcomes for accompanying legal questions. Distinguish historical kickoff totals from current counts. Route remaining actionable gaps back to the owning step before sign-off.

## Acceptance

Validate the ledger against the export, native sources and actual test references. Reject unassigned, double counted, unsupported or lost items, hidden deferrals, changed statuses without evidence or untested adopted defaults. Show before/after totals including unchanged entries. Keep an explicit reason and next step for each residual. Account for every seed in all 19 files. Check all four named probes have traceable results.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
