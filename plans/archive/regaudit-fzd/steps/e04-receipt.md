---
id: e04-receipt
status: done
depends_on: [e03-amount]
touches:
  - compliance_mcp/fzd/*
  - tests/test_fzd_evaluator.py
  - tests/fixtures/regimes/fzd.json
  - specs/regimes/issues/fzd.md
  - compliance_common/templates/catalog/fzd.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:54:51Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A retained seller or lessor assurance needs no record of receipt by the borrower

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F04, FZD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`. The specification decides. Do not change it.
- `compliance_mcp/fzd/` and `tests/test_fzd_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Replace `notice.record_retained` with `notice.borrower_receipt_retained` and `notice.servicer_receipt_retained` in `pack/input.schema.json` and `rules.py` lines 149-185, and replace the catalog field entry.
- The schema description says that an assurance applies to a sale or lease transaction. An assurance recorded as not retained gives a message about the assurance, not "No borrower notice date" (FZD-F19 item 3, probe P16).
- Add `test_assurance_needs_no_borrower_receipt` (probe P4), change the case of line 181, and add a case with a notice of the institution and an assurance.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export fzd` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/fzd.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py fzd --current && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator`
- Result: both parts pass (33 tests OK). Date: 2026-12-12.
- Evaluator and pack version are now 0.6.0.

## Resume notes

(none)
