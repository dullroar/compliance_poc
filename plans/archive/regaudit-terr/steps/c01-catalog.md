---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/terr.yaml
  - compliance_mcp/terr/regime.yaml
  - tests/test_terr_evaluator.py
  - tests/fixtures/regimes/terr.json
lane: none
gate: python3 scripts/check_wording.py terr --marker && PYTHONPATH=tests python3 scripts/trace_spec.py terr && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:43:09Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F04, TERR-F05, TERR-F08, TERR-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/terr.yaml` and the catalog tests in `tests/test_terr_evaluator.py`.

## Change

- The `rule` of `similar_credit_institutions` and of `loan_date` covers the notice rules also (TERR-F04). Add the catalog test.
- The `action` of each rule fits a recorded failure and a missing record (TERR-F09).
- Add loan purchases, with 12 CFR 614.4070(d), and leases to the `scope_note` of `compliance_mcp/terr/regime.yaml` (TERR-F02, TERR-F07).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/terr/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_wording.py terr --marker && PYTHONPATH=tests python3 scripts/trace_spec.py terr && PYTHONPATH=tests python3 -m unittest tests.test_terr_evaluator`
- Result: each part exits 0 (wording ok, 9 requirements traced, 91 tests OK). Date: 2026-12-12.

## Resume notes

(none)
