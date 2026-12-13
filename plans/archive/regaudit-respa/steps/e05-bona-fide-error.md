---
id: e05-bona-fide-error
status: done
depends_on: [e04-section-8-payments]
touches:
  - compliance_mcp/respa/*
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa.json
  - specs/regimes/issues/respa.md
  - compliance_common/templates/catalog/respa.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator
requirements: [R2]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:59:15Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A claimed bona fide error gives review in each of the three disclosure rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F04, RESPA-F24, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`. The specification decides. Do not change it.
- `compliance_mcp/respa/` and `tests/test_respa_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Change `_disclosure_content` and `_disclosure_timing` for a failure with a claimed bona fide error (`review_required`).
- RESPA-F25: make `lender_requires_provider` and `use_required` agree (probe P11), with a consistency check or one fact.
- Add tests for probes P2a, P2b and P2c, with the result Potential Issue and status Review Required (RESPA-F24).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export respa` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/respa.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa --current && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator`. Result: both parts pass (51 tests). Date: 2026-12-12.

- RESPA-F04: `_disclosure_content` and `_disclosure_timing` give `review_required` for a failure with a claimed bona fide error. A shared helper does this for all three rules.
- RESPA-F25: `RESPA-AFBA-REQUIRED-USE` gives `review_required` when `lender_requires_provider` is true and `use_required` is false (probe P11). This is the more restrictive reading. The fact `lender_requires_provider` stays.
- RESPA-F24: tests for probes P2a, P2b and P2c, and a result test (Potential Issue, Review Required).
- Versions: evaluator and pack are 0.6.0.

## Resume notes

- The specification has telephone-referral rules for the timing rule. No finding of this step names them. A later step does them.
- The catalog `refer` wording is unchanged. The rule messages are the work of a later step.
