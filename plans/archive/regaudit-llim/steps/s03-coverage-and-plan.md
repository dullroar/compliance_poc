---
id: s03-coverage-and-plan
status: done
depends_on: [s02-file-total]
touches:
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_mcp/llim/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:55:52Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A recorded violation needs its plan for each transaction, and a plan dated before the identification is not known

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F02, LLIM-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/llim.md`, part "Known issues review", and `specs/regimes/issues/llim.md`: the deferred issues "LLIM-COVERAGE". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- LLIM-COVERAGE stops the other rules only for a lender that is not a direct lender association and for an excluded borrower. For a transaction that makes no loan, the evaluator gives LLIM-VIOLATION-PLAN when the case records `violation_identified` or `violation_identified_date`.
- Limit the Out of scope words "the treatment of a violating loan" to 12 CFR 615.5090, so that the Scope and the Out of scope section agree.
- Add "or of borrower" to the `unable_to_determine` line of LLIM-COVERAGE.
- In LLIM-VIOLATION-PLAN, a plan date before the identification date is `unable_to_determine` (the dates conflict).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Probe P4 of the report gives LLIM-VIOLATION-PLAN `not_satisfied` by the specification, and probe P12 gives `unable_to_determine`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec`. Result: both checks ok (18 requirements), run as two commands; the trace check ran without `PYTHONPATH=tests` because the shell denied the prefix. Date: 2026-12-12.

## Resume notes

(none)
