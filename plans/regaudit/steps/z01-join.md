---
id: z01-join
status: pending
depends_on: [m01-series]
touches:
  - compliance_common/*
  - agents/*
  - orchestrator/*
  - tests/*
  - benchmarks/*
  - sample_loan.json
  - sample_loan_results.json
  - sample_ybs_case.json
  - tests/fixtures/*
  - README.md
lane: none
gate: python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --all && python3 scripts/check_wording.py --all --marker && python3 plans/regaudit/tools/plan_tool.py suite
requirements: [R9]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The shared loan files and the shared tests follow the changed regimes

Write for an agent with no chat history.

## Read first

- `plans/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/regaudit/reference/shared-work.md`: the shared work that the audit and the plan author found before the run.
- The "Record" and "Resume notes" of each step file in `plans/regaudit-*/steps/`: the shared tests and the shared files that the regime workers named.
- `plans/regaudit/reference/regime-decisions.md`, part "Findings with no step".

## Change

- Run the full suite first (`python3 plans/regaudit/tools/plan_tool.py suite`) and list each failing test.
- `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`: add the facts that the changed evaluators read, for each regime. The sample loan stays one consistent loan: a fact has the same value in each case object that holds it. The loan of the fixture keeps its purpose: each regime fails in it.
- Do not change a value of the sample loan to make a regime pass. When a changed rule gives another result for the sample loan, decide from the facts of the loan: if the new result is right for those facts, change the expected result in the test and say so under "Record".
- Do the items of `shared-work.md` that name a shared test, a shared loan file or shared code. Leave the items that it marks for another step.
- `sample_loan_results.json`: write it again from a run with code-written text, or remove it and each reference to it.
- Repair each shared test that failed. Keep what the test proves.

## Do not change

- A regime specification, an evaluator, a catalog and a regime test file, except a regime test that reads a shared loan file.
- The protected checks.
- A file outside `touches`. The gate command. A file in `plans/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- The full suite passes.
- The "Record" names each expected result of a shared loan that changed, with the reason.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
