---
id: s05-payment-and-penalties
status: done
depends_on: [s04-applicability-and-results]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:37:47Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The payment rule, the designations and the prepayment rules give no firm result on an untested fact

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F09, ATR-F16, ATR-F17, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Prepayment penalty offers through a broker or an originator". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- In ATR-PAYMENT-CALCULATION, a first-lien balloon loan with the designation `small_creditor`, a spread in the band of (b)(4), and a payment that does not meet the schedule maximum gives `review_required`.
- Split the designation `other` into `agency` ((e)(4)) and `seasoned` ((e)(7)). ATR-QM-PACE gives `review_required` for `agency`. ATR-PREPAY-PERMITTED gives `not_satisfied` for `seasoned`, as the class 2 answer of the report says.
- Record in ATR-PREPAY-PERMITTED the chain of 1026.43(a)(3), (b)(1) and (g)(1)(ii)(B) for a loan that is exempt from repayment ability.
- Add the authorities (g)(1)(i) and (g)(6) to ATR-PREPAY-PERMITTED, with the fact `prepayment_penalty.permitted_by_other_law`. With no consummation date, a failed condition of the three ATR-PREPAY-* rules gives `review_required`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probe cases P9, P16, P21 and P8 of the report each have an outcome that the specification states.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`. Result: both commands pass (29 requirements, stage spec), 2026-12-12. `scripts/check_context.py` also passes.
The specification states an outcome for P9, P16, P21 and P8. The manifest needed no change. The code, the pack schema and the catalog still use the value `other`: a later step changes them. The shared tests that use the old designation can fail until then.

## Resume notes

(none)
