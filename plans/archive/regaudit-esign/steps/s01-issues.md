---
id: s01-issues
status: done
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
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:06:43Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The issue file records each decision, reading for counsel and gap of the audit

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F01, ESIGN-F03, ESIGN-F05, ESIGN-F06, ESIGN-F07, ESIGN-F10, ESIGN-F15, ESIGN-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/esign.md`, part "Known issues review", and `specs/regimes/issues/esign.md`: the deferred issues "Definitions in 15 U.S.C. 7006 are not pinned", "No institution policy file". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest esign`: it adds each new source to `compliance_mcp/esign/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add one issue entry for each finding of this step: the question, the answer of the plan (plan.md, owner questions), its basis with each URL, and the evidence. Quote only pinned text or the audit report.
- Where plan.md says "Decided by the plan author" (ESIGN-F01, ESIGN-F03, ESIGN-F07, ESIGN-F10, ESIGN-F15), the entry also says: "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- Revise "ESIGN-COVERAGE: no exemption for an agricultural or business purpose": the coverage follows 15 U.S.C. 7006(1), and this reverses the owner decision of 2026-12-10. Name the FCA final rule 67 FR 16627 (2002-04-08). Close "Definitions in 15 U.S.C. 7006 are not pinned" with a pointer.
- For ESIGN-F05 and ESIGN-F06, name the texts that the pack does not pin and give the quotes of the report. For 12 CFR 609.950, record that the eCFR of 2026-12-09 holds it, and that 88 FR 85825 prints part 609 with 609.905 to 609.945 only.
- In "No institution policy file", record that ESIGN-COVERAGE held an institution policy (each natural person who borrows is a consumer) inside a requirement with the mark V, and that the decision of 2026-12-11 removes it.
- Record the class 2 answers of part "Known issues review": "ESIGN-RECORD-RETAINABLE reaches more than consumer records" gets the status `applied` with its note, and the six other class 2 entries close. Raise `revision` to 3.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The requirements of `specs/regimes/esign.md`. This step changes only `revision` there. The next steps change the requirements.
- A file outside `touches`. The gate command.

## Done when

- Each finding of this step has an issue entry, and each class 2 and class 3 entry of "Known issues review" has its new status.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec`
Result: `ok esign: 20 requirements` and `ok esign: 20 requirements traced (stage spec)` (run as two commands). `scripts/check_context.py` passes. Date: 2026-12-12.

## Resume notes

- Both new sources (15 U.S.C. 7006, 12 CFR 1002.4) were fetched and added to the manifest. No source was missing.
- Not pinned, so recorded as open questions in the issue file: 15 U.S.C. 7003 and 7004(d)(1), 12 CFR 609.945 and 609.950, 12 CFR 1026.17. The quotes of the issue file for these come from the audit report or from plan.md.
- The issue file now uses the status `closed` (defined in its header) for the six class 2 entries and for "Definitions in 15 U.S.C. 7006 are not pinned". The gate accepts it.
- Next steps: `s02-consumer-purpose` changes ESIGN-COVERAGE in the specification.
