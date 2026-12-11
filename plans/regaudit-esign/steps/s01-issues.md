---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_mcp/esign/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The issue file records each open question, reading for counsel and gap of the audit

Write for an agent with no chat history.

## Read first

- `plans/regaudit-esign/goal.md` and `plans/regaudit-esign/plan.md`.
- `plans/regaudit/reference/audits/esign.md`: the findings ESIGN-F01, ESIGN-F03, ESIGN-F05, ESIGN-F06, ESIGN-F07, ESIGN-F10, ESIGN-F15, ESIGN-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/esign.md`, part "Known issues review", and `specs/regimes/issues/esign.md`: the deferred issues "Definitions in 15 U.S.C. 7006 are not pinned", "No institution policy file". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest esign`: it adds each new source to `compliance_mcp/esign/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each finding of this step, with the question, the default of the plan (plan.md, owner questions) and the evidence. For ESIGN-F05 and ESIGN-F06, name the texts that the pack does not pin and give the quotes of the report.
- Reopen "ESIGN-COVERAGE: no exemption for an agricultural or business purpose" for the owner: quote the pinned 15 U.S.C. 7006(1), give probe P13 and the two answers. Close "Definitions in 15 U.S.C. 7006 are not pinned" with a pointer to it.
- In "No institution policy file", record that ESIGN-COVERAGE holds an institution policy (each natural person who borrows is a consumer) inside a requirement with the mark V.
- Raise `revision` to 3. In `specs/regimes/esign.md`, change only the sentences that say that 7006 is not pinned or that the pinned text has no definition of a consumer (Scope, ESIGN-COVERAGE, Out of scope).
- Record the class 2 answers of part "Known issues review": "ESIGN-RECORD-RETAINABLE reaches more than consumer records" gets the status `applied` with its note, and the six other class 2 entries close.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The outcomes of ESIGN-COVERAGE. The owner decides ESIGN-F01.
- A file outside `touches`. The gate command.

## Done when

- Each finding of this step has an issue entry, and each class 2 and class 3 entry of "Known issues review" has its new status.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
