---
id: s04-entity-rules
status: done
depends_on: [s03-scope-and-terms]
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
  - compliance_mcp/ybs/pack/entity_policy.yaml
  - compliance_mcp/ybs/*
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs.json
  - compliance_common/templates/catalog/ybs.yaml
  - tests/fixtures/ybs/scenarios.json
  - tests/fixtures/ybs/representative_loan_cases.json
  - sample_ybs_case.json
lane: none
gate: python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec && python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T18:49:25Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The entity rules follow FCA FAQ question 4, and an entity with a fact that is not recorded is never compliance

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F05, YBS-F10, YBS-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ybs.md`, part "Known issues review", and `specs/regimes/issues/ybs.md`: the deferred issues "YBS entity kind not recorded", "YBS entity mixed outcomes". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.
- The pinned FAQ page in `compliance_mcp/ybs/pack/sources/`: question 4.

## Change

- An entity with no recorded `entity_kind` gets `review_required` from YBS-ENTITY-*-ATTRIBUTION before the TRUST and SUCCESSION rules. Put the case in the order of the entity rules in the Scope and in the outcome lines.
- New requirement YBS-ENTITY-*-CLOSELY-HELD, mark P, with a quote of FAQ question 4. New fact `closely_held`: recorded false gives `not_eligible`, first in the order; not recorded gives `unable_to_determine`, after the review rules and before the derived categories.
- YBS-ENTITY-*-ATTRIBUTION, mark P, Young and Beginning: `eligible` when one attributed person or more with `material_ownership_interest: true` is eligible; else `unable_to_determine` when a person who is not determined, or whose interest is not recorded, can decide it; else `not_eligible`.
- Small for an entity: compare its own `annual_gross_cash_farm_income` with the limit of the threshold record; not recorded gives `unable_to_determine`. Remove the clause "an attributed person needs review" (YBS-F15). State that the institution records `closely_held` and `material_ownership_interest` by its own criteria.
- `entity_policy.yaml`: `entity_category_rule: one_owner_with_material_interest_qualifies`, keys for the closely-held rule and the entity income, `trust_handling` with "controlling person" (YBS-F10), `authority_note` names the FAQ. Update the sha256 in `pack/manifest.yaml`. Quote the new keys and the FAQ.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): `input.schema.json`: add `closely_held` to an entity and `material_ownership_interest` to an attribution, each a boolean or null with a description. `rules.py` `_entity_categories`: the order and the outcomes of the specification, with YBS-ENTITY-*-CLOSELY-HELD; no recorded `entity_kind` gives `review_required`.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Young and Beginning follow `entity_category_rule` of the policy file (probe P3 now gives Young and Beginning). Small compares the income of the entity (probe P10 now gives `not_eligible`). Add the catalog entries of the new rule and the new facts.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Add `entity_kind`, `closely_held` and `material_ownership_interest` to each entity of the fixtures and of `sample_ybs_case.json`. Change the expected result of `joint-operating-llc-renewal` and `ownership-control-divergence` only where the new rule gives another answer.
- Evaluator work of this step (it cannot wait for a later step: see the rules of this step): Add the tests `test_entity_kind_not_recorded_is_never_compliance`, `test_entity_not_closely_held_is_not_eligible`, `test_closely_held_not_recorded_is_never_compliance`, `test_one_owner_with_material_interest_decides_the_entity`, a case with the interest not recorded, and the tests of YBS-F16 for an attributed subject that is unknown or is an entity.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- This step changes a policy file of the pack that is also a pinned source of the specification and that the evaluator reads. The quotes of the specification must be in the new file, and the evaluator tests must pass with it. So this step changes the specification first, then the policy file, then the evaluator, the input schema, the catalog entries, the fixtures and the tests, in that order. The specification still leads: the code follows it, never the reverse.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- The prompt. A later step changes it.
- A requirement that no finding of this step names.
- The mark S and the outcomes of YBS-ENTITY-*-CONFLICT, YBS-ENTITY-*-TRUST and YBS-ENTITY-*-SUCCESSION. The FAQ does not hold them.
- A file outside `touches`. The gate command.

## Done when

- YBS-ENTITY-*-CLOSELY-HELD and YBS-ENTITY-*-ATTRIBUTION state the outcome of each case and quote FAQ question 4.
- The specification and the policy file use "controlling person" only.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec && python3 scripts/check_regime_spec.py ybs --current && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator`.
Result (2026-12-12): each command passed (10 requirements; 32 tests ok). `python3 scripts/check_context.py` also passed.
Notes: `authorities.yaml` was exported again from the specification. The test of the authorities of a non-producer now expects the two 12 CFR 613.3000 cites that step s03 added to the producer requirement. The shared tests of the catalog and the builders were not run.

## Resume notes

(none)
