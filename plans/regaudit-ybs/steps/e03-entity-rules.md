---
id: e03-entity-rules
status: pending
depends_on: [e02-origination-date]
touches:
  - compliance_mcp/ybs/*
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs.json
  - specs/regimes/issues/ybs.md
  - compliance_common/templates/catalog/ybs.yaml
  - tests/fixtures/ybs/scenarios.json
  - tests/fixtures/ybs/representative_loan_cases.json
  - sample_ybs_case.json
lane: none
gate: python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The evaluator follows the entity rules of FCA FAQ question 4

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ybs/goal.md` and `plans/regaudit-ybs/plan.md`.
- `plans/regaudit/reference/audits/ybs.md`: the findings YBS-F05, YBS-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/ybs.md`, part "Known issues review", and `specs/regimes/issues/ybs.md`: the deferred issues "YBS entity kind not recorded", "YBS entity mixed outcomes". The audit says that each one gives a wrong answer now.
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`. The specification decides. Do not change it.
- `compliance_mcp/ybs/` and `tests/test_ybs_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `input.schema.json`: add `closely_held` to an entity and `material_ownership_interest` to an attribution, each a boolean or null with a description. `rules.py` `_entity_categories`: the order and the outcomes of the specification, with YBS-ENTITY-*-CLOSELY-HELD; no recorded `entity_kind` gives `review_required`.
- Young and Beginning follow `entity_category_rule` of the policy file (probe P3 now gives Young and Beginning). Small compares the income of the entity (probe P10 now gives `not_eligible`). Add the catalog entries of the new rule and the new facts.
- Add `entity_kind`, `closely_held` and `material_ownership_interest` to each entity of the fixtures and of `sample_ybs_case.json`. Change the expected result of `joint-operating-llc-renewal` and `ownership-control-divergence` only where the new rule gives another answer.
- Add the tests `test_entity_kind_not_recorded_is_never_compliance`, `test_entity_not_closely_held_is_not_eligible`, `test_closely_held_not_recorded_is_never_compliance`, `test_one_owner_with_material_interest_decides_the_entity`, a case with the interest not recorded, and the tests of YBS-F16 for an attributed subject that is unknown or is an entity.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ybs` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/ybs.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
