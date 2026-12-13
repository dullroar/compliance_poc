---
id: s04-applicability-and-results
status: done
depends_on: [s03-verification]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:36:12Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The applicability rules and the result mapping follow paragraphs (a), (c), (d) and (e)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F08, ATR-F10, ATR-F12, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Safe harbor and presumption of compliance", "Refinancing of a non-standard mortgage". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- In ATR-APPLIES-REPAYMENT, `construction_phase` is for a case that holds only the construction phase; add the fact `permanent_phase_in_this_case` (true gives `applies`); `exemption_term_months` is the initial term, without a renewal of one year or less.
- Extend the quote of 1026.43(a)(3)(v)(B) to the end of the paragraph, and state that `downpayment_assistance_provider` means that the file records the designation and the operation under the HUD regulations.
- In "How the requirements work together", ATR-APPLIES-REFINANCE does not run when ATR-APPLIES-REPAYMENT gives `does_not_apply`.
- Add the result mapping of the two class 3 issues of this step (the report, part "Known issues review"). Replace the sentence that the evaluator checks paragraph (c) with no effect of the designation.
- The test "not a higher-priced covered transaction" of this mapping uses the maximum rate of the first five years for a rate that can change (1026.43(b)(4), second sentence; ATR-F19).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probe cases P10, P4a, P4b, P18, Q2, Q3 and P22c of the report each have an outcome that the specification states.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`
Result: `ok atr: 29 requirements`, then `ok atr: 29 requirements traced (stage spec)` (2026-12-12). I ran the two commands one by one.
Not changed: `compliance_mcp/atr/pack/manifest.yaml` (no source or hash changed) and `pack/authorities.yaml` (outside `touches`; a later step exports it, because `ATR-APPLIES-REPAYMENT` and `ATR-APPLIES-REFINANCE` have new authorities).

## Resume notes

(none)
