---
id: s02-waiver
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:12:37Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The counsel statement is required only for a paragraph (c) waiver, and the loan sale path and the designation are decided

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F01, BRR-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "BRR-WAIVER-PERMITTED when two paths are open", "Section 617.7015 is not pinned". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 4. BRR-WAIVER-FORM requires the counsel statement only when the waiver rests on 617.7010(c). When the record does not show which path applies, the outcome is `unable_to_determine`. Add the two paragraph (c) sentences on form as an authority.
- BRR-WAIVER-PERMITTED takes the loan sale conditions of 617.7015(c)(1)(ii) and (c)(2), and gives `not_satisfied` for a loan conditioned on the consent (617.7015(c)(4)). Write which outcome wins when two paths are open.
- Add the facts of 617.7015(b): the loan was designated for secondary market sale when it was made, the designation date, and the sale. For a made loan that is sold, or whose 180 days have not ended, each BRR-CRC rule is `does_not_apply`.
- The designation removes no other rule. Sections 4.13 and 4.13B of the Act (12 U.S.C. 2199 and 2201 - the disclosures and the decision notice) are not in the list of 617.7015(b)(1). Section 4.14 is 12 U.S.C. 2202, the CRC.
- A denied application has no loan made, so it keeps the CRC rules. A designation that is not recorded, or one with no recorded sale after the 180 days, removes no rule.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Probes P2 and P2b of BRR-F01 have a stated outcome, and each new outcome of 617.7015 quotes the pinned 617.7015.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec`
Result: both commands exit 0 ("ok brr: 25 requirements", "25 requirements traced (stage spec)"). Date: 2026-12-12.
Changed: `specs/regimes/brr.md` (revision 4) and `specs/regimes/issues/brr.md`. The manifest already pins 617.7015, so it has no change.
Not done here (outside `touches`): `compliance_mcp/brr/pack/authorities.yaml` export (`check_regime_spec.py --export brr`). A later step runs it. The evaluator still gives `review_required`, so tests of it can fail until the evaluator step.

## Resume notes

(none)
