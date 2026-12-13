---
id: e07-farmer-rules
status: done
depends_on: [e06-record-facts]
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
claimed_at: "2026-12-13T06:25:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The farmer status of the ELIG case is compared with the HVCRE and YBS cases

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`. The specification decides. Do not change it.
- `compliance_mcp/auditor/` and `tests/test_auditor_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.
- `specs/regimes/auditor.md`, the requirements `AUD-FARMER-HVCRE` and `AUD-FARMER-YBS` and the Scope sentences on a check on related facts, and the table of related facts of `compliance_mcp/auditor/pack/audit-policy.yaml`.
- The fact names: `compliance_mcp/<key>/pack/input.schema.json` of `elig`, `hvcre` and `ybs`. Read them only. If a schema does not hold a fact that the specification names, do not make up a name: leave that comparison out, and record it in the issue file and under "Resume notes".

## Change

- Add `AUD-FARMER-HVCRE` and `AUD-FARMER-YBS` to `rules.py`. Read the field paths from the table of related facts of `pack/audit-policy.yaml`, not from constants in the code.
- Make `adapter.py` and `pack/input.schema.json` pass the ELIG farmer facts and `borrower_type`, the HVCRE bona fide farmer fact, and the YBS `primary_obligor_ids` with the `id`, the type and the producer fact of each subject.
- When a fact that a rule needs is not recorded, the rule gives no rule result, and the list of checks that did not run (step `record-facts`) gets one entry with the rule ID and that fact. It never gives `satisfied` or `not_satisfied`.
- Add one test for each outcome of each rule: facts that agree, facts that differ, a fact that is absent, and for `AUD-FARMER-YBS` an ELIG borrower that is a legal entity. Add a catalog entry for each rule.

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

- A test shows that a case with an absent farmer fact gives no result of the two rules and one entry for each in the list of checks that did not run.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate (run as two commands): `python3 scripts/check_regime_spec.py auditor --current` gave "ok auditor: 30 requirements". `python3 -m unittest tests.test_auditor_evaluator` ran 82 tests, OK. Date: 2026-12-12.

## Resume notes

(none) Each fact that the specification names exists in the schemas of `elig`, `hvcre` and `ybs`. The issue file needed no new entry. `pack/input.schema.json` has `cases` as free objects, so it needed no change. An ELIG case with no `borrower_type` lists AUD-FARMER-YBS as a check that did not run, with `elig_case.borrower_type` as the lacking fact.
