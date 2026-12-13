---
id: z10-close
status: done
depends_on: [z09-memory-sweep]
touches:
  - plans/archive/regaudit/spec.md
  - plans/archive/regaudit/plan.md
  - plans/AGENTS.md
lane: none
gate: grep -q '^Status: complete' plans/archive/regaudit/spec.md && python3 scripts/check_context.py
requirements: [R12]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T13:34:44Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Close the plan specification

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/spec.md` and the "Record" of each step of this plan.

## Change

- `plans/archive/regaudit/spec.md`: set the status line to `Status: complete (<date>)` with two sentences on the result. Fill "Exceptions and retirements": each test whose expected outcome changed in this plan or in a regime plan, with the case that applies (the steps recorded them). Say which requirements were met with a limit, if one was.
- `plans/archive/regaudit/plan.md`: add a part "After the run" with the numbers of `records/measure-opening.json` and `records/measure-final.json` in one small table, and the items that wait for the owner.
- Do not change a requirement or a protected check. This step records; it does not decide.

## Do not change

- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- The status of the specification is complete, and the open items for the owner are in one list.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `grep -q '^Status: complete' plans/archive/regaudit/spec.md && python3 scripts/check_context.py`
Result: exit 0 on 2026-12-13. `spec.md` has the status and the part "Exceptions and retirements". `plan.md` has the table of the two measures and the list for the owner. The list of changed tests comes from the "Record" of the regime step files that name a changed outcome; a regime plan that recorded none has no entry.

## Resume notes

(none)
