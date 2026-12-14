---
id: 06-collateral
status: pending
depends_on: [04a-authorities]
touches:
  - compliance_mcp/cev/**
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
  - prompts/cev.md
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev/**
  - compliance_mcp/ybs/**
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_common/templates/catalog/ybs.yaml
  - prompts/ybs.md
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs/**
  - compliance_mcp/hvcre/**
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_common/templates/catalog/hvcre.yaml
  - prompts/hvcre.md
  - tests/test_hvcre_evaluator.py
  - tests/fixtures/regimes/hvcre/**
  - compliance_mcp/fzd/**
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_common/templates/catalog/fzd.yaml
  - prompts/fzd.md
  - tests/test_fzd_evaluator.py
  - tests/fixtures/regimes/fzd/**
  - tests/test_rdd_collateral.py
  - docs/rdd-collateral.csv
  - tests/fixtures/ybs/**
lane: none
gate: python3 scripts/check_regime_spec.py --current cev ybs hvcre fzd && PYTHONPATH=tests python3 scripts/trace_spec.py cev ybs hvcre fzd && PYTHONPATH=tests python3 -m unittest -v test_rdd_collateral
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make collateral, flood and YBS decisions reproducible

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Own only cev ybs hvcre fzd. Read their baseline issues and transfer records. Fix YBS arithmetic and display in all views at $349,999.99, equality, and one cent above. Avoid float round trips, preserve schema and stable IDs where valid. Test cutoff without income proof, overlapping sources and non-closely-held entities. Externalize flood 5000 and 12, distinguish discretion, contents and reasonable-time practice. Check HVCRE transition dates, category LTV and FCA value boundaries. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
