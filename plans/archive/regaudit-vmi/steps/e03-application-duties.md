---
id: e03-application-duties
status: done
depends_on: [e02-coverage-exceptions]
touches:
  - compliance_mcp/vmi/*
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi.json
  - specs/regimes/issues/vmi.md
  - compliance_common/templates/catalog/vmi.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:25:30Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The evaluator tests the written application and the first co-applicant

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F04. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/vmi.md`, part "Known issues review", and `specs/regimes/issues/vmi.md`: the deferred issues "VMI co-applicants". The audit says that each one gives a wrong answer now.
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`. The specification decides. Do not change it.
- `compliance_mcp/vmi/` and `tests/test_vmi_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the facts `written_application` and `co_applicant_present` to `input.schema.json`, the rule VMI-WRITTEN-APPLICATION to `rules.py`, and the co-applicant outcome. Add the tests (probe P19) and the catalog entries.
- Write under "Resume notes" the new facts that `vmi_case` of `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json` need. The parent plan changes those files.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export vmi` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/vmi.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

Gate: `python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator`. Result: both pass (37 tests). Date: 2026-12-12.

EVALUATOR_VERSION and pack version are now 0.5.0.

New facts for the parent plan (`vmi_case` of `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`):
- `written_application`: boolean. Required when collection is required. Without it, VMI-WRITTEN-APPLICATION gives `unable_to_determine` and the record is a potential issue. Set it to true in the sample loan; set it to false in the every-regime-fails loan.
- `co_applicant_present`: boolean. True gives VMI-CO-APPLICANT `unable_to_determine` (the schema holds no co-applicant items yet). Set it to false in the sample loan.

Shared tests may fail on the new `unable_to_determine` result until the closing steps of plan `regaudit` repair the loan files.

The specification was not changed. No issue entry was needed.
