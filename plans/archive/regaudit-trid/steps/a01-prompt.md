---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/trid.md
  - plans/archive/regaudit-trid/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T19:01:12Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F01, TRID-F05, TRID-F07, TRID-F11, TRID-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/trid.md` and `specs/regimes/trid.md`.

## Change

- The body uses "creditor business day" and "specific business day" as the record does, names the presumption of receipt and the evidence of earlier receipt, the natural-person test, and the limits of the scope note.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-trid/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain trid --file plans/archive/regaudit-trid/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate run as two commands (the compound form was denied by the shell): `python3 -m builders.build verify-prompts --domain trid` gave `ok trid`; `PYTHONPATH=tests python3 scripts/trace_spec.py trid` gave `ok trid: 10 requirements traced (stage code)`. Date: 2026-12-12. Prompt version 0.1.9.

## Resume notes

(none)
