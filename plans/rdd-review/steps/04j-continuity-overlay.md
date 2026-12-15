---
id: 04j-continuity-overlay
status: pending
depends_on: [04i-repin-regression]
touches:
  - compliance_common/rdd_continuity.py
  - compliance_common/suite_data.py
  - docs/rdd-continuity-decisions.json
  - docs/rdd-evidence/rdd-structural-plumbing.json
  - scripts/check_rdd_coverage.py
  - scripts/rdd_acceptance_evidence.py
  - tests/test_rdd_acceptance_evidence.py
  - tests/test_rdd_continuity.py
  - tests/test_rdd_coverage.py
lane: none
gate: python3 scripts/import_rdd.py --check && python3 scripts/project_rdd.py --check && PYTHONPATH=tests python3 -m unittest -v test_rdd_continuity test_rdd_coverage
requirements: [R1, R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Implement the audited regulatory continuity overlay and structural coverage scoping

## Inputs and boundaries

Read [regulatory-decisions.md](../reference/regulatory-decisions.md), [lender-decisions.md](../reference/lender-decisions.md), [alignment.md](../reference/alignment.md), and [contract.md](../reference/contract.md).

Do **NOT** modify `suite.lock.json` or anything under `suite_data/`. The pinned Foundation 1.1 release (`af2ac41293de11b5ca9efdbb37f753f1e1826935`) must remain cryptographically untouched so `scripts/import_rdd.py --check` and `scripts/project_rdd.py --check` stay green.

## Work

1. **Create `docs/rdd-continuity-decisions.json`:** Encode the complete, machine-readable continuity, 2027 federal adjustment, BLS CPI-W extrapolation, synthetic APOR benchmark, and institutional policy overlay specified in Sections 1–4 of [regulatory-decisions.md](../reference/regulatory-decisions.md). Every entry MUST carry:
   - `key` (matching `suite_data/config/lending.json` or explicitly named cross-consumer setting)
   - `row_id`, `effective_start`, `effective_end` (`"ongoing"` for standing statutes/CFR/policies; exact dates for annual/bounded windows such as `policy.native.lending_limit_base` ending `2027-07-01`)
   - `value` (typed string/number/object matching `lending.schema.json`)
   - `authority_class` (`regulatory_continuity`, `federal_published_2027`, `federal_published_2026_grace`, `cpi_extrapolation`, `extrapolated_benchmark`, `institutional_policy`, `regulatory_alignment_policy`, `audit_standard`, or `synthetic_demo_profile`)
   - `citation`, `source_url` (US Federal `.gov` URL or AICPA/PCAOB standard), `verified_snapshot_date`, `extrapolation_method` (empty string unless extrapolated), `counsel_review_required_before_production: true`, and `rationale`
   - Include ALL 89 standing `law` keys (fixing 1-day snapshot windows and disjoint MLA dates `2026-12-07` vs `2026-12-10` to `2016-10-03..ongoing`), all 2027 annual/extrapolated thresholds (including `atr.qm.small_creditor.asset_threshold` `$2,785,000,000` pre-April-1-2027 grace + `$2,885,000,000` CPI-W +3.6% extrapolation), cross-consumer keys (`policy.native.lending_limit_base`, P-9 `10%` warning, `hvcre.exposure.risk_weight`), and all 31 resolved `unknown` rows.
2. **Create `compliance_common/rdd_continuity.py` and wire into `compliance_common/suite_data.py`:**
   - Provide `load_continuity_overlay(root)` (verifying canonical JSON structure and non-duplicate keys) and `select_setting_with_continuity(root, key, as_of_date, *, application_date=None)` that:
     - First checks the verified pinned Foundation `suite_data/config/lending.json` for an exact `known` row matching `as_of_date` (preserving 100% of historical 2024–2026 replay tests verbatim!).
     - When the pinned Foundation row is absent for `as_of_date` (e.g., 1-day 2026 snapshot evaluated on `2027-03-01`/`2027-03-03`) or `status == "unknown"`, resolves from `docs/rdd-continuity-decisions.json` and returns both the value and full overlay provenance (`authority_class`, `citation`, `source_url`, `extrapolation_method`, `counsel_review_required_before_production`).
     - Still returns unresolved/hold when an explicit out-of-window negative test date falls outside both Foundation and the overlay (e.g., `policy.native.lending_limit_base` on `2027-08-01`).
3. **Update `scripts/check_rdd_coverage.py` per Section 5 of `regulatory-decisions.md`:**
   - Implement deterministic AST classification of non-regulatory `structural_plumbing` candidates (docstrings, `None`/`True`/`False`/`""`, exception message strings passed solely to `ValueError`/`TypeError`/`KeyError`/`RuntimeError`/`ContractError`/`DispatchError`, 64-char hex SHA-256 constants, dict/JSON field-name keys, and pure structural checks like `is None`/`is not None`/`isinstance`) so `--strict` verifies them as a single reproducible cohort in `docs/rdd-evidence/rdd-structural-plumbing.json`, while keeping `--strict` 100% strict on substantive numeric/date/threshold/citation literals and business fallbacks.
   - Support `non_consumed_scope` for projection settings strictly outside Compliance evaluation scope, and the structured duty dispositions (`paired`, `one_sided`, `different_scope`, `acceptance_reference`, `auditor_separate`, `non_duty_artifact`, `deferred_boundary`) in `docs/rdd-mapping.csv`.
   - For `acceptance_reference`, use the shared receipt validator. Cross-verify against the clean LOS checkout when `RDD_LOS_REPO` is set. In standalone runs, verify the committed receipt against the exact Foundation manifest and native LOS pin. The manifest predates the receipt, so record and verify the manifest digest and receipt digest as a pair in Compliance. Keep the receipt's catalog membership and execution checks in both modes.
4. **Write `tests/test_rdd_continuity.py` and update `tests/test_rdd_coverage.py`:**
   - Verify all 89 `law` keys resolve on `2027-03-01` and `2027-03-03` with `.gov` citations.
   - Verify MLA (`32 CFR 232.4`, `232.5`, `232.13`) resolves simultaneously on `2027-03-03`.
   - Verify historical 2025/2026 rows still resolve from Foundation unchanged, and out-of-window negative tests (e.g., `policy.native.lending_limit_base` on `2027-08-01`) still return unresolved.
   - Verify `check_rdd_coverage.py` distinguishes `structural_plumbing` from substantive regulatory literals (rejecting an unmapped numeric threshold literal in a test fixture!).

## Acceptance

Run the exact gate. All tests pass, `suite.lock.json` and `suite_data/` are untouched, and every domain step `05a`–`09b` can import `select_setting_with_continuity` cleanly.

## Resume notes

Ready for execution. Unblocks `05a-borrower-rights` through `09b-respa-mla`.

Partial work: Added a preliminary selector and two policy entries. The exact gate passed, but acceptance is not met: the law and policy overlay, application-date grace, structural coverage and receipt verification remain incomplete. The pinned P-2 table contains 25 counties; the lead confirmed the register's 12-county count is a typo. Identity values are available in the exact pinned LOS native parameter files. Do not use the preliminary selector as a complete implementation.

Overlay follow-up: Added 89 law snapshots, supported policy resolutions, annual amounts and a single-product synthetic APOR projection backed by the pinned offline FFIEC observation. Nine HMDA contact and agency/tax identity values remain unresolved because the pinned LOS source explicitly says Unknown; no identities were invented. The APOR projection covers only the verified 30-year fixed product. The register's P-2 count is a typo: the pinned table has 25 counties. Flood profile is canonical JSON text to match the pinned setting type. The exact step gate passed; coverage and acceptance receipt work remain assigned separately, and the unresolved identities prevent claiming full overlay acceptance.

Selector hardening: Canonical overlay now uses one sorted entry per line, rejects duplicate JSON keys and overlapping decisions, and preserves strict date and source checks. Targeted release reads reject symlink directory components. The ATR 2027 alternative holds without an application date. Historical 2025/2026 replay, simultaneous MLA citations and corrupt-input cases pass. The exact gate passed with 22 tests. Nine unavailable HMDA identity values remain unresolved.
