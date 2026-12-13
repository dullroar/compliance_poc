---
id: e05-inquiry-decisions
status: done
depends_on: [e04-channels]
touches:
  - compliance_mcp/vmi/*
  - tests/test_vmi_evaluator.py
  - tests/fixtures/regimes/vmi.json
  - specs/regimes/issues/vmi.md
  - compliance_common/templates/catalog/vmi.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:27:12Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The evaluator tests the self-test disclosure and the terms of an inquiry under the community property exception

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F08, VMI-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`. The specification decides. Do not change it.
- `compliance_mcp/vmi/` and `tests/test_vmi_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add `self_test_disclosure_given` (boolean) to `inquiry_permissions` in `compliance_mcp/vmi/pack/input.schema.json`. Its description names the four statements of 1002.5(b)(1)(i) to (iv). Add the rule VMI-SELF-TEST-DISCLOSURE to `_not_required_rules` in `rules.py`, with the missing fact.
- In `evaluate_vmi`, run `_marital_terms_rule` also when the application is individual unsecured credit and `community_property` is true.
- Add tests: the disclosure true, false and not recorded with `self_test` true; no VMI-SELF-TEST-DISCLOSURE result without `self_test`; `terms_valid` true, false and not recorded with `community_property` true; no VMI-MARITAL-TERMS result when `community_property` is false or not recorded.
- Add the catalog entries that the tests need. The field `inquiry_permissions.self_test_disclosure_given` has the route refer, because it is a fact about what the institution did.

## Rules of this kind of step

- Run `python3 scripts/check_regime_spec.py --export vmi` first: it writes the authorities of the pack from the specification.
- Add or change a test for each changed outcome. A test states the facts of a case and the expected rule outcome. Change an expected outcome of an existing test only where the audit finding or the issue file says that the old outcome was wrong.
- When a new rule or a new input field needs a catalog entry for the tests of this regime to pass, add the entry in the form of `plans/archive/regaudit/reference/formats.md`, part F2.
- Raise `EVALUATOR_VERSION` and the pack version, and repair the tests of this regime that hold a hash or a decision ID.
- A later evaluator step does the other changes of the specification. Do the findings of this step only. A rule or an outcome that the specification has and the code lacks can stay open, if no finding of this step names it.

## Do not change

- `specs/regimes/vmi.md`. If it is wrong or unclear, add an entry to the issue file, build the more restrictive reading and say so under "Resume notes".
- A test of another regime, a shared test, `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`. The closing steps of plan `regaudit` repair the shared files.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator`
Result: both parts pass (45 tests OK). Date: 2026-12-12.
Changes: EVALUATOR_VERSION and pack version 0.7.0. New field `inquiry_permissions.self_test_disclosure_given`. New rule VMI-SELF-TEST-DISCLOSURE. VMI-MARITAL-TERMS also runs under the community property exception. New tests. New catalog rule and field entries.

## Resume notes

- The classification "Prohibited Information Request" for a failed VMI-PROHIBITED, VMI-INQUIRY-LIMIT or VMI-SELF-TEST-DISCLOSURE is not in this step. A failed rule still gives "VMI Collection Deficiency". A later step does it.
