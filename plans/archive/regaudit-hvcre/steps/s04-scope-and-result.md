---
id: s04-scope-and-result
status: done
depends_on: [s03-exposure-date]
touches:
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_mcp/hvcre/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:10:55Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The exclusions decide an unknown definition, and each classification has a stated compliance result

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F02, HVCRE-F03, HVCRE-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- In "Scope", state that the exclusions are decided when HVCRE-DEFINITION is `applies` or `unable_to_determine`. An exclusion that applies gives Non-HVCRE. Without one, an unknown definition stays Unable To Determine.
- In "Scope", state the mapping of each classification to the compliance result, as question 2 of `plan.md` gives it, with one sentence that says what the result means for a definition.
- `does_not_apply` of HVCRE-IMPLEMENTATION gives Not Applicable, as for HVCRE-EFFECTIVE. When a date rule is `unable_to_determine`, the other rules are decided, and a facility that none of them makes Non-HVCRE is not classified more favorably than Potential HVCRE.
- State that a fact with the value `null` is a fact that is not recorded, for numbers as for booleans (HVCRE-F17).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each classification in "Scope" has one compliance result, and the path with a reclassification that is not decided agrees with the path without one.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec`. Result: both checks print ok (11 requirements). Date: 2026-12-12.

## Resume notes

(none)
