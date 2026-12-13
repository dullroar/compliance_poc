---
id: e08-disclosure-time
status: done
depends_on: [e07-account-access]
touches:
  - compliance_mcp/mla/*
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla.json
  - specs/regimes/issues/mla.md
  - compliance_common/templates/catalog/mla.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:43:56Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The evaluator tests the time of the oral information and reads a later time that Regulation Z permits

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F07, MLA-F13, MLA-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`. The specification decides. Do not change it.
- `compliance_mcp/mla/` and `tests/test_mla_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `disclosures.oral.date`, `time` and `given_at_obligation` to `compliance_mcp/mla/pack/input.schema.json`. Rename `given_at_closing` to `given_at_obligation` in the schema, `rules.py`, the tests, the regime fixture and the catalog.
- Add the test of probe G6 of MLA-F07 with an oral date after the obligation. An oral date that is not recorded is `unable_to_determine`.
- Add `disclosures.regulation_z_permits_later_time` (boolean). In MLA-DISCLOSURE-TIMING, an item given after the obligation is `review_required` when the fact is true, and `not_satisfied` when it is false or not recorded. Add a test row for each case and the catalog field entry.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export mla` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/mla.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator`
Result: both parts passed (spec check ok, 38 tests OK). Run as two commands, because one Bash call allows one simple command. Date: 2026-12-12.

## Resume notes

(none)
- The `--export mla` run wrote no change to the authorities file.
- Evaluator and pack version are now 0.1.8.
- Oral information in person is tested in MLA-DISCLOSURE-TIMING. A toll-free number has no time of its own: it is in time with the document that shows it.
