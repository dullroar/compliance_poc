---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/hmda.yaml
  - compliance_mcp/hmda/regime.yaml
  - tests/test_hmda_evaluator.py
  - tests/fixtures/regimes/hmda.json
lane: none
gate: python3 scripts/check_wording.py hmda --marker && PYTHONPATH=tests python3 scripts/trace_spec.py hmda && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:40:35Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F05, HMDA-F07, HMDA-F09, HMDA-F10, HMDA-F11, HMDA-F12, HMDA-F13, HMDA-F14, HMDA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/hmda.yaml` and the catalog tests in `tests/test_hmda_evaluator.py`.

## Change

- Write the `scope_note` of `compliance_mcp/hmda/regime.yaml` from "Out of scope" and the deferred issues. Say what is not checked for purchased loans and preapproval requests, not that they are not checked (HMDA-F10).
- The 38 item `requirement` sentences keep the capitals of the item name and state the condition of each conditional item. Use "NMLSR identifier". Remove the repeated cites (HMDA-F11, HMDA-F13).
- One field entry for each ethnicity, race and sex field and for each `lar_context` fact, with its own rule ID and the legal test. Route `lar.income` and `lar.preapproval` to `refer` (HMDA-F12, HMDA-F07).
- The text of `lar.applicant` and `lar.co_applicant` names the in-person rule of appendix B paragraph 10. The `apr`/`apor` entry may name the intake command (HMDA-F14).
- HMDA-LAR-DENIAL-REASON-LIMIT gets basis `regulation` and the cite of comment 4(a)(16)-1. `loan_purpose` says "in whole or in part". The agricultural fields have two entries. The HMDA-EXCL-FIDUCIARY-CAPACITY entry has a `refer` text for an application that the institution took as a fiduciary - counsel decides if it is reported - and cites 1003.2(b)(1) (HMDA-F09, HMDA-F05, HMDA-F15).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/hmda/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- A grep for "hOEPA", "nMLS" and "register context flag" in the catalog finds nothing, and a record with one missing context fact adds no label to a finding of another item.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py hmda --marker && PYTHONPATH=tests python3 scripts/trace_spec.py hmda && PYTHONPATH=tests python3 -m unittest tests.test_hmda_evaluator`
Result: all three commands exit 0 (wording ok, 58 requirements traced, 85 tests ok). `python3 scripts/check_context.py` also passes. Date: 2026-12-12.
Shared tests were not run (out of scope for this step).
Not changed, no test needed: `tests/fixtures/regimes/hmda.json` does not exist and the step does not need it.

## Resume notes

(none)
