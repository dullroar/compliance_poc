---
id: a11-pin-sources
status: done
depends_on: [a10-baseline]
touches:
  - compliance_mcp/*/pack/sources/*
  - plans/archive/regaudit/records/fetched-sources.yaml
lane: none
gate: python3 plans/archive/regaudit/tools/fetch_sources.py check
requirements: [R7]
agent: operator
claimed_by: operator
claimed_at: "2026-12-12T15:27:58Z"
evidence: gate passed 2026-12-12 (operator step, driver-verified)
---

# OPERATOR: pin the regulation text that the audit found missing

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.

## Change

- This is an operator step. No agent does it: the loop agents have no web access.
- `python3 plans/archive/regaudit/tools/fetch_sources.py list` shows the sources. They come from the field `sources` of each file in `plans/archive/regaudit/reference/regimes/`.
- On a machine with network access, in the plan worktree of `regaudit`, run `python3 plans/archive/regaudit/tools/fetch_sources.py fetch`. It writes each text to `compliance_mcp/<key>/pack/sources/` and records it in `plans/archive/regaudit/records/fetched-sources.yaml`. It does not change a manifest, so no test changes. One source that fails does not stop the others. Run it again later for the ones that failed: the eCFR service refuses requests at some times.
- Three sources are official interpretations of a whole part (Supplement I to 12 CFR parts 1002, 1003 and 1026). Each file is large. If the owner does not want one in the repository, or a source cannot be fetched, run `python3 plans/archive/regaudit/tools/fetch_sources.py waive <ID> <reason>`. The regime plan then keeps the more restrictive reading and records the open question.
- Commit the new files and the record on the plan branch, then start the driver again.

## Done when

- `python3 plans/archive/regaudit/tools/fetch_sources.py check` passes: each source is fetched or waived.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-12, operator (Claude Opus orchestrator): `python3 plans/archive/regaudit/tools/fetch_sources.py fetch` fetched 73 of 75 sources. Two eCFR requests for `atr` (Supplement I to part 1026 and 12 CFR 1026.36) failed with HTTP 503. `fetch atr` fetched both on the second run. No source is waived. The three Supplement I files are kept (the owner accepted the default). The new files total about 16 MB.
- Gate: `python3 plans/archive/regaudit/tools/fetch_sources.py check` exited with 0 (each of the 75 sources is fetched, with its sha256 recorded).

## Resume notes

(none)
