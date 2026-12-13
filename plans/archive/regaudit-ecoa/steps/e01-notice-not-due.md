---
id: e01-notice-not-due
status: done
depends_on: [s08-result-and-citations]
touches:
  - compliance_mcp/ecoa/*
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa.json
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:54:13Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A notice that is not due yet gives no failure

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F01, ECOA-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-NOTICE-TIMING counteroffer notice not sent". The audit says that each one gives a wrong answer now.
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`. The specification decides. Do not change it.
- `compliance_mcp/ecoa/` and `tests/test_ecoa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- In `compliance_mcp/ecoa/rules.py`, pass the deadline and the review date to `_content` and `_incompleteness_content`, and give `_deadline_rule` an outcome for a notice that is not sent while the period is open.
- Add `counteroffer.notice_sent` to `pack/input.schema.json` and use the not-sent logic of `_deadline_rule` for the counteroffer notice.
- Rename the pack key `counteroffer_response_days` to `counteroffer_notice_days` in `pack/thresholds.yaml` and in the code (ECOA-F10).
- Change `test_no_notice_at_all_on_a_denial`. Add tests for the probes P1, P1b, P1c, P1d and P21.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ecoa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/ecoa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The outcome of an approval with no notice. The step evaluator `approved-withdrawal` changes it.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`. Result: pass (35 tests OK). Date: 2026-12-12.

## Resume notes

- `tests/fixtures/regimes/ecoa.json` does not exist, so it is not changed.
- The catalog `ecoa.yaml` lines 9 and 131 ("response period passed") and the F10 messages in `rules.py` are not changed: the plan gives them to the later wording step.
- Evaluator version and pack version are now 0.2.1. The thresholds hash in `manifest.yaml` is updated.
