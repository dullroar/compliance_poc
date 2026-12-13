---
id: s02-open-periods
status: done
depends_on: [s01-issues]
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
claimed_at: "2026-12-12T15:32:50Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A duty whose period has not ended, or whose facts conflict, is not a failure

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F01, HPML-F02, HPML-F11, HPML-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`.
- The pinned text in `compliance_mcp/hpml/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3.
- HPML-APPRAISAL-DISCLOSURE: `not_satisfied` only when the statement is recorded as not given and the period has ended (consummation recorded, or more than 3 business days from the start date to `review_date`). This also applies to a later determination date.
- HPML-APPRAISAL-COPY: a recorded written appraisal together with `appraisal_performed: false` gives `unable_to_determine`. A copy not yet due (review date inside the 30 days of (c)(6)(ii)(B)) gives `unable_to_determine` with no missing fact.
- HPML-SPREAD reading - a supplied limit lower than the pinned baseline of the year cannot be used for a loan above the baseline; the outcome is `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the four findings has an outcome line that a test can state (the probes of HPML-F01, HPML-F02, P7 and HPML-F13).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec`
Result: both commands pass (8 requirements). Date: 2026-12-12.
Note: `revision` was already 3 from step s01-issues. The step file is outside `touches`, so the driver may reject this record line.

## Resume notes

(none)
