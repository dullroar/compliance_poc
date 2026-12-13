---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/brr.md
  - plans/archive/regaudit-brr/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr
requirements: [R4]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:37:16Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F05, BRR-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/brr.md` and `specs/regimes/brr.md`.

## Change

- The lines of "What You Must Not Do" name the limits of the "Out of scope" lines. The body names the three new CRC rules, the loan designated for secondary market sale, and that a Truth in Lending loan needs no rate review notice.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-brr/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain brr --file plans/archive/regaudit-brr/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr`
Result: `ok brr`; `ok brr: 28 requirements traced (stage code)`. Prompt version 0.1.3. Date: 2026-12-12.

## Resume notes

(none)
