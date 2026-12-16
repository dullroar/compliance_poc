---
id: 09-other
status: done
depends_on: [09a-hmda, 09b-respa-mla, 07a-atr-trid]
touches:
  - tests/test_rdd_other.py
  - docs/rdd-other.csv
  - docs/rdd-continuity-decisions.json
lane: none
gate: python3 scripts/check_regime_spec.py --current hmda respa mla && PYTHONPATH=tests python3 scripts/trace_spec.py hmda respa mla && PYTHONPATH=tests python3 -m unittest -v test_rdd_other
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:48:53Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Align report, referral and military credit facts

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Join the domain-step results into the family mapping fragment. Check
that each seed appears once. Put shared and cross-domain cases in the
named family test. The domain steps own the native changes described
below. Preserve the original combined gate.

Carry `hmda.appendix_b.native_categories`, `hmda.lar.native_item_table`
and `hmda.lar.native_validation_limits` into the 2027 demo as dated
native references. Their Foundation rows are one-day engineering
snapshots. Use the pinned pack and the FIG evidence from 09a to show
the supported scope. Preserve each table's original data and source
limits. These rows do not establish complete filing coverage or prove
each native validation limit is a legal requirement. Check the 2027
selectors and historical replay in the existing family gate.

Own only hmda respa mla. Read their baseline issues and transfer records. Distinguish a locked LAR from an editable record. Retain unsupported FIG fields. Verify RESPA independent counseling, referral and exemption facts, MLA covered status, add-ons, dated exemption and 36% boundary. Keep safe harbor separate from operational review. Distinguish incomplete evidence from a recorded breach. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The family fragment retains all 52 distinct HMDA, RESPA and MLA issue seeds and all child evidence and residual columns. The three 2027 HMDA native alignment rows copy the exact Foundation snapshot values, retain their pinned pack references and acquired 2027 FIG provenance, and expire at 2028-01-01. Historical snapshots retain precedence. They are engineering alignment references, not federal thresholds or complete filing-edit proof.

The exact gate checked and traced 58 HMDA, 26 RESPA and 23 MLA requirements and passed 22 family tests. Tests cover the synthetic HMDA profile and filing identity holds, FIG supported scope, simultaneous MLA settings and 36.00/36.01 boundaries, status and off-file/state-law holds, RESPA sourced scope and timing, missing and changed evidence, and the named YBS and HPML probes. Existing child residuals remain explicit.
