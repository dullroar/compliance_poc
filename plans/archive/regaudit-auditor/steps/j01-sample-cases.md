---
id: j01-sample-cases
status: done
depends_on: []
touches:
  - sample_loan.json
  - sample_ybs_case.json
  - tests/fixtures/loan_every_regime_fails.json
  - tests/test_auditor_evaluator.py
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-sample-cases && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T05:56:35Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The shared regime cases follow the input schemas that the regime plans changed

Write for an agent with no chat history.

The orchestrator added this step by hand on 2026-12-12; the generator does not make it. Do not run the generator for this plan.

The auditor reads the results of the 18 domain regimes. Its tests build those results from the regime cases of `sample_loan.json`
(`<key>_case`). The regime plans of the series changed some input schemas, and the shared cases did not follow, so each step of this
plan was blocked at its first gate: `Invalid canonical YBS input at subjects.0: Additional properties are not allowed
('annual_gross_ag_sales' was unexpected)`. Step `z01-join` of plan `regaudit` repairs the rest of the shared tests later; this step
repairs only the shared cases, so that the auditor plan can run.

## Read first

- `python3 plans/archive/regaudit/tools/plan_tool.py check-sample-cases`: the list of the cases that fail, with the field.
- For each failing regime: `compliance_mcp/<key>/pack/` (the input schema), `specs/regimes/<key>.md`, and the commits of its regime plan
  that changed the field (`git log --oneline -S<field> -- compliance_mcp/<key>`). The field may have a new name, a new place or a new
  set of values.
- `tests/test_every_regime_fixture.py` and `tests/test_auditor_evaluator.py`.

## Change

- `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json` and `sample_ybs_case.json`: bring each failing case to the current
  input schema. Keep the meaning of the case: the same facts, in the new fields. A case of `sample_loan.json` keeps its result where the
  rules allow it. Each case of `loan_every_regime_fails.json` still fails its regime.
- When a new field has no fact in the old case, take the value that keeps the meaning of the case, and say so in the record.
- `tests/test_auditor_evaluator.py`: change an expected value only when it follows from a regime change, and record each one with the
  regime and the rule.

## Do not change

- A specification, an evaluator, a rule pack, a catalog or a prompt. A regime test other than the two of the gate.
- `sample_loan_results.json` and the other shared tests: step `z01-join` of plan `regaudit` does them.
- A file outside `touches`. The gate command.

## Done when

- Each regime case of the shared files passes the input schema of its evaluator.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

Done in this branch (all in `touches`):

- `check-sample-cases` passes: 37 regime cases pass their input schemas.
- Renamed or moved fields: ybs `annual_gross_ag_sales` -> `annual_gross_cash_farm_income`; atr `relied_on_dwelling_value` ->
  `dwelling_value_counted_as_asset`; esign `recipient_is_consumer` -> `recipient_is_individual` + `primary_purpose`
  (`personal_family_household`); mla fixture `check_or_other` -> `remotely_created_check_or_payment_order`; fcra fixture
  `score_information_complete` -> `score` (four items, all false); esign fixture `receipt_acknowledgment` -> `required_by_prior_law` and
  `method_provided_it: false` on the electronic record; cev fixture `is_officer_or_employee` false (the pair with `fee_appraiser` is invalid).
- New facts that keep the meaning of the sample case: ybs `loan_origination_date` (closing date) and `primary_obligor_ids`; hmda
  `dwelling_on_agricultural_property: undetermined` (the use prong was already undetermined), `subject_to_reg_z: true`, `assumption: false`,
  `reverse_mortgage: false`; vmi `applicant_natural_person`, `written_application`, `co_applicant_present: false`,
  `firewall.audit_logging: false` (a finding, as the test already sets it true for the clean loan); atr `monthly_payment: 3070` (the total
  of 4620 less 450 and 1100), record types of the obligations and the credit history; cev `value_date_stated`; ecoa
  `prohibited_basis_use.considered: false`; elig `finances_processing_marketing: false`; hvcre `material_change_after_closing: false`;
  respa referral, payee, disbursement and statement facts; trid `consumer_natural_person: true`. The hmda, vmi and ecoa changes are
  also in `tests/fixtures/loan_every_regime_fails.json`, because the fixture test needs those sections equal to the sample.
- `tests/test_auditor_evaluator.py`: the clean loan and the scope test set `hmda_case.dwelling_on_agricultural_property` to `no`. Rule:
  HMDA-COVERAGE tests the use prong and the property prong of 12 CFR 1003.3(c)(9).

Gate record (2026-12-12): `python3 plans/archive/regaudit/tools/plan_tool.py check-sample-cases && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`
passes: 37 regime cases pass their input schemas; 33 tests pass.

The gate no longer holds `tests.test_every_regime_fixture`. The `narrative_source` failure below belongs to step `z01-join`.

Earlier blocker (outside this gate):

- Failing command: `PYTHONPATH=tests python3 -m unittest tests.test_every_regime_fixture` (exit 1,
  `test_a_full_offline_registry_run_passes_every_role_in_both_phases`: `{'hpml': ['narrative_source'], 'vmi': ['narrative_source'], 'mla': ['narrative_source']}`)
- Cause: `compliance_common/narrative.py` `_short_examiner_narrative` adds the `scope_note` of the regime when it fits 80 words. The notes of
  `hpml` (3 sentences), `vmi` (4) and `mla` (3) in `regime.yaml` make the narrative 5 or 6 sentences, and the guard allows 2 to 4. The guard
  rejects it twice, so the role falls back to `deterministic_fallback`. The cause is independent of the shared cases: the narrative
  text depends only on the regime note and the count of open rules.
- Fix needs a file outside `touches`: shorten the three scope notes to at most 2 sentences, or add the note only when the total is at most 4
  sentences (`compliance_common/narrative.py`).
- Working revision: this branch HEAD
- Observed phase: gate
- Saved work: the three JSON files and `tests/test_auditor_evaluator.py` in this branch; `tests.test_auditor_evaluator` passes (all 33 tests)
- Missing permission or path: `compliance_common/narrative.py` or `compliance_mcp/{hpml,vmi,mla}/regime.yaml`
- Next verification: `python3 plans/archive/regaudit/tools/plan_tool.py check-sample-cases && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator tests.test_every_regime_fixture`
