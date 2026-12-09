---
id: a05-ybs-source
status: done
depends_on: [a04-rule-trace]
touches:
  - compliance_mcp/ybs/pack/manifest.yaml
  - builders/sources.yaml
  - builders/sources.lock.yaml
  - tests/fixtures/ybs/*
  - tests/test_ybs_evaluator.py
  - tests/test_builders.py
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-ybs-source && python3 -m unittest tests.test_ybs_evaluator tests.test_mcp_contract tests.test_builders tests.test_response_catalog
requirements: [R1]
claimed_by: claude sonnet
claimed_at: "2026-12-09T21:39:18Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Make the fetched text of 12 CFR 614.4165 the regulatory source of the YBS pack

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, part 6 (what the author measured).
- `compliance_mcp/ybs/pack/manifest.yaml` and `YBS_CHANGE_CONTROL.md`.
- `plans/reg-driven-regimes/reference/fetched-sources.yaml`, the entry of regime `ybs`.

## Why

The regulatory source of the YBS pack is `12-cfr-614-4165-extract.md`, a summary that a reviewer wrote. A quote of a regime specification must be text of the regulation. Step `a03-sources` fetched the section to `compliance_mcp/ybs/pack/sources/12-cfr-614-4165.xml`.

## Change

- `compliance_mcp/ybs/pack/manifest.yaml`: the regulatory source of 12 CFR 614.4165 names the fetched XML file, with the `id`, `url`, `retrieved_date`, `issue_date` and `sha256` of the record `fetched-sources.yaml`. Keep the summary file in the folder as a review aid. It is no longer a source.
- `builders/sources.lock.yaml` and `builders/sources.yaml`: make the YBS entry agree with the manifest (the snapshot path is the XML file).
- Repair each test and fixture that holds a hash or a decision ID of the YBS pack. Do not change an expected classification or an expected rule outcome.

## Do not change

- A YBS rule, threshold or policy file. The evaluator decides the same results as before.

## Done when

- The gate passes. `python3 plans/reg-driven-regimes/tools/plan_tool.py check-ybs-source` prints `ok`.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

2026-12-09: `python3 plans/reg-driven-regimes/tools/plan_tool.py check-ybs-source && python3 -m unittest tests.test_ybs_evaluator tests.test_mcp_contract tests.test_builders tests.test_response_catalog` exited with 0 (47 tests).

- The manifest and the lock now name the fetched XML file. `builders/sources.yaml` named it before this step and did not change.
- The normalized text of the XML file has the same hash as the lock entry. Thus, only the lock date and URL changed.
- No test or fixture held a hash or a decision ID of the YBS pack. No rule, threshold or policy file changed.

## Resume notes

(none)
