---
id: e07-remaining-tests
status: done
depends_on: [e06-rural-home]
touches:
  - compliance_mcp/elig/*
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig.json
  - specs/regimes/issues/elig.md
  - compliance_common/templates/catalog/elig.yaml
lane: none
gate: python3 scripts/check_regime_spec.py elig --current && PYTHONPATH=tests python3 scripts/trace_spec.py elig --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:42:28Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The pack labels are right and each boundary of the audit has a test

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F08, ELIG-F12, ELIG-F18, ELIG-F21, ELIG-F22. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`. The specification decides. Do not change it.
- `compliance_mcp/elig/` and `tests/test_elig_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `pack/thresholds.yaml` follows suite convention S-4: the source type `reference_data`, not `regulatory_values` as ELIG-F18 proposes. Schema descriptions: `owns_agricultural_land` names 619.9025 (ELIG-F08); "essentially other than farming" is separate from `full_time_farmer` (ELIG-F12).
- Conflicting path 4 facts give `unable_to_determine` (probe B5). The builder `service()` records `act_title` "I" with `lender_operates_under_section_1_7a` (ELIG-F21 item 2).
- Add the boundary and missing cases of ELIG-F22 (probes B1 to B4, `loan_proceeds_uses=["capital_structures"]`). Correct the docstring at `tests/test_elig_evaluator.py:406`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export elig` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py elig --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/elig.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The names and the meaning of `owns_agricultural_land` and `produces_agricultural_products` (12 CFR 613.3000(a)(1)): the regime `ybs` and the auditor read the same meaning.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig --current && PYTHONPATH=tests python3 scripts/trace_spec.py elig --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator`.
Result: each part passed (59 tests OK). Date: 2026-12-12.
Changes: thresholds `source_type: reference_data`; schema descriptions for `owns_agricultural_land` and `business_essentially_other_than_farming`; conflict of path 4 facts gives `unable_to_determine`; `service()` uses title I; tests for B1 to B5, S-1 and `capital_structures`; `EVALUATOR_VERSION` and pack version 0.1.7.
Shared tests: none named. Rule of S-3: the regime has no `institution_policy` rule, so no test was added.

## Resume notes

(none)
