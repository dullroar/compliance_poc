---
id: e09-shared-fact-rules
status: done
depends_on: [e08-regz-esign-rules]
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
claimed_at: "2026-12-13T06:32:20Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The community property state, the escrow account, the natural person, the open days and the lender kind are compared

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.
- `specs/regimes/auditor.md`, the requirements `AUD-MARITAL`, `AUD-ESCROW`, `AUD-NATURAL-PERSON`, `AUD-OPEN-DAYS` and `AUD-LENDER-KIND`, and the table of related facts and the table of lender classes of `compliance_mcp/auditor/pack/audit-policy.yaml`.
- The fact names: the schema of `ecoa`, `vmi`, `respa`, `fzd`, `hpml`, `atr`, `mla`, `trid`, `brr`, `elig`, `llim`, `terr` and `cev`. Read them only.
- If a schema does not hold a fact that the specification names, do not make up a name: leave that comparison out, and record it in the issue file and under "Resume notes".

## Change

- Add the five rules to `rules.py`. Read the field paths and the lender classes from `pack/audit-policy.yaml`. A `lender_kind` value that the table does not hold is a value that is not recorded.
- Make `adapter.py` and `pack/input.schema.json` pass each fact that the five rules read. Plan `regaudit` made the audit input hold only what a rule reads.
- A rule with fewer than two recorded values gives no rule result and one entry in the list of checks that did not run. `AUD-ESCROW` gives no result and no entry when the RESPA fact is true and no other case records an escrow.
- Add one test for each outcome of each rule, and a catalog entry for each rule.
- Add a test that runs the ten rules on related facts on `sample_loan.json` and expects no `not_satisfied`. If a rule gives one, do not change the loan file: assert the true result, and name the two facts under "Record" for step `z01-join` of plan `regaudit`.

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

- The suite passes, and a test holds each field path of the table of related facts against the schema of its regime.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor --current && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`
Result: pass (`ok auditor: 30 requirements`; 144 tests, OK). Date: 2026-12-12.
Sample loan: the ten rules on related facts give no `not_satisfied` on `sample_loan.json`, so nothing is named for step `z01-join`.

## Resume notes

- Open point: the HPML schema has no `creditor_closed_dates`. `AUD-OPEN-DAYS` compares the closed dates only when both cases record them. Recorded in the issue file.
- `tests/fixtures/regimes/auditor.json` does not exist and no change needed it.
