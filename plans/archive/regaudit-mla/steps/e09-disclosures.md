---
id: e09-disclosures
status: done
depends_on: [e08-disclosure-time]
touches:
  - compliance_mcp/mla/*
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla.json
  - specs/regimes/issues/mla.md
  - compliance_common/templates/catalog/mla.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:45:44Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The evaluator tests the Regulation Z disclosures, the refinance fact and the toll-free rule

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F07, MLA-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "Regulation Z disclosures under 232.6(a)(2)", "New disclosures on a refinance or renewal". The audit says that each one gives a wrong answer now.
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`. The specification decides. Do not change it.
- `compliance_mcp/mla/` and `tests/test_mla_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add the new rule for 232.6(a)(2), with its schema fields, catalog entries and tests. A fact that is not recorded is `unable_to_determine`. The fact `regulation_z_permits_later_time` gives `review_required`, as in MLA-DISCLOSURE-TIMING.
- Add the refinance fact of 232.6(e), with its schema field, catalog entry and tests. When the fact is not recorded, the five disclosure rules stay as today.
- `_toll_free`: `does_not_apply` when `disclosures.oral.in_person` is true. With `in_person` not recorded and the number on neither document: `unable_to_determine`. Probe P6 of MLA-F14 expects `does_not_apply`; add the two test rows.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export mla` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/mla.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla --current && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator`
Result: pass (23 requirements; 40 tests OK). Date: 2026-12-12.

Change: new rule MLA-DISCLOSURE-REGULATION-Z (field `disclosures.regulation_z`); refinance fact `refinance.new_transaction_under_regulation_z` (false gives `does_not_apply` for the seven disclosure rules); `_toll_free` gives `does_not_apply` for `in_person` true, and `unable_to_determine` when `in_person` is not recorded and the number is on neither document. Evaluator and pack version 0.1.9.

## Resume notes

- The shared file `docs/traceability.md` and the shared fixtures lack the new rule. The closing steps of plan `regaudit` repair them.
- `good_case()` of the test file now records `disclosures.regulation_z`, because a missing fact gives `unable_to_determine` for the new rule.
