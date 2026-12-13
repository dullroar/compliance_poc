---
id: s05-readings
status: done
depends_on: [s04-rate-review]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:15:46Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The stock risk statement, the collateral evaluation and the last day for an existing borrower follow the decided readings

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F06, BRR-F07, BRR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "BRR-EIR-TIMING for an existing borrower with no recorded event". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- BRR-EIR-STOCK-RISK reads a new fact, "the borrower holds stock or participation certificates of the lender". `does_not_apply` needs no purchase for this loan and that fact recorded as false. Else an absent or incomplete statement is `not_satisfied`. With the fact not recorded it is `unable_to_determine`.
- Add 12 U.S.C. 2199(a)(5) as a second authority of BRR-EIR-STOCK-RISK. Say that 617.7130(a)(5) does not have the words "in connection with the loan" that (a)(3) has.
- BRR-CRC-EVALUATION covers any interest in property that secures the loan or is offered as security, except stock or participation certificates of the lender. Add the second sentence of 617.7310(d) and 12 U.S.C. 2202(d)(1) as authorities. A refused request stays `not_satisfied`. Add no fact.
- BRR-EIR-TIMING, existing borrower - the last day is the earlier of the closing date and the earliest event date. A disclosure after the closing is `not_satisfied` (probe P13). Add 12 U.S.C. 2199(a) as an authority ("not later than the time of the loan closing").
- Write the reading of the code for an existing borrower with no recorded event. When the loan closed and the closing date is not recorded, a disclosure on or before the event date gives `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Probes P7, P10 and P13 have a stated outcome in the specification, and each new authority quotes a pinned file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr` gave `ok brr: 25 requirements`. `python3 scripts/trace_spec.py brr --stage spec` gave `ok brr: 25 requirements traced (stage spec)`. Date: 2026-12-12. The shell denied the `PYTHONPATH=tests` prefix, so I ran the trace command without it.

## Resume notes

(none) The manifest needed no change: the three U.S.C. sources were already pinned. `scripts/check_context.py` reports a stale index `memory/AGENTS.md`. That file is outside `touches` and outside the gate.
