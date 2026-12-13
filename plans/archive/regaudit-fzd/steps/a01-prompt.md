---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/fzd.md
  - plans/archive/regaudit-fzd/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:04:48Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F01, FZD-F06, FZD-F07, FZD-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/fzd.md` and `specs/regimes/fzd.md`.

## Change

- Add the FEMA servicer notice to the Purpose sentence, and say that exempt loans of 614.4932, transactions before the start date and a loan that the institution services itself are handled as the specification says. The audit found no other fault in the body.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-fzd/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain fzd --file plans/archive/regaudit-fzd/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd`
Result: both parts passed (run as two commands): `ok fzd`, `ok fzd: 8 requirements traced (stage code)`. Prompt version 0.3.8. Date: 2026-12-12.

## Resume notes

(none)
