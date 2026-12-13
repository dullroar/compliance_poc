---
id: a01-install-checker
status: done
depends_on: []
touches:
  - scripts/check_wording.py
  - scripts/AGENTS.md
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-install && python3 scripts/check_wording.py --all --report && python3 scripts/build_indexes.py --check
requirements: [R2]
agent: script
run: python3 plans/archive/regaudit/tools/plan_tool.py install && python3 scripts/build_indexes.py
claimed_by: script cli-default
claimed_at: "2026-12-12T08:28:54Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Install the wording checker as a protected script

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.

## Change

- This is a script step. The driver copies `plans/archive/regaudit/acceptance/check_wording.py` to `scripts/check_wording.py` and builds the script index again.
- The gate runs the checker for each regime in report mode. It prints the count of wording findings before the work. The count is not zero, and the gate does not fail on it.

## Done when

- `scripts/check_wording.py` is an exact copy of the file in `acceptance/`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
