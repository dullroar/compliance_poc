---
id: a00-dependencies
status: done
depends_on: []
touches:
  - requirements.txt
  - requirements-mcp.lock
  - tests/test_mcp_dependency_compat.py
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-pins
requirements: [R11]
agent: script
run: python3 plans/reg-driven-regimes/tools/plan_tool.py pin-dependencies
claimed_by: script cli-default
claimed_at: "2026-12-09T21:29:03Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Set the patched versions of the two packages that have security alerts

A script does this step. It is the first step of the plan (owner, 2026-12-09). See `plans/reg-driven-regimes/reference/dependency-alerts.md`.

On 2026-12-09 GitHub reported seven security alerts for `requirements.txt`: five for `mcp` (fixed in 2.2.0) and two for `anyio` (fixed in 4.14.2, one of them critical). The script changes these texts, and no other:

- `requirements.txt`: `mcp==2.0.0` to `mcp==2.2.0`, and `anyio==4.13.0` to `anyio==4.14.2`;
- `requirements-mcp.lock`: the same two pins, and `mcp-types==2.0.0` to `mcp-types==2.2.0`;
- `tests/test_mcp_dependency_compat.py`: the two versions that the test expects.

The gate reads the files only. It needs no package. The next step gives the run a Python with the new versions and proves that the MCP path works with them.

## Do not change

- Another pin. The author installed the new versions with all other pins of the lock unchanged, and the package check found no conflict.

## Done when

- The gate prints `ok   the requirement files and the version test hold mcp 2.2.0 and anyio 4.14.2`.

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
