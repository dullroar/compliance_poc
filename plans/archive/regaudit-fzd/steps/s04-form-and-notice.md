---
id: s04-form-and-notice
status: done
depends_on: [s03-insurance]
touches:
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_mcp/fzd/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:48:00Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A form record gap fails only FZD-DETERMINATION, and FZD-NOTICE reads receipt, (b)(3) and timing as the text gives them

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F02, FZD-F04, FZD-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fzd.md`, part "Known issues review", and `specs/regimes/issues/fzd.md`: the deferred issues "FZD-NOTICE element (b)(3)", "FZD-NOTICE reasonable time". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`.
- The pinned text in `compliance_mcp/fzd/pack/sources/`. It is your only regulation text.

## Change

- FZD-APPLICABILITY gives `review_required` or `unable_to_determine` from the form only when `completed` or `standard_form_used` is false or not recorded. A form that is not retained or has a late or absent date fails FZD-DETERMINATION only.
- FZD-NOTICE uses two facts, `notice.borrower_receipt_retained` and `notice.servicer_receipt_retained`. With a retained seller or lessor assurance and no notice of the institution, only the servicer record and the assurance are necessary.
- Element (b)(3) is necessary only when `sfha.flood_insurance_available` is true. Extend the quote of 614.4955(b)(5) to its second statement (FZD-F13 item 2).
- A notice dated at least the pack value of days (mark P, default 10) before the transaction is `satisfied`; a later notice is `review_required`. Update the two issue entries.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec`
Result: both commands pass ("ok fzd: 8 requirements", "8 requirements traced (stage spec)"). Date: 2026-12-12.
No change to `compliance_mcp/fzd/pack/manifest.yaml`: the pack value for the notice days is for the code step (`thresholds.yaml` is outside `touches`).

## Resume notes

(none)
