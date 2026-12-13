---
id: e05-new-facts
status: done
depends_on: [e04-permission-rules]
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
claimed_at: "2026-12-13T04:18:21Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The schema holds the merger end date and the kind of liability, and each defined term has its definition

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F07, LLIM-F09, LLIM-F10, LLIM-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`. The specification decides. Do not change it.
- `compliance_mcp/llim/` and `tests/test_llim_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add to `input.schema.json` the end date of the extension or renewal (LLIM-F07) and the kind of liability of the borrower (LLIM-F09). Use them in `_merger`, `_abundance` and `_liability`, and add the tests.
- Give the schema fields of LLIM-F13 a `description` with the defining words of the regulation, and the field `borrower_loans` the items of the definition of loan (LLIM-F10).
- Put the words of the pinned 614.4345 in the description of `agreement_under_614_4345` (class 2 answer "Guaranty agreements").

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export llim` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/llim.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json`. If a new fact is required, the parent plan repairs the shared loan files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
