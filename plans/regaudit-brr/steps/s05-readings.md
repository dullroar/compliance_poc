---
id: s05-readings
status: pending
depends_on: [s04-rate-review]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Three readings for counsel get a safe outcome

Write for an agent with no chat history.

## Read first

- `plans/regaudit-brr/goal.md` and `plans/regaudit-brr/plan.md`.
- `plans/regaudit/reference/audits/brr.md`: the findings BRR-F06, BRR-F07, BRR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "BRR-EIR-TIMING for an existing borrower with no recorded event". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- BRR-EIR-STOCK-RISK gives `review_required` for an absent statement on a loan that requires no new purchase (BRR-F06).
- BRR-CRC-EVALUATION reads the new fact "agricultural real estate secures the loan or is offered as security". A refused request gives `review_required` when the fact is recorded as false (BRR-F07).
- Write the reading of the code into BRR-EIR-TIMING for an existing borrower with no recorded event, and the open question of BRR-F15 item 3.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The outcome `not_satisfied` of BRR-EIR-TIMING for a disclosure after closing to an existing borrower. Counsel decides it.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
