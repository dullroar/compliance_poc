---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/mla.md
  - plans/archive/regaudit-mla/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla
requirements: [R4]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:57:08Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F12, MLA-F13, MLA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/mla.md` and `specs/regimes/mla.md`.

## Change

- The body uses the terms of the specification ("creditor", "obligation", "covered borrower", one name of the database) at prompt lines 34, 40 and 46.
- The body states the same limits as the `scope_note`. It says that Regulation Z decides the primary purpose and that the proceeds test is an institution aid.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-mla/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain mla --file plans/archive/regaudit-mla/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla`
Result: `ok mla` and `ok mla: 23 requirements traced (stage code)`. Prompt version 0.1.3. Date: 2026-12-12.

## Resume notes

(none)
