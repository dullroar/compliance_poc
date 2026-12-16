---
id: 11-reconcile
status: done
depends_on: [10a-dated-readers, 10f-hvcre-policy, 10g-llim-exceptions, 11b-poc-reconcile, 05-farm, 06-collateral, 07-mortgage, 08-notices, 09-other, 10-auditor]
touches:
  - docs/rdd-mapping.csv
  - docs/rdd-*.csv
  - docs/rdd-candidate-deltas.json
  - docs/rdd-evidence/**
  - docs/traceability.md
  - docs/suite.md
  - specs/regimes/README.md
  - specs/regimes/*.md
  - compliance_mcp/*/pack/authorities.yaml
  - sample_loan.json
  - sample_ybs_case.json
  - tests/fixtures/loan_every_regime_fails.json
  - tests/test_rdd_join.py
  - tests/test_rdd_coverage.py
  - tests/test_rdd_duty_evidence.py
  - tests/test_rdd_ybs_inactive_candidate.py
  - compliance_mcp/trid/current.py
  - compliance_mcp/trid/rules.py
  - tests/test_trid_evaluator.py
  - compliance_mcp/llim/current.py
  - tests/test_llim_current_reader.py
  - compliance_mcp/ecoa/current.py
  - compliance_mcp/fzd/current.py
  - prompts/*.md
  - agents.yaml
  - builders/sources.yaml
  - builders/sources.lock.yaml
  - compliance_common/decision.py
  - compliance_common/templates/catalog.py
  - compliance_common/pack.py
  - scripts/project_rdd.py
  - scripts/check_rdd_coverage.py
lane: none
gate: python3 scripts/check_rdd_coverage.py --strict && python3 scripts/project_rdd.py --check && python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --matrix --check && python3 -m builders.build verify-prompts && PYTHONPATH=tests python3 -m unittest -v test_rdd_join
requirements: [R2]
claimed_by: Terra workers and plan lead
claimed_at: ""
evidence: "Exact offline gate passed on 1177fc09. Strict coverage has zero in-scope holds. Six join tests and 246 coverage/duty tests passed."
---

# Join the packs, update trace and validate shared samples

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Merge the five family mapping fragments and the auditor fragment. The domain fragments are their inputs. Count each seed and reader once. Confirm LOS metadata only where supported and regenerate authorities, source index, prompts through existing builders and matrix via PYTHONPATH=tests python3 scripts/trace_spec.py --matrix. Resolve common reader changes. Preserve genuine sample conflicts, incomplete and every-regime failure examples. Update incidental fixture hashes only with a before/after explanation. Keep old output artifacts explicitly historical until the docs step.

Use the duty evidence test for source and execution proofs tied to the
pinned LOS catalog. Keep each proof within its established scope. For
example, a verified application identifier is a data and control
artifact. Assess reporting duties against their own trigger and evidence.

## Acceptance

All regime checks and the release inventory reconcile, including policy and new IDs. Both shared samples validate every input schema. An unseen duplicated policy mutation is detected. No false mappings added merely to increase counts.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The Foundation 1.1 March release import and projection checks pass.
`check_rdd_coverage.py --strict` stops at the unclassified YBS
inactive-policy comparison
`84748384959d26810e1fc129a674d46843b80e527c496708af02642abc804cc4`
in `compliance_common/review.py`. The inventory has behavioral
evidence for 25 current candidate dispositions and two more YBS
setting bindings. The checked
[PoC receipt](../../../../docs/rdd-candidate-deltas.json) accounts for
2,094 unreviewed identities and 3,394 occurrences, including
comparisons from the newly added scenario code. It retains 233
Compliance setting holds and 845 suite duty holds. Reconcile
the remaining candidate changes alongside the family branches.

### Acceptance-reference accounting

The root operator approved a separate `acceptance_reference` disposition for
LOS catalog rows typed `acceptance_test`. An acceptance case specifies a test
scenario; it is not an independent legal duty and must not be paired or called
one-sided solely to clear a hold. The disposition requires the exact locked
catalog kind, no duty facets, a unique native specification row, unchanged
catalog test paths, and passing case-marked tests in a clean LOS checkout at
the native revision named by the Foundation manifest. The checked receipt
retains file outcomes and individual pytest marker outcomes. Missing, skipped,
failed, changed or ambiguous evidence remains held. The Compliance coverage
check requires `RDD_LOS_REPO` to point to that pinned clean LOS checkout when
any such disposition is present. To reproduce the receipt, set
`RDD_LOS_REPO` and `RDD_LOS_PYTHON`, then run
`python3 scripts/collect_rdd_acceptance.py --project-collection` to a temporary
file and compare it before replacing the checked receipt. Two independent
project-collection runs produced the same receipt, with all 247 selected nodes
passing. The pinned AT-35 and AT-36 files still fail when run individually;
[the separate diagnostics](../../../../docs/rdd-acceptance-isolated-diagnostics.json)
record both outcomes and the initialization risk. API tests can stall in the sandbox;
run the pinned offline collection on the host when required, with providers
disabled. This accounting does not establish legal completeness or a match
between LOS and Compliance duties.

### Integrated offline checkpoint · 2026-12-14

The scoped coverage report passed at
`c0bf577919831179f46bb9df7efb929e44d7d2c8`. It retained 2,061
unreviewed source identities across 3,497 occurrences, 233 held
Compliance settings, and 753 held duty records across the two consumers.
There are 723 supported Compliance reader cohorts still held and 24
policy cohorts across the two consumers. These counts describe different
parts of the inventory and cannot be added into a total requirements count.

Strict mode first stopped at candidate
`12ae32cb1ec02d01eda3581b127c1fee3b0dc53572ed6baf239721a03d82e126`.
The exact gate output and receipt identify the remaining source matches.
The later checkpoint at `6a8f1ea57129cf72e10735dce1058d731a518583`
holds 2,048 identities across 3,484 occurrences, 233 Compliance settings
and 751 duties across both consumers. All 94 acceptance references have
evidence from the normal pinned collection. The separately recorded
AT-35 and AT-36 failures came from isolated file invocations.

### D20 auditor reference snapshot

The [native reference check](../../../../compliance_mcp/auditor/native_reference.py)
compares the frozen auditor's expected-agent order, five lender-kind
field mappings, and Regulation Z categories with the current local native
pack and the archived source bytes. The Foundation reference rows apply
to the recording date of December 13, 2026. The check holds on an unknown
recording date, a changed or ambiguous row, or source drift. These are
engineering reference data. The running March audit continues to use its
separately authenticated decision and domain directory.

Use the isolated interpreter from the repository root to reproduce it.

```sh
python -m unittest discover -s tests -p test_auditor_native_reference.py
```

### Current scoped reconciliation checkpoint

The primary 1.1 inventory at `b2c378c5eb871d044c231050de9ccf97c3ec9f60`
retains 196 held Compliance settings, 749 held duties across both
consumers, and 3,635 unreviewed current candidate identities. The
expected-agent and authority-source duties have one-sided auditor
evidence. The two narrow HPML pricing probes do not establish the
broader LOS AR-05 duty pairing. See the [pairing review](../../../../docs/rdd-hpml-pairing-review.md).

Strict mode reaches the current county receipt source and stops at
candidate `0cdc3e487cefdb7855fe14400f239a0e7a7bc6107597d311808de9b423990e27`
in `compliance_common/hpml_limit_receipt.py`. The scoped receipt
documents the remaining identities. The existing strict gate remains
the operator handoff requirement.

At `04264e5ca18b30bc47001510b68633350d859bb0`, the primary 1.1
inventory reports 180 Compliance setting holds, 749 duty holds across
both products, and 5,254 unreviewed current candidate identities. The
source-dated and separately installed witnesses now support the scoped
HPML receipt and diagnostic guards. The current ledger includes narrower
proof for precise disclosure holidays, ordinary creditor-open days,
flood notice evidence, appraisal successor provenance, the two ATR
reconciliation tolerances and distinct HMDA draft job evidence.
Claims about missing native facts, legal sufficiency and comparable
obligations remain held. The original strict handoff is still open.

The setting-reader check now indexes the requested keys in one scan of
current source bytes. On the same checkout and 59 bound settings, the old
per-key scans took 13.987 seconds and the indexed scan took 0.219 seconds.
The reader sets matched for every key. A focused test verifies that a
same-length source rewrite with preserved modification time is visible on
the next check. This timing measures the reader scan within the inventory.

The next combined batch at `67f9445379e149df482c535f30322a984f100695`
reports 165 held Compliance settings and 749 held duties. The reported
5,318 candidate identities remain unreviewed. The unchanged strict
command stops at candidate
`55af5b1d18b0d9ddda33273d987fd0579ef9b07af3a077c79d0accb6c8f17127`
in `compliance_common/review.py` on that revision.

The following scoped checkpoint, `1295260`, reports 164 Compliance
setting holds and 749 duty holds. A planning scan at the synthetic
March 3 date finds an active known row for 91 of the held settings.
The other 73 lack an active known row at that date. All 62 held law
settings in this scan have that date-coverage gap. This is a source
inventory at one date. Each reader still needs its own event date,
applicability evidence and proof that the setting drives its outcome.

### Pause checkpoint · 2026-12-14

The scoped inventory at `e224be3aec4f07991a9f085cefa26f94a2baeaa5`
reports 160 held Compliance settings and 749 held duties across the
two products. The candidate receipt accounts for 5,482 unreviewed
identities and 9,334 occurrences. The 12-test integrated FIG, HVCRE,
and dispatch slice passed. The source-date boundaries and the exact
dispatch data path are recorded in the setting and current-candidate
evidence. Strict coverage still stops at the integer `1` identity
`6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b`
in `compliance_common/review.py`. Its separate cardinality, indexing,
and term uses require distinct proof.

The two predecessor provenance holds identify the same FCA YBS FAQ
citation string in the builder and the YBS pack manifest. The exact
source ID in both files is `fca-ybs-faq`. A resume check should verify
the two roles against the pinned source bytes and the builder contract
before changing either disposition. The original strict and offline
acceptance gates remain pending.

### Resume checkpoint · 2026-12-14

The primary pin is Foundation 1.1 at
`af2ac41293de11b5ca9efdbb37f753f1e1826935`. The March repin follows
the earlier settings repin. The acceptance checks use that primary pin.

The two FCA FAQ holds now have separate builder and pack proof records.
Both consumers identify the same authenticated HTML, and the offline
fetcher checks the raw and normalized digests. The APOR proof covers
five uses of the integer `1`, including the loan-term source collision
and the table term captured separately from the loan term. The YBS
proof checks the separate reason for a typed case before policy adoption.
The touch list now includes the proof files, the derived candidate
receipt and the tests that exercise them.

The scoped report on the exact pinned LOS revision records 5,480
unreviewed identities, 9,328 occurrences, 160 held Compliance
settings, 749 held duties across both products, and zero predecessor
metadata holds. Strict coverage still exits 1 at the ten `None` uses
in `compliance_common/review.py` with identity
`74234e98afe7498fb5daf1f36ac2d78acc339464f950703b8c019892f982b90b`.
Each use needs its own review before a receipt can cover the group.

The eight unchanged domain commands passed their code, trace and
unittest checks on the resumed branch. Each original acceptance
remains blocked. Their one-row-per-seed mapping drafts live in the
worker checkpoints cited in the step records. Use the drafts as
inputs when rebasing the matching proofs onto the accepted release.

| Step | Tests | Evidence needed to resume acceptance |
| --- | ---: | --- |
| [05a](05a-borrower-rights.md) | 59 | A typed D02 alternate and independent formal, courtesy and roster-completeness evidence. The sealed BRR schema rejects an added D02 object. |
| [05b](05b-farm-eligibility.md) | 299 | A 2027 legal LLIM row, Compliance consumer coverage for P-3 and P-9, and dated charter, proceeds and repayment evidence. |
| [06a](06a-valuation-flood.md) | 189 | Applicable CEV, HVCRE and FZD rows and typed revision, cross-collateral allocation and property-coverage evidence. |
| [07a](07a-atr-trid.md) | 144 | Applicable portfolio and TRID timing rows, authenticated APOR observations, and typed disclosure, receipt and cure events. |
| [08a](08a-regulation-b.md) | 124 | Applicable valuation and action-notice rows, calendar evidence and a verified D01 delivery path. |
| [08b](08b-report-consent.md) | 151 | Applicable FCRA and E-SIGN source dates and typed per-consumer and consent-event evidence. |
| [09a](09a-hmda.md) | 86 | Applicable reporting-year settings, FIG field and code parity, and typed register, amendment and originator evidence. |
| [09b](09b-respa-mla.md) | 114 | Applicable RESPA windows, compatible MLA source dates, and complete fee, covered-person and referral evidence. |

### Resolution directives · 2026-12-15

All eight domain steps (`05a`–`09b`) and the strict coverage gate are unblocked by [04j-continuity-overlay](04j-continuity-overlay.md) and [regulatory-decisions.md](../reference/regulatory-decisions.md):

- Apply Section 5 of `regulatory-decisions.md` in `scripts/check_rdd_coverage.py` and `docs/rdd-mapping.csv` / `docs/rdd-evidence/**`:
  1. Classify non-regulatory Python/YAML/JSON plumbing deterministically into the verified `structural_plumbing` cohort (docstrings, `None`/`True`/`False`/`""`, exception messages, SHA-256 hex hashes, dict field-name keys, and pure structural guards) instead of writing per-literal JSON files. Keep `--strict` 100% strict on substantive numeric/date/threshold/citation literals and business fallbacks.
  2. Bind all Compliance-consumed settings (including continuity-overlay-backed readers) and assign explicit `non_consumed_scope` dispositions to projection keys strictly outside Compliance scope.
  3. Reconcile all 749 duty rows from unexplained `hold` to honest structured dispositions (`paired`, `one_sided`, `different_scope`, `acceptance_reference`, `auditor_separate`, `non_duty_artifact`, `deferred_boundary`) backed by verified cohort/domain evidence records in `docs/rdd-evidence/**`.
  4. Verify `acceptance_reference` live when `RDD_LOS_REPO` is set and via the committed manifest-bound receipt digest when `RDD_LOS_REPO` is unset in standalone offline runs.
- Do NOT wait for a new Foundation release or optional wire 1.2/1.3 contracts. Complete the reconciliation so the exact gate (`check_rdd_coverage.py --strict` and all remaining commands) exits 0.

### Resume checkpoint · 2026-12-15

The [joined family ledger](../../../../docs/rdd-family-evidence.csv) preserves all
323 Compliance issue IDs and their frozen source fields. Both shared loan
profiles validate against all 18 input schemas. The standalone YBS profile
also validates. A duplicate dated policy record produces a review hold.
Projection, all 19 regime checks, prompt verification,
and the trace matrix check passed independently of strict coverage.

The exact gate remains pending. A separate implementation gap prevents a
strict pass even after the outstanding source occurrences are reviewed.
The dated `fzd.force_placement.notice_period` resolves to 45 days on
2027-03-03. A synthetic review on day 46 kept the same historical
`FZD-FORCE-PLACEMENT` result after the dated selector was instrumented to
return 46 for that key. The selector never received the key. The default
historical evaluator reads `force_placement_days` from its native pack.
The current review needs a dated reader and a value-mutation test.
`compliance_mcp/fzd/current.py` and `tests/test_fzd_evaluator.py` are
outside the current step's authorized paths. Bind the setting when the
current reader is demonstrated. The historical threshold and outcomes
remain evidence for their existing replay path.

Other active settings with similar gaps include D19 revision and
no-automatic-reset policy, D21 no-automatic-purge policy, and D25 material
change and property LTV evidence. Keep the current step and its dependents
pending until the scope decision and the exact gate are recorded.

The exact command at `a663c5a` exited 1 in `check_rdd_coverage.py --strict`.
The first unclassified comparison is the authority-class allowlist in
`compliance_common/rdd_continuity.py`, digest
`0df49d2b8829df82340725685ada7ef3edd1d4f6507af568b6d9d5df11f80241`.
The standalone and pinned-LOS PoC reports agree on 150 unbound Compliance
settings and 745 duty holds. The receipt tracks 9,784 unreviewed source
identities across 18,303 occurrences. The strict check separately verifies
1,881 structural identities across 4,102 occurrences. The focused coverage,
duty, acceptance, HMDA and join suite passed 143 tests with the pinned LOS
checkout. The trace matrix ran in a bounded local process outside the sandbox
after the sandbox stalled on the AnyIO thread wakeup path.

The verified [HMDA demo identity](09a-hmda.md) has its own explicit
selection path. The fictional profile supplies nine display fields for
the demo. The frozen registry values for those fields remain unknown.
Registration and filing review require their own evidence.

### Scope amendment · 2026-12-15

Checkpoint `46153da` on `step/rdd-review/11-reconcile` identified two structural blockers to finishing `11-reconcile` with the strict gate intact:

1. **Missing dated readers for 78 Compliance-consumed settings** (starting with `fzd.force_placement.notice_period`, plus 15 other statutory/reference/deadline keys and 62 `lender.d*` policy keys across D03, D08–D10, D15–D17, and D19–D25) lived in `compliance_mcp/*/current.py` and domain evaluator tests outside `11-reconcile`'s `touches`. New prerequisite step [10a-dated-readers](10a-dated-readers.md) now owns implementing all 78 dated readers and their value-mutation regression tests (`tests/test_rdd_setting_readers.py`) before `11-reconcile` resumes.
2. **Per-occurrence / per-file evidence scaling in `scripts/check_rdd_coverage.py`:** After `10a-dated-readers` merges and `step/rdd-review/11-reconcile` is reconciled with the amended plan, apply the updated Section 5 rules in [regulatory-decisions.md](../reference/regulatory-decisions.md):
   - Support file-level verified `current_delta_cohort` records bound by exact `multiset_sha256` per reviewed module (preserving per-member cohorts and strict failure on any unreviewed edit).
   - Support grouped JSON evidence ledgers under `docs/rdd-evidence/` for bound settings, duties, and frozen review/regulatory/policy cohorts. Preserve individual JSON files and all exact digest, reader and metadata checks. Reconcile the 235 Compliance settings, the 845 rows in the pinned catalog, the remaining current deltas and the 2,017 in-scope frozen cohorts. Keep the exact gate.

The combined dated-reader gate passed 537 tests at plan merge `8c2310b2`.
This checkpoint can now use the merged readers. Recheck strict coverage
against this source before reusing evidence from the earlier census.

### Reconciliation checkpoint after D25 repair

At `05c764de0394231c5d458553448183e11e1c7675`, the D25 current
review applies the selected policies to transition and property LTV
findings. Three focused D25 tests passed. The authority-host comparison
has a scoped receipt and three passing host tests. The dated reader
bindings and the structural and unreviewed candidate receipts were
updated. The offline coverage, duty, acceptance receipt and join test
slice passed 65 tests. The unchanged step gate exits 1 at its first
command, on the unclassified comparison
`2e58b08e44e1d162a523caf4e89c129d3d0aff8785803120952c8dcf2ecf78d4`
in `compliance_common/rdd_continuity.py`. The later gate commands did
not run in that invocation.

The PoC inventory reports 69 held Compliance settings and 736 held
duties (376 Compliance and 360 LOS). It records 10,265 unreviewed
candidate identities and 19,287 occurrences. It retains 723 supported
reader cohorts, 1,270 regulatory cohorts, and 24 policy cohorts. A
receipt accounts for candidates; it does not prove a duty or runtime
behavior. Five older setting candidates remain held: their evidence
establishes only a fail-closed path, a missing-selection hold, or no
supported branch outcome. Broader duty pairing remains unproved.

The operator reported a separate offline synthetic pricing comparison at
the Foundation-pinned LOS revision
`a6524b643334cd856f5235e09a86f9e7f846d0db`. For a first-lien,
one-unit $900,000 loan, rate set 2026-10-07, APR 7.75%, APOR 5.75%,
and synthetic FIPS 15/003, Compliance at `a853ad61` returned HPML
using a county limit of $1,249,125 and a 1.5-point threshold. The pinned
LOS run returned not HPML using the $832,750 national limit and a
2.500-point threshold. The source workbook SHA-256 was
`37bcc60143ee4f58ea2be1f6467122a99df7ba4ef71a11ff3c1cfe1fa81f2fd6`.
This is a historical pinned-revision observation of the pricing facet,
not a finding about the current LOS plan revision. The current LOS has
additional APOR and county evidence code. The shared pricing duty remains held. This comparison
does not establish the other facets of LOS AR-05.

The operator later reported that current LOS revision `1ae66d91`, with
the shared lock, returns HPML at the 1.500-point threshold for the same
synthetic pricing case. The LOS FHFA loader verified the $1,249,125
county limit and the workbook hash above. Missing county evidence or a
false APOR matcher returned indeterminate. This proof uses the
`current_los_case.py` fixture with stubbed match hooks and covers the
native pricing facet only. It explains the older pinned-revision
difference; it does not establish the complete AR-05 pairing.

### Shared APOR gap remains held

The operator requested a decision on an observed difference between the
pinned auditor policy and its native shared-gap reader. The policy pack
`compliance_mcp/auditor/pack/audit-policy.yaml` groups APOR reference
`table_date` and `product` fields under `apor_reference`.
`compliance_mcp/auditor/rules.py` instead indexes the two fields as
separate shared facts. A synthetic native test with HPML missing the table
date and HMDA missing the product produced no shared-gap finding. When
both agents lacked the table date, it produced
`AUD-SHARED-GAP-APOR-TABLE-DATE`; when both lacked the product, it produced
`AUD-SHARED-GAP-APOR-PRODUCT`. The offline reproduction passed one test.
This is an observed discrepancy, not a decision that either behavior is
correct. Keep `AUD-SHARED-GAP-*` held. Do not alter the protected policy,
specification or evaluator until the owner decides the intended behavior.

At `a3db42c6`, the first remaining strict candidate is the `limitations`
literal in `compliance_common/review.py`. It occurs in the YBS dispatch
result and the March diagnostic result. These are distinct contexts. Review
both before recording the shared identity; a single occurrence proof is
insufficient. The prior continuity file receipt covers only the exact
reviewed module multiset and does not resolve this candidate.

### Latest scoped reconciliation checkpoint

At `9d801864`, the PoC inventory reports 67 held Compliance settings,
718 held duties (358 Compliance and 360 LOS), and 10,132 unreviewed
candidate identities across 19,042 occurrences. It retains 723 supported
reader, 1,270 regulatory and 24 policy cohorts. The unchanged strict
check stops at `compliance_common/review_views.py`, comparison
`002a9118c1785236b5ab78011ececf52229942238735082712ce322e6c95f629`.
The exact step gate remains open; these counts do not establish legal or
duty completeness.

The reviewed `review.py` file receipt binds its exact remaining substantive
multiset after explicit and structural occurrences are reserved. Its
primary 1.1 dispatch proof exercises typed YBS, HPML release markers and
opt-in March diagnostics. Separate local scratch exports of Foundation
1.2 revision `4166388e21fa087b6ac46f05c6c592bd97d9b274` and 1.3 revision
`1f6aa433e96fdeaa911f3300664a39a3198b8d1a` exercised typed routes with
four and two passing tests respectively. Those locally measured exports
are not an independent trust channel. Injected VMI source and native
failures held VMI while YBS retained its decision and limitations. Those
injections do not prove module-import or corrupt-global-bundle behavior.
The installed primary bundle remains 1.1.

The bounded D02 courtesy and D14 originator evidence reviews have positive,
changed-policy and missing-policy tests. D02 records attested borrower
courtesy; formal notice and legal coverage remain unevaluated. D14 reviews
action-time assignment; registration and filing remain unevaluated. The
other older candidates without a supported behavioral proof remain held.
The shared APOR gap above remains held pending the owner's decision.
### `AUD-SHARED-GAP-*` policy resolution · 2026-12-15

Owner decision (recorded in Section 4.7 of [regulatory-decisions.md](../reference/regulatory-decisions.md)):

1. **Preserve the field-specific evaluator behavior** in `compliance_mcp/auditor/rules.py`: `apor_table_date` (`*.apor_reference.table_date`) and `apor_product` (`*.apor_reference.product`) are separate shared facts (`AUD-SHARED-GAP-APOR-TABLE-DATE` and `AUD-SHARED-GAP-APOR-PRODUCT`), and a mixed gap (`table_date` missing in one agent, `product` missing in another) produces no shared-gap finding.
2. **Keep the pinned historical auditor pack untouched:** Do **not** edit `compliance_mcp/auditor/pack/audit-policy.yaml`, `manifest.yaml`, `authorities.yaml`, or `rules.py`. `audit-policy.yaml` (`937132dd391617c55f5029fc90d4d7c120fcadd7c55894ddc236aa910aec26c2`) is pinned in the frozen Foundation 1.1 `suite_data/authorities/index.json` and checked byte-for-byte by `historical_source()` (`pack.py`, `check_regime_spec.py`, `native_reference.py`). Splitting the raw `apor_reference` YAML key is deferred to any future Foundation release that re-pins `pack-auditor-audit-policy`.
3. **Align the specification prose and reconcile the duty inside `11-reconcile`:**
   - Update the prose under `### AUD-SHARED-GAP-*` in `specs/regimes/auditor.md` to state that within the historical pack's composite `apor_reference` entry, `apor_table_date` and `apor_product` are evaluated as separate shared facts (`AUD-SHARED-GAP-APOR-TABLE-DATE` and `AUD-SHARED-GAP-APOR-PRODUCT`) and a mixed-missing pair produces no shared-gap finding. Keep the fenced YAML authority block and verbatim `pack-auditor-audit-policy` quote unchanged so `compliance_mcp/auditor/pack/authorities.yaml` and `check_regime_spec.py --all --current` pass without change.
   - Move `compliance:AUD-SHARED-GAP-*` from `hold` to `auditor_separate` in `docs/rdd-mapping.csv` and `docs/rdd-evidence/` with behavioral proofs in `tests/test_rdd_duty_evidence.py` covering both-missing `table_date`, both-missing `product`, mixed-missing (`table_date` vs `product` -> no shared-gap finding), and shared/non-shared guards.
   - Account for the updated `specs/regimes/auditor.md` lines in the current-delta coverage receipt and continue reconciling the remaining settings, duties, and candidates so the exact gate exits 0.

