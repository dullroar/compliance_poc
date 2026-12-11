---
id: b-trid-code
status: done
depends_on: [b-trid-spec]
touches:
  - compliance_mcp/trid/*
  - tests/test_trid_evaluator.py
  - compliance_common/templates/catalog/trid.yaml
  - specs/regimes/issues/trid.md
lane: none
gate: python3 scripts/trace_spec.py trid
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-10T00:33:48Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Make the trid evaluator, its tests and its templates follow the regime specification

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`. The specification decides. Do not change it.
- `compliance_mcp/trid/`, `tests/test_trid_evaluator.py` and `compliance_common/templates/catalog/trid.yaml`.
- `YBS_CHANGE_CONTROL.md`: the change control of each evaluator.

## Change

- Run `python3 scripts/trace_spec.py trid`. Each line that it prints is work of this step.
- The evaluator: each rule has the ID, the basis and the outcomes of its requirement. Apply each open entry of the issue file, and set its `Status:` to `applied`. Raise the evaluator version and the pack version as `docs/design/versions-live-in-artifacts.md` says.
- The tests: add a test for each outcome of a requirement that no test produces. A test states the facts of a case and the expected rule outcome.
- The template catalog: each rule entry has the basis of its requirement, and its `cite` is the citations of the requirement, joined with "; ".
- The pack: run `python3 scripts/check_regime_spec.py --export trid`. List the file under `files:` in `manifest.yaml` as `authorities: authorities.yaml`, and make the evaluator load it with the pack, so that its hash is in each record.
- Repair the tests of this regime that hold a hash or a decision ID.

## Do not change

- `specs/regimes/trid.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading, and say so under "Resume notes".
- A test of another regime or a shared test. Step `b90-existing-join` repairs the shared tests.
- An expected outcome of an existing test, unless an entry of the issue file says that the old outcome was wrong.

## Done when

- The gate passes: the trace of the regime has no finding.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09, `python3 scripts/trace_spec.py trid`: exit 0, "10 requirements traced (stage code)".

## Resume notes

No work remains in this step. These points are for step `b90-existing-join`.

- The specification does not name the classification when TRID-SCOPE is `unable_to_determine`. The code gives "Review Required". See the issue file.
- The evaluator has new facts: `consumer_purpose`, the three group facts of a ten percent charge and `tolerance_refund.corrected_disclosure_delivery_date`. It also treats an absent `cd_changes_requiring_new_waiting_period` as not recorded.
- `sample_loan.json` does not record these facts. It is not in `touches` of this step or of `b90`. Its TRID result is now "Review Required". `tests/test_agent_runner.py` expects "TRID Covered". The TRID cases in `tests/test_response_runtime.py` and `tests/test_live_every_regime.py` also fail.
- The full suite (`PYTHONPATH=tests`) had failures outside the tests of this regime. Some of them were failures of the TRID catalog texts and the examiner limit; this step repaired those. `b90` repairs the shared tests. This step did not compare the other failures with the base revision.
- `examiner_limit` in `compliance_mcp/trid/regime.yaml` is now 120 (before: 100). The citation lists made the longest full paragraph 118 words.
- `prompts/trid.md` was not changed. Step `c05-rebuild-prompts` builds it again.
