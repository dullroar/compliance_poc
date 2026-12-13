---
id: e04-other-credit
status: done
depends_on: [e03-pm-file-duties]
touches:
  - compliance_mcp/elig/*
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig.json
  - specs/regimes/issues/elig.md
  - compliance_common/templates/catalog/elig.yaml
lane: none
gate: python3 scripts/check_regime_spec.py elig --current && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:38:55Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A preferred part-time farmer passes only for a mortgage or family needs

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F04, ELIG-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/elig.md`, part "Known issues review", and `specs/regimes/issues/elig.md`: the deferred issues "ELIG-NONFARM-PURPOSE and the preferred part-time farmer". The audit says that each one gives a wrong answer now.
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`. The specification decides. Do not change it.
- `compliance_mcp/elig/` and `tests/test_elig_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `other_credit_kinds` (a list of `mortgage`, `family_needs`, `other`) to `pack/input.schema.json` and `rules.py`, with a catalog field entry. Both rules follow the specification. Kinds that are not recorded never give a pass to a preferred part-time farmer.
- The schema description of `includes_nonagricultural_credit` says "not agricultural and not aquatic" (ELIG-F19).
- `ProductionPurposeTests`: change the test at `:213-216`. Add the probe P5, the three outcomes of ELIG-NONFARM-PURPOSE for a preferred part-time farmer, and the case of kinds that are not recorded.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export elig` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/elig.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig --current && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator`. Result: pass (spec check ok, 50 tests OK). Date: 2026-12-12.

## Resume notes

(none)
