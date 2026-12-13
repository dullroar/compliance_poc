---
id: e04-failed-cure
status: done
depends_on: [e03-services-performed]
touches:
  - compliance_mcp/trid/*
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid.json
  - specs/regimes/issues/trid.md
  - compliance_common/templates/catalog/trid.yaml
lane: none
gate: python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T16:05:53Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A cure that failed on the record is Non-Compliant, and the result follows the stated mapping

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F04, TRID-F14, TRID-F16, TRID-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/` and `tests/test_trid_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- The compliance result in `rules.py`: a refund date or a corrected-disclosure date after day 60 gives "Non-Compliant"; an uncured excess with no `review_date` reports the missing fact `review_date`. Add its catalog field entry.
- Tests: `test_failed_cure_on_the_record_is_non_compliant` (probes P5a and P5b), probe P5c, and TRID-F16 item 6.
- Add schema descriptions for `revision_documented` (comment 19(e)(3)(iv)-3), `review_date`, `consummation_date` and `application_received_date` (the date of the sixth item of 1026.2(a)(3)(ii), TRID-F17 item 4).
- Make the code agree with the new section "Compliance result and classification", the defaults and the limit of 12 charges (TRID-F14).

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export trid` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid --current && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator`
Result: pass (spec check ok, 56 tests OK). Date: 2026-12-12.
Changes: `EVALUATOR_VERSION` and pack version 0.2.4. A refund or corrected-disclosure date after day 60 gives "Non-Compliant". An uncured excess with no `review_date` reports the missing fact `review_date`. Schema descriptions and a catalog field entry added. Three new tests.

## Resume notes

(none)
