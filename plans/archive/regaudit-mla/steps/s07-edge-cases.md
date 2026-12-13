---
id: s07-edge-cases
status: done
depends_on: [s06-disclosures]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:34:36Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The specification states each edge case where the code and the text differ

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F17, MLA-F18, MLA-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- State each case of items 1 to 4 and 6 of MLA-F18. A society fact that is not recorded is `unable_to_determine`, as the charter fact is. The step `access-and-terms` did item 5 and the other-law cases of item 4.
- Correct "reads the recorded content of the statement" (item 6 of MLA-F18).
- MLA-MAPR-CHARGES and MLA-CHARGES-AGREED: a credit with a finance charge and no charge of the type `finance_charge` is `unable_to_determine` (conflict).
- State that the pack values start on the compliance date of the pinned 32 CFR 232.13, and which date selects them.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec`
Result: pass (ran as two commands: "ok mla: 23 requirements" and "ok mla: 23 requirements traced (stage spec)"). Date: 2026-12-12.
The manifest needed no change. The issue file has three new entries. The specification states the firm offer, no-check, allotment, statement, finance charge and pack date cases.

## Resume notes

(none)
