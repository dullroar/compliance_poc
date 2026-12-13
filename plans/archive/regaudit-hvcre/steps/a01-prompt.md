---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/hvcre.md
  - plans/archive/regaudit-hvcre/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:27:40Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F01, HVCRE-F03, HVCRE-F07, HVCRE-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/hvcre.md` and `specs/regimes/hvcre.md`.

## Change

- The body names the rule HVCRE-RECLASS-CONDITIONS, says what the compliance result means for a definition, and says that the record shows the loan category and the limit used.
- The body names HVCRE-IMPLEMENTATION as a policy rule from FCA guidance. The narrative says so when a Non-HVCRE result rests on that rule, and it names a material change that makes a loan of an earlier date a new exposure.
- Keep the bullet "Say which facts the case supplied and the evaluator did not check" (`prompts/hvcre.md:35`) only if the record now carries those facts; else remove it.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-hvcre/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain hvcre --file plans/archive/regaudit-hvcre/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre`
Result: pass (`ok   hvcre`; `ok   hvcre: 11 requirements traced (stage code)`). The two parts ran as separate commands.
Date: 2026-12-12. Prompt version 0.3.8. The bullet on supplied facts stays, because the record carries `facts_used`.

## Resume notes

(none)
