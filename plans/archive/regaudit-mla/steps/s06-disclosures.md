---
id: s06-disclosures
status: done
depends_on: [s05-scope-and-terms]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:33:14Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The time of the oral information, the toll-free number, the Regulation Z disclosures and a refinance

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F07, MLA-F14, MLA-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "Regulation Z disclosures under 232.6(a)(2)", "New disclosures on a refinance or renewal". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- Extend MLA-DISCLOSURE-TIMING to the oral information given in person, with its date and time or "given at the obligation", and the same outcomes as the written items. A toll-free number is in time when the document that shows it was in time.
- Add a requirement for 232.6(a)(2) that reads two recorded facts (the Regulation Z disclosures were given; they were given before or at the obligation). Correct the out-of-scope line about Regulation Z.
- From 232.6(e), the five disclosure rules give `does_not_apply` when the case records that a refinance is not a new transaction under Regulation Z. When the fact is not recorded, the rules stay as today.
- MLA-DISCLOSURE-TOLL-FREE-NUMBER: `does_not_apply` when the case records that the creditor gave the information in person, also when a number exists. With that fact not recorded and the number on neither document: `unable_to_determine`. Add the quote of 81 FR 58840, answer 13.
- Item 5 of MLA-F21 (quote 81 FR 58840, answer 14): an item given after the obligation is `review_required` in MLA-DISCLOSURE-TIMING and the new rule when the case records that Regulation Z permits a later time (12 CFR 1026.17(g)). With no such record, `not_satisfied` stays.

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

Gate: `python3 scripts/check_regime_spec.py mla` (ok, 23 requirements) and `PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec` (ok, 23 requirements traced). Date: 2026-12-12.

## Resume notes

- The audit says "the five disclosure rules" for the refinance fact. The specification applies it to all six existing disclosure rules and to the new MLA-DISCLOSURE-REGULATION-Z. The issue file records this. Step `e09-disclosures` must follow the specification.
- The new requirement is MLA-DISCLOSURE-REGULATION-Z. MLA-DISCLOSURE-TIMING and the new rule have the outcome `review_required`.
- The pinned text of 81 FR 58840 has a line break in "toll-free"; the quote in MLA-DISCLOSURE-TOLL-FREE-NUMBER keeps it as "toll- free".
- `compliance_mcp/mla/pack/manifest.yaml` needed no change.
