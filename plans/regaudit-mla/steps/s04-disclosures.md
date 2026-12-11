---
id: s04-disclosures
status: pending
depends_on: [s03-scope-and-terms]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The time of the oral information, the Regulation Z disclosures and new disclosures on a refinance

Write for an agent with no chat history.

## Read first

- `plans/regaudit-mla/goal.md` and `plans/regaudit-mla/plan.md`.
- `plans/regaudit/reference/audits/mla.md`: the findings MLA-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "Regulation Z disclosures under 232.6(a)(2)", "New disclosures on a refinance or renewal". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- Extend MLA-DISCLOSURE-TIMING to the oral information given in person, with its date and time or "given at the obligation", and the same outcomes as the written items.
- Add a requirement for 232.6(a)(2) that reads two recorded facts (the Regulation Z disclosures were given; they were given before or at the obligation). Correct the out-of-scope line about Regulation Z.
- From 232.6(e), the five disclosure rules give `does_not_apply` when the case records that a refinance is not a new transaction under Regulation Z. When the fact is not recorded, the rules stay as today.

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

## Resume notes

(none)
