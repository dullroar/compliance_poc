---
id: b-fzd-code
status: done
depends_on: [b-fzd-spec]
touches:
  - compliance_mcp/fzd/*
  - tests/test_fzd_evaluator.py
  - compliance_common/templates/catalog/fzd.yaml
  - specs/regimes/issues/fzd.md
lane: none
gate: python3 scripts/trace_spec.py fzd
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-09T22:41:36Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Make the fzd evaluator, its tests and its templates follow the regime specification

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`. The specification decides. Do not change it.
- `compliance_mcp/fzd/`, `tests/test_fzd_evaluator.py` and `compliance_common/templates/catalog/fzd.yaml`.
- `YBS_CHANGE_CONTROL.md`: the change control of each evaluator.

## Change

- Run `python3 scripts/trace_spec.py fzd`. Each line that it prints is work of this step.
- The evaluator: each rule has the ID, the basis and the outcomes of its requirement. Apply each open entry of the issue file, and set its `Status:` to `applied`. Raise the evaluator version and the pack version as `docs/design/versions-live-in-artifacts.md` says.
- The tests: add a test for each outcome of a requirement that no test produces. A test states the facts of a case and the expected rule outcome.
- The template catalog: each rule entry has the basis of its requirement, and its `cite` is the citations of the requirement, joined with "; ".
- The pack: run `python3 scripts/check_regime_spec.py --export fzd`. List the file under `files:` in `manifest.yaml` as `authorities: authorities.yaml`, and make the evaluator load it with the pack, so that its hash is in each record.
- Repair the tests of this regime that hold a hash or a decision ID.

## Do not change

- `specs/regimes/fzd.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading, and say so under "Resume notes".
- A test of another regime or a shared test. Step `b90-existing-join` repairs the shared tests.
- An expected outcome of an existing test, unless an entry of the issue file says that the old outcome was wrong.

## Done when

- The gate passes: the trace of the regime has no finding.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-09: `python3 scripts/trace_spec.py fzd` gave `ok   fzd: 7 requirements traced (stage code)`.
- 2026-12-09: the full suite (`python3 -m unittest discover -s tests` with `PYTHONPATH=tests`) ran 792 tests with 8 skipped and no failure. `python3 scripts/check_context.py` passed.
- `examiner_limit` of the regime is now 115 words (was 90). The longest full paragraph has 111 words, because `cite` holds all citations of a requirement. See the issue file.

## Resume notes

(none)
