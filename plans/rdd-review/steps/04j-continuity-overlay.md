---
id: 04j-continuity-overlay
status: done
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
claimed_by: reconcile no-worker
claimed_at: "2026-12-15T16:46:24Z"
evidence: gate passed 2026-12-15 (driver-verified)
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
   - Include ALL 89 standing `law` keys (fixing 1-day snapshot windows and disjoint MLA dates `2026-12-07` vs `2026-12-10` to `2016-10-03..ongoing`), all 2027 annual/extrapolated thresholds (including `atr.qm.small_creditor.asset_threshold` `$2,785,000,000` pre-April-1-2027 grace + `$2,885,000,000` CPI-W +3.6% extrapolation), and cross-consumer keys (`policy.native.lending_limit_base`, P-9 `10%` warning, `hvcre.exposure.risk_weight`). Resolve 22 Foundation unknown rows through ordinary continuity and use a separately labeled synthetic demo profile for the nine HMDA identity fields. Require explicit profile selection. Preserve ordinary filing evidence gaps.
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

### Terra implementation checkpoint · 2026-12-15

The lead combined and reviewed the Terra worker commits at `cddf2e0`.
The exact gate verified the Foundation release, checked 27 historical
pack projections, and passed 28 tests. The five receipt tests also
passed. The validator verified all 94 acceptance references both
standalone and against the clean LOS native pin `a6524b643334`.
Plan preflight, the context checks and the whitespace check passed.
`suite.lock.json` and `suite_data/` have no changes.

The overlay covers all 89 standing law keys and supplies values for
22 of the 31 previously unknown Foundation rows. Tests verify historical
replay, simultaneous MLA citations, rejection of corrupt data, and
the ATR hold when the application date is missing. The P-2 table uses
the same 25 counties in both pinned copies. The flood lender profile
uses JSON text to preserve the native reader's data type. The saved
FFIEC response supports the 30-year fixed synthetic projection.
Other APOR products still require evidence. The structural receipt
accounts for 900 candidate identities and 1,699 occurrences.

The register calls for existing synthetic HMDA identity values. The
LOS native pin records all seven `hmda_contact_*` fields,
`hmda_federal_agency` and `hmda_tax_id` as `Unknown` in
`data/reference/parameters/base.csv`. Its transmittal test requires
an unrecorded contact to stay absent. The selector keeps these nine
fields unresolved. The owner must decide whether to retain the
filing evidence gaps in the demo or approve a separate synthetic
profile that preserves those gaps. This step remains pending.

The independent `python3 scripts/check_rdd_coverage.py --strict`
check exited 1 on the `synthetic_demo_profile` authority-class
comparison in `compliance_common/rdd_continuity.py` at `cddf2e0`.
That check belongs to 11-reconcile, which must account for remaining
substantive candidates, settings and duties. The scoped gate does
not establish release-wide strict coverage.

Owner approved a separately labeled synthetic HMDA profile. The explicit demo loader supplies nine fictional display values with demo-only and non-filing flags; generic selection still holds all nine Foundation unknowns. Focused tests cover those boundaries and reject modified filing or official status flags. The structural receipt is regenerated from the committed implementation before the exact gate.

The exact gate passed after the final profile boundary changes: release and projection checks passed and 30 continuity/coverage tests passed. The structural receipt was regenerated from committed code `0f17fb1`.
