---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The issue file holds each open question and the answers of the audit

Write for an agent with no chat history.

## Read first

- `plans/regaudit-atr/goal.md` and `plans/regaudit-atr/plan.md`.
- `plans/regaudit/reference/audits/atr.md`: the findings ATR-F01, ATR-F04, ATR-F05, ATR-F07, ATR-F15, ATR-F17, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Safe harbor and presumption of compliance", "Refinancing of a non-standard mortgage", "Prepayment penalty offers through a broker or an originator". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- Add an issue entry for the question of each finding that `plan.md` lists under "Owner questions", with the default of the plan. Change `specs/regimes/issues/atr.md` only; the next steps change the specification.
- Add the evidence of ATR-F05 to the entry "Annual dollar amounts have no pinned source and no policy source", with the two bands of a false `satisfied`. Do not change the recorded owner decision.
- Add an entry for the one simultaneous loan of the schema and for the fact `higher_priced_mortgage_loan` that no rule compares with `apr` (ATR-F19).
- Record the class 2 answers of the report for "Other qualified mortgage types", "Points and fees cure" and "ATR-PREPAY-PERMITTED for a loan that is exempt from repayment ability". Mark that counsel confirms them.
- Set the three class 3 entries of this step to `open`; (g)(4) and (g)(5) of the prepayment entry stay deferred. In "Refinancing of a non-standard mortgage", record that the 10 percent reading of "materially lower" needs commentary that is not pinned.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each owner question of `plan.md` and each class 2 answer of the report has an entry or a changed entry in the issue file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
