---
id: e03-coverage-rules
status: done
depends_on: [e02-same-event]
touches:
  - compliance_mcp/auditor/*
  - tests/test_auditor_evaluator.py
  - tests/fixtures/regimes/auditor.json
  - specs/regimes/issues/auditor.md
  - compliance_common/templates/catalog/auditor.yaml
lane: none
gate: python3 scripts/check_regime_spec.py auditor --current && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:18:41Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The HPML flag and the coverage facts are compared

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F04, AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the new rules of the specification to `rules.py`, with the table of agreeing values from `pack/audit-policy.yaml`.
- Make `adapter.py` pass each case field that the new rules read, and the HPML, TRID and ATR classifications.
- Add one test for each outcome of each new rule, from the probes of AUD-F05, and a catalog entry for each new rule.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export auditor` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/auditor.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor --current && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`. Result: pass (30 requirements; 62 tests OK). Date: 2026-12-12.

## Resume notes

(none)

- The audit of a test reads two more repaired facts of the shared sample loan: the FCRA case lists one consumer and the HMDA test mutation sets no co-applicant, while the ECOA and BRR cases say two borrowers (`AUD-BORROWERS`). The test helpers change the loan that the audit reads only. Plan `regaudit` repairs the sample loan.
- The new rules use the final rule IDs of the specification (`AUD-DWELLING-SECURED`, `AUD-DWELLING-UNITS`, `AUD-COVERAGE-FLAGS-TRID`, `AUD-COVERAGE-FLAGS-ATR`). Step `e05-rule-ids` renames the older rules.
- `tests/fixtures/regimes/auditor.json` does not exist and no test needed it.
