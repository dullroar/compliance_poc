---
id: 10-auditor
status: done
depends_on: [04-inventory]
touches:
  - compliance_mcp/auditor/**
  - specs/regimes/auditor.md
  - specs/regimes/issues/auditor.md
  - compliance_common/templates/catalog/auditor.yaml
  - prompts/auditor.md
  - tests/test_auditor_evaluator.py
  - tests/test_rdd_auditor.py
  - docs/rdd-auditor.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor && PYTHONPATH=tests python3 -m unittest -v test_rdd_auditor
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-14T00:56:02Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Stop false comparisons without masking real errors

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Use release policy for expected agents, comparison mappings, rounding, severity and exclusions. Support optional typed source identity and event meaning in the auditor adapter and case. Evaluate the two auditor probes with documented distinct meanings and again with identical meaning. Keep original standalone cases and the conservative no-lineage path. Never infer provenance by equality. Report incompleteness beside findings. Preserve the auditor policy-only ceiling, independent domain failures and checks not run. Export authorities and provide a mapping fragment. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Only the documented different-stage examples stop generating false correction instructions. Unexplained same-source discrepancies, the two sample conflicts, missing agents and a conflicting finding plus missing agent all survive. Keep noncomparable checks visible. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The standalone auditor retains the two original sample findings. The
joined path confirms the same-price conflict from matching evidence and
retains missing agents and independent domain findings. It marks a
comparison unavailable when the request lacks a safe shared measure.
This applies to the original demographic example because the pinned
contract lacks an authorized shared measure for that comparison.

The dated D20 rows select the current comparison policy. The historic
pack retains its original sources and severity labels. The joined path
reports current severity and ranking as unassessed where the dated
release lacks those choices. The domain and integration steps own the
additional evidence and the merged HPML and YBS proof cases.
