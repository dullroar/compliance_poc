---
id: 11a-issues
status: done
depends_on: [11-reconcile]
touches:
  - docs/rdd-issues.csv
  - docs/rdd-issues.md
  - docs/rdd-mapping.csv
  - docs/rdd-evidence/**
  - docs/kickoff.md
  - scripts/check_rdd_issues.py
  - scripts/AGENTS.md
  - specs/regimes/issues/*.md
  - specs/regimes/fzd.md
  - tests/test_rdd_issues.py
  - compliance_mcp/ecoa/current.py
  - compliance_mcp/hpml/current.py
  - tests/test_rdd_mortgage_current_settings.py
  - tests/test_ecoa_current_reader.py
  - compliance_mcp/records/current.py
  - tests/test_records_current_reader.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_issues && python3 scripts/check_rdd_issues.py && python3 scripts/check_regime_spec.py --all --current
requirements: [R5]
claimed_by: codex
claimed_at: "2026-12-16T02:36:25Z"
evidence: Exact offline issue gate and strict coverage passed on 204386e9. All 323 frozen seeds accounted for.
---

# Reconcile all 323 Compliance issues against actual behavior

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Use the imported inventory and schema. Publish docs/rdd-issues.csv and a brief before/after by domain in docs/rdd-issues.md. Recount actual statuses from native sources. Match by frozen ID and locator, never by row number after edits. Keep new items separate. Correct proved stale entries under native conventions. Cite tests, policy key or authority and effective dates. Preserve the old rationale. Track unsupported authority, missing acts and deliberate product boundaries separately with owner and next proof. A decision does not supply missing evidence. Update the scripts index. Join the six owner fragments. Start from 173 open and 150 deferred. Use the four named probes and require separate outcomes for accompanying legal questions. Distinguish historical kickoff totals from current counts. Route remaining actionable gaps back to the owning step before sign-off.

## Acceptance

Validate the ledger against the export, native sources and actual test references. Reject unassigned, double counted, unsupported or lost items, hidden deferrals, changed statuses without evidence or untested adopted defaults. Show before/after totals including unchanged entries. Keep an explicit reason and next step for each residual. Account for every seed in all 19 files. Check all four named probes have traceable results.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

### Resolution directives · 2026-12-15

Apply Section 6 of [regulatory-decisions.md](../reference/regulatory-decisions.md) to all 323 Compliance seeds in `docs/rdd-issues.csv` and `docs/rdd-issues.md`:
- Close `Authority` seeds as `reconciled_authority` (where implemented via the continuity overlay and `.gov` citations) or `deferred_legal_boundary` (where out-of-scope statutory subparts remain excluded), preserving `counsel_review_required_before_production: true` metadata.
- Close `Decision` seeds as `policy_implemented` with their changed-value tests; close `Boundary` seeds as `excluded_boundary_verified`; close proved `Proof`/`Trace` seeds; and record explicit `wire_scope_limit` metadata for `Build` seeds intentionally limited by the minimized v1.1 wire.
- Record the `AUD-SHARED-GAP-*` APOR field-split decision from Section 4.7 of `regulatory-decisions.md` in `specs/regimes/issues/auditor.md` (preserving field-specific `apor_table_date` / `apor_product` behavior and noting that splitting the raw `apor_reference` key in pinned `audit-policy.yaml` waits for a future Foundation release).
- Do NOT block waiting for pre-production counsel sign-off or a new Foundation release. Run the exact gate and mark this step done when green.
- Because `specs/regimes/issues/*.md` is scanned by `scripts/check_rdd_coverage.py`, refresh `docs/rdd-evidence/rdd-structural-plumbing.json` (if changed) and the affected file-level `current_delta_cohort` receipt(s) in `docs/rdd-mapping.csv` / `docs/rdd-evidence/` citing `source_step: "11a-issues"` and `test: "tests/test_rdd_issues.py"`, and confirm `python3 scripts/check_rdd_coverage.py --strict` still exits 0 before finishing.

### Partial checkpoint · 2026-12-15

The immutable Foundation JSON remains unchanged. The live CSV accounts for all
323 seeds: 143 have bounded behavior proofs with residuals, 77 cite bound policy
settings with residuals, seven retain deferred legal boundaries, and 96 still
require evidence review. Seven seeds also record a tested native schema field
boundary. A rejected field does not prove that every encoding is unavailable.

This step remains pending. Its gate can pass while these issue dispositions are
incomplete. In particular, ECOA-008 has a request-window reader but leaves the
requested response and written confirmation unevaluated. RESPA-006 keeps the
monthly cushion calculation at review pending legal interpretation. Do not claim
Section 6 completion until each residual has an evidence-backed disposition.

### Targeted domain evidence amendment · 2026-12-15

The owner approved two native evidence changes. Keep the header gate and
standalone wire contract unchanged. The existing 23 scoped settings retain
their reader boundaries.

- ECOA-008 adds an optional, evidence-bound review of a recorded reasons
  response. Use the pinned authority, distinguish supported response branches
  and written confirmation, and hold missing or mismatched recipient,
  source or event evidence. Preserve the existing request-window result for
  callers without response evidence. The issue gate runs the focused native
  proof of supported and held cases.
- ATR-017 extends D21 record-class review to recorded ATR determination
  evidence. Use the adopted class policy and verified or attested trigger
  and later-floor evidence, with explicit missing-trigger and active-hold
  outcomes. A review date does not authorize destruction. Section 1026.25
  is absent from the pinned ATR source. Preserve the legal-minimum gap,
  and do not calculate a statutory date from an unverified source.

Refresh the audited candidate receipts for the native source changes. Preserve
the frozen issue records, exact gates and offline execution controls.

### Verified FZD-020 specification alignment · 2026-12-15

Align the FZD S-1 mapping prose with the native distinction already
supported by the pinned servicer notice authority. With SFHA established
and insurance availability unknown, a recorded failed FEMA servicer notice
remains a failure. An unrecorded notice stays undetermined. Add the
reproducible issue proof and refresh the FZD specification receipt. Keep
the native evaluator, authority quotations and exact header gate unchanged.

### HMDA and HPML issue boundaries

The HMDA-014 collection notice, raw collection evidence and guarantor
handling remain outside the minimized review input. Exercise the wire
boundary and keep Appendix B collection and form duties under review.
Use the dated D23 proof for its actual VMI and audit scope.

HPML-004 concerns the insured depository institution or insured credit
union exemption. Exercise the exemption boundary for the fictional ACA.
Keep independently supported cooperative exemption evidence and any
acquisition question separate. Preserve the counsel review flag.

### HPML-001 and HPML-002 dated policy proofs

Record the documented comparable product and table date separately from
authentication of the APOR value and any held quantitative spread result.
Recognize independent FHFA annual county source evidence only when the
caller supplies the exact source and amount and both match the released
year, county, units and authenticated source object. Keep missing and
conflicting records under review. Use the existing case fields, preserve
the wire and historical legal outcomes, and refresh the current reader
receipt with both focused proofs under the unchanged issue gate.

### Verified reconciliation

The live ledger accounts for all 323 seed IDs and retains the original
173 open and 150 deferred baseline. The checked revision records 75
bounded policy implementations, 59 legal deferrals with counsel
review, 11 authority reconciliations, 162 scoped behavior proofs,
six reconciled trace groups, three partial trace groups, five verified
exclusion boundaries and two wire limits. The original checkpoint
counts above record an earlier stage.

The frozen bundle and issue JSON remain byte-identical. Unavailable
authority, unrecorded acts and incomplete trace links remain visible.
The issue gate and strict coverage passed independently at `204386e9`
with the pinned offline interpreter.
