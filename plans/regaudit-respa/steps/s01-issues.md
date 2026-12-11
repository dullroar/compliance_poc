---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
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

- `plans/regaudit-respa/goal.md` and `plans/regaudit-respa/plan.md`.
- `plans/regaudit/reference/audits/respa.md`: the findings RESPA-F01, RESPA-F03, RESPA-F06, RESPA-F07, RESPA-F08, RESPA-F09, RESPA-F10, RESPA-F12, RESPA-F17, RESPA-F18, RESPA-F22, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/respa.md`, part "Known issues review", and `specs/regimes/issues/respa.md`: the deferred issues "Other definitions and texts that the pinned files lack". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/regaudit/tools/fetch_sources.py manifest respa`: it adds each new source to `compliance_mcp/respa/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Raise `revision` of `specs/regimes/respa.md` to 5 and change no other part of it. Add one entry to `specs/regimes/issues/respa.md` for each finding of this step. An entry for counsel states the question and the default of this plan.
- RESPA-F06: re-open the entry "RESPA-AFBA-DISCLOSURE-TIMING: a loan with no good faith estimate" with the statute words of the finding and the question for counsel. The owner decision stays in force. Say that 12 U.S.C. 2607 and 2604 are not pinned.
- In the entry "Other definitions and texts that the pinned files lack", record the telephone clause of 12 U.S.C. 2607(c)(4)(A)(ii) as the audit quotes it, the unpinned statute, and the `review_required` reading of this plan.
- Apply the part "Known issues review": name 12 CFR 1024.3 and 1024.12 in the booklet entry, remove (f)(2)(iii) from "Escrow duties after the loan closes", update the home equity line entry, and close "Counseling list: more than one lender or applicant" with the (a)(6) answer.
- RESPA-F17: record the proceeds test and the rounding to the next cent as institution readings. RESPA-F25: record that the cross-reference to 1024.7(d) is old (the section is now the content and form of the good faith estimate).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The issue file has an entry for each finding of this step and for each owner question of the plan.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
