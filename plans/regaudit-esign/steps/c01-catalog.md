---
id: c01-catalog
status: pending
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/esign.yaml
  - compliance_mcp/esign/regime.yaml
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
lane: none
gate: python3 scripts/check_wording.py esign --marker && PYTHONPATH=tests python3 scripts/trace_spec.py esign && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/regaudit-esign/goal.md` and `plans/regaudit-esign/plan.md`.
- `plans/regaudit/reference/audits/esign.md`: the findings ESIGN-F05, ESIGN-F07, ESIGN-F08, ESIGN-F09, ESIGN-F10, ESIGN-F11, ESIGN-F12, ESIGN-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/esign.yaml` and the catalog tests in `tests/test_esign_evaluator.py`.

## Change

- Use the three statement terms in `requirement`, `action`, `label` and `why`. ESIGN-CHANGE-WITHDRAWAL-TERMS gets the meaning of the sentence of ESIGN-F09, and ESIGN-RECORD-RETAINABLE the "may be denied" sentence of ESIGN-F10, each in at most 25 words.
- Change the ESIGN-RECEIPT-ACKNOWLEDGMENT `requirement` to the words of ESIGN-F14.
- The `action` of each rule fits a recorded failure and a missing fact. Today each starts with "Record" (ESIGN-F08).
- Each field entry names each rule that reads its fact (a glob such as `ESIGN-*` where all rules read it), so that each paragraph names its missing fact. Add field entries for `consent.shows_access` and the new facts of a record.
- The `scope_note` of `compliance_mcp/esign/regime.yaml` says that a case holds one consumer and that a record that a regulation exempts from consent is not counted.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/esign/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
