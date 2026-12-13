---
id: s03-decisions-and-conflicts
status: done
depends_on: [s02-waiver]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:13:51Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A notice duty starts with a decision, and facts in conflict are not a pass

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F02, BRR-F04, BRR-F09, BRR-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "A disclosure or notice recorded as not provided, with other facts", "BRR-CRC-DECISION with a notice dated before the decision", "BRR-CRC-RECORD when no decision date is recorded". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- BRR-CRC-DECISION, BRR-DECISION-NOTICE, BRR-DECISION-RECIPIENT and the three BRR-ADVERSE content rules give `not_satisfied` for "no notice" only when a decision is recorded. Else the outcome is `unable_to_determine` with `decision` as the missing fact.
- Add to "Order of the rules" that two recorded facts in conflict give `unable_to_determine` and name both. Apply it to the three cases of BRR-F04. A recorded refusal counts as a request.
- Make line 229 and the three BRR-ADVERSE content rules say what line 33 says (BRR-F09). Write the rules of the three issues, also the approved loan recorded as not closed (probe P9).
- In BRR-DECISION-RECIPIENT, remove "the designated applicant" and say that the rule does not tell the original from a copy (BRR-F10).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each probe of BRR-F02 (P5, P5b, P6) and BRR-F04 (P4, P16, P7c) has a stated outcome in the specification.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec`. Result: `ok brr: 25 requirements` and `ok brr: 25 requirements traced (stage spec)`. Date: 2026-12-12.

Outcomes stated in the specification: P5, P5b and P6 give `unable_to_determine` (no decision); P4, P16 give `unable_to_determine` (conflict); P7c gives `not_satisfied` (a refusal counts as a request).

## Resume notes

(none)
