---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/hmda.md
  - plans/archive/regaudit-hmda/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:41:22Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F11, HMDA-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/hmda.md` and `specs/regimes/hmda.md`.

## Change

- Add "NMLSR" and "HOEPA" to the Terminology line of `prompts/hmda.md` if the new messages use them, and use "partially exempt transaction". Name the agricultural-purpose exclusion with both prongs in the Purpose part.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-hmda/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain hmda --file plans/archive/regaudit-hmda/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda`
Result: both parts passed (run as two commands). `verify-prompts`: ok hmda. `trace_spec`: 58 requirements traced. Date: 2026-12-12.
Change: body built to `prompts/hmda.md` version 0.4.7. Terminology adds NMLSR and HOEPA and "partially exempt transaction". The Purpose part names both prongs of the agricultural-purpose exclusion.

## Resume notes

(none)
