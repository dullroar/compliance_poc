---
id: e03-record-names
status: done
depends_on: [e02-lease]
touches:
  - compliance_mcp/terr/*
  - tests/test_terr_evaluator.py
  - tests/fixtures/regimes/terr.json
  - specs/regimes/issues/terr.md
  - compliance_common/templates/catalog/terr.yaml
lane: none
gate: python3 scripts/check_regime_spec.py terr --current && PYTHONPATH=tests python3 scripts/trace_spec.py terr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:39:51Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The record names the right institutions and the right reason

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F03, TERR-F05, TERR-F10, TERR-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/terr.md` and `specs/regimes/issues/terr.md`. The specification decides. Do not change it.
- `compliance_mcp/terr/` and `tests/test_terr_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- The summary names failing institutions only for a rule that applies. It names the institutions with an unrecorded or a planned notice or concurrence. A planned date has its own reason in `missing_facts`.
- A rule that does not apply because of the finding of the lender says so, and does not look the same as a rule that does not apply because of the location.
- Add the tests for the probes P2, P2b, P1c, P4 and P8, the boundary cases of TERR-F11, and a `partial` case in `tests/fixtures/regimes/terr.json`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export terr` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py terr --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/terr.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py terr --current && PYTHONPATH=tests python3 scripts/trace_spec.py terr --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator`.
Result: all three parts pass (80 tests, OK; 9 requirements traced). Date: 2026-12-12.

Changes: `EVALUATOR_VERSION` and pack version are 0.4.0. The summary names failures only for a rule that applies. It adds the lists of unrecorded and planned institutions and the finding of the lender. A planned date has its own reason in `missing_facts`. Unknown coverage with a recorded failure gives Potential Issue (S-1). S-3 and S-4 need no change: each rule has the basis `regulatory`, and the pack has no value file.

## Resume notes

(none)
