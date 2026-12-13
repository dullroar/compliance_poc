---
id: e06-agricultural
status: done
depends_on: [e05-preapproval]
touches:
  - compliance_mcp/hmda/*
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
  - specs/regimes/issues/hmda.md
  - compliance_common/templates/catalog/hmda.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:23:43Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Either prong of the agricultural-purpose exclusion excludes the loan, and a fiduciary application needs review

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F05, HMDA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`. The specification decides. Do not change it.
- `compliance_mcp/hmda/` and `tests/test_hmda_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the property prong fact (for example `dwelling_on_agricultural_property`, values `yes`, `no`, `undetermined`) to `input.schema.json`, with a `description`, and give `agricultural_purpose` a `description` of the use of the funds.
- `rules.py` (lines 107-117): either prong excludes; a prong not recorded gives `unable_to_determine`. Add the catalog field entry of the new fact with route `refer`.
- Add `test_a_dwelling_on_agricultural_property_is_excluded` and one test for each prong not recorded.
- `rules.py` (lines 30-35 and 95-96): with `fiduciary_capacity` true and an action other than `originated` or `purchased`, HMDA-EXCL-FIDUCIARY-CAPACITY gives `review_required`, and the result is as the specification states (Potentially Covered). A flag that is not recorded stays as now: the rule does not run.
- Give `exclusions.fiduciary_capacity` of `input.schema.json` a `description` (the institution acts as a fiduciary, for example as a trustee). The fiduciary case of the test at lines 81-82 expects Potentially Covered, `review_required` and Potential Issue; add the actions `withdrawn`, `incomplete` and `approved_not_accepted`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hmda` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hmda.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda --current && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`. Result: both pass (70 tests OK). Date: 2026-12-12.

## Resume notes

(none)
