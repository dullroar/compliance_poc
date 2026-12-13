---
id: 15-offline
status: pending
depends_on: [14-guides]
touches:
  - docs/suite.md
lane: none
gate: python3 scripts/import_rdd.py --check && python3 scripts/project_rdd.py --check && python3 scripts/check_rdd_coverage.py --strict && python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --matrix --check && python3 -m builders.build verify-prompts && python3 scripts/check_rdd_docs.py && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py && python3 scripts/check_rdd_issues.py
requirements: [R4]
agent: script
run: PYTHONPATH=tests python3 -m unittest discover -s tests
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Run the complete offline review gate

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Use the existing offline environment. Disable every live flag and remote tracer. Preserve separate provider accounting and optional LangGraph requirements. The driver executes the complete offline suite. Provide the clean revision to the LOS operator.

## Acceptance

All required offline checks run. Report optional dependency skips separately. Never reuse a provider result as proof of the integrated command.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
