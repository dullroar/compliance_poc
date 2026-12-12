---
id: e08-corrected-list
status: pending
depends_on: [e07-revised-estimates]
touches:
  - compliance_mcp/trid/*
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid.json
  - specs/regimes/issues/trid.md
  - compliance_common/templates/catalog/trid.yaml
lane: none
gate: python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 scripts/trace_spec.py trid --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Each corrected Closing Disclosure gets its own limit

Write for an agent with no chat history.

## Read first

- `plans/regaudit-trid/goal.md` and `plans/regaudit-trid/plan.md`.
- `plans/regaudit/reference/audits/trid.md`: the findings TRID-F08, TRID-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the list `corrected_closing_disclosures` to `input.schema.json`. Each entry has the delivery facts, the receipt facts of step evaluator `receipt-evidence` and the changes of (f)(2)(ii) that it corrects. Keep `revised_closing_disclosure` as a one-entry form.
- `_corrected_disclosure` in `rules.py`: one result per rule, the worst outcome first; the message names the entry.
- Tests: `test_two_corrected_disclosures_each_get_their_limit` (the two-correction file of comment 19(f)(2)(ii)-1.iii), and TRID-F16 item 5 (TRID-CD-REVISED-3DAY for a timeshare).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export trid` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py trid --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- A case with the old object `revised_closing_disclosure` gives the same outcome as before this step.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
