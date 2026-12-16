---
id: 05b-farm-eligibility
status: done
depends_on: [04a-authorities, 04j-continuity-overlay]
touches:
  - compliance_mcp/elig/**
  - specs/regimes/elig.md
  - specs/regimes/issues/elig.md
  - compliance_common/templates/catalog/elig.yaml
  - prompts/elig.md
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig/**
  - compliance_mcp/terr/**
  - specs/regimes/terr.md
  - specs/regimes/issues/terr.md
  - compliance_common/templates/catalog/terr.yaml
  - prompts/terr.md
  - tests/test_terr_evaluator.py
  - tests/fixtures/regimes/terr/**
  - compliance_mcp/llim/**
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_common/templates/catalog/llim.yaml
  - prompts/llim.md
  - tests/test_llim_evaluator.py
  - tests/fixtures/regimes/llim/**
  - docs/rdd-farm-eligibility.csv
lane: none
gate: python3 scripts/check_regime_spec.py --current elig terr llim && PYTHONPATH=tests python3 scripts/trace_spec.py elig terr llim && PYTHONPATH=tests python3 -m unittest -v test_elig_evaluator test_terr_evaluator test_llim_evaluator
requirements: [R2]
claimed_by: codex cli-default
claimed_at: "2026-12-15T17:10:51Z"
evidence: gate passed 2026-12-15 (driver-verified)
---

# Align eligibility, territory and lending limits

Read the repository instructions and [the family step](05-farm.md).
Apply its Work and Acceptance sections to ELIG, TERR, LLIM. The family
step retains the protected combined gate and owns its final mapping
fragment and shared tests.

Reproduce the named baseline probes for these domains before changing
the evaluator. Keep the original issue identities, native source and
test references, and unresolved scope. Follow the policy and proof
requirements in [alignment](../reference/alignment.md). Record each
assigned entry once in `docs/rdd-farm-eligibility.csv`. Use shared release values for
changed settings and show the effect with isolated cases. Add boundary,
missing-evidence and mutation cases to the named evaluator tests. Use
generated exports for pack authorities and prompts.

## Acceptance

Run the exact gate. Record the executed tests and the result of each
assigned proof. Preserve the protected rule outcomes and report any
material discrepancy with its source and remaining decision.

## Resume notes

The worker checkpoint is `a5bc6aa` on `step/rdd-review/05b-farm-eligibility`.
It preserves the 38 original issue IDs and covered local D05 and D15
policy evidence, dated legal snapshot checks and D16 reconciliation.
The verified Compliance projection lacks P-3 and P-9, which are LOS
only in this release. It also has no applicable legal 15 percent row
on the 2027 demonstration date. This blocks D16's separate 20 and
30 million dollar boundary checks on that date. The Compliance legal
check proves the 15 percent boundary at the verified 2026 snapshot
with separately supplied synthetic case evidence.

## Resolution directives (2026-12-15)

Unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md) Sections 1, 3, and 4.2:

- Read `llim.borrower.maximum_fraction` (`15%`, `12 CFR § 614.4353`), `llim.exposure_and_base`, `llim.related_borrower.attribution`, `llim.merger_and_violation.conditions`, `llim.transition.pre_effective_commitment`, `elig.*` (`12 CFR §§ 613.3005–613.3030`), and `terr.chartered_territory.conditions` (`12 CFR § 614.4070`) through `select_setting_with_continuity` (`ongoing`).
- Read cross-consumer P-3 (`$200,000,000` lending limit base, `2026-01-01..2027-07-01`) and P-9 (`10%` internal warning) from the continuity overlay so D16's `$20,000,000.00` vs `$20,000,000.01` internal warning and `$30,000,000.00` vs `$30,000,000.01` statutory 15% boundary checks pass cleanly on `2027-03-03` (while preserving out-of-window negative tests for `>= 2027-07-01`).
- Apply `12 CFR § 614.4150` as standing FCA underwriting authority (`ongoing`, abundance-of-caution denied unless documented and independently approved per D16), D05 no-peer search sign-off (`no_peer_search_signed_by`), and D15 dual-metric (`>50%` request AND `>50%` aggregate + second approval for part-time operations) with structured holds for missing case facts.
- Verify the acquired `llim-614-4150` authority through the pinned Foundation authority index and content digest. Use it to check the scope of underwriting evidence. Keep an evidence gap when the loan lacks documented analysis or independent approval.
- Do NOT wait for a new Foundation release. Reconcile from checkpoint `a5bc6aa` or current branch, run the exact gate, and mark this step done when green.

### Worker verification (2026-12-15)

The baseline gate traced 23 ELIG, 9 TERR and 19 LLIM requirements and ran
299 tests. The final gate traced the same requirements and passed 310 tests.
The D16 cases test the March warning and legal cent boundaries, independent
source availability, dated finance and analysis evidence, and the July 1 hold.
The ELIG current reader tests a changed population threshold against the native
rule. The D05 screen preserves independent signoff evidence.

The rural-home portfolio cap is not applied by the current case reader because
its case does not supply a verified portfolio numerator and denominator. It
remains a review item. The LLIM current reader remains limited to its documented
simple portfolio; complex attribution, merger and transition evidence is not
inferred. D16 portfolio completeness and finance signatures are attestations,
not independent verification. The family step owns combined trace and mapping.
