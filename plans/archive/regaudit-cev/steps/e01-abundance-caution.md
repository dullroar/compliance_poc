---
id: e01-abundance-caution
status: done
depends_on: [s07-report-content]
touches:
  - compliance_mcp/cev/*
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
  - specs/regimes/issues/cev.md
  - compliance_common/templates/catalog/cev.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:52:46Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The abundance of caution fact is on each real property item, and a statutorily required lien defeats the exception

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F02. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`. The specification decides. Do not change it.
- `compliance_mcp/cev/` and `tests/test_cev_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `pack/input.schema.json`: move `lien_taken_in_abundance_of_caution` from the case to the collateral item. Its description gives the two conditions of 614.4240(a). `five_credit_factors_support_without_real_estate` stays on the case and gets a description.
- Change `_exceptions` in `rules.py` as the specification states. A real property item with `lien_statutorily_required: true`, or with one of the facts not recorded, does not meet exception 3.
- Add tests: the probe P2 (CEV-APPRAISAL-REQUIRED `applies`), the probe P5 with the fact on each item (`does_not_apply`) and on one item only (`applies`), and an item that does not record the fact (`applies`).
- Change the regime fixture and the catalog field entry where they name the moved fact.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export cev` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/cev.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- The appraiser rules for a loan with exempt and not exempt items. The next step changes them.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev --current && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator`. Result: both parts passed (50 tests OK). Date: 2026-12-12.
The fixture and the catalog do not name the moved fact, so they did not change. The evaluator and pack version is 0.1.1. The prompt version (0.1.2) is outside `touches` and did not change.

## Resume notes

(none)
