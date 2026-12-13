---
id: e07-prohibited-basis-use
status: done
depends_on: [e06-notice-content]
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
claimed_at: "2026-12-12T21:04:54Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The evaluator has the rule for 12 CFR 1002.6(b)(9), and silence on the use is never a pass

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`. The specification decides. Do not change it.
- `compliance_mcp/ecoa/` and `tests/test_ecoa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the object `prohibited_basis_use` with the booleans `considered` and `permitted_by_law` to `pack/input.schema.json`. Add the rule ECOA-PROHIBITED-BASIS-USE to `rules.py` after ECOA-AGE-PUBLIC-ASSISTANCE, with the outcomes of the specification.
- Add the catalog rule entry and the two field entries. Each fact is about what the institution did, so its route is not a request to the customer.
- Add one test for each outcome, and one test in which only this rule is `not_satisfied` (expected - Non-Compliant). A case with no `prohibited_basis_use` gives `unable_to_determine`, never `satisfied`.
- Each existing test and each case of `tests/fixtures/regimes/ecoa.json` that expects Compliant gets `considered` false. The issue entry of question 6 is the reason for this change of the test inputs; do not change an expected outcome for it.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ecoa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/ecoa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- A case that records a use with no law that permits it gives Non-Compliant, and a case that does not record the fact gives Potential Issue.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`
Result: passed (spec check ok, 53 tests OK). Date: 2026-12-12.
Note: `tests/fixtures/regimes/ecoa.json` does not exist, so no change was made there.

## Resume notes

(none)
