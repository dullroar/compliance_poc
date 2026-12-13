---
id: s07-adverse-score-items
status: done
depends_on: [s06-affiliate-conditions]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:05:35Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# FCRA-ADVERSE-SCORE names each item of 15 U.S.C. 1681g(f)(1)(B) to (E)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`, part "Known issues review", and `specs/regimes/issues/fcra.md`: the deferred issues "Content of 15 U.S.C. 1681g(f)(1)". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- FCRA-ADVERSE-SCORE reads one recorded fact for each item - the range of possible scores (B), the key factors (C), the date on which the score was created (D), the name of the person that provided the score or the file (E). Keep one requirement ID.
- It also reads the number of key factors and whether the number of enquiries is a key factor. The maximum is 4, or 5 with the enquiries factor (1681g(f)(1)(C) and (f)(9)); the pack values `key_factors_maximum` and `key_factors_maximum_with_enquiries` hold the numbers.
- Add one authority with a quote of the pinned `15-usc-1681g.htm` for each of (f)(1)(B), (C), (D), (E) and (f)(9). An item that the case records as absent gives `not_satisfied`. An item that is not recorded gives `unable_to_determine`, never `satisfied`.
- Set the issue entry "Content of 15 U.S.C. 1681g(f)(1)" to applied. In "Section 609(g) disclosure", say that the pinned section holds 1681g(g) and that the content rule keeps its one fact; close the entry.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- FCRA-RBP-NOTICE-SCORE and its authorities of 12 CFR 1022.73.
- A file outside `touches`. The gate command.

## Done when

- FCRA-ADVERSE-SCORE has an authority for each of the four items and for the enquiries rule, and `scripts/check_regime_spec.py fcra` finds each quote.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`
Result: both checks pass (22 requirements; trace stage spec ok). Date: 2026-12-12.
Note: the manifest needed no change; the source `usc-15-1681g-2024` was already pinned. The specification and the schema may still say elsewhere that the pack does not pin 1681g; a later step changes that wording.

## Resume notes

(none)
