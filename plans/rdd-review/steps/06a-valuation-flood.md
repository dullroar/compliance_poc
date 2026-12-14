---
id: 06a-valuation-flood
status: blocked
depends_on: [04a-authorities]
touches:
  - compliance_mcp/cev/**
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
  - prompts/cev.md
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev/**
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
  - docs/rdd-valuation-flood.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current cev hvcre fzd && PYTHONPATH=tests python3 scripts/trace_spec.py cev hvcre fzd && PYTHONPATH=tests python3 -m unittest -v test_cev_evaluator test_hvcre_evaluator test_fzd_evaluator
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align valuation, capital and flood evidence

Read the repository instructions and [the family step](06-collateral.md).
Apply its Work and Acceptance sections to CEV, HVCRE, FZD. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-valuation-flood.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `9a05cbe` on `step/rdd-review/06a-valuation-flood`.
It includes the 49-seed evidence ledger, bounded valuation and flood
checks, revision receipt checks and explicit sale or lease assurance
proof. Historical native findings stay separate from current holds.

The sealed CEV appraisal and income-capacity thresholds, HVCRE LTV
limits and FCA guidance, and FZD small-loan principal and original-term
rows do not supply the corresponding values on the 2027 demonstration
date. The frozen native case shapes also omit separate revision and
property evidence. The current bounded paths preserve both limitations.
LOS owns authoring the revision and its immutable act evidence. Actual
allocation and coverage rules for individual cross-collateral
properties still need verified authority and dated case evidence.

Preserve the checkpoint and original acceptance. Reconcile after the
Foundation owner decision and the missing authority or case evidence,
then run the exact gate against the complete native path.
