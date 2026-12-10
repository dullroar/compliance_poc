---
id: b-vmi-code
status: done
depends_on: [b-vmi-spec]
touches:
  - compliance_mcp/vmi/*
  - tests/test_vmi_evaluator.py
  - compliance_common/templates/catalog/vmi.yaml
  - specs/regimes/issues/vmi.md
lane: none
gate: python3 scripts/trace_spec.py vmi
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-10T00:20:32Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Make the vmi evaluator, its tests and its templates follow the regime specification

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`. The specification decides. Do not change it.
- `compliance_mcp/vmi/`, `tests/test_vmi_evaluator.py` and `compliance_common/templates/catalog/vmi.yaml`.
- `YBS_CHANGE_CONTROL.md`: the change control of each evaluator.

## Change

- Run `python3 scripts/trace_spec.py vmi`. Each line that it prints is work of this step.
- The evaluator: each rule has the ID, the basis and the outcomes of its requirement. Apply each open entry of the issue file, and set its `Status:` to `applied`. Raise the evaluator version and the pack version as `docs/design/versions-live-in-artifacts.md` says.
- The tests: add a test for each outcome of a requirement that no test produces. A test states the facts of a case and the expected rule outcome.
- The template catalog: each rule entry has the basis of its requirement, and its `cite` is the citations of the requirement, joined with "; ".
- The pack: run `python3 scripts/check_regime_spec.py --export vmi`. List the file under `files:` in `manifest.yaml` as `authorities: authorities.yaml`, and make the evaluator load it with the pack, so that its hash is in each record.
- Repair the tests of this regime that hold a hash or a decision ID.

## Do not change

- `specs/regimes/vmi.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading, and say so under "Resume notes".
- A test of another regime or a shared test. Step `b90-existing-join` repairs the shared tests.
- An expected outcome of an existing test, unless an entry of the issue file says that the old outcome was wrong.

## Done when

- The gate passes: the trace of the regime has no finding.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/trace_spec.py vmi` exit 0, "12 requirements traced (stage code)".

## Resume notes

No work of this step remains. Notes for `b90-existing-join`:

- `tests/test_auditor_evaluator.py`, test `test_all_clear_with_a_missing_agent_is_unable_to_determine_not_pass`, now fails. Its clean VMI case records a marital status request with no `terms_valid`. VMI-MARITAL-TERMS gives `unable_to_determine` for that fact. The repair is to add `terms_valid: true` to that case.
- The other shared tests that this step ran pass (316 tests, 1 failure).
- `specs/regimes/issues/vmi.md` has one open entry that a person must confirm: "VMI-PROHIBITED facts that contradict each other".
