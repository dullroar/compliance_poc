---
id: e08-regz-esign-rules
status: done
depends_on: [e07-farmer-rules]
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
claimed_at: "2026-12-13T06:29:21Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The Regulation Z coverage statements and the consent to electronic delivery are compared

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.
- `specs/regimes/auditor.md`, the requirements `AUD-REGZ-COVERAGE`, `AUD-ESIGN-TRID` and `AUD-ESIGN-RESPA`, and the table of related facts of `compliance_mcp/auditor/pack/audit-policy.yaml` with its list of covered classifications.
- The fact names and the classifications: the schema and the specification of `mla`, `hmda`, `trid`, `atr`, `hpml`, `esign` and `respa`. Read them only.
- If a schema does not hold a fact that the specification names, do not make up a name: leave that comparison out, and record it in the issue file and under "Resume notes".

## Change

- Add the three rules to `rules.py`. Read the field paths and the covered classifications from `pack/audit-policy.yaml`. A classification that the list does not hold is no statement.
- Make `adapter.py` and `pack/input.schema.json` pass the MLA and HMDA facts, the delivery method and date of each TRID disclosure, the RESPA delivery and consent facts, `electronic_record_used`, and the consent and withdrawal of each E-Sign consumer, as one `consent` object or as the list `consumers`.
- A fact that is not recorded gives no rule result and one entry in the list of checks that did not run. A bad date in a consent or delivery fact counts as not recorded, and does not stop the audit.
- Add one test for each outcome of each rule, with: an MLA exempt fact true against `TRID Covered`, a consent dated after the electronic delivery, and a consent withdrawn before it. Add a catalog entry for each rule.
- Add tests with no result - no electronic delivery in the TRID case, and an absent E-Sign case with an electronic delivery.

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

- A test shows that a TRID case with no electronic delivery gives no result of `AUD-ESIGN-TRID` and no entry in the list of checks that did not run.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor --current && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`
Result: passed (30 requirements; 113 tests OK). Date: 2026-12-12.

## Resume notes

- The evaluator is 0.3.8 and the pack is 0.3.8.
- The specification is silent on an absent withdrawal fact. The code reads it as not recorded (no result). See the issue "Withdrawal not recorded in AUD-ESIGN-TRID".
- No schema had a missing fact. `tests/fixtures/regimes/auditor.json` needed no change.
