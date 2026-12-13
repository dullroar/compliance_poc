---
id: s04-incomplete-start-date
status: done
depends_on: [s03-incomplete-application]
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
claimed_at: "2026-12-12T20:47:01Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# An application that never became complete has two stated last days, and one fact selects the receipt period

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F03, ECOA-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA oral request for information". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- Add the fact `incomplete_matters_applicant_can_complete`. For `closed_incomplete`, and for `denied` with no completed-application date, state two last days - receipt plus 30 days when the fact is true (1002.9(c)(1)), and decision date plus 30 days for an action notice (1002.9(a)(1)(ii)).
- A conforming notice on or before the receipt last day gives `satisfied`. An action notice after the decision last day gives `not_satisfied`. A notice of incompleteness can meet the receipt last day only.
- An action notice between the two last days - fact true gives `not_satisfied`, fact false gives `satisfied`, fact not recorded gives `unable_to_determine` with the missing fact. No case gives `review_required` for the start date. A decision date that is not recorded gives `unable_to_determine`.
- State that an oral request for information does not move the receipt last day (1002.9(c)(3)), with the quote of comment 9(c)(3)-1 of Supplement I. No fact is necessary for an oral request.
- Add the quote of 1002.2(f) as an authority of ECOA-NOTICE-TIMING. In `compliance_mcp/ecoa/pack/manifest.yaml`, remove the `end` marker of the 1002.2 excerpt so that the agent text holds 1002.2(e) to the end of the section.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of each probe P4 and P24 for the fact true, false and not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec`. Result: `ok ecoa: 9 requirements` and `ok ecoa: 9 requirements traced (stage spec)`. Date: 2026-12-12. (Run as two separate commands.)

## Resume notes

(none)
