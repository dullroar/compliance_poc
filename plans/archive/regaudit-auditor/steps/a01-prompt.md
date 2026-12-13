---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/auditor.md
  - plans/archive/regaudit-auditor/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor
requirements: [R4]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:39:55Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F10, AUD-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/auditor.md` and `specs/regimes/auditor.md`.

## Change

- The body uses the definition of "cross-regime finding" of the specification, the date terms of AUD-DATES, and the new rules.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-auditor/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain auditor --file plans/archive/regaudit-auditor/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor`. Result: both parts pass (run as two commands). Date: 2026-12-12. Prompt version 0.3.8.

## Resume notes

(none)
