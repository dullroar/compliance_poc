---
id: e01-reclass-conditions
status: done
depends_on: [s06-facts-and-quotes]
touches:
  - compliance_mcp/hvcre/*
  - tests/test_hvcre_evaluator.py
  - tests/fixtures/regimes/hvcre.json
  - specs/regimes/issues/hvcre.md
  - compliance_common/templates/catalog/hvcre.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre --current && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:14:58Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A failed condition of a recorded reclassification gives the result of the specification and a finding

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`. The specification decides. Do not change it.
- `compliance_mcp/hvcre/` and `tests/test_hvcre_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the rule HVCRE-RECLASS-CONDITIONS in `_reclassification` and the final mapping of `compliance_mcp/hvcre/rules.py`. Its result names the condition that failed.
- Change the test at `tests/test_hvcre_evaluator.py:77-82` to assert the compliance result, and add a test for each of the four cases of the two conditions (probe P1 of the finding).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hvcre` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hvcre.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The probe P1 of HVCRE-F01 gives the classification HVCRE, a finding outcome and the result Non-Compliant.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre --current && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator`
Result: spec check ok (11 requirements); 32 tests ran, all OK. Date: 2026-12-12.
Changes: rule HVCRE-RECLASS-CONDITIONS added; EVALUATOR_VERSION and pack version are 0.3.0; authorities exported. No catalog entry was needed for the tests; step c01-catalog adds it.

## Resume notes

(none)
