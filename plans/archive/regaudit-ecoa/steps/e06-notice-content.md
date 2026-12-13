---
id: e06-notice-content
status: done
depends_on: [e05-spouse-signature]
touches:
  - compliance_mcp/ecoa/*
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa.json
  - specs/regimes/issues/ecoa.md
  - compliance_common/templates/catalog/ecoa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:03:56Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The notice content rule tests the disclosure of the right to reasons and the small business rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F06. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-NOTICE-CONTENT small business exceptions". The audit says that each one gives a wrong answer now.
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`. The specification decides. Do not change it.
- `compliance_mcp/ecoa/` and `tests/test_ecoa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `notice.contents.right_disclosure_terms` and `notice.contents.right_disclosure_contact` to `pack/input.schema.json` and to `_content`.
- Add the facts of the specification for 1002.9(a)(3)(i)(A) to (C). `business_revenue_over_1m` not recorded gives `unable_to_determine`.
- Add tests for the probes P5, P5b and P22, each new item absent and not recorded, and `business_credit` true with revenue over $1 million false and not recorded.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export ecoa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/ecoa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa --current && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`. Result: pass (50 tests OK) on 2026-12-12.

## Resume notes

(none)
