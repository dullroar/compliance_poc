---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/respa.md
  - plans/archive/regaudit-respa/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa
requirements: [R4]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:22:53Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F18, RESPA-F20, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/respa.md` and `specs/regimes/respa.md`.

## Change

- The body names the good faith estimate as out of scope, says that the business day, the affiliate relationship and the kind of payment are recorded facts, and uses "settlement", not "closing".
- The body says that a failed condition of the affiliated business exemption is the loss of the exemption, and that the narrative names a violation of section 8 only when the record holds a thing of value from the arrangement.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-respa/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain respa --file plans/archive/regaudit-respa/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa`
Result: `ok respa` and `ok respa: 26 requirements traced (stage code)`. Prompt version 0.1.3. Date: 2026-12-12.
Note: the build refuses the digit 8, so the body says "the referral and fee prohibition" for section 8.

## Resume notes

(none)
