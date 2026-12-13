---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/cev.md
  - plans/archive/regaudit-cev/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev
requirements: [R4]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:07:52Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F01, CEV-F02, CEV-F04, CEV-F05, CEV-F10, CEV-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/cev.md` and `specs/regimes/cev.md`.

## Change

- The body defines the transaction value as the specification does and says that a lease of real property gives `unable_to_determine`. Remove the sentence "It is not the value of the collateral" where it is false (CEV-F05).
- The body names the limits of the scope note, says that a credential alone is not qualification, and says that a part in the credit decision fails independence for the primary security (CEV-F10, CEV-F04, CEV-F01).
- The body says that the abundance of caution exception is read for each real property item, that a statutorily required lien does not meet it, and that a loan with a consumer purpose is not a business loan (CEV-F02, CEV-F11).

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-cev/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain cev --file plans/archive/regaudit-cev/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev`
Result: both parts ran with exit 0 (`ok   cev`; `ok   cev: 24 requirements traced (stage code)`). Prompt version is now 0.1.3. Date: 2026-12-12.

## Resume notes

(none)
