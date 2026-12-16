---
id: 09a-hmda
status: done
depends_on: [04a-authorities, 04j-continuity-overlay]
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
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:01:08Z"
evidence: gate passed 2026-12-15 (driver-verified)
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

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1, 2, 3, and 4.6:

- Read `hmda.*` (`12 CFR Part 1003`: 25 closed-end / 200 open-end institutional thresholds under `§ 1003.2(g)(2)` & `§ 1003.3(c)(11)-(12)`, 500 partial-exemption threshold, 30,000 county population threshold, March 1 annual filing with weekend shift, business/agricultural exclusion unless home purchase/improvement/refi, temporary-financing exclusion) and the 2026/2027 FFIEC FIG native tables (`hmda.appendix_b.native_categories`, `hmda.lar.native_*`) through `select_setting_with_continuity` (`ongoing`).
- Record the `$59M` (2026, `91 FR 445`) / `$61M` (2027 BLS CPI-W +3.6% extrapolation) depository asset threshold as reference metadata only, noting that FCS associations are non-depository lenders evaluated under `12 CFR § 1003.2(g)(2)`.
- Validate field/code parity against the pinned 2026/2027 FFIEC FIG schema; preserve locked-register vs amendment separation (D13/D14) and emit structured `evidence_gap` / `review` dispositions where the v1.1 wire lacks optional register-act sub-fields rather than blocking.
- Keep the separately selected synthetic HMDA identity profile in demo views. Verify that filing evidence and transmittal still report the nine unrecorded contact, agency and tax fields after a demo view uses the profile.
- Reconcile from checkpoint `73cedde` or current branch, run the exact gate, and mark this step done when green.

## Worker verification (2026-12-15)

The native continuity review selects dated exclusion and partial-exemption values and holds missing register or event evidence. The explicitly selected synthetic profile does not fill filing evidence. The 2026 depository amount is owner-register reference metadata; its cited source bytes were not independently verified here. The 2027 amount is extrapolated reference metadata. Neither decides FCS coverage.

The acquired official 2026 and 2027 guide objects establish that the trailing digits in native layout fields 15, 19 and 33 are footnote markers. The comparison normalizes only those exact labels and finds the supported code table rows match. Other name or code differences remain review findings. The published edit identifiers do not establish edit implementation or filing readiness.
