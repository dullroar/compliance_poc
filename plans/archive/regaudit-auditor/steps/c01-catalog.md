---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/auditor.yaml
  - compliance_mcp/auditor/regime.yaml
  - tests/test_auditor_evaluator.py
  - tests/fixtures/regimes/auditor.json
lane: none
gate: python3 scripts/check_wording.py auditor --marker && PYTHONPATH=tests python3 scripts/trace_spec.py auditor && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:39:12Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog and the scope note say what the evaluator compares

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F10, AUD-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/auditor.yaml` and the catalog tests in `tests/test_auditor_evaluator.py`.

## Change

- Make the catalog sentences equal to the specification for AUD-AMOUNT, AUD-DATES and AUD-PRICING (lines 23, 31, 39), with the date terms of the specification.
- Bring each entry to part F2, with the new rules and rule IDs of this plan, and the cite of the policy file.
- Add to the `scope_note` of `compliance_mcp/auditor/regime.yaml` that a check runs only when two or more cases give the value.
- The entry of each rule on related facts names both regimes and both facts in words and cites only the policy file. Its `action` tells the reviewer to confirm the fact with the loan file, not which case to change.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/auditor/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py auditor --marker && PYTHONPATH=tests python3 scripts/trace_spec.py auditor && PYTHONPATH=tests python3 -m unittest tests.test_auditor_evaluator`.
Result: the wording check passed, 30 requirements traced, 166 tests passed. Date: 2026-12-12.

## Resume notes

(none)
