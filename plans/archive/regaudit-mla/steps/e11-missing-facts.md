---
id: e11-missing-facts
status: done
depends_on: [e10-term-rules]
touches:
  - compliance_mcp/mla/*
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla.json
  - specs/regimes/issues/mla.md
  - compliance_common/templates/catalog/mla.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 scripts/trace_spec.py mla --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:49:54Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The record names the right missing fact, and the pack values cover the whole compliance period

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F10, MLA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`. The specification decides. Do not change it.
- `compliance_mcp/mla/` and `tests/test_mla_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- For a fact that two rules need, `rules.py` reports a rule-specific field name for the second rule, as for `borrowers.conclusive_status_determination` (MLA-F10 part 2). Add the catalog field entries.
- Set `effective_start` in `compliance_mcp/mla/pack/thresholds.yaml` to the date that the specification states, and add the test of probe P13.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export mla` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py mla --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/mla.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- A test in `SampleCaseTests` shows that each `unable_to_determine` paragraph names one missing fact.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 scripts/trace_spec.py mla --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator`. Result: all three parts pass (45 tests). Date: 2026-12-12.

## Resume notes

(none)
- MLA-F10 part 1 was already fixed: a recorded `purchase_credit_has_other_money` is not a missing fact.
- S-3 does not apply (no `institution_policy` rule). S-4: `thresholds.yaml` keeps `regulatory_values`; it was never `institution_policy`.
- The missing fact `pack_values_for_review_date` is now `pack_values_for_obligation_date`.
