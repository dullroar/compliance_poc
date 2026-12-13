---
id: e06-transition
status: done
depends_on: [e05-new-facts]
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
claimed_at: "2026-12-13T04:21:45Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The evaluator gives LLIM-TRANSITION-COMMITMENT, and a permitted advance on an old commitment is not Non-Compliant

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`. The specification decides. Do not change it.
- `compliance_mcp/llim/` and `tests/test_llim_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add to `input.schema.json` the optional facts `commitment_date`, `commitment_amount`, `commitment_funded_amount` (with this advance), `commitment_within_limit_when_made` and `commitment_terms_unchanged`. Give each a `description` with the words of the specification.
- Add `transition_effective_date: '2012-07-01'` to the record of `compliance_mcp/llim/pack/thresholds.yaml`. The rule reads the date from the pack. Add a function `_transition` to `rules.py` and give its result to `_limit` and `_violation_plan`, as the specification says.
- LLIM-TRANSITION-COMMITMENT is a permission rule. When it is the only `not_satisfied` rule, the compliance result is Potential Issue.
- Add tests: each fact met gives `satisfied` and LLIM-LIMIT `review_required`; no `commitment_date` gives `does_not_apply` and LLIM-LIMIT `not_satisfied`; one fact not recorded gives `unable_to_determine` for both rules; a funded amount over the commitment gives `not_satisfied`; the date 2012-07-01 gives `does_not_apply`.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export llim` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/llim.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. Their LLIM cases are of the kind `commitment`, so the new rule is `does_not_apply` and no new fact is required.
- A file outside `touches`. The gate command.

## Done when

- A total over the limit never gives LLIM-LIMIT `satisfied`, with or without the new facts.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
