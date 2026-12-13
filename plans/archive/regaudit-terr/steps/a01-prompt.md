---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/terr.md
  - plans/archive/regaudit-terr/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:43:49Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-terr/goal.md` and `plans/archive/regaudit-terr/plan.md`.
- `plans/archive/regaudit/reference/audits/terr.md`: the findings TERR-F03, TERR-F05, TERR-F06, TERR-F07, TERR-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/terr.md` and `specs/regimes/terr.md`.

## Change

- The body names loan purchases and leases under "What You Must Not Do", uses one term for "timely", and says how the record names unrecorded and planned institutions and the finding of the lender.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-terr/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain terr --file plans/archive/regaudit-terr/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain terr && PYTHONPATH=tests python3 scripts/trace_spec.py terr`
Result: both parts ok (run as two commands). Prompt version 0.1.3. Date: 2026-12-12.

## Resume notes

(none)
