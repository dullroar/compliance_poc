---
id: z09-memory-sweep
status: done
depends_on: [z08-live-check]
touches:
  - memory/*
  - plans/archive/regaudit/records/memory-sweep.md
  - AGENTS.md
  - README.md
  - docs/*
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-memory-sweep && python3 scripts/build_indexes.py --check && python3 plans/archive/regaudit/tools/plan_tool.py check-counts && python3 scripts/check_context.py
requirements: [R11]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T13:33:13Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each memory file is true after the run

Write for an agent with no chat history.

The owner asked on 2026-12-12 for a memory sweep before the plan is finished and archived. The plan changed the forms of a result, the
regime specifications, the test suite and the way the plans run. A memory that describes the state before the plan misleads the next
agent.

## Read first

- `memory/README.md`, `memory/AGENTS.md`, and every file of `memory/`.
- `plans/archive/regaudit/goal.md`, `plan.md`, `spec.md`, and the "Record" of each step of this plan.
- `plans/archive/regaudit/reference/owner-decisions.md`.
- `README.md`, `AGENTS.md` and `docs/README.md`, for the facts that the memories repeat.

## Change

- Read each file of `memory/` against the repository as it is now. For each statement, ask: is it still true, and does it still help?
  - True and useful: keep it.
  - No longer true: correct it, or mark it as history with its date ("Until 2026-12-11, ..."). Correct a path, a count, a command, a
    time or a default that changed. Known changes of this plan: the tight forms of a result (F1 to F7) and the retired catalog option
    `templates: model`; the full offline suite runs in about 75 seconds in parallel (`plans/archive/regaudit/tools/plan_tool.py suite`), not
    35 minutes; the plans are model-neutral (owner, 2026-12-12: a plan agent step names no agent, and Codex continues on a usage limit),
    while live checks stay Claude only; local models stay out of testing.
  - Two files that say the same thing: merge them, and retire one.
  - No longer useful: retire it (delete the file). Git keeps its history.
- Do not change or remove an owner decision in `owner-standing-decisions.md`. A later decision is a new dated line that names the one it
  replaces.
- Update the `gist` line of each file that you changed, so that it says when to read the file. Run `python3 scripts/build_indexes.py`.
- Fix each link in `AGENTS.md`, `README.md` or `docs/` that points to a retired file. Change nothing else in those files.
- Write the links to the plan folders for their present place (`plans/archive/regaudit/`, `plans/archive/regaudit-<key>/`). The orchestrator moves
  them to `plans/archive/` after step `z10-close` and corrects the links then.
- Write `plans/archive/regaudit/records/memory-sweep.md`: a line `Swept: <date>`, then one line for each file of `memory/` (the index files
  `README.md` and `AGENTS.md` aside): the file name, the outcome (kept, corrected or retired), and in a few words what changed. A retired
  file keeps its line.

## Do not change

- A specification, code and tests.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- An agent with no chat history can act on each memory file without being misled.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 plans/archive/regaudit/tools/plan_tool.py check-memory-sweep && python3 scripts/build_indexes.py --check && python3 plans/archive/regaudit/tools/plan_tool.py check-counts && python3 scripts/check_context.py`
Result: all four checks passed. Date: 2026-12-13.

## Resume notes

(none)
