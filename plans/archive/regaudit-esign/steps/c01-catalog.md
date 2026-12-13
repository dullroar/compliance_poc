---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/esign.yaml
  - compliance_mcp/esign/regime.yaml
  - tests/test_esign_evaluator.py
  - tests/fixtures/regimes/esign.json
lane: none
gate: python3 scripts/check_wording.py esign --marker && PYTHONPATH=tests python3 scripts/trace_spec.py esign && PYTHONPATH=tests python3 -m unittest tests.test_esign_evaluator
requirements: [R3]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T03:54:23Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F01, ESIGN-F05, ESIGN-F07, ESIGN-F08, ESIGN-F09, ESIGN-F10, ESIGN-F11, ESIGN-F12, ESIGN-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/esign.yaml` and the catalog tests in `tests/test_esign_evaluator.py`.

## Change

- Use the three statement terms in `requirement`, `action`, `label` and `why`. ESIGN-CHANGE-WITHDRAWAL-TERMS gets the meaning of the sentence of ESIGN-F09, and ESIGN-RECORD-RETAINABLE the "may be denied" sentence of ESIGN-F10, each in at most 25 words.
- Change the ESIGN-RECEIPT-ACKNOWLEDGMENT `requirement` to the words of ESIGN-F14. The ESIGN-COVERAGE `requirement` names the consumer of 15 U.S.C. 7006(1): an individual with a primarily personal, family or household purpose.
- The `action` of each rule fits a recorded failure and a missing fact. Today each starts with "Record" (ESIGN-F08). The `action` of ESIGN-RECORD-RETAINABLE tells a reviewer to judge if the lender gives the record again.
- Each field entry names each rule that reads its fact (a glob such as `ESIGN-*` where all rules read it). Add or complete the entries for `consent.shows_access`, `recipient_is_individual`, `primary_purpose`, `electronic_recipient_count` and the new facts of a record and of a consumer.
- The `scope_note` of `compliance_mcp/esign/regime.yaml` says that a consumer has a personal, family or household purpose, that a case holds each consumer who got a required record only in electronic form, and that an exempt record is not counted.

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
