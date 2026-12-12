---
id: s04-entity-rules
status: pending
depends_on: [s03-scope-and-terms]
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
  - compliance_mcp/ybs/pack/entity_policy.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The entity rules follow FCA FAQ question 4, and an entity with a fact that is not recorded is never compliance

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ybs/goal.md` and `plans/regaudit-ybs/plan.md`.
- `plans/regaudit/reference/audits/ybs.md`: the findings YBS-F05, YBS-F10, YBS-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/ybs.md`, part "Known issues review", and `specs/regimes/issues/ybs.md`: the deferred issues "YBS entity kind not recorded", "YBS entity mixed outcomes". The audit says that each one gives a wrong answer now.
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

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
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

## Resume notes

(none)
