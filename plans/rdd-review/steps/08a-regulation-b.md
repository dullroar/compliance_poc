---
id: 08a-regulation-b
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/ecoa/**
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
  - prompts/ecoa.md
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa/**
  - compliance_mcp/vmi/**
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_common/templates/catalog/vmi.yaml
  - prompts/vmi.md
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi/**
  - docs/rdd-regulation-b.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current ecoa vmi && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa vmi && PYTHONPATH=tests python3 -m unittest -v test_ecoa_evaluator test_vmi_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align Regulation B notices and monitoring evidence

Read the repository instructions and [the family step](08-notices.md).
Apply its Work and Acceptance sections to ECOA, VMI. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-regulation-b.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `e847bb4` on `step/rdd-review/08a-regulation-b`.
It pins the acquired section 1002.14 and interpretation objects using
the verified release, keeps 40 original issue entries, and implements
bounded copy, action policy and privacy-limited inquiry evidence.

The valuation-copy requirements row covers only 2026-12-10. The
action-notice timing row covers only 2026-10-07. Neither source window
covers the 2027 legal examples. The copy row gives a day count but
does not establish a legal business-day calendar for these events.
The checkpoint proves mechanics with explicit synthetic calendar and
wider-window test evidence. It preserves the actual source hold,
separates institutional policy and omits protected answers.

The original acceptance remains open. Keep the saved checkpoint and
the exact gate. Resume the legal clock, D01 integration and current
mapping after applicable source, calendar and transport evidence.
