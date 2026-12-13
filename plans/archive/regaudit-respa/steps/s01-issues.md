---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:40:14Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The issue file records each open question, reading for counsel and gap of the audit

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F01, RESPA-F03, RESPA-F06, RESPA-F07, RESPA-F08, RESPA-F09, RESPA-F10, RESPA-F12, RESPA-F17, RESPA-F18, RESPA-F22, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/respa.md`, part "Known issues review", and `specs/regimes/issues/respa.md`: the deferred issues "Other definitions and texts that the pinned files lack". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest respa`: it adds each new source to `compliance_mcp/respa/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Add an issue entry for each finding of this step and each owner question of `plan.md`. For an answer with a basis, write the question, the decision, the URLs and "decided by the plan author for the owner on 2026-12-11; counsel must confirm".
- Set the entries "RESPA-AFBA-DISCLOSURE-TIMING: a loan with no good faith estimate" and "Other definitions and texts that the pinned files lack" to `open`, with the decisions of owner questions 2 and 3. Question 2 reverses the owner decision of 2026-12-10: say so and keep the old line.
- RESPA-F18: the entry for owner question 7 names the consent order 2014-CFPB-0005 of 2014-05-28 with its URL and, as the point against the decision, the words "a violation of the provisions of subsection (c)(4)(A)" of 12 U.S.C. 2607(d)(3).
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

- The issue file has an entry for each finding of this step and for each owner question of `plan.md`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec`
- Result: `ok respa: 25 requirements` and `ok respa: 25 requirements traced (stage spec)`.
- Date: 2026-12-12.

## Resume notes

- `fetch_sources.py manifest respa` added all 10 sources. None failed.
- This step raised `revision` of `specs/regimes/respa.md` from 4 to 5. Later steps must not raise it again.
- This step changed no requirement. It changed the scope line on pinned sources only. Later steps make the requirement changes that the issue entries name.
- The issue entry "Counseling list: more than one lender or applicant" has the status `applied` (closed with the (a)(6) answer), because the existing status words are open, applied and deferred.
- Shared-file note (RESPA-F25): `sample_loan.json` needs a repair by the parent plan.
