---
id: 05a-borrower-rights
status: done
depends_on: [04a-authorities, 03b-repin-review-wire, 04j-continuity-overlay]
touches:
  - compliance_mcp/brr/**
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_common/templates/catalog/brr.yaml
  - prompts/brr.md
  - tests/test_brr_evaluator.py
  - tests/fixtures/regimes/brr/**
  - docs/rdd-borrower-rights.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr && PYTHONPATH=tests python3 -m unittest -v test_brr_evaluator
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T16:53:54Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Align borrower rights and notice timing

Read the repository instructions and [the family step](05-farm.md).
Apply its Work and Acceptance sections to BRR. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-borrower-rights.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The clean worker checkpoint is `1dd03564233852273d27b6e1018f0c3f14720dbe`
on `step/rdd-review/05a-borrower-rights`, reconciled against the shared
Foundation 1.1 pin. The exact gate checked and traced 28 requirements and
passed 66 tests. The current reader verifies the registry and projection
bytes and uses `brr.secondary_market.designation_period` for the December
10, 2026 review-date snapshot. It distinguishes designation and actual sale,
holds the 179- and 180-day counting cases, and preserves historical replay.

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1 and 4.1:

- Read `brr.secondary_market.designation_period` and `brr.independent_evaluators.minimum_count` through `select_setting_with_continuity` (`12 CFR § 617.7015` and `12 CFR Part 617`, `ongoing`).
- Resolve the 179/180-day counting rule per `12 CFR § 617.7015(b)`: Day 1 is `designation_date`; `(review_date - designation_date).days < 180` (elapsed `0..179`) stays exempt if unsold, and `(review_date - designation_date).days >= 180` (Day 181 onward) attaches statutory borrower rights until actual sale. Cover elapsed `179`, `180`, and post-designation sale in `tests/test_brr_evaluator.py`.
- Encode D02 as typed policy flags (`courtesy_rate_review_on_tila: true`, `formal_notice_on_non_tila: true`). Evaluate per-borrower formal notice, courtesy notice, and completeness on the v1.1 wire; emit a structured `evidence_gap` / `review` disposition when optional per-borrower sub-fields are absent rather than blocking for wire v1.2/v1.3.
- Apply `12 CFR § 617.7310(a)` (30 calendar days from borrower receipt of adverse notice for mandatory CRC review; post-30-day requests logged as discretionary).
- Reconcile from checkpoint `1dd03564233852273d27b6e1018f0c3f14720dbe` or current branch, run the exact gate, and mark this step done when green.

Current implementation reconciles checkpoint `1dd0356` with continuity. The exact gate checked and traced 28 requirements and passed 72 evaluator tests. Current review uses designation and evaluator settings with provenance, separates day 179 from day 180 and actual sale, preserves formal legal failures when a D02 policy row is unavailable, and classifies per-borrower CRC requests only after coverage and adverse decision are established. Missing party receipts and completeness remain an evidence-gap review. The v1.1 native case does not require party-level formal/courtesy receipts or adverse notice receipt and request dates. `evaluate_brr_wire_case` is the native entry point; shared dispatch integration remains with step 12-engine. The legacy evaluator and its historical replay remain unchanged. `docs/rdd-borrower-rights.csv` retains the 21 assigned issue seeds and their residual scope.
