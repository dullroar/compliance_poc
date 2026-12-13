---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/brr.yaml
  - compliance_mcp/brr/regime.yaml
  - tests/test_brr_evaluator.py
  - tests/fixtures/regimes/brr.json
lane: none
gate: python3 scripts/check_wording.py brr --marker && PYTHONPATH=tests python3 scripts/trace_spec.py brr && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:36:33Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F11, BRR-F12, BRR-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "Other CRC duties". The audit says that each one gives a wrong answer now.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/brr.yaml` and the catalog tests in `tests/test_brr_evaluator.py`.

## Change

- Give the `closing_date` field entry a `rule` that matches BRR-EIR-TIMING and BRR-RATE-REVIEW-NOTICE (BRR-F11). Add a test that the examiner paragraph of BRR-RATE-REVIEW-NOTICE names the closing date.
- Correct the wording of BRR-F12 items 1, 2, 4, 5, 6, 7 and 10, and remove the repeated `cite` lines of item 11 where `trace_spec.py` permits it.
- Complete the rule entries of BRR-CRC-APPEARANCE, BRR-CRC-COPIES and BRR-CRC-CONSIDERATION and a field entry for each new input fact. A fact about what the lender or the committee did is not a request to the customer.
- Give the `scope_note` of `compliance_mcp/brr/regime.yaml` the limits of the "Out of scope" lines of the specification (BRR-F13). It does not name the three CRC duties that are rules now.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/brr/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py brr --marker && PYTHONPATH=tests python3 scripts/trace_spec.py brr && PYTHONPATH=tests python3 -m unittest tests.test_brr_evaluator`
Result: each part passed (59 tests OK, 28 requirements traced, wording ok). Date: 2026-12-12.
Note: `scripts/check_context.py` reports `build_indexes.py` as failing. This step changed no index file.

## Resume notes

(none)