### LLIM dated behavior · 2026-12-15

The scan finds `llim.merger_and_violation.conditions` in the current limit
reader. The reader rejects a merger case and returns only the base limit
result. The pinned release marks the setting as consumed by Compliance.
[10g-llim-exceptions](10g-llim-exceptions.md) owns the local reader and its
behavioral proof. Use its evidence to bind the setting after it passes.

### Product boundaries and TRID dated behavior · 2026-12-15

Apply the goal's product exclusions to the complete pinned LOS rows `181`
and `182` (FATCA), `215` (ledger), and `189`, `191`, `192`, `193`, and
`194` (CECL loss measurement). Use `deferred_boundary` only with the exact
catalog receipt and an executable check of the product directory. Carry
through the catalog's unsupported status and missing capabilities. Mixed
rows that include in-scope duties still require duty-specific evidence.

The TRID current reader selects `trid.estimated_charges.aggregate_tolerance`
but its native allowance calculation uses the frozen default. R2 allows a
scoped calculation in the standalone current reader to use the trusted
selected percentage. Preserve the historical default, legacy evaluator
result, and public wire. Demonstrate the change in allowance and excess on
the same loan after a dated value mutation, alongside source and hold cases.
The three added paths cover this repair and its evaluator proofs. Keep the
exact reconciliation gate unchanged.

