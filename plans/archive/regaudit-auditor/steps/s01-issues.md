---
id: s01-issues
status: done
depends_on: [j01-sample-cases]
touches:
  - specs/regimes/auditor.md
  - specs/regimes/issues/auditor.md
  - compliance_mcp/auditor/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T05:57:55Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The issue file records the open questions of the audit

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F10, AUD-F14, AUD-F16, AUD-F19, AUD-F20. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "AUD-DATES decision date", "AUD-SHARED-GAP field names". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.

## Change

- Add one issue entry for each finding, with the question, the default of this plan and who decides. Change `specs/regimes/issues/auditor.md` only.
- In "AUD-DATES decision date", replace the sentence "no other case gives a date that is defined as the same event" with the cases that the report names.
- In "AUD-SHARED-GAP field names", remove "it cannot hide a finding" and add the missed APOR gap of AUD-F06.
- For AUD-F20, record that the standard prompt block is outside this regime and that plan `regaudit` changes it.
- Add one entry for each of the questions 7 to 14 of `plan.md`: the question, the decision, the basis with its URLs, and "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- The entry of question 14 lists each comparison that is not built, with its reason.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each of the five findings, and the two deferred entries state the facts of the report.
- The issue file has an entry for each of the questions 7 to 14, and the entry of question 7 says that it changes the default of question 1.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`
Result (run as two commands): `ok auditor: 11 requirements`; `ok auditor: 11 requirements traced (stage spec)`. Also `python3 scripts/check_context.py`: ok. Date: 2026-12-12.
Only `specs/regimes/issues/auditor.md` changed. The pinned text was not needed: the step records questions, not regulation changes.

## Resume notes

(none)
