---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/mla.yaml
  - compliance_mcp/mla/regime.yaml
  - tests/test_mla_evaluator.py
  - tests/fixtures/regimes/mla.json
lane: none
gate: python3 scripts/check_wording.py mla --marker && PYTHONPATH=tests python3 scripts/trace_spec.py mla && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:56:16Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F09, MLA-F10, MLA-F11, MLA-F13, MLA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/mla.yaml` and the catalog tests in `tests/test_mla_evaluator.py`.

## Change

- Remove the repeated cites (`mla.yaml` lines 30, 118, 150) so that each `cite` list equals the changed specification.
- Give each shared fact of MLA-F10 part 2 a field entry for each rule. Use "authorized" in the entry and the label of `permitted_by_law` (MLA-F11).
- Use the terms of MLA-F13 at catalog lines 39, 71, 87, 88, 95, 119, 167, 254, 409 and 414.
- The `scope_note` of `compliance_mcp/mla/regime.yaml` says that the review takes the Regulation Z result and the status of each borrower from the case, does not judge a contract term or other law, and applies the interpretive rules of the Department of 2016, 2017 and 2020.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/mla/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py mla --marker && PYTHONPATH=tests python3 scripts/trace_spec.py mla && PYTHONPATH=tests python3 -m unittest tests.test_mla_evaluator`
Result: all three parts pass (wording ok; 23 requirements traced; 45 tests OK). Date: 2026-12-12.
Label tests in `tests/test_mla_evaluator.py` follow the shorter catalog labels (6 words at most).

## Resume notes

(none)
