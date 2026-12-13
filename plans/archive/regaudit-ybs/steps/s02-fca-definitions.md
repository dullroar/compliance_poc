---
id: s02-fca-definitions
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
  - compliance_mcp/ybs/pack/thresholds.yaml
  - compliance_mcp/ybs/*
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs.json
  - compliance_common/templates/catalog/ybs.yaml
  - tests/fixtures/ybs/scenarios.json
  - tests/fixtures/ybs/representative_loan_cases.json
  - sample_ybs_case.json
lane: none
gate: python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec && python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T18:44:27Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The person rules use the FCA definitions and the date the loan is originally made

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F01, YBS-F02, YBS-F03, YBS-F04, YBS-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.
- The pinned FAQ page in `compliance_mcp/ybs/pack/sources/`: questions 6, 8 and 10.

## Change

- Raise `revision` to 3. `thresholds.yaml`: replace the two records with one record `ybs-fca-2024`, effective from 2024-01-01 with no end: `young_age_limit: 35`, `young_operator: lte`, `beginning_years_limit: 10`, `beginning_operator: lte`, `small_farmer_income_limit: 350000`, `small_operator: lt`. Update its sha256 in `pack/manifest.yaml`.
- `authority_note` and `authority_reference` of the file name FCA Bookletter BL-040 (revised 2023-12-29) as the policy that the institution adopts. YBS-PERSON-YOUNG-DOB, YBS-PERSON-YOUNG-AGE and YBS-PERSON-BEGINNING-EXPERIENCE get the mark P and quote the new values.
- YBS-PERSON-SMALL-SALES becomes YBS-PERSON-SMALL-INCOME, mark P, one authority (YBS-F08). It compares the fact `annual_gross_cash_farm_income`: the normal annual total of crop and livestock sales, government payments, receipts from custom work, and other farm-related income (BL-040, footnote 2).
- Scope: the measurement date is the new fact `loan_origination_date` of the case, with the meaning of FAQ question 10. The age and `years_farming` are as of that date. The threshold record is the one effective on that date. Remove "No FCA guidance is pinned".
- `loan_origination_date` not recorded: YOUNG-DOB, BEGINNING-EXPERIENCE and SMALL-INCOME give `unable_to_determine`, never a pass. A date before 2024-01-01 has no record: "Unable To Determine". Add an authority of the FAQ source to BEGINNING-EXPERIENCE (question 6) and SMALL-INCOME (question 8).
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): `input.schema.json`: `annual_gross_cash_farm_income` (with a description) replaces `annual_gross_ag_sales`. `rules.py` `_person_categories`: the rule YBS-PERSON-SMALL-INCOME reads this fact and `small_farmer_income_limit`. Add its catalog entry and remove the entry of YBS-PERSON-SMALL-SALES.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Rename the fact in each fixture and in `sample_ybs_case.json`. `young-at-2026-boundary` now expects `eligible` (probe P1). Replace `small-at-2026-boundary`, `2025-threshold-before-transition` and `2026-threshold-after-transition` with cases at 349999 (eligible) and 350000 (not eligible).
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Add the tests: age 35 and 364 days is Young, the 36th birthday is not; 10 years is Beginning, 10.5 years is not; 300000 in 2025 is Small (probe P2b), 375000 in 2026 is not (probe P2d).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- This step changes a policy file of the pack that is also a pinned source of the specification and that the evaluator reads. The quotes of the specification must be in the new file, and the evaluator tests must pass with it. So this step changes the specification first, then the policy file, then the evaluator, the input schema, the catalog entries, the fixtures and the tests, in that order. The specification still leads: the code follows it, never the reverse.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- The prompt. A later step changes it.
- A requirement that no finding of this step names.
- YBS-PERSON-*-PRODUCER and the entity requirements. Later steps change them.
- The date that the age uses. The step `origination-date` changes it.
- A file outside `touches`. The gate command.

## Done when

- Each person requirement other than YBS-PERSON-*-PRODUCER has the mark P and a quote of the record `ybs-fca-2024`.
- The Scope names `loan_origination_date` and the outcome when it is not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-12, worker: the gate passed. Gate: `python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec && python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator`. Result: each part ok, 25 tests ok.
- Open for the closing step `z01-join` of plan `regaudit`: shared tests outside `touches` (`tests/test_examiner_finding.py`, `tests/test_loan_officer_sheet.py`, `tests/test_openai_backend.py`, `tests/test_agent_runner.py`) and `sample_loan.json`, `tests/fixtures/loan_every_regime_fails.json`, `docs/traceability.md` still use `annual_gross_ag_sales`. The input schema now rejects that fact. `tests/fixtures/regimes/ybs.json` does not exist, so it is unchanged.
- The evaluator now reads `loan_origination_date` for the age, the years of farming and the threshold record (the specification of this step requires it). Step `e01-origination-date` can check the remaining details.

## Resume notes

- 2026-12-12, orchestrator: the first run of this step blocked after three attempts, because the old step could not change the evaluator. This step now holds the evaluator work too (see "Rules of this kind of step").
- The specification work of the first run is saved at the tag `keep/regaudit-ybs-s02-partial` (revision 3 of `specs/regimes/ybs.md`, the issue entries, the record `ybs-fca-2024` in `thresholds.yaml`, the sha256 in `manifest.yaml`; `check_regime_spec.py ybs` passed). Start from it: `git checkout keep/regaudit-ybs-s02-partial -- specs/regimes/ybs.md specs/regimes/issues/ybs.md compliance_mcp/ybs/pack/thresholds.yaml compliance_mcp/ybs/pack/manifest.yaml`. Read it again against this step before you continue. Do not take the step file from the tag.
