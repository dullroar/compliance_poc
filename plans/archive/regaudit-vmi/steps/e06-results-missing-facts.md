---
id: e06-results-missing-facts
status: done
depends_on: [e05-inquiry-decisions]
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
claimed_at: "2026-12-12T21:28:40Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The classification and the missing facts of a record tell what is wrong and who has the fact

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F05, VMI-F12, VMI-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`. The specification decides. Do not change it.
- `compliance_mcp/vmi/` and `tests/test_vmi_evaluator.py`.
- `YBS_CHANGE_CONTROL.md` and `docs/design/versions-live-in-artifacts.md`.

## Change

- Add "Prohibited Information Request" and "Policy Exception" to `pack/decision-record.schema.json` and to the verdict of `evaluate_vmi`, as section "Scope" names them. A permitted collection with no other tested duty gives "Not Applicable" (probes P4, P13).
- A record where only VMI-USE or VMI-FIREWALL fails gives "Policy Exception", Determined, Potential Issue (probe P15). Add one test for each of the three classifications of a failed rule, and one for probe Q5 (coverage not determined).
- An answer with a declination reports the missing field `monitoring.items.<item>.answer_or_declination`, route refer. `_required` adds no coverage fact to `missing_facts` when the result is `does_not_apply` (probes P8b, Q2).
- Write under "Resume notes" the classification names that `tests/test_agent_runner.py` and `specs/vmi.md` hold. The parent plan changes those files.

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

Gate: `python3 scripts/check_regime_spec.py vmi --current && PYTHONPATH=tests python3 -m unittest tests.test_vmi_evaluator`. Result: both pass (50 tests OK). Date: 2026-12-12.

## Resume notes

- Classification names for the parent plan (`tests/test_agent_runner.py`, `specs/vmi.md`): "Prohibited Information Request" (a failed VMI-PROHIBITED, VMI-INQUIRY-LIMIT or VMI-SELF-TEST-DISCLOSURE; Determined, Non-Compliant) and "Policy Exception" (only VMI-USE or VMI-FIREWALL failed; Determined, Potential Issue). "VMI Collection Deficiency" stays for other failed regulatory rules. With coverage unknown, any failed rule gives "Unable To Determine" / Unable To Determine / Potential Issue (suite convention S-1, probe Q5).
- "VMI Permitted" with no other tested duty now gives "Not Applicable".
- Missing field for an answer with a declination: `monitoring.items.<item>.answer_or_declination`. A catalog entry routes it to refer.
- `EVALUATOR_VERSION` and the pack version are now 0.8.0. No hash or decision ID in the tests of this regime needed repair.
- The catalog `refer` sentence for a recorded failure (second sentence, VMI-F12) is left to step `c01-catalog`.
- Shared tests that expect "VMI Collection Deficiency" for a VMI policy failure may now fail. The closing steps of plan `regaudit` repair them.
