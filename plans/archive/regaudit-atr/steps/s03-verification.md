---
id: s03-verification
status: done
depends_on: [s02-consideration]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:34:30Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each factor that the determination relies on has a verification requirement

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F03, ATR-F07, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- In the three ATR-VERIFY-* requirements, a record that a person other than the consumer, the creditor, the broker or their agents prepared or reviewed is a third-party record (1026.43(b)(13)(i)). Add the facts `record_reviewed_by` and the party `mortgage_broker_agent`.
- Add ATR-VERIFY-OBLIGATIONS, ATR-VERIFY-SIMULTANEOUS-LOAN and ATR-VERIFY-CREDIT-HISTORY, each with the quote of 1026.43(c)(3) and the record definitions of (b)(13). Give the record facts of each and the outcome for each case.
- List the words of `record_type` that the rules read, as a closed list (ATR-F19, the first note).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probe cases P6, Q4 and Q5 of the report each have an outcome that the specification states.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py atr` then `PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`.
- Result: `ok atr: 29 requirements`, then `ok atr: 29 requirements traced (stage spec)`.
- Date: 2026-12-12.
- Outcomes that the specification states: P6 (a record that an accountant reviewed) gives `satisfied`. Q4 (record type `tax_return`, a word outside the closed list) gives `unable_to_determine`; `filed_tax_return` gives `satisfied`. Q5 (a property tax with no record) gives `not_satisfied` for `ATR-VERIFY-OBLIGATIONS`.
- The step kept `revision: 5`, because step s02 already raised it.

## Resume notes

(none)
