---
id: s04-exemptions-and-days
status: done
depends_on: [s03-copy-and-diligence]
touches:
  - specs/regimes/hpml.md
  - specs/regimes/issues/hpml.md
  - compliance_mcp/hpml/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:35:27Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# An appraisal exemption counts only with its amount or criteria, and business days follow 12 CFR 1026.2(a)(6)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hpml.md`, part "Known issues review", and `specs/regimes/issues/hpml.md`: the deferred issues "HPML-APPRAISAL exemption amounts and criteria", "HPML business day". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`.
- The pinned text in `compliance_mcp/hpml/pack/sources/`. It is your only regulation text.

## Change

- `small_credit_amount` counts only when the amount is not more than the threshold of comment 35(c)(2)(ii)-3 for the consummation year. Name a new pack value file of the amounts by year. `refinance` counts only when the three criteria of (c)(2)(vii)(A) to (C) are recorded as met.
- An unrecorded amount or criterion gives `unable_to_determine`. State comment 35(c)(2)(iii)-1 (a mobile home is not a manufactured home). The qualified mortgage exemption stays a named fact that a reviewer confirms; say so in the issue entry.
- Business day: the general definition of 1026.2(a)(6), quoted from the pinned 12 CFR 1026.2, counted from the recorded open days of the creditor. When the calendar days alone decide the outcome, the business-day count is not necessary (HPML-F15, probes P4b and P5b).
- Close the two class 3 issue entries as applied.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome for a named exemption with and without its amount or criteria, and for a period with and without the open days of the creditor.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec`
Result: both parts passed (8 requirements, stage spec). `python3 scripts/check_context.py` passed. Date: 2026-12-12.

## Resume notes

- The pack value file `compliance_mcp/hpml/pack/appraisal_exemption_amounts.yaml` is named in the specification and the issue file. It is not created and not in the manifest: it is outside `touches`, and a manifest entry for a missing file would fail the pack checks. The step `e06-appraisal-exemptions` creates the file and adds it to the manifest.
- The new facts `creditor_open_days` and the criteria facts of `refinance` have no schema entry yet. The code steps `e01-business-days` and `e06-appraisal-exemptions` add them.
- The issue entry for the qualified mortgage exemption is inside "HPML-APPRAISAL exemption amounts and criteria": it stays a named fact that a reviewer confirms.
