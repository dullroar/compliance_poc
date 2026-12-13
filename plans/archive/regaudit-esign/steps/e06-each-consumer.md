---
id: e06-each-consumer
status: done
depends_on: [e05-missing-facts]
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
claimed_by: codex cli-default
claimed_at: "2026-12-13T03:40:36Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The evaluator decides the consumer rules for each consumer of the case

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F07, ESIGN-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`. The specification decides. Do not change it.
- `compliance_mcp/esign/` and `tests/test_esign_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `electronic_recipient_count`, `consumers` and `recipients` to `compliance_mcp/esign/pack/input.schema.json`, each with a description. A case with `consumers` and one of the single objects is not valid.
- In `compliance_mcp/esign/rules.py`, decide the consumer rules one time for each consumer and keep the worst outcome, as the specification says. A missing fact names its consumer, for example `consumers.1.consent.date`.
- With no recorded count, or fewer consumers than the count, ESIGN-CONSENT-AFFIRMATIVE gives `unable_to_determine` with the missing fact `electronic_recipient_count`. Add the count to the base case of the tests and to `tests/fixtures/regimes/esign.json`.
- Add `test_one_of_two_consumers_without_consent_fails`, `test_two_consumers_who_consented_pass`, `test_no_recipient_count_is_unable` and `test_fewer_consumers_than_the_count_is_unable`. Add the catalog field entries that these tests need.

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

## Resume notes

(none)
