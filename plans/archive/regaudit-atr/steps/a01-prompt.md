---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/atr.md
  - plans/archive/regaudit-atr/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr
requirements: [R4]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:09:52Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/atr.md`, part "Known issues review", and `specs/regimes/issues/atr.md`: the deferred issues "Safe harbor and presumption of compliance", "Refinancing of a non-standard mortgage", "Prepayment penalty offers through a broker or an originator". The audit says that each one gives a wrong answer now.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/atr.md` and `specs/regimes/atr.md`.

## Change

- The body says that a paragraph (c) finding on a loan that the file calls a general qualified mortgage is a question for a reviewer, and that the evaluator reads the other-law fact of a prepayment penalty and does not decide the other law.
- The body names the limits of the `scope_note` (ATR-F14).
- The body says that a debt left out of the total with a recorded reason is a question for a reviewer, and that a refinancing with a payment at least 10 percent lower can be exempt from paragraph (c).

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-atr/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain atr --file plans/archive/regaudit-atr/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
- The body says what this agent knows about its regime. It does not hold the output format, a citation that the specification lacks, or a number of the rule pack.
- Raise the patch part of the agent version in the header line.

## Do not change

- `builders/` and the prompt of another agent.
- A citation or a rule ID that the specification does not have.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 -m builders.build verify-prompts --domain atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr`
Result: both parts ok (prompt version 0.1.3; 31 requirements traced). Date: 2026-12-12.

## Resume notes

(none)
