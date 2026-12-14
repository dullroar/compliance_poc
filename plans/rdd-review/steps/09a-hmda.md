---
id: 09a-hmda
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/hmda/**
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
  - prompts/hmda.md
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda/**
  - docs/rdd-hmda.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda && PYTHONPATH=tests python3 -m unittest -v test_hmda_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Separate locked HMDA evidence and editable records

Read the repository instructions and [the family step](09-other.md).
Apply its Work and Acceptance sections to HMDA. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-hmda.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `73cedde` on `step/rdd-review/09a-hmda`.
It preserves 16 original entries, verifies year-specific FIG overview
digests and checks supported institution-year, lock, amendment and
scope evidence separately from a filing decision.

The sealed legal reporter and transaction thresholds, and annual
filing timing, cover specific 2026 snapshots. They do not prove the
2027 reporter and filing outcomes. The FIG overviews do not prove
field and code parity. The frozen case contract also lacks the
current typed register, event and amendment evidence. The LOS branch
owns the actual year-end and originator acts and their provenance.

Preserve the checkpoint and exact gate. Resume after the source and
contract decision, then verify the applicable filing scenario and
real source-act evidence. Keep filing readiness unresolved until
the original acceptance is proved.
