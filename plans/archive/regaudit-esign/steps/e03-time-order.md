---
id: e03-time-order
status: done
depends_on: [e02-consumer-purpose]
touches:
  - compliance_mcp/esign/*
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
  - specs/regimes/issues/esign.md
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:24:35Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The evaluator gives a pass only for a recorded order of events

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F02, ESIGN-F03, ESIGN-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`. The specification decides. Do not change it.
- `compliance_mcp/esign/` and `tests/test_esign_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the order facts of the specification to `compliance_mcp/esign/pack/input.schema.json`.
- Change `_consent_affirmative`, `_access_demonstration`, `_change_statement` and `_change_demonstration`: the same date with no recorded order gives `unable_to_determine`, and a new confirmation before the change or before the revised statement gives `not_satisfied`.
- Change `test_satisfied` of ConsentTests (a consent on the record date). Add `test_confirmation_before_the_change_fails`, `test_confirmation_before_the_revised_statement_fails`, `test_same_day_consent_is_unable`, and a case for each of the probes P1b, P12 and P16.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export esign` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/esign.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py esign --current && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator`
- Result: both parts exit 0. The spec check prints `ok esign: 20 requirements`. The tests run 62 tests, all OK.
- Date: 2026-12-12
- Version: `EVALUATOR_VERSION` and the pack version are 0.1.3.
- Shared tests: none were run. A shared loan file with a consent on the date of the first record now gives `unable_to_determine` for that rule. The closing steps of plan `regaudit` repair the shared files.

## Resume notes

- The order facts are `time` on each electronic record and the order flags `consent.given_before_record`, `consent.confirmation_time`, `consent.confirmation_before_record`, `change.time`, `change.revised_statement.time`, `change.revised_statement.given_before_next_record`, `change.new_confirmation.time`, `after_change`, `after_revised_statement` and `before_next_record`.
- The spec leaves the names of the flags open ("an order flag"). I chose these names. I made no change to `specs/regimes/esign.md` or to the issue file.
- Not done, because no finding of this step names it: the (C)(i) authority of ESIGN-CHANGE-NEW-DEMONSTRATION in the spec and the catalog cite. A specification step owns the spec. The catalog needed no change for the tests to pass.
