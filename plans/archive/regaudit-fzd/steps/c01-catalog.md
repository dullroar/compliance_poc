---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/fzd.yaml
  - compliance_mcp/fzd/regime.yaml
  - tests/test_fzd_evaluator.py
  - tests/fixtures/regimes/fzd.json
lane: none
gate: python3 scripts/check_wording.py fzd --marker && PYTHONPATH=tests python3 scripts/trace_spec.py fzd && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:04:15Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F06, FZD-F10, FZD-F13, FZD-F14, FZD-F15, FZD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fzd.md`, part "Known issues review", and `specs/regimes/issues/fzd.md`: the deferred issues "Repeated citations in the catalog". The audit says that each one gives a wrong answer now.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/fzd.yaml` and the catalog tests in `tests/test_fzd_evaluator.py`.

## Change

- Use the regulation terms of FZD-F13 items 1 and 3 to 10 in `fzd.yaml`, and the title of the specification in `regime.yaml`. Write "not dated after the transaction" for FZD-DETERMINATION (FZD-F10).
- Set `collateral.personal_property` to `route` refer, and make `who` and each field sentence agree, or write the sentence with no role (FZD-F14). The field `notice.institution_is_servicer` has the route refer, and its sentence fits a loan with no other servicer (FZD-F19).
- Take the `scope_note` from the Out of scope list of the specification, with the FEMA servicer notice and the exemptions (FZD-F15).
- Each `cite` has no repeat. Lower `examiner_limit` from 115 when the examiner paragraphs fit. If the shared citation join still repeats, write that under "Resume notes" for plan `regaudit`.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/fzd/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py fzd --marker && PYTHONPATH=tests python3 scripts/trace_spec.py fzd && PYTHONPATH=tests python3 -m unittest tests.test_fzd_evaluator`. Result: pass (wording ok, 8 requirements traced, 41 tests OK). Date: 2026-12-12.

## Resume notes

(none) The spec cites now differ by qualifier, so no cite repeats and the shared join needs no change. `examiner_limit` is 60. The fixture `tests/fixtures/regimes/fzd.json` does not exist and was not needed.
