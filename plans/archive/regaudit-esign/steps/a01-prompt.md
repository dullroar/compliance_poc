---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/esign.md
  - plans/archive/regaudit-esign/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign
requirements: [R4]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T03:56:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F01, ESIGN-F05, ESIGN-F07, ESIGN-F09, ESIGN-F10, ESIGN-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/esign.md` and `specs/regimes/esign.md`.

## Change

- The Terminology block uses the three statement terms. The body says "has not withdrawn the consent" in place of "the lender stops electronic delivery" (prompt line 34), and that an exempt record is not counted.
- Replace the sentence that each natural person who borrows is a consumer (prompt line 33): a consumer is an individual with a primarily personal, family or household purpose, and a loan with an agricultural or business purpose is not covered.
- The body says that a case holds each consumer who got a required record only in electronic form, and that a record that is not retainable needs a review and is not a recorded failure.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-esign/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain esign --file plans/archive/regaudit-esign/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

## Resume notes

(none)
