---
id: 04-inventory
status: done
depends_on: [03-projections]
touches:
  - scripts/check_rdd_coverage.py
  - scripts/AGENTS.md
  - docs/rdd-mapping.csv
  - tests/test_rdd_coverage.py
  - compliance_common/suite_data.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_coverage && python3 scripts/check_rdd_coverage.py --inventory
requirements: [R1]
claimed_by: codex cli-default
claimed_at: "2026-12-14T00:43:15Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Add a check for omitted settings and one-sided duties

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Trace all release inventory rows to real read sites, case fields, citations and tests. Separate changeable choices from fixed mechanics. Include hidden policy in thresholds, schema limits, template actions, role ordering, shared calendar and auditor comparisons. Mark legacy sites for migration. Build --inventory to reject unclassified sites and --strict to reject any remaining duplicate reader, unbound setting or unexplained duty. Keep the crosswalk machine-readable and validate that one-sided IDs have explicit reasons. Rebuild indexes.

## Acceptance

Tests inject an unregistered regulatory literal, a dead setting and a wrong LOS reference and catch all three. Keep tests independent of generated answers.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
