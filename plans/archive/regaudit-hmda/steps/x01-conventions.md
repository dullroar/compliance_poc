---
id: x01-conventions
status: done
depends_on: [v01-verify]
touches:
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - compliance_common/templates/catalog/hmda.yaml
  - prompts/hmda.md
  - plans/archive/regaudit-hmda/records/prompt-body.md
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-conventions hmda && python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 scripts/trace_spec.py hmda && python3 scripts/check_wording.py hmda --marker && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator && python3 -m builders.build verify-prompts --domain hmda && python3 scripts/check_context.py
requirements: [R1, R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:15:21Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The specification states the suite conventions S-1 and S-3, and the evaluator follows them

Write for an agent with no chat history.

The orchestrator added this step on 2026-12-12, after this plan was done. The last specification step of this plan had the rules for S-1 and S-3 in its list "Rules of this kind of step", but the specification does not state them. These rules are part of the work. They are not optional.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/owner-decisions.md`: item 11 (suite convention S-1) and item 23 (suite convention S-3). Read item 25 if this regime is named there.
- `specs/regimes/hmda.md`: the Scope and the part that maps the rule outcomes to the classification, the status and the compliance result.
- `compliance_mcp/hmda/rules.py`: the code that gives the classification, the status and the compliance result.

## Change

- Specification, first. In the part of `specs/regimes/hmda.md` that maps the rule outcomes to the result (add the part "Compliance result and classification" if there is none), state the two conventions by name:
  - **S-1:** when a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is "Potential Issue" and the status is "Unable To Determine", not "Non-Compliant". A recorded failure is a violation only when the record shows that the duty exists. If the regime has no coverage rule, write one sentence that says that S-1 does not apply, and why.
  - **S-3:** when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is "Potential Issue", not "Non-Compliant". "Non-Compliant" needs one `not_satisfied` rule with the basis `regulatory`. If the regime has no requirement with the mark P or S, write one sentence that says that S-3 does not apply.
  - If the specification states another mapping now, change it, and add an entry to `specs/regimes/issues/hmda.md` that names the old mapping and the new one.
- Evaluator, second, only if the code does not follow the mapping. Make the result mapping of `rules.py` equal to the mapping of the specification. Add the tests that the code needs:
  - S-1, if it applies: one test with a recorded failure and coverage not determined (expected: "Potential Issue", status "Unable To Determine").
  - S-3, if it applies: one test in which only a rule with the basis `institution_policy` is `not_satisfied` (expected: "Potential Issue").
  - If the code already follows the mapping, add the tests that prove it, and change no code.
- Within one requirement, each authority has its own `cite` (the gate checks this). Do not change a quote.
- If a changed outcome changes a catalog entry, a rule message or the prompt, update them: `compliance_common/templates/catalog/hmda.yaml`, then build the prompt again with `python3 -m builders.build` as the step `a01-prompt` of this plan did, and update `plans/archive/regaudit-hmda/records/prompt-body.md`.
- Update the hashes, schemas and regression tests that the change affects (`YBS_CHANGE_CONTROL.md`). Keep the pack at the status `draft_engineering_review`.

## Rules of this kind of step

- The specification leads. Never change the specification to match the code.
- Absence of a fact is never compliance. A model never decides a result.
- Your only source of regulation text is the pinned files in `compliance_mcp/hmda/pack/sources/`. Do not quote from memory.

## Do not change

- An outcome that S-1 and S-3 do not touch.
- A shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files. Record what they need under "Resume notes".
- A file outside `touches`. The gate command.

## Done when

- `python3 plans/archive/regaudit/tools/plan_tool.py check-conventions hmda` passes.
- Each convention that applies has a test.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: each command of the gate ran alone and passed, and the evaluator tests passed (86 tests). Date: 2026-12-12.
The specification now has the part "Compliance result and classification". S-1 applies and the code already followed it, so the step added one test and no code change. S-3 does not apply: the regime has no requirement with the mark P or S.

## Resume notes

(none)
