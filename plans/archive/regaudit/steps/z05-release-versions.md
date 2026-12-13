---
id: z05-release-versions
status: done
depends_on: [z04-traceability]
touches:
  - prompts/*
  - builders/agent_builder.md
  - builders/mcp_builder.md
  - tests/*
  - agent_prompts.py
  - YBS_CHANGE_CONTROL.md
  - docs/design/versions-live-in-artifacts.md
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-versions && python3 -m builders.build verify-prompts && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R10]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T08:35:49Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each built agent and each builder has the agent version 1.0.0

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/owner-decisions.md`, the part on the release version.
- `compliance_common/versioning.py` (`set_prompt_version`) and `docs/design/versions-live-in-artifacts.md`.

## Change

- Set the agent version in the header line of each file in `prompts/` and of both builder prompts to `1.0.0`. Use `compliance_common.versioning.set_prompt_version`. Change nothing else in those files.
- Do not change `EVALUATOR_VERSION` or a pack version. They follow their own changes.
- Repair the tests that hold a prompt version or a prompt hash.
- `docs/design/versions-live-in-artifacts.md`: add three sentences. The release 1.0.0 of the repository is the state after plan `regaudit`. Each built agent has the agent version 1.0.0 in that release. The owner puts the tag `v1.0.0` on the merge commit.

## Do not change

- The body of a prompt.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- `python3 plans/archive/regaudit/tools/plan_tool.py check-versions` passes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 plans/archive/regaudit/tools/plan_tool.py check-versions && python3 -m builders.build verify-prompts && python3 plans/archive/regaudit/tools/plan_tool.py suite`
Result: check-versions ok (22 prompts at 1.0.0), verify-prompts ok (20), suite 2133 tests, no failure. Date: 2026-12-13.

## Resume notes

(none)
