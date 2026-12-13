---
id: s06-disclosure-timing
status: done
depends_on: [s05-affiliated-business]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:48:11Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The disclosure timing rule follows 12 U.S.C. 2607(c)(4)(A) for a lender referral and for a telephone referral

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F06, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/respa.md`, part "Known issues review", and `specs/regimes/issues/respa.md`: the deferred issues "Other definitions and texts that the pinned files lack". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- RESPA-AFBA-DISCLOSURE-TIMING gets authorities with quotes: the second sentence of 12 CFR 1024.15(b), clauses (ii) and (iii) of 12 U.S.C. 2607(c)(4)(A), 12 U.S.C. 2604(c), 12 CFR 1024.5(d), and comment 29(a)-4.ii in 78 FR 79730. Remove the sentence that a loan estimate gives no later date.
- Lender referral: the estimates of section 2604(c) are the good faith estimate or, for a loan that 1024.5(d)(1) names, the first Loan Estimate (new fact `affiliated_business.loan_estimate_date`). A disclosure on or before the recorded date of the estimates is `satisfied`.
- A lender disclosure after the time of the referral (or of the application, when the lender requires the provider) with no recorded date of the estimates is `unable_to_determine`, with the date as the missing fact. After each recorded time it is `not_satisfied`.
- Telephone referral (new facts `referral_by_telephone`, `verbal_disclosure_during_call`, `third_business_day_after_referral`): with a recorded verbal disclosure and a written disclosure on or before the recorded third business day, `satisfied`. Verbal disclosure recorded as not made: no later time. A telephone fact that is not recorded: `unable_to_determine`.
- A lender that refers by telephone and discloses after the referral and after the estimates, but within the 3 business days, is `review_required`: clause (iii) says "notwithstanding clause (i) or (ii)". Add `review_required` to the outcomes. RESPA-F25: state that the timing test is by date.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The rule states its outcome for probe P24 of the report (`satisfied` with a recorded Loan Estimate date on or after the disclosure date, `unable_to_determine` with no recorded date of the estimates).
- Each quote of 12 U.S.C. 2607 passes `check_regime_spec.py`. No quote crosses the footnote mark "1" that the pinned text prints after "by telephone," in clause (ii).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec`. Result: `ok respa: 26 requirements`, `ok respa: 26 requirements traced (stage spec)`. Date: 2026-12-12.

Note: the pinned comment 29(a)-4.ii in 78 FR 79730 is quoted from the final-rule text of the file. The manifest needed no change. The revision stays at 6 (raised by an earlier specification step).

## Resume notes

(none)
