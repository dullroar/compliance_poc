---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/llim.md
  - plans/archive/regaudit-llim/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain llim && PYTHONPATH=tests python3 scripts/trace_spec.py llim
requirements: [R4]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T04:43:53Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F02, LLIM-F08, LLIM-F09, LLIM-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/llim.md` and `specs/regimes/llim.md`.

## Change

- The sentence on LLIM-COVERAGE says that a recorded violation still needs its plan (LLIM-F02). The abundance of caution sentence concerns a guarantee of the borrower (LLIM-F09).
- Add LLIM-TRANSITION-COMMITMENT. An advance on a recorded commitment made before the 15 percent limit started can be permitted; a reviewer confirms it. An old loan stays in the total of a new loan (LLIM-F08).
- The last bullet of the Purpose adds that the agent does not decide if an old loan alone is a violation, and does not test a limit of the institution's own policy (LLIM-F14).

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-llim/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain llim --file plans/archive/regaudit-llim/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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
