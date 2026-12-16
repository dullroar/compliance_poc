---
id: 06-collateral
status: done
depends_on: [04c-ybs, 06a-valuation-flood]
touches:
  - tests/test_rdd_collateral.py
  - docs/rdd-collateral.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current cev ybs hvcre fzd && PYTHONPATH=tests python3 scripts/trace_spec.py cev ybs hvcre fzd && PYTHONPATH=tests python3 -m unittest -v test_rdd_collateral
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:31:25Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Make collateral, flood and YBS decisions reproducible

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Join the domain-step results into the family mapping fragment. Check
that each seed appears once. Put shared and cross-domain cases in the
named family test. The domain steps own the native changes described
below. Preserve the original combined gate.

Own only cev ybs hvcre fzd. Read their baseline issues and transfer records. Fix YBS arithmetic and display in all views at $349,999.99, equality, and one cent above. Avoid float round trips, preserve schema and stable IDs where valid. Test cutoff without income proof, overlapping sources and non-closely-held entities. Externalize flood 5000 and 12, distinguish discretion, contents and reasonable-time practice. Check HVCRE transition dates, category LTV and FCA value boundaries. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

For YBS-007, the dated probe and D06 both use the 36th birthday as
the exit from Young status. Its residual refers to an older
less-than-35 statement. Preserve that historical discrepancy.
Exercise the dated boundary and retain a review result when the
minimized wire omits age evidence.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The family ledger combines 14 YBS and 49 valuation/flood entries with original issue provenance and preserves each child fragment's evidence and residual. The family suite ran 26 tests successfully, including exact March wire income boundaries, the 36th birthday, missing wire DOB, source overlap, D08/D11/D12/D25 and both named HPML probes.

The sandbox specification check passed. The trace and a bounded
YBS MCP probe stalled. A minimal probe reproduced the stall at
`anyio.to_thread.run_sync`. The same probe completed outside the
sandbox. With live flags and provider credentials removed, Ralph
ran the unchanged gate outside the sandbox, traced all 54 requirements,
and passed all 26 family tests before merging `2296f32`.
