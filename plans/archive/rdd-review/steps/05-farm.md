---
id: 05-farm
status: done
depends_on: [05a-borrower-rights, 05b-farm-eligibility]
touches:
  - tests/test_rdd_farm.py
  - docs/rdd-farm.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current elig terr llim brr && PYTHONPATH=tests python3 scripts/trace_spec.py elig terr llim brr && PYTHONPATH=tests python3 -m unittest -v test_rdd_farm
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:15:56Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Align the Farm Credit borrower tests

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Join the domain-step results into the family mapping fragment. Check
that each seed appears once. Put shared and cross-domain cases in the
named family test. The domain steps own the native changes described
below. Preserve the original combined gate.

Own only elig terr llim brr. Read their baseline issues and transfer records. Resolve §617.7100 and §617.7200 against actual pins. Preserve the TILA exclusion and unknown applicability for rate review, recipient, written evidence and future meeting cases. Externalize the 180-day designation value. Check processing paths, per-institution planned vs actual notice and complete attribution totals. Keep notice timing policy distinct. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.

Integrated both predecessor fragments without dropping fields. The family ledger covers all 59 Compliance BRR, ELIG, TERR and LLIM seed IDs once, and retains each source fragment and residual. The exact gate checked and traced 79 requirements and passed 5 family tests. The family tests cover shared March 3 policy and legal selections, D16 independent limits and signed finance evidence, D15 and D05 changed and missing evidence, and current versus historical BRR designation. The four named YBS-007, YBS-008, HPML-014 and HPML-015 regression tests also passed. Per-loan evidence remains attested, and family tests do not independently establish the historical facts, remaining statutory boundaries, or shared dispatcher integration.
