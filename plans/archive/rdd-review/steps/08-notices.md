---
id: 08-notices
status: done
depends_on: [08a-regulation-b, 08b-report-consent]
touches:
  - tests/test_rdd_notices.py
  - docs/rdd-notices.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current ecoa fcra esign vmi && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa fcra esign vmi && PYTHONPATH=tests python3 -m unittest -v test_rdd_notices
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:41:06Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Close the Regulation B copy gap and align recipients

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Join the domain-step results into the family mapping fragment. Check
that each seed appears once. Put shared and cross-domain cases in the
named family test. The domain steps own the native changes described
below. Preserve the original combined gate.

Own only ecoa fcra esign vmi. Read their baseline issues and transfer records. Pin through the release before adding §1002.14 requirements and quotes. Implement first-lien scope, later discovery, notice, prompt copies by version, applicable business days, waiver timing, nonconsummation and electronic consent. Respect missing, not due and actual non-delivery. Preserve the independent HPML clock. Cover action, counteroffer, individual score and inquiry paths. Keep unsupported person-level monitoring limited. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The family fragment preserves all 69 distinct child seed entries and their original columns and residuals. The combined suite runs 25 assertions and inherited proofs, including separate legal and policy clocks, per-person notice and withdrawal evidence, source drift and mutation, VMI privacy, and the named YBS and HPML probes. The exact gate checked and traced ECOA 13, FCRA 22, E-SIGN 20 and VMI 16 requirements, and passed all 25 family tests.

Separate evidence gap: an incomplete applicant population or missing scope stays in review; no public identity or protected monitoring answer is inferred from a minimized wire. Source attestations and existing domain residuals remain as recorded in the child ledgers.
