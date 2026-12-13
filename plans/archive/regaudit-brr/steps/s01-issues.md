---
id: s01-issues
status: done
depends_on: []
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:09:53Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The issue file records each decided question, each gap and each reading

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F03, BRR-F05, BRR-F06, BRR-F07, BRR-F08, BRR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.
- `plans/archive/regaudit-brr/plan.md`, part "Decisions": the 8 answers with the basis of each.

## Change

- The operator pinned new regulation text for this regime (plan `regaudit`, step `a11-pin-sources`). Run `python3 plans/archive/regaudit/tools/fetch_sources.py manifest brr`: it adds each new source to `compliance_mcp/brr/pack/manifest.yaml`. Do not write a manifest entry or a source file by hand.
- If the command says that a source was not fetched, do not use that text: keep the more restrictive reading, and record the source and the open question in the issue file and under "Resume notes".
- Write one entry for each of the 8 answers of the part "Decisions" of the plan - the question, the decision, the basis with its URLs, and "decided by the plan author for the owner on 2026-12-11; counsel must confirm". Change `specs/regimes/issues/brr.md` only.
- Use the existing entry where one exists (the Truth in Lending Act, 617.7015, "Other CRC duties", the existing borrower with no recorded event). The Truth in Lending entry says that the answer replaces the reading of revision 3. Give each the status `open`.
- Add one gap entry for items 1, 3 and 4 of BRR-F08 (deferred, with the reason). Add the three items of BRR-F05 to the entry "Section 617.7015 is not pinned", and BRR-F15 item 3 with probe P13 to the entry on the existing borrower.
- Close the class 2 entries "Section 617.7135 is not pinned", "Paper notices for a primary residence" and "Distressed loan rights" with the answer of the audit. Record the class 2 answers on the rate review on request and the day counts (add BRR-F15 item 4).
- The FCA page of answers 2 and 6 is guidance, not a pinned source. Name it with its date and URL in the entry only. In the Federal Register file a line end can split a word; a quote must not cross such a word.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the 8 answers, each finding of this step and each class 2 heading of the report has an entry or a changed entry, and each answer says that counsel must confirm it.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec`
Result: both parts ok (25 requirements). Date: 2026-12-12.
The manifest command added 6 sources (617.7015, 617.7135, 12 USC 2199, 2200, 2202, 69 FR 16455). All were fetched.

## Resume notes

(none)
Note: the URLs for 12 USC 2201, 2202a and the FCA page are guidance in the issue file only. They are not pinned. I did not check their quotes against a pinned file.
