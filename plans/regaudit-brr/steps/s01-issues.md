---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The issue file records each new question, gap and reading

Write for an agent with no chat history.

## Read first

- `plans/regaudit-brr/goal.md` and `plans/regaudit-brr/plan.md`.
- `plans/regaudit/reference/audits/brr.md`: the findings BRR-F03, BRR-F05, BRR-F06, BRR-F07, BRR-F08, BRR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest brr`: it adds each new source to `compliance_mcp/brr/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one entry for each of BRR-F06 and BRR-F07 (kind unclear), one gap entry for items 1 to 4 of BRR-F08 (deferred, with the reason), and one unclear entry for "each borrower" (BRR-F08 item 2). Change `specs/regimes/issues/brr.md` only.
- For BRR-F03, record that the pinned files do not show which sections are in subpart C. The audit read 617.7200 as all of subpart C in the fetched part text. Mark it a reading for counsel.
- Add the three items of BRR-F05 to the entry "Section 617.7015 is not pinned". Add BRR-F15 item 3 and probe P13 to the entry "BRR-EIR-TIMING for an existing borrower with no recorded event".
- Close the class 2 entries "Section 617.7135 is not pinned", "Paper notices for a primary residence" and "Distressed loan rights" with the answer of the audit. Mark that counsel confirms it.
- Record the class 2 answers in the entries on the Truth in Lending Act, the rate review on request, and the day counts (add BRR-F15 item 4).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each finding of this step and each class 2 heading of the report has an entry or a changed entry, and each answer says that counsel confirms it.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
