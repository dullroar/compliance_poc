---
id: e02-hygiene
status: done
depends_on: [e01-origination-date]
touches:
  - compliance_mcp/ybs/*
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs.json
  - specs/regimes/issues/ybs.md
  - compliance_common/templates/catalog/ybs.yaml
  - tests/fixtures/ybs/scenarios.json
lane: none
gate: python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T18:55:26Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The evaluator rejects bad input, reports each missing fact once and its tests cover each boundary

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F07, YBS-F13, YBS-F15, YBS-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`. The specification decides. Do not change it.
- `compliance_mcp/ybs/` and `tests/test_ybs_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `rules.py`: a duplicate subject ID is a validation error; a date of birth that gives no age is not in `facts_used`; an unknown attributed subject adds its missing fact once (YBS-F15, probes P9, P6, P14).
- Assert `compliance_result` in `tests/test_ybs_evaluator.py` for each kind of classification (YBS-F07). Add the missing tests of YBS-F16: conflicting date of birth and producer status, a 29 February date of birth, and the rule IDs of one fixture of each rule family.
- Delete `compliance_mcp/ybs/pack/sources/12-cfr-614-4165-extract.md`, and correct `effective_date` of `pack/manifest.yaml` with a comment that says what the field means (YBS-F13).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ybs` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- This is the last evaluator step. Run `PYTHONPATH=tests python3 scripts/trace_spec.py ybs --no-catalog`. Each line that it prints is also work of this step: a requirement with no rule, a rule with no requirement, an outcome with no test.
- Suite convention S-1: make the result mapping of the evaluator equal to the mapping that the specification states, and add one test for a recorded failure with coverage not determined (expected: Potential Issue, status Unable To Determine).
- Suite convention S-3: if the regime has a rule with the basis `institution_policy`, add one test in which only such a rule is `not_satisfied` (expected: Potential Issue).
- Suite convention S-4: a pack value file that holds only numbers that the regulation prints has the source type `reference_data` in the manifest, not `institution_policy`, and its citation names the paragraphs. A value that the institution chooses keeps `institution_policy`. If the regime has no such file, change nothing.

## Do not change

- `specs/regimes/ybs.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- `test_rule_pack_sources_and_contracts_validate` passes and the sources folder holds only pinned files.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --no-catalog && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator`. Result: all three parts pass (50 tests). Date: 2026-12-12.

## Resume notes

- A duplicate subject ID is now a validation error. A date of birth that gives no age leaves `facts_used`. An unknown attributed subject adds its missing fact once. `EVALUATOR_VERSION` is 0.5.0 and the pack version is 0.4.0.
- `effective_date` of the manifest is now 2026-12-07 (issue date of the pinned eCFR text), with a comment. The stale extract is deleted.
- Convention S-1 and S-3: not applied. The YBS specification has no coverage rule, no duty and no `not_satisfied` outcome. The outcomes are `eligible`, `not_eligible`, `unable_to_determine` and `review_required`. The specification maps "Unable To Determine" to itself (code and test agree). A change needs a decision in the issue file.
- Convention S-4: not applied. `thresholds.yaml` holds FCA guidance limits, not numbers that the regulation prints. No change.
- Tests of the sample file `tests/test_agent_runner.py` hold "ybs 0.3.0"; they are shared tests and out of scope. Plan `regaudit` repairs them if they fail.
