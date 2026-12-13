---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/vmi.yaml
  - compliance_mcp/vmi/regime.yaml
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi.json
lane: none
gate: python3 scripts/check_wording.py vmi --marker && PYTHONPATH=tests python3 scripts/trace_spec.py vmi && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:33:24Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F10, VMI-F12, VMI-F13, VMI-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/vmi.yaml` and the catalog tests in `tests/test_vmi_evaluator.py`.

## Change

- `requirement` of VMI-DISCLOSURE: ethnicity, race and sex are noted by observation or surname, not the declination (VMI-F06). VMI-REQUEST: the creditor requests each item as part of the application (VMI-F10).
- `cite` of each rule follows the changed authorities, with no repeat (VMI-F06, VMI-F07, VMI-F09). `action` of VMI-INQUIRY-LIMIT fits a claimed permission under review. The entry of VMI-SELF-TEST-DISCLOSURE tells the officer to give the disclosure and to record it (VMI-F08).
- The new missing fields and the blank item by mail go to refer, not to the customer (VMI-F12). Removing `refer` closes part 3 of VMI-F12.
- `who` of VMI-MARITAL-TERMS: compliance reviewer, because the terms are a property of the form (VMI-F17).
- Write the `scope_note` of `compliance_mcp/vmi/regime.yaml` from the fix of VMI-F13, and name the first co-applicant and the exceptions of the interpretation. It says that a reviewer, not the evaluator, confirms the conditions of a self-test.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/vmi/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_wording.py vmi --marker && PYTHONPATH=tests python3 scripts/trace_spec.py vmi && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator`
- Result: each of the three checks passed (wording ok, 16 requirements traced, 56 tests ok).
- Date: 2026-12-12
- The catalog has the tight forms and no `refer` key. The scope note is new, `narrative_contract` is 2 and `examiner_limit` is 60. The `who` of VMI-SELF-TEST-DISCLOSURE is now `loan officer`, because the action tells the officer to give and record the disclosure.

## Resume notes

(none)
