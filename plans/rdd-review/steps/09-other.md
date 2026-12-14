---
id: 09-other
status: pending
depends_on: [04a-authorities]
touches:
  - compliance_mcp/hmda/**
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
  - prompts/hmda.md
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda/**
  - compliance_mcp/respa/**
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_common/templates/catalog/respa.yaml
  - prompts/respa.md
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa/**
  - compliance_mcp/mla/**
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_common/templates/catalog/mla.yaml
  - prompts/mla.md
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla/**
  - tests/test_rdd_other.py
  - docs/rdd-other.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current hmda respa mla && PYTHONPATH=tests python3 scripts/trace_spec.py hmda respa mla && PYTHONPATH=tests python3 -m unittest -v test_rdd_other
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align report, referral and military credit facts

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Own only hmda respa mla. Read their baseline issues and transfer records. Distinguish a locked LAR from an editable record. Retain unsupported FIG fields. Verify RESPA independent counseling, referral and exemption facts, MLA covered status, add-ons, dated exemption and 36% boundary. Keep safe harbor separate from operational review. Distinguish incomplete evidence from a recorded breach. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
