---
id: z06a-finding-lines
status: done
depends_on: [z06-documents]
touches:
  - compliance_common/templates/examiner.py
  - compliance_common/templates/report.py
  - compliance_common/templates/loan_officer.py
  - compliance_mcp/atr/rules.py
  - compliance_mcp/auditor/rules.py
  - tests/*
  - sample_loan_results.json
  - README.md
  - docs/*
lane: none
gate: python3 plans/archive/regaudit/tools/measure.py check --stage final && python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --all && python3 scripts/check_wording.py --all --marker && python3 plans/archive/regaudit/tools/plan_tool.py suite && python3 scripts/check_context.py
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T09:05:34Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each finding line and each page of the two loans is inside its limit

Write for an agent with no chat history.

The orchestrator added this step on 2026-12-13. Step `z07-verify` failed: `measure.py check --stage final` found 16 problems. A finding
line of HMDA had 207 words, of TRID 134, of ATR 105 (the limit is 60), and the finding lines of HMDA (474 words, limit 420) and ATR
(1008, limit 900) were over the page. Almost all of the words are citations: the audit gave each requirement its own authorities, and
the line printed all of them. The orchestrator changed form F3 (`plans/archive/regaudit/reference/formats.md`, the bullets on `<citations>`):
the printed citations of one line have at most 15 words; a longer citation prints the governing section and `and <n> more in the
record`. The decision record and the catalog keep each authority.

## Read first

- `plans/archive/regaudit/reference/formats.md`, part F3 (the new bullet on the 15 words) and part F7 (`report.regime_view`).
- `plans/archive/regaudit/spec.md`, R1.
- `compliance_common/templates/examiner.py` (`compress_citations` and the line of a finding), `compliance_common/templates/report.py`.
- `python3 plans/archive/regaudit/tools/measure.py check --stage final`: the list of the problems.

## Change

- `compliance_common/templates/examiner.py`: the citation of a finding line and of a rule in the group line follows F3: the compressed
  `cite` when it has at most 15 words; otherwise the governing section with its paragraphs cut to their first two levels, then
  `and <n> more in the record`. Keep `compress_citations` (no loss) for the record and for each other use; add the short form as its
  own function.
- `compliance_mcp/atr/rules.py`: the message of `ATR-CONSIDER-DEBTS` says "The file records that the file records that"; write it
  once. `compliance_mcp/auditor/rules.py`: when the message of a dates rule (for example `AUD-DATES-CONSUMMATION`) makes a line of
  more than 60 words, shorten the message (for example name the regimes of each date in one list) without losing a date or a regime.
  Change the message string only, not the logic.
- When a line is still over 60 words after the citation is short, shorten the wording of that line in the shared template, never by
  cutting a finding, a fact or an action.
- `tests/`: a test of the short citation (a long `cite` gives the governing section and the count; a short `cite` is unchanged; a
  `cite` with only comments gives its first entry and the count), and the shared tests that read a finding line.
- `sample_loan_results.json`: write it again from a run with code-written text.
- `README.md` and `docs/`: an example finding line that no longer matches the output.

## Do not change

- A specification, a catalog, an authority, a rule pack, or the logic of an evaluator. The protected checks.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- `measure.py check --stage final` reports no problem for both loans.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: the command in the front matter. Result on 2026-12-13: all six parts pass (`measure.py check --stage final`: 0 problems; the suite: 2136 tests, none failed).

Decision to confirm: F3 says to cut the paragraphs of the governing section to their first two levels. A cut gives a parent paragraph (for example `(a)(4)` from `(a)(4)(A)`), and `test_code_wording_citations` rejects it (a parent is not an authority of the record). A paragraph has no spaces, so the cut saves no words. `short_citations` keeps each paragraph of the governing section in full. The count rule is as F3 states.

Other changes: the group line (`Unable to determine, <n> rules`) prints the governing section of each rule with no count when its citations are over 15 words together. The ATR debts message no longer repeats "the file records that". The auditor dates message writes the verb once when it is over 30 words.

## Resume notes

(none)
