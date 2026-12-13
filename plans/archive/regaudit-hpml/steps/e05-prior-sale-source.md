---
id: e05-prior-sale-source
status: done
depends_on: [e04-copy-delivery]
touches:
  - compliance_mcp/hpml/*
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml.json
  - specs/regimes/issues/hpml.md
  - compliance_common/templates/catalog/hpml.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:43:11Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Two appraisals are not needed only when written source documents show it

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F04, HPML-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`. The specification decides. Do not change it.
- `compliance_mcp/hpml/` and `tests/test_hpml_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- `input.schema.json`: add the fact for the written source documents of the prior sale facts. `_two_needed`: `does_not_apply` by dates and prices only when the fact is true, as the specification states.
- Add tests in `HPMLSecondAppraisalTests` for the fact true, false and not recorded, and for two appraisals that meet all conditions with the fact not recorded.
- Keep the field `price_analysis_included`, and name the three parts of (c)(4)(iv) in its schema description (HPML-F08).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export hpml` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/hpml.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml --current && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator`. Result: pass (59 tests OK). Date: 2026-12-12.

## Resume notes

- The catalog `cite` line of HPML-APPRAISAL-SECOND does not yet name (c)(4)(vi)(A). The authority step (plan step 4) changes the `cite` lines.
- The issue entry "HPML-APPRAISAL-SECOND reasonable diligence of the prior sale facts" stays `deferred`: counsel must confirm the fact.
- Shared files that hold a second_appraisal case (`sample_loan.json`, every-regime loan) were not changed. They need `prior_sale_source_documents: true` to keep `does_not_apply` by dates and prices.