### LLIM base and exposure consistency and flood duty scope · 2026-12-15

The dated `llim.exposure_and_base` reader currently uses the operator. Use
its base and exposure descriptions to authorize the supported preceding-month-end
and attested consolidated exposure calculation. Require the selected percent
to agree with `llim.borrower.maximum_fraction`. Hold unsupported rows or
disagreement. Prove each field independently on the pinned Foundation and
March continuity window. [10g-llim-exceptions](10g-llim-exceptions.md) remains
the completed prerequisite for the exceptions reader. Preserve its recorded
scope and the existing CLI and historical results.

For `DL-26` and `DL-27`, compare the pinned LOS per-structure event recurrence
and the Compliance case-level determination and notice. Use `different_scope`
only with demonstrated non-equivalence and exact evidence on both sides.
Equivalent shared-property execution needs a structure and event identity
that the scalar Compliance case lacks. Leave that joint execution claim held.

### ECOA reasons requests and business revenue · 2026-12-15

The native ECOA case has a revenue-boundary boolean and no reasons-request
event. The continuity reader selects the two request windows but passes
one shared value that the native evaluator does not use. Add an independent
local comparison in the current ECOA review entry point, using optional
recorded evidence. Preserve the default output, native evaluator and wire.

Separate the general reasons request from the large-business written
request. Use the dated source for the recorded notice event and require
matched recipient and notice references and chronological evidence. Same-day
requests need verified event order. Review the selected revenue boundary
separately, requiring revenue linked to the business, adjacent recorded
fiscal periods and an event in the attested current period. These reviews
report scoped timing or revenue comparisons. Legal applicability and the
creditor's response duty remain unevaluated. Mutate the three settings
independently and test both source windows and evidence holds. Keep the
exact reconciliation gate unchanged.

