---
id: s02-consideration
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:32:56Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The debt, total and ratio requirements test what the file records

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F01, ATR-F02, ATR-F04, ATR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- ATR-CONSIDER-DEBTS tests each recorded debt, alimony and child support item, also an item that is not stated on the application. A recorded item with `included_in_total` false and no `exclusion_reason` gives `not_satisfied`.
- Add the fact `debts[].exclusion_reason` with the values `paid_off_at_or_before_consummation`, `likely_paid_off_soon_after_consummation` and `credit_report_item_inaccurate_or_disputed`. An item left out with a reason gives `review_required`, never `satisfied`. Add authorities with quotes of comments 43(c)(2)(vi)-1 and 43(c)(3)-3 of Supplement I.
- Add the authorities 1026.43(c)(7)(i)(A) and (c)(7)(i)(B) to ATR-CONSIDER-DTI. The total is `not_satisfied` when it is less than the sum of its recorded parts, and `unable_to_determine` when a part is not recorded. Add the facts `payment.monthly_payment` and `simultaneous_loan.monthly_payment`.
- Move the agreement of the recorded value with the totals to a new requirement ATR-DTI-AGREEMENT (basis `institution_policy`, mark S, source `pack-atr-thresholds`, outcome `review_required`). Name the two tolerances in "Pack values".
- Define the fact of ATR-CONSIDER-INCOME as "the income or assets that the determination counts include the value of the dwelling that secures the loan", with the name `dwelling_value_counted_as_asset`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probe cases P2, P3, Q1, P20 and P12 of the report each have an outcome that the specification states.
- The specification states the outcome of probe P2 with each value of `exclusion_reason` and with none.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`
- Result: `ok atr: 26 requirements` and `ok atr: 26 requirements traced (stage spec)`.
- Date: 2026-12-12.
- Changes: specification revision 5; `ATR-CONSIDER-DEBTS`, `ATR-CONSIDER-DTI`, `ATR-CONSIDER-INCOME` changed; `ATR-DTI-AGREEMENT` added; "Pack values" names the two tolerances; issue entries note the change. `manifest.yaml` needed no change.

## Resume notes

(none)
