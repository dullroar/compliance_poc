---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/ecoa.yaml
  - compliance_mcp/ecoa/regime.yaml
  - tests/test_ecoa_evaluator.py
  - tests/fixtures/regimes/ecoa.json
lane: none
gate: python3 scripts/check_wording.py ecoa --marker && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:15:53Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F10, ECOA-F11, ECOA-F12, ECOA-F13, ECOA-F14, ECOA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/ecoa.yaml` and the catalog tests in `tests/test_ecoa_evaluator.py`.

## Change

- Correct the `requirement` of ECOA-NOTICE-TIMING, ECOA-NOTICE-CONTENT, ECOA-NOTICE-RECIPIENT and ECOA-ADVERSE-ACTION and the `why` of `notice.date**` as ECOA-F12 says. Lines 9 and 131 do not say "response period" (ECOA-F10).
- The `action` of ECOA-MARITAL-INQUIRY, ECOA-SPOUSE-SIGNATURE and ECOA-AGE-PUBLIC-ASSISTANCE names the corrective action for a recorded violation (ECOA-F11).
- Each `cite` equals the specification, with no duplicate 1002.5(d)(1) (ECOA-F13). The field entries of ECOA-F14 have their own labels and name each rule that reports the fact.
- The `scope_note` of `compliance_mcp/ecoa/regime.yaml` says which duties the evaluator tests and that it does not test the other duties of 12 CFR part 1002 (ECOA-F15).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/ecoa/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py ecoa --marker && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa && PYTHONPATH=tests python3 -m unittest tests.test_ecoa_evaluator`
Result: the wording check passes, the trace passes (10 requirements), and 68 evaluator tests pass. Date: 2026-12-12.

## Resume notes

(none)
