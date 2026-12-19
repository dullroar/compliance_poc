---
id: 07-mortgage
status: done
depends_on: [04b-hpml, 07a-atr-trid]
touches:
  - tests/test_rdd_mortgage.py
  - docs/rdd-mortgage.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current hpml atr trid && PYTHONPATH=tests python3 scripts/trace_spec.py hpml atr trid && PYTHONPATH=tests python3 -m unittest -v test_rdd_mortgage
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:40:18Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Use effective mortgage limits and real evidence dates

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Join the domain-step results into the family mapping fragment. Check
that each seed appears once. Put shared and cross-domain cases in the
named family test. The domain steps own the native changes described
below. Preserve the original combined gate.

Own only hpml atr trid. Read their baseline issues and transfer records. Run the two HPML probes. Use applicable limit evidence above the baseline and require a source. Apply each dated adjustment separately. Keep a missing year unresolved. Check later appraisal trigger, delivery vs receipt, abandoned loan, statutory/public and office calendars. Remove hardcoded ATR month and spread defaults. Keep small-creditor portfolio scope distinct from general QM. Use the shared projection and dated keys for every configurable branch and policy. Never edit a generated value. Update specification before evaluator, then schema, catalog, test and prompt where necessary. Run python3 scripts/check_regime_spec.py --export for the affected keys and follow the prompt builder contract. Keep pack hashes and versions current. Write mapping changes and shared fixture needs to the named CSV fragment. Leave combined files to integration. For each assigned issue seed follow alignment.md. Reproduce Proof rows first, use the dated D decisions and implement the policy portion of Decision rows. Record the evidence, relevant subparts and residuals in your fragment. Run changed-value tests for each applicable decision. Apply only proved native changes. Preserve original reasons, counsel flags and a linked unresolved remainder for mixed entries.

## Acceptance

Exercise every assigned edge in regimes.md including missing and contradictory cases, negative and threshold branches, source drift and an isolated configuration mutation. Native evaluator trace must still produce every required outcome. Preserve the intent of protected cases. Report cross-pack work to the lead. Include positive, changed and unknown evidence for all affected readings. Reproduce the relevant YBS and HPML probes in alignment.md as regression tests.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.

Joined the ATR/TRID and HPML predecessor fragments without dropping source fields or residuals. All 65 assigned Compliance seed IDs appear once. The exact gate checked and traced 49 requirements and passed 5 family tests. The four named YBS-007, YBS-008, HPML-014 and HPML-015 regression probes passed separately. Family tests exercise product and amount distinctions, annual tiers and dated asset alternatives, D17 policy adoption, distinct calendars, receipt evidence and isolated source mutations. Synthetic APOR remains explicitly labeled; missing actual evidence stays on hold and the tests do not establish historical facts or production readiness.
