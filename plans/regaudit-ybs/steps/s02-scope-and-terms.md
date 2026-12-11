---
id: s02-scope-and-terms
status: pending
depends_on: [s01-issues]
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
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

# The Scope states the result mapping, the meaning of the labels and what the review does not test

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ybs/goal.md` and `plans/regaudit-ybs/plan.md`.
- `plans/regaudit/reference/audits/ybs.md`: the findings YBS-F06, YBS-F07, YBS-F08, YBS-F10, YBS-F12, YBS-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3.
- Scope: state the mapping from the classification to the compliance result and what "Compliant" means (YBS-F07); that "Not Eligible" means "in none of the three categories" and is not eligibility to borrow (YBS-F10); the default of the requested subjects (YBS-F15).
- Scope: the review does not test program credit or the territory, a classification is not a finding on the program duties, and the demonstration values differ from FCA guidance that is not pinned (YBS-F12).
- YBS-PERSON-*-PRODUCER: the fact means "a farmer, a rancher, or a producer or harvester of aquatic products", and the outcome lines use these words in place of "agricultural producer" (YBS-F06).
- YBS-PERSON-SMALL-SALES: put the effective dates of its threshold record in the `cite` of each of the two authorities, so that a reader can tell which limit applies (YBS-F08).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The values, operators and dates of `thresholds.yaml` (owner question of YBS-F01).
- A file outside `touches`. The gate command.

## Done when

- The Scope holds each of the points, and each `cite` of YBS-PERSON-SMALL-SALES names the dates of its record.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
