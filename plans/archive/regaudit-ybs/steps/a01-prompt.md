---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/ybs.md
  - plans/archive/regaudit-ybs/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:04:14Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F07, YBS-F10, YBS-F11, YBS-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/ybs.md` and `specs/regimes/ybs.md`.

## Change

- The body says that the age, experience, income, entity and primary-obligor rules are institution policy that follows FCA Bookletter BL-040 and the FCA FAQ (line 35), and that the evaluator reads recorded facts and no evidence (line 48 against the catalog) (YBS-F11).
- The body says what "Compliant" and "Not Eligible" mean for this regime, and that the review does not test program credit, the territory or the program duties (YBS-F07, YBS-F10, YBS-F12).

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-ybs/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain ybs --file plans/archive/regaudit-ybs/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
- The body says what this agent knows about its regime. It does not hold the output format, a citation that the specification lacks, or a number of the rule pack.
- Raise the patch part of the agent version in the header line.

## Do not change

- `builders/` and the prompt of another agent.
- A citation or a rule ID that the specification does not have.
- `agent_track` in `builders/sources.yaml`. The parent plan changes the name of the agent (see "Not planned").
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 -m builders.build verify-prompts --domain ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs`
Result: both parts pass (prompt version 0.3.9; 11 requirements traced). Date: 2026-12-12.

## Resume notes

(none)
