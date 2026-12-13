---
id: s05-capital-exclusion
status: done
depends_on: [s04-scope-and-result]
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
claimed_at: "2026-12-12T22:11:57Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# HVCRE-EXCL-CAPITAL takes its limit from Appendix A and tests the basis of the value

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hvcre.md`, part "Known issues review", and `specs/regimes/issues/hvcre.md`: the deferred issues "HVCRE-EXCL-CAPITAL Appendix A limit", "HVCRE-EXCL-CAPITAL appraisal and evaluation rules". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- Add an authority with a quote of the pinned Appendix A to HVCRE-EXCL-CAPITAL. The case records the loan category, and the limit comes from the table, with the limit of the final phase for a loan that funds more than one phase.
- Add the supplied facts for the basis of the value (appraisal or evaluation) and for the permission of 12 CFR 614.4260(c), with `unable_to_determine` when they are not recorded.
- The record carries the loan category, the limit that the evaluator used and its source (HVCRE-F07). Remove the line about the supplied limit from "Out of scope".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- HVCRE-EXCL-CAPITAL states the outcome for a missing loan category, a ratio above the table limit, and a missing value basis.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec`
Result: both pass (11 requirements). Date: 2026-12-12.

## Resume notes

(none)
