---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/trid.yaml
  - compliance_mcp/trid/regime.yaml
  - tests/test_trid_evaluator.py
  - tests/fixtures/regimes/trid.json
lane: none
gate: python3 scripts/check_wording.py trid --marker && PYTHONPATH=tests python3 scripts/trace_spec.py trid && PYTHONPATH=tests python3 -m unittest tests.test_trid_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T16:17:51Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F01, TRID-F03, TRID-F07, TRID-F10, TRID-F11, TRID-F13, TRID-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/trid.yaml` and the catalog tests in `tests/test_trid_evaluator.py`.

## Change

- The `requirement` of TRID-CD-REVISED-3DAY: a new wait when the APR becomes inaccurate, the loan product changes or a prepayment penalty is added (TRID-F10). The `action` of TRID-CD-3DAY names the evidence of receipt (TRID-F01).
- Use "consummation", "corrected Closing Disclosure", "good faith limit", "creditor business day" and "specific business day". The ten percent group "may not exceed the disclosed total by more than 10 percent" (TRID-F11).
- The `cite` lines follow the authorities of the specification (TRID-F13). The `action` of TRID-CREDITOR-OPEN-DAYS says "open to the public for carrying on substantially all of its business functions" (TRID-F03).
- `compliance_mcp/trid/regime.yaml`: the title of the specification; the `scope_note` adds the limits of TRID-F15 (a), and that an application received before 2018-10-01 gets no result (TRID-F07).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/trid/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts run on 2026-12-12: `scripts/check_wording.py trid --marker` ok; `scripts/trace_spec.py trid` ok (10 requirements traced); `python3 -m unittest tests.test_trid_evaluator` ok (73 tests). The `PYTHONPATH=tests` prefix was refused by the shell in this session, so the full gate string was not run as one command.
The field entry `revised_closing_disclosure` became `corrected_closing_disclosures`, the name that the evaluator reports.

## Resume notes

(none)
