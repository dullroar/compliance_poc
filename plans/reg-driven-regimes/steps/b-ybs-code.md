---
id: b-ybs-code
status: done
depends_on: [b-ybs-spec]
touches:
  - compliance_mcp/ybs/*
  - tests/test_ybs_evaluator.py
  - compliance_common/templates/catalog/ybs.yaml
  - specs/regimes/issues/ybs.md
  - tests/fixtures/ybs/*
lane: none
gate: python3 scripts/trace_spec.py ybs
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-10T00:47:51Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Make the ybs evaluator, its tests and its templates follow the regime specification

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`. The specification decides. Do not change it.
- `compliance_mcp/ybs/`, `tests/test_ybs_evaluator.py` and `compliance_common/templates/catalog/ybs.yaml`.
- `YBS_CHANGE_CONTROL.md`: the change control of each evaluator.

## Change

- Run `python3 scripts/trace_spec.py ybs`. Each line that it prints is work of this step.
- The evaluator: each rule has the ID, the basis and the outcomes of its requirement. Apply each open entry of the issue file, and set its `Status:` to `applied`. Raise the evaluator version and the pack version as `docs/design/versions-live-in-artifacts.md` says.
- The tests: add a test for each outcome of a requirement that no test produces. A test states the facts of a case and the expected rule outcome.
- The template catalog: each rule entry has the basis of its requirement, and its `cite` is the citations of the requirement, joined with "; ".
- The pack: run `python3 scripts/check_regime_spec.py --export ybs`. List the file under `files:` in `manifest.yaml` as `authorities: authorities.yaml`, and make the evaluator load it with the pack, so that its hash is in each record.
- Repair the tests of this regime that hold a hash or a decision ID.

## Do not change

- `specs/regimes/ybs.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading, and say so under "Resume notes".
- A test of another regime or a shared test. Step `b90-existing-join` repairs the shared tests.
- An expected outcome of an existing test, unless an entry of the issue file says that the old outcome was wrong.

## Done when

- The gate passes: the trace of the regime has no finding.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/trace_spec.py ybs` gave `ok   ybs: 9 requirements traced (stage code)`.
- 2026-12-09: `python3 -m unittest tests.test_ybs_evaluator tests.test_response_catalog tests.test_mcp_contract tests.test_mcp_server_runtime tests.test_regime_method` ran 54 tests with no failure. The full suite was stopped before it completed. Step `b90-existing-join` runs it.
- The entity of `sample_ybs_case.json` now gets "Review Required" (see the issue file).

## Resume notes

(none)
