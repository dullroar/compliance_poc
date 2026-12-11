---
id: s03-incomplete-application
status: pending
depends_on: [s02-notice-not-due]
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Each notice on an incomplete application is tested as a whole, with a stated start date

Write for an agent with no chat history.

## Read first

- `plans/regaudit-ecoa/goal.md` and `plans/regaudit-ecoa/plan.md`.
- `plans/regaudit/reference/audits/ecoa.md`: the findings ECOA-F03, ECOA-F04, ECOA-F05, ECOA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA oral request for information". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- For `closed_incomplete`, timing and content are `satisfied` only when one notice is in time and has its content. A notice of incompleteness in time with each item of 1002.9(c)(2) gives `satisfied`, and a later notice is not tested.
- Add the fact `incompleteness_notice.applicant_responded`. Not recorded gives `unable_to_determine` only where it changes the outcome (ECOA-F04).
- For an action notice with no conforming notice of incompleteness, and for a denial with no completed-application date, state both start dates (receipt, 1002.9(c)(1); decision date, 1002.9(a)(1)(ii)). In time by one reading only gives `review_required`.
- Add the quote of 1002.2(f) as an authority of ECOA-NOTICE-TIMING. In `compliance_mcp/ecoa/pack/manifest.yaml`, remove the `end` marker of the 1002.2 excerpt so that the agent text holds 1002.2(e) to (p).
- In ECOA-ADVERSE-ACTION, add that treating a closed incomplete application as adverse action is the reading of the institution (owner decision 2026-12-10), and that counsel must confirm it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of each probe P4, P20, P23 and P24.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
