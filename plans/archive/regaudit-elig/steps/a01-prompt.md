---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/elig.md
  - plans/archive/regaudit-elig/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:52:26Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F17, ELIG-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/elig.md` and `specs/regimes/elig.md`.

## Change

- The last bullet of the body names the limits of the new scope note (ELIG-F17). The body names ELIG-PM-BASIS and the rule of each legal entity, calls the Act "the Farm Credit Act of 1971", and does not define "throughput" (ELIG-F23).
- The body states that an aquatic purpose counts with the agricultural purposes (question 6) and that a borrower who will move to the financed rural home gives `review_required` (question 5).

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-elig/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain elig --file plans/archive/regaudit-elig/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain elig` then `PYTHONPATH=tests python3 scripts/trace_spec.py elig`. Result: both pass (prompt version 0.1.3). Date: 2026-12-12.

## Resume notes

- Difference from the step text: the body says "the Farm Credit Act", not "the Farm Credit Act of 1971". The builder refuses the number "1971" (`builders/contract.py:111`: "the evaluator owns the numbers of a regulation"). The step forbids a change to `builders/`.
- Decision needed: allow a statute year in a body, or accept "the Farm Credit Act".
- Done: the last bullets name the limits of the scope note (ELIG-F17); ELIG-PM-BASIS and the rule of each legal entity are named; "throughput" is not defined (ELIG-F23); the body states the aquatic purpose and the review_required result for a borrower who will move to the rural home.
