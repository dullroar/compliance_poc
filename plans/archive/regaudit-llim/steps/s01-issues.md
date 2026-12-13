---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/llim.md
  - specs/regimes/issues/llim.md
  - compliance_mcp/llim/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:54:15Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record the decisions of the plan, the open questions and the answers of the audit in the issue file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F02, LLIM-F07, LLIM-F08, LLIM-F09, LLIM-F10, LLIM-F11, LLIM-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest llim`: it adds each new source to `compliance_mcp/llim/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for LLIM-F02, LLIM-F10 and LLIM-F11 (the per-loan reading of 614.4359(b) is the reading of the specification). Add the answer of LLIM-F07 to "Extension after a merger" and the notes on LLIM-F09 and LLIM-F13 to "Attribution table and text differ".
- For each of the four questions of the plan, the issue entry gives the question, the decision, the basis with its URLs as the plan gives them, and the words: decided by the plan author for the owner on 2026-12-11; counsel must confirm.
- In "Grandfathered loans", write that the decision of 2026-12-11 reverses the owner decision of 2026-12-10. Add the pinned text of 614.4361, the dates 1994-01-01 (original subpart) and 2012-07-01 (15 percent limit), and the question for counsel on the second sentence of 614.4361(b).
- The final rule 58 FR 40311 (1993-07-28, `https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf`) is a PDF and is not pinned. Name it in the four entries and do not quote it. Its preamble at 40320 says that the plan of 614.4360(c) does not apply to a grandfathered loan.
- Name 614.4362 in the issue "Institution limits" (LLIM-F14); that owner decision stays. Record the class 2 answers of part "Known issues review" of the report. Close the entries that the report closes. Mark that counsel confirms each answer.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry or a note for each finding of this step, for each of the four questions of the plan and for each class 2 issue of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim --stage spec`
- Result: `ok llim: 18 requirements` and `ok llim: 18 requirements traced (stage spec)`. Run as two commands.
- Date: 2026-12-12

## Resume notes

- `fetch_sources.py manifest llim` fetched all six new sources. None was left out.
- The issue file has entries for LLIM-F02, LLIM-F10, LLIM-F11, the four questions, and the class 2 answers. Closed entries have the status `applied`.
- Not done, by design: `specs/regimes/README.md` (count of deferred issues) is outside `touches`. The count of llim is now lower than the 20 in the table. A later step of plan `regaudit-llim` or the closing step of `regaudit` must update it.
- 58 FR 40311 is a PDF and is not pinned. The issue file names it and does not quote it.
- Open: the status of "LLIM-COVERAGE" and "LLIM-TOTAL-INCLUSIONS" (class 3) is unchanged. Steps `s02` and `s03` handle them.
