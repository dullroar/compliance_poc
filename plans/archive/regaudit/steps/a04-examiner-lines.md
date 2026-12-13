---
id: a04-examiner-lines
status: done
depends_on: [a03-model-narrative]
touches:
  - compliance_common/*
  - agents/*
  - orchestrator/*
  - tests/*
  - benchmarks/*
lane: none
gate: python3 plans/archive/regaudit/tools/measure.py check --stage opening --part findings && python3 plans/archive/regaudit/tools/measure.py check --stage opening --part narrative && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T13:58:49Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The examiner findings of a regime are one line for each finding, and the report prints them from one view

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/formats.md`, parts F3 and F7. Part F3 is the form. Part F7 is the function that `plans/archive/regaudit/tools/measure.py` reads.
- `compliance_common/templates/examiner.py`, `compliance_common/templates/report.py`, `compliance_common/templates/catalog.py`.
- `tests/test_examiner_finding.py`, `tests/test_report_assembly.py`, `tests/test_code_wording_citations.py`.

## Change

- `examiner.py`: write one line for each finding in the form of F3: the rule ID, the citations, the outcome words, the message of the rule result, and `Action:` with the action of the catalog. No requirement sentence, no "Condition", no "Basis", no "Effect". Remove the sentence "Not satisfied: the facts break the rule." and each other fixed sentence that says what an outcome means.
- Add the citation compression of F3 as one function with no loss, and test it with the example of F3 and with a list that has a repeat, two parts, and a United States Code citation.
- Add the grouping rule of F3 for more than 12 findings. Keep the grouping of the HMDA register items by section.
- Keep the word limit of `examiner_limit` in `regime.yaml`: it is now the limit of one finding line of that regime. A regime with the marker 1 keeps its present number.
- `report.py`: add `regime_view(key, result)` of F7, with `over_page` by the limits of F3. `build_report` prints the heading, the narrative and the lines that the view gives. The result object carries `over_page`, and the batch prints one line for each regime that is over a page.
- Each citation in a printed line still comes from the authorities of the record (`tests/test_code_wording_citations.py`). Change that test only where it reads the old paragraph form.
- Repair each test that holds the old paragraph text, in each regime test file also. Keep what the test proves: change the expected text, not the subject.

## Do not change

- A rule message and a catalog file. The lines are longer than the limits until the regime plans do their work: that is expected, and the gate checks the form only.
- `scripts/`, `plans/archive/regaudit/`.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- `regime_view` gives the six keys of F7 for each regime on both shared loans.
- No printed finding has the labels "Requirement:", "Condition:", "Basis:" or "Effect:".
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Date: 2026-12-12.
- `measure.py check --stage opening --part findings` and `--part narrative`: ok, 0 problems.
- `plan_tool.py suite`: 1451 tests; the only failures were the 19 of `test_response_runtime` (the new `over_page` key). I fixed the test and ran the file again: OK.

## Resume notes

- `benchmarks/floor_bar.py` still holds the 25-word floor for a paragraph. A finding line can be shorter. The live bar is not part of this gate; a later step must set the floor for lines.
- `compliance_common/narrative.py`: the sibling-paragraph reader now reads a first-level `(i)` as a letter, so `1026.43(i)(2), (b)(15)` names `(b)(15)`.
