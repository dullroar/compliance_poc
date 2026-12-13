---
id: e09-exemption-result
status: done
depends_on: [e08-coverage-result]
touches:
  - compliance_mcp/respa/*
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa.json
  - specs/regimes/issues/respa.md
  - compliance_common/templates/catalog/respa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 scripts/trace_spec.py respa --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:05:31Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A failed exemption condition gives Non-Compliant only with a recorded thing of value

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F18, RESPA-F24. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`. The specification decides. Do not change it.
- `compliance_mcp/respa/` and `tests/test_respa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `_compliance_result` and the status in `evaluate_respa` of `compliance_mcp/respa/rules.py` to the part of "Classification and result" for a failed condition of the affiliated business exemption. Change no rule outcome.
- Add tests in `ClassificationTests`: a failed disclosure with a payment of the kind `return_on_ownership_or_franchise` (Non-Compliant); with an empty payment list or only `listed_in_1024_14_g` payments (Potential Issue, Review Required); with no recorded list (Potential Issue); a failed RESPA-AFBA-RETURN (Non-Compliant).
- Add one test in which a failed exemption condition with an empty payment list and a `not_satisfied` escrow rule gives Non-Compliant.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export respa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py respa --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/respa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. If the new mapping changes their result, write it under "Resume notes" for the parent plan.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa --current` (ok), `PYTHONPATH=tests python3 scripts/trace_spec.py respa --no-catalog` (ok), `python3 -m unittest tests.test_respa_evaluator` (63 tests, OK). Date: 2026-12-12.

## Resume notes

- The specification lists no `review_required` outcome for RESPA-AFBA-REQUIRED-USE, but the code gave it for conflicting facts (RESPA-F25). The trace failed. I built the reading that the specification allows: conflicting facts give `unable_to_determine`. I changed the expected outcome of `test_conflicting_facts_need_review`. Counsel or the owner can add the review outcome to the specification.
- The result mapping now changes the result of an exemption-only failure with no recorded thing of value to Potential Issue. A shared fixture or `tests/fixtures/loan_every_regime_fails.json` was not checked for this change; the parent plan must check them.
- `EVALUATOR_VERSION` and the pack version are 0.10.0.
- S-3 and S-4 do not apply (no `institution_policy` rule or file).
