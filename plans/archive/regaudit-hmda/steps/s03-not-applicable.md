---
id: s03-not-applicable
status: done
depends_on: [s02-supplement-i]
touches:
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_mcp/hmda/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:10:08Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Items 9, 10, 22, 25, 33 and 34 state when "not applicable" is the valid report

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F01, HMDA-F02. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hmda.md`, part "Known issues review", and `specs/regimes/issues/hmda.md`: the deferred issues "HMDA-LAR-10 age and income of an applicant who is not a natural person", "HMDA-LAR-34 purchased loans". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`.
- The pinned text in `compliance_mcp/hmda/pack/sources/`. It is your only regulation text.

## Change

- In HMDA-LAR-09, -10 (income), -22, -25, -33 and -34, state when "not applicable" is the valid report, each with a quote of its comment (HMDA-F01 and the two issues list them). Change the general rule at the "not applicable" sentence of HMDA-LAR-ITEMS to match.
- Name the new `lar_context` facts that decide it (for example `property_address_known`, `property_location_known`, `has_prepayment_penalty`, `has_definite_term`, `initially_payable_determined`, `loan_to_employee`, `mlo_has_nmlsr_id`). A fact not recorded with the value "not applicable" leaves the item open.
- HMDA-LAR-10 states that age and income of an applicant who is not a natural person are "not applicable", and that the age of the first co-applicant is reported (comment 4(a)(10)(ii)-2).
- HMDA-LAR-10 states that income is a number in thousands of dollars, rounded (comment 4(a)(10)(iii)-10), with no lower limit - a negative number is a valid report. The basis stays `regulatory`. Do not quote the Filing Instructions Guide; the issue entry names it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each probe case of HMDA-F01 and of the two issues has a stated outcome in the specification.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec`
Result: both parts passed (58 requirements; run as two commands). Date: 2026-12-12.

## Resume notes

(none)

- Items 22, 25 and 33: no difference between the audit and the pinned text.
- Item 34: the pinned comment 4(a)(34)-4 gives two cut-off dates by Regulation Z coverage. The specification uses one fact, `purchased_before_nmlsr_dates`. The issue entry records this for counsel.
- `manifest.yaml` needed no change.
