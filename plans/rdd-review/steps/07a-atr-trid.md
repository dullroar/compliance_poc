---
id: 07a-atr-trid
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/atr/**
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_common/templates/catalog/atr.yaml
  - prompts/atr.md
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr/**
  - compliance_mcp/trid/**
  - specs/regimes/trid.md
  - specs/regimes/issues/trid.md
  - compliance_common/templates/catalog/trid.yaml
  - prompts/trid.md
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid/**
  - compliance_common/calendar.py
  - docs/rdd-atr-trid.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current atr trid && PYTHONPATH=tests python3 scripts/trace_spec.py atr trid && PYTHONPATH=tests python3 -m unittest -v test_atr_evaluator test_trid_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align repayment and disclosure evidence

Read the repository instructions and [the family step](07-mortgage.md).
Apply its Work and Acceptance sections to ATR, TRID. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-atr-trid.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

Own the shared calendar integration. Keep its existing callers working.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `5d69ce3` on `step/rdd-review/07a-atr-trid`.
The exact host gate traced 31 ATR and 10 TRID requirements and ran
154 tests. The limited legal snapshot checks, calendar evidence and
separate D17 and D19 policy evidence remain available for review.

The selected release has no applicable 2027 legal rows for the
requested portfolio term, spread and several TRID timing rules.
It includes the APOR methodology but no acquired observation.
An independently attested comparable observation is case evidence.
It does not establish release provenance for a missing observation.
The native shapes lack the separate current evidence. Full revised
disclosure, cure and joined paths still need review.

The booked synthetic diagnostic reads the General QM annual amounts,
fee tiers, and spread tiers from the authenticated release at actual
consummation. It reuses the existing points-and-fees and pricing rules
when the released tier semantics match. An unsupported tier change or
missing annual record leaves those rules unable to determine. The case
still supplies the recorded pricing inputs, including APOR. The proof
leaves final General QM and ability-to-repay findings open. The 2027
dollar values are published adjustments, and the demonstration inputs
are fictional. [2027 annual rule, 91 FR 80837](https://www.govinfo.gov/content/pkg/FR-2026-12-10/html/2026-25165.htm).

Preserve the clean checkpoint and exact gate. Reconcile after the
Foundation owner decision and supply the missing applicable evidence
before claiming the original mortgage acceptance.
