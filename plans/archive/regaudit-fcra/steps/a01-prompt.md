---
id: a01-prompt
status: done
depends_on: [c01-catalog]
touches:
  - prompts/fcra.md
  - plans/archive/regaudit-fcra/records/prompt-body.md
lane: none
gate: python3 -m builders.build verify-prompts --domain fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra
requirements: [R4]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:29:17Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the prompt of the agent again from the specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `builders/agent_builder.md`: the builder contract. You are the builder.
- `prompts/fcra.md` and `specs/regimes/fcra.md`.

## Change

- The last bullet of the Purpose names the limits of FCRA-F12, as the changed `scope_note` gives them. The body states the open-end timing, the top group of the lender and the conditions of 15 U.S.C. 1681m(b).
- The body also states the two conditions of the prescreened exception, the items of the score information of an adverse action notice, and that an accepted counteroffer is not adverse action.

## Rules of this kind of step

- Write the prompt body to `plans/archive/regaudit-fcra/records/prompt-body.md` as the builder contract says, then run `python3 -m builders.build body --domain fcra --file plans/archive/regaudit-fcra/records/prompt-body.md`. The build adds the header and the standard blocks and refuses a body that breaks a hard rule.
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

Gate: `python3 -m builders.build verify-prompts --domain fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra`
Result: `ok fcra` and `ok fcra: 22 requirements traced (stage code)`. Prompt version is now 0.1.3. Date: 2026-12-12.

## Resume notes

(none)
