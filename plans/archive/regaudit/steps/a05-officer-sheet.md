---
id: a05-officer-sheet
status: done
depends_on: [a04-examiner-lines]
touches:
  - compliance_common/*
  - agents/*
  - orchestrator/*
  - tests/*
  - benchmarks/*
lane: none
gate: python3 plans/archive/regaudit/tools/measure.py check --stage opening --part sheet && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T14:58:34Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The loan-officer sheet says what to get, from where, and why

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/formats.md`, part F4.
- `compliance_common/templates/loan_officer.py`, `compliance_common/templates/report.py`, `tests/test_loan_officer_sheet.py`.

## Change

- `loan_officer.py`: build the three parts of F4 for one regime: "Get", "Do" and "With others". A part with no line is not printed, and a regime with no line prints no sheet.
- A "Get" line is `- <label> (from <source>): <why> [<RULE-ID>]`. When a catalog entry has no `source` yet (marker 1), print the line without the words in parentheses.
- "With others" has one line for each other `who`, with the rule IDs only. The sheet does not print `refer` text. A catalog can still hold the key.
- Keep the routing rule exactly: a finding about what the institution did never becomes a request to the customer. Keep the decline sentence for a fact that the applicant may decline.
- `report.py`: `regime_view` gives the printed sheet lines in `sheet`, and `build_report` prints them.
- Repair the tests that hold the old sheet text. `tests/test_loan_officer_sheet.py` keeps each routing test.

## Do not change

- A catalog file and a rule message.
- The examiner lines of step `a04-examiner-lines`.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- Each printed sheet line is the title, a part heading or a line that starts with a hyphen.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

- Saved work: commit `0c7aa79` (`loan_officer.py` gets `sheet_lines`; `report.py` `regime_view` and `build_report` use it; `tests/test_report_assembly.py` repaired).
- Verified: `measure.py check --stage opening --part sheet` gave 0 problems.
- Not verified: `plan_tool.py suite` (about 35 minutes) did not finish in the session. The targeted tests `test_report_assembly`, `test_loan_officer_sheet`, `test_response_runtime` and `test_floor_bar` were also still running.
- Next verification: `PYTHONPATH=tests python3 plans/archive/regaudit/tools/plan_tool.py suite`. Check the old sheet text only in tests that read `Needed from the customer` or `Refer to compliance` headings.