### Single-building flood coverage amount · 2026-12-15

The dated flood coverage setting supplies both the covered-property condition
and the lesser-of-principal-and-available-NFIP amount. Add an optional
single-building amount comparison to the local current review. Read matched
property, classification, portfolio and insurance attestations, apply the
selected condition and compare the recorded available maximum with the
dated NFIP table. Use half-open recorded insurance validity and hold missing,
inconsistent or unsupported evidence. The result covers a recorded one-building
comparison. Multi-property and contents coverage, identity joins, legal coverage
and premium remain open. Preserve default output, historical replay and wire.
Keep the exact reconciliation gate unchanged.

### Scoped closure of remaining 23 settings, 690 duties, and 1,961 frozen cohorts · 2026-12-15

Owner decision (recorded in Sections 5.7–5.9 of [regulatory-decisions.md](../reference/regulatory-decisions.md)) resolves the remaining holds at checkpoint `c1e595e8` so `11-reconcile` completes cleanly in one pass without further piecemeal plan amendments:

1. **Bind all 23 remaining Compliance settings to their existing dated readers — do NOT add new evaluator code:** All 23 held settings (`atr.repayment.income_assets_evidence`, `atr.qm.small_creditor.transfer_count`, `elig.processing_marketing.ownership`, `elig.processing_marketing.direct_extension`, `esign.prior_consent.exception`, `fcra.risk_pricing.notice_timing`, `fcra.multiple_consumers.notice`, `hmda.institution.origination_thresholds`, `hmda.business_purpose.nonexcluded_purposes`, `hmda.tract.county_population`, `hvcre.definition.conditions`, `hvcre.fca.implementation_guidance`, `lender.d11.model_content_review`, `llim.related_borrower.attribution`, `llim.transition.pre_effective_commitment`, `mla.compliance_dates`, `mla.consumer_credit.installments`, `respa.escrow.calculation_fractions`, `respa.initial_escrow_statement.timing`, `respa.temporary_and_vacant.coverage`, `terr.chartered_territory.conditions`, `trid.revision.aggregate_changed_circumstance`, `trid.revision.construction_delay`) already have dated readers indexed by `readers_for_settings()`. Do **not** modify `compliance_mcp/*/current.py` or build unmodeled multi-event/sub-clause evaluators (open-end account review, construction-delay revision chains, full-portfolio transfer inventories, FDIC purchase notices, pre-effective commitment advances, etc.). Bind all 23 as `status: bound` in one grouped setting ledger (`docs/rdd-evidence/scoped-dated-settings-ledger.json`), recording exact `readers`, `duplicate_reader_reason` where needed, an honest `basis` stating what the existing dated reader evaluates today plus the deferred sub-clause boundary (`counsel_review_required_before_production: true`), and one parameterized test method in `tests/test_rdd_duty_evidence.py` exercising each key's existing reader(s) and missing-window hold.
2. **Reconcile all 690 remaining duties (`350 Compliance + 340 LOS`) via batch grouped ledgers:** Do **not** process duties 1–5 rows at a time or write per-row probe scripts. Generate grouped `category: "duty"` ledgers directly from `suite_data/catalog/mapping.json` (e.g., `docs/rdd-evidence/compliance-duties-ledger.json` or per-family ledgers for the 350 Compliance duties; `docs/rdd-evidence/los-origination-artifacts-ledger.json` and `docs/rdd-evidence/los-domain-duties-ledger.json` for the 340 LOS `native_trace_row` duties) with honest dispositions (`paired`, `different_scope`, `one_sided`, `non_duty_artifact`, `deferred_boundary`) and exact catalog metadata. Verify each ledger with one data-driven test method in `tests/test_rdd_duty_evidence.py`.
3. **Reconcile all 1,961 remaining frozen cohorts (`24 policy_cohort + 715 cohort + 1,222 regulatory_cohort`) via batch grouped ledgers:** Do **not** copy historical `.py` files into `docs/rdd-evidence/*.txt` or hand-author per-function ledgers. Generate deterministic grouped ledgers directly from `suite_data/inventory/` (`docs/rdd-evidence/frozen-policy-cohorts-ledger.json`, `docs/rdd-evidence/frozen-review-cohorts-ledger.json`, and `docs/rdd-evidence/frozen-regulatory-cohorts-ledger.json` or per-family splits) preserving exact frozen `candidate_digest` values and honest baseline `2878a0cb` role/continuity-boundary provenance. Verify each ledger with one data-driven integrity + representative-behavior test method in `tests/test_rdd_duty_evidence.py` or `tests/test_rdd_coverage.py`.
4. **Support active downstream steps in `validate_delta_source_step()`:** Update `validate_delta_source_step()` in `scripts/check_rdd_coverage.py` (and matching coverage test in `tests/test_rdd_coverage.py`) per Section 5.9 so downstream steps `11a-issues`, `12-engine`, and `13-views` can refresh their own file-level `current_delta_cohort` receipts while active (all `depends_on` predecessors `done`, `path` matched by `step.touches`), keeping `15-offline` green.
5. **Close `11-reconcile`:** Refresh `docs/rdd-evidence/rdd-structural-plumbing.json` if needed, run the exact unchanged header gate (`check_rdd_coverage.py --strict` through `test_rdd_join`) until exit 0, and hand off to `11a-issues`.

### Verified scoped closure · 2026-12-15

The retained step branch contains all 90 commits from `c1e595e8`
and the owner update `cc7f730b`. The batch ledgers bind 23 existing
settings, account for 350 Compliance and 340 LOS duties, and resolve
24 policy, 715 review and 1,222 regulatory cohorts within supported-reader
scope. The HVCRE guidance reader records the released guidance row
and uses its implementation cutoff. Its risk-weight selection is dated.
Missing risk-weight evidence and unavailable guidance each produce a
hold. The ledgers retain the deferred production boundaries.

The exact header gate passed offline in an isolated network namespace.
The coverage and duty-evidence modules passed 246 tests, including
the active-step receipt checks and every new ledger proof. The
structural receipt still matches the census. Handoff is to
[11a-issues](11a-issues.md).
