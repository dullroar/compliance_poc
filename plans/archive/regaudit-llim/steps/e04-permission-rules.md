---
id: e04-permission-rules
status: done
depends_on: [e03-coverage-and-plan]
touches:
  - compliance_mcp/llim/*
  - tests/test_llim_evaluator.py
  - tests/fixtures/regimes/llim.json
  - specs/regimes/issues/llim.md
  - compliance_common/templates/catalog/llim.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim --current && PYTHONPATH=tests python3 -m unittest tests.test_llim_evaluator
requirements: [R2]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T04:15:02Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A failed permission rule alone gives Potential Issue, and overlapping exclusion claims are not counted against the file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F04. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/llim.md`, part "Known issues review", and `specs/regimes/issues/llim.md`: the deferred issues "Failed exception or exclusion claim", "More than one exclusion claim on one loan". The audit says that each one gives a wrong answer now.
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`. The specification decides. Do not change it.
- `compliance_mcp/llim/` and `tests/test_llim_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change the mapping from outcomes to the compliance result in `rules.py` (near the line that the finding names), and the `does_not_apply` case of LLIM-MERGER-ADVANCE.
- Add the fact for a separate portion to the exclusion claims in `compliance_mcp/llim/pack/input.schema.json`, and use it in `_count`.
- Change the tests of `MergerAdvanceTests` that the finding names, and add tests for the probes P7, P8, P21 and P50.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export llim` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/llim.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
