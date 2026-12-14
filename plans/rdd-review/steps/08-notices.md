---
id: 08-notices
status: pending
depends_on: [04a-authorities]
touches:
  - compliance_mcp/ecoa/**
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
  - prompts/ecoa.md
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa/**
  - compliance_mcp/fcra/**
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_common/templates/catalog/fcra.yaml
  - prompts/fcra.md
  - tests/test_fcra_evaluator.py
  - tests/fixtures/regimes/fcra/**
  - compliance_mcp/esign/**
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_common/templates/catalog/esign.yaml
  - prompts/esign.md
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign/**
  - compliance_mcp/vmi/**
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_common/templates/catalog/vmi.yaml
  - prompts/vmi.md
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi/**
  - tests/test_rdd_notices.py
  - docs/rdd-notices.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current ecoa fcra esign vmi && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa fcra esign vmi && PYTHONPATH=tests python3 -m unittest -v test_rdd_notices
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Close the Regulation B copy gap and align recipients

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Own only ecoa fcra esign vmi. Read their baseline issues and transfer records. Pin through the release before adding §1002.14 requirements and quotes. Implement first-lien scope, later discovery, notice, prompt copies by version, applicable business days, waiver timing, nonconsummation and electronic consent. Respect missing, not due and actual non-delivery. Preserve the independent HPML clock. Cover action, counteroffer, individual score and inquiry paths. Keep unsupported person-level monitoring limited. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
