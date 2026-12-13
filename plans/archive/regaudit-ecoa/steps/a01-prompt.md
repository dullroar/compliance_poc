---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/ecoa.md
  - plans/archive/regaudit-ecoa/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:16:31Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/ecoa.md` and `specs/regimes/ecoa.md`.

## Change

- The body states the limits of the scope note and names the duties of part 1002 that the evaluator does not test. Keep the rest of the body; the audit found no defect in it.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-ecoa/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain ecoa --file plans/archive/regaudit-ecoa/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa`
Result: both parts passed (run as two commands; prompt version 0.3.8). Date: 2026-12-12.

## Resume notes

(none)
