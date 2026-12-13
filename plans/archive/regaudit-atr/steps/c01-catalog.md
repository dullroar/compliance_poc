---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/atr.yaml
  - compliance_mcp/atr/regime.yaml
  - tests/test_atr_evaluator.py
  - tests/fixtures/regimes/atr.json
lane: none
gate: python3 scripts/check_wording.py atr --marker && PYTHONPATH=tests python3 scripts/trace_spec.py atr && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:08:56Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F01, ATR-F03, ATR-F08, ATR-F13, ATR-F14, ATR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/atr.yaml` and the catalog tests in `tests/test_atr_evaluator.py`.

## Change

- Change the entries that the findings name (`atr.yaml` lines 7, 62, 88-90, 112, 183, 234-238, 264-268, 354-358 and 482 of the audit) to the terms of the text and to the facts of the changed specification.
- Each new rule and fact of the evaluator steps has an entry in the form of part F2.
- Add to the `scope_note` of `compliance_mcp/atr/regime.yaml` the limits that ATR-F14 lists, without the line about demonstration values. Say that the annual amounts cover consummation dates from 2024 to 2027.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/atr/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py atr --marker && PYTHONPATH=tests python3 scripts/trace_spec.py atr && PYTHONPATH=tests python3 -m unittest tests.test_atr_evaluator`
Result: each of the three commands exits 0 (71 evaluator tests ran). Date: 2026-12-12.
Shared tests were not run. A shared test that reads the catalog or the marker may need the closing steps of plan `regaudit`.

## Resume notes

(none)
