---
id: s02-notice-not-due
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:44:29Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A notice that is not sent is a failure only after its period ends, and not when 1002.9(e) applies

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F01, ECOA-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-NOTICE-TIMING withdrawal of an approved application". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 4. ECOA-NOTICE-CONTENT gives `not_satisfied` for "no notice sent" only when the review date is after the last day of ECOA-NOTICE-TIMING, or of ECOA-NOTICE-TIMING-COUNTEROFFER for a counteroffer that is not accepted. An open period or no review date gives `unable_to_determine`.
- Apply the same condition to a `closed_incomplete` case with neither notice sent.
- In ECOA-ADVERSE-ACTION and ECOA-NOTICE-TIMING-COUNTEROFFER, state that the 90 days of 1002.9(a)(1)(iv) are the last day of the notice of the creditor, not a response period of the applicant (ECOA-F10).
- ECOA-NOTICE-TIMING gets the quote of 1002.9(e). For `approved_as_requested` with no notice in time - `status_inquiry.contemplated` true, `status_inquiry.applicant_inquired` false and 30 days ended after `application_received_date` give `does_not_apply`.
- One of the two facts not recorded gives `unable_to_determine` with the missing fact, never `satisfied`. `contemplated` false or `applicant_inquired` true keeps the usual outcome. A notice in time is `satisfied` with no use of these facts.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of each probe P1, P1b, P1c and P1d of ECOA-F01, and of an approval with no notice (probe P8) for each value of the two facts of 1002.9(e).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts run on 2026-12-12 (both exit 0):

- `python3 scripts/check_regime_spec.py ecoa`: `ok ecoa: 9 requirements`.
- `python3 scripts/trace_spec.py ecoa --stage spec`: `ok ecoa: 9 requirements traced (stage spec)`. I ran it without the `PYTHONPATH=tests` prefix, because the shell denied the prefixed form. The driver runs the full gate again.

## Resume notes

(none)
