---
id: s03-entity-rules
status: pending
depends_on: [s02-scope-and-terms]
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

# An entity with no recorded kind is never compliance, and one person who does not qualify decides the entity

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ybs/goal.md` and `plans/regaudit-ybs/plan.md`.
- `plans/regaudit/reference/audits/ybs.md`: the findings YBS-F10, YBS-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/ybs.md`, part "Known issues review", and `specs/regimes/issues/ybs.md`: the deferred issues "YBS entity kind not recorded", "YBS entity mixed outcomes". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.

## Change

- An entity with no recorded `entity_kind` gets `review_required` from YBS-ENTITY-*-ATTRIBUTION before the TRUST and SUCCESSION rules. Put the case in the order of the entity rules in the Scope and in the outcome lines.
- YBS-ENTITY-*-ATTRIBUTION: `not_eligible` when one attributed person or more is `not_eligible`, whatever the other persons are; `unable_to_determine` only when none is `not_eligible`. Remove the clause "an attributed person needs review" (YBS-F15).
- Use one term for the trust role, "controlling person" (the role of the schema): change `trust_handling` in `entity_policy.yaml`, the quote and the text of YBS-ENTITY-*-TRUST, and the sha256 of the policy file in `pack/manifest.yaml` (YBS-F10).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The value `all_attributable_people_must_qualify` (owner question of YBS-F05).
- A file outside `touches`. The gate command.

## Done when

- The specification and the policy file use "controlling person" only, and YBS-ENTITY-*-ATTRIBUTION states the outcome of each case.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
