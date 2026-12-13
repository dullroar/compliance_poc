---
id: s05-prohibitions
status: done
depends_on: [s04-incomplete-start-date]
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:48:20Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The inquiry, signature and age rules fail only on a recorded fact

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F02, ECOA-F07, ECOA-F08, ECOA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-SPOUSE-SIGNATURE state law flag", "ECOA-SPOUSE-SIGNATURE additional party". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- ECOA-MARITAL-INQUIRY gives `not_satisfied` only when `community_property` is recorded false; not recorded gives `unable_to_determine`. Remove the sentence that reads it as "no". Define `asked` as asked in the credit decision process (ECOA-F18).
- Keep the test of the three terms for each permitted inquiry, also for individual unsecured credit in a community property state. Add the quote of 1002.2(u) as an authority, and say that this case rests on that definition and is the more restrictive reading (question 5).
- ECOA-SPOUSE-SIGNATURE gets a fact that joint intent is shown other than by a joint financial statement (1002.7(d)(1), second sentence). `joint_applicant` true with that fact not recorded gives `unable_to_determine`. Add the quote of 1002.2(e).
- ECOA-SPOUSE-SIGNATURE gets facts that the credit is secured and the spouse signed only the instrument of 1002.7(d)(4), and whether the creditor required the spouse as the additional party (1002.7(d)(5)). Each not recorded gives `unable_to_determine`.
- ECOA-AGE-PUBLIC-ASSISTANCE permits the use "capacity to contract" (proviso of 1002.6(b)(2)(i)). Add the quotes of 1002.2(o) and 1002.2(p)(1), and state that `credit_scoring_non_negative` asserts that the system qualifies.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each new fact has a name and an outcome for recorded true, recorded false and not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec`. Result: both parts exit 0 (run as two commands). Date: 2026-12-12.

## Resume notes

(none)
