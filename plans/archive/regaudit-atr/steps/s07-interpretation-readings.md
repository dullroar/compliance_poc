---
id: s07-interpretation-readings
status: done
depends_on: [s06-annual-amounts]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:40:39Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The refinancing exemption and the prepayment offer duties follow the official interpretation

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Refinancing of a non-standard mortgage", "Prepayment penalty offers through a broker or an originator". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- ATR-APPLIES-REFINANCE gets the outcome `does_not_apply` - each condition is met and the new payment is at least 10 percent lower than the old payment. A smaller reduction keeps `review_required`. Add an authority with the quote of comment 43(d)(2)(ii)-1 and the quote of 1026.43(d)(3).
- In "How the requirements work together", with this `does_not_apply` the requirements that only paragraph (c) requires do not run; the five income and debt requirements run only when the designation is not `none`; the ATR-QM-* and ATR-PREPAY-* requirements run; the classification stays `Covered`.
- Add ATR-PREPAY-BROKER (1026.43(g)(4)(i) and (ii), 1026.36(a)(2), comment 43(g)(4)-1) with the facts `prepayment_penalty.offered_through_mortgage_broker`, `broker_given_alternative` and `broker_agreement_to_present_alternative`. No penalty or no broker gives `does_not_apply`. A recorded false of the last two gives `not_satisfied`.
- Add ATR-PREPAY-ORIGINATOR (1026.43(g)(5), 1026.36(a)(1), comment 43(g)(5)-1) with the facts `prepayment_penalty.table_funded_for_assignee` and `assignee_alternative_presented`. No penalty or a loan that is not table-funded gives `does_not_apply`. A recorded false of the second fact gives `not_satisfied`.
- In both new requirements, a fact that is not recorded gives `unable_to_determine`, never a pass, and a failed condition with no consummation date gives `review_required` (1026.43(g)(6)). Define each fact in the words of the quoted text.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The result mapping for a claimed refinance exemption with `review_required` that step `applicability-and-results` wrote.
- A file outside `touches`. The gate command.

## Done when

- The specification states an outcome for a refinance claim with a reduction of 10 percent, of less than 10 percent and of zero.
- Each new requirement has the mark V and quotes of pinned text only.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`. Result: `ok atr: 31 requirements` and `ok atr: 31 requirements traced (stage spec)`. Date: 2026-12-12.

Step s04 had already added the outcome `does_not_apply` and the two authorities of `ATR-APPLIES-REFINANCE`. This step added the explicit 10 percent, under 10 percent and zero outcomes, the run rule for the five income and debt requirements, `ATR-PREPAY-BROKER` and `ATR-PREPAY-ORIGINATOR`, and the issue entries. Comment 25(c)(3)-2 is not pinned, so no requirement quotes it (see the issue file).

## Resume notes

(none)
