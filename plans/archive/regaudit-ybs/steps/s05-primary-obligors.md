---
id: s05-primary-obligors
status: done
depends_on: [s04-entity-rules]
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
  - compliance_mcp/ybs/pack/entity_policy.yaml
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
claimed_at: "2026-12-12T18:52:42Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The record classifies the loan from its primary obligors, and each "Review Required" has a rule ID

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F07, YBS-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ybs.md`, part "Known issues review", and `specs/regimes/issues/ybs.md`: the deferred issues "YBS different results for requested subjects". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.
- The pinned FAQ page in `compliance_mcp/ybs/pack/sources/`: questions 1, 3 and 7.

## Change

- Scope: the record gives the classification of the loan from its primary obligors. The new fact `primary_obligor_ids` lists the subjects who signed the note as primary obligors. It replaces `determination_subject_ids` and has no default (YBS-F15). A guarantor is not a primary obligor.
- New requirement YBS-CASE-*-OBLIGORS, basis `institution_policy`, mark P, one rule for each category, with quotes of FAQ questions 1, 3 and 7. `unable_to_determine` when `primary_obligor_ids` is not recorded. `not_eligible` when a primary obligor is an entity recorded as not closely held.
- Young and Beginning: `eligible` when one primary obligor or more is eligible for the category; else `review_required` when one needs review; else `unable_to_determine` when one is not determined; else `not_eligible`.
- Small: the sum of `annual_gross_cash_farm_income` of all primary obligors against the limit. `not_eligible`: the recorded sum is at or above the limit, or no primary obligor is a farmer. Else `review_required`: an entity needs review. Else `unable_to_determine`: an income is not recorded. Else `eligible`.
- The classification of the record comes from the three outcomes of YBS-CASE-*-OBLIGORS, by the rules that the Scope gives for a subject. Add a policy key for this rule to `entity_policy.yaml` and update its sha256 in `pack/manifest.yaml`.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): `input.schema.json`: `primary_obligor_ids` replaces `determination_subject_ids`. `rules.py` `evaluate_ybs`: add the rules YBS-CASE-*-OBLIGORS and take the classification of the record from them. An unknown ID is a validation error. Add the catalog entries.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Rename the field in each fixture and in `sample_ybs_case.json`. Give a list to each fixture that has none. A list that is not recorded gives "Unable To Determine", never a category.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Add the fixtures `joint-borrowers-one-young` (the loan is Young), `joint-borrowers-combined-income` (each income under the limit, the sum is not: not Small), `guarantor-not-counted` and `primary-obligors-not-recorded`.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Add a test that each record with the result "Potential Issue" has one finding or more (probes P4, P8, P12).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.
- This step changes a policy file of the pack that is also a pinned source of the specification and that the evaluator reads. The quotes of the specification must be in the new file, and the evaluator tests must pass with it. So this step changes the specification first, then the policy file, then the evaluator, the input schema, the catalog entries, the fixtures and the tests, in that order. The specification still leads: the code follows it, never the reverse.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- The prompt. A later step changes it.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- A record "Review Required" always has a requirement that gives it, and the Scope does not name requested subjects.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec && python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator`. Result: each command passed; 41 tests ran, all OK. Date: 2026-12-12.

Shared tests that the rename `determination_subject_ids` to `primary_obligor_ids` can break (not in `touches`): `tests/test_examiner_finding.py`, `tests/test_loan_officer_sheet.py`, `tests/test_openai_backend.py`. The closing steps of plan `regaudit` repair them.

The fixture `joint-borrowers-different-results` (expected "Review Required") is now `joint-borrowers-one-young` (expected "Young"). The issue entry names the old result as the defect.

## Resume notes

- The shared function `findings` in `compliance_common/templates/examiner.py` reads the rule results of the subjects only. The rules YBS-CASE-*-OBLIGORS are in the top-level `rule_results`, so no examiner line shows them (for example "primary_obligor_ids not recorded"). A "Potential Issue" record still always has a subject rule with `review_required`, and a test asserts it. A shared-code step must make the examiner read the case rules.
