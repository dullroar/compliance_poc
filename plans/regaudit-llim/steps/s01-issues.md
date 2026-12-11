---
id: s01-issues
status: pending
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Record the new open questions and the answers of the audit in the issue file

Write for an agent with no chat history.

## Read first

- `plans/regaudit-llim/goal.md` and `plans/regaudit-llim/plan.md`.
- `plans/regaudit/reference/audits/llim.md`: the findings LLIM-F02, LLIM-F07, LLIM-F08, LLIM-F09, LLIM-F10, LLIM-F11, LLIM-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/llim.md` and `specs/regimes/issues/llim.md`.
- The pinned text in `compliance_mcp/llim/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest llim`: it adds each new source to `compliance_mcp/llim/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for LLIM-F02, LLIM-F10 and LLIM-F11 (the per-loan reading of 614.4359(b) is the reading of the specification). Add the question of LLIM-F07 to "Extension after a merger" and the notes on LLIM-F09 and LLIM-F13 to "Attribution table and text differ".
- For LLIM-F08, add the pinned text of 614.4361, the evidence and the question of the effective date to "Grandfathered loans". The owner decision and the outcome stay.
- In the Scope term of the specification, replace the reason "because 12 CFR 614.4361 is not pinned" with a reference to the owner decision (LLIM-F08).
- Name 614.4362 in the issue "Institution limits" (LLIM-F14). The owner decision stays.
- Record the class 2 answers of part "Known issues review" of the report. Close the entries that the report closes. Mark that counsel confirms each answer.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry or a note for each finding of this step and for each class 2 issue of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
