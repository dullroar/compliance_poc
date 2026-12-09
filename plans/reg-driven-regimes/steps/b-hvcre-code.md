---
id: b-hvcre-code
status: done
depends_on: [b-hvcre-spec]
touches:
  - compliance_mcp/hvcre/*
  - tests/test_hvcre_evaluator.py
  - compliance_common/templates/catalog/hvcre.yaml
  - specs/regimes/issues/hvcre.md
lane: none
gate: python3 scripts/trace_spec.py hvcre
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-09T23:34:14Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Make the hvcre evaluator, its tests and its templates follow the regime specification

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`. The specification decides. Do not change it.
- `compliance_mcp/hvcre/`, `tests/test_hvcre_evaluator.py` and `compliance_common/templates/catalog/hvcre.yaml`.
- `YBS_CHANGE_CONTROL.md`: the change control of each evaluator.

## Change

- Run `python3 scripts/trace_spec.py hvcre`. Each line that it prints is work of this step.
- The evaluator: each rule has the ID, the basis and the outcomes of its requirement. Apply each open entry of the issue file, and set its `Status:` to `applied`. Raise the evaluator version and the pack version as `docs/design/versions-live-in-artifacts.md` says.
- The tests: add a test for each outcome of a requirement that no test produces. A test states the facts of a case and the expected rule outcome.
- The template catalog: each rule entry has the basis of its requirement, and its `cite` is the citations of the requirement, joined with "; ".
- The pack: run `python3 scripts/check_regime_spec.py --export hvcre`. List the file under `files:` in `manifest.yaml` as `authorities: authorities.yaml`, and make the evaluator load it with the pack, so that its hash is in each record.
- Repair the tests of this regime that hold a hash or a decision ID.

## Do not change

- `specs/regimes/hvcre.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading, and say so under "Resume notes".
- A test of another regime or a shared test. Step `b90-existing-join` repairs the shared tests.
- An expected outcome of an existing test, unless an entry of the issue file says that the old outcome was wrong.

## Done when

- The gate passes: the trace of the regime has no finding.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- `python3 scripts/trace_spec.py hvcre`: `ok   hvcre: 9 requirements traced (stage code)`, 2026-12-09.

## Resume notes

- No work of this step remains.
- The specification has two sentences that disagree: a facility with a reclassification that is not decided, and with a part of the definition recorded as false. The code builds the more restrictive reading (Potential HVCRE, review). See `specs/regimes/issues/hvcre.md`.
- `examiner_limit` of the regime is now 110 words (was 90). See the issue file.
- Some facts of existing tests changed because the issue file says that the old reading was wrong (for example, reclassification now needs substantial completion and sufficient cash flow).
- For step `b90-existing-join`: in the full suite (815 tests, 2026-12-09) one test fails, `test_all_clear_with_a_missing_agent_is_unable_to_determine_not_pass` in `tests/test_auditor_evaluator.py`. The cause is the ECOA result `ECOA-NOTICE-RECIPIENT unable_to_determine`, not this regime.
- For step `b90-existing-join`: `tests/fixtures/loan_every_regime_fails.json` does not record the new HVCRE facts (for example `secured_by_land_or_improved_real_property`). Its HVCRE result is now `unable_to_determine` at the definition. The tests pass.
