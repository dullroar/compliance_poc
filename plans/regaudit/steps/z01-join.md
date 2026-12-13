---
id: z01-join
status: pending
depends_on: [m01-series]
touches:
  - compliance_common/*
  - agents/*
  - orchestrator/*
  - tests/*
  - benchmarks/*
  - sample_loan.json
  - sample_loan_results.json
  - sample_ybs_case.json
  - tests/fixtures/*
  - README.md
  - compliance_mcp/hpml/regime.yaml
  - compliance_mcp/hpml/rules.py
  - compliance_mcp/hpml/pack/authorities.yaml
  - compliance_mcp/ecoa/regime.yaml
  - compliance_mcp/ecoa/rules.py
  - compliance_mcp/ecoa/pack/authorities.yaml
  - compliance_mcp/fzd/regime.yaml
  - compliance_mcp/fzd/rules.py
  - compliance_mcp/fzd/pack/authorities.yaml
  - compliance_mcp/hvcre/regime.yaml
  - compliance_mcp/hvcre/rules.py
  - compliance_mcp/hvcre/pack/authorities.yaml
  - compliance_mcp/fcra/regime.yaml
  - compliance_mcp/fcra/rules.py
  - compliance_mcp/fcra/pack/authorities.yaml
  - compliance_mcp/elig/regime.yaml
  - compliance_mcp/elig/messages.py
  - compliance_mcp/elig/rules.py
  - compliance_mcp/elig/pack/authorities.yaml
  - compliance_mcp/terr/regime.yaml
  - compliance_mcp/terr/rules.py
  - compliance_mcp/terr/pack/authorities.yaml
  - compliance_mcp/hmda/regime.yaml
  - compliance_mcp/hmda/rules.py
  - compliance_mcp/hmda/pack/authorities.yaml
  - compliance_mcp/ybs/regime.yaml
  - compliance_mcp/ybs/rules.py
  - compliance_mcp/ybs/pack/authorities.yaml
  - compliance_mcp/brr/regime.yaml
  - compliance_mcp/brr/rules.py
  - compliance_mcp/brr/pack/authorities.yaml
lane: none
gate: python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --all && python3 scripts/check_wording.py --all --marker && python3 plans/regaudit/tools/plan_tool.py suite
requirements: [R9]
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The shared loan files and the shared tests follow the changed regimes

Write for an agent with no chat history.

## Read first

- `plans/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/regaudit/reference/shared-work.md`: the shared work that the audit and the plan author found before the run.
- The "Record" and "Resume notes" of each step file in `plans/regaudit-*/steps/`: the shared tests and the shared files that the regime workers named.
- `plans/regaudit/reference/regime-decisions.md`, part "Findings with no step".

## Change

- Run the full suite first (`python3 plans/regaudit/tools/plan_tool.py suite`) and list each failing test.
- `sample_loan.json` and `tests/fixtures/loan_every_regime_fails.json`: add the facts that the changed evaluators read, for each regime. The sample loan stays one consistent loan: a fact has the same value in each case object that holds it. The loan of the fixture keeps its purpose: each regime fails in it.
- Do not change a value of the sample loan to make a regime pass. When a changed rule gives another result for the sample loan, decide from the facts of the loan: if the new result is right for those facts, change the expected result in the test and say so under "Record".
- Do the items of `shared-work.md` that name a shared test, a shared loan file or shared code. Leave the items that it marks for another step.
- `sample_loan_results.json`: write it again from a run with code-written text, or remove it and each reference to it.
- Repair each shared test that failed. Keep what the test proves.

## Orchestrator decision (2026-12-13): the regime wording that the shared tests reject

The first attempt left four shared test modules failing (`test_response_catalog`, `test_loan_officer_sheet`, `test_floor_bar`,
`test_code_wording_citations`) because each needs a change to the wording of a regime. The orchestrator decides that this step makes
those changes, as wording only, and does not weaken a test:

- A catalog in `compliance_common/templates/catalog/<key>.yaml`: add the missing field entry (HMDA `assumption`, `reverse_mortgage`,
  `subject_to_reg_z`), make the route of a field agree with the kind of its rule family (YBS `primary_obligor_ids`), write customer
  text in the active voice with the word the catalog uses for the person (HMDA, FZD, BRR), make a referral one sentence of at most
  twenty words (ELIG `lender_kind`), and fix the YBS entity entry. Each entry follows the specification of its regime.
- A citation that names no authority of the record, in a scope note (`compliance_mcp/<key>/regime.yaml`), in a rule message (the
  message string in `compliance_mcp/<key>/rules.py`, not the logic) or in a catalog entry (HPML, ECOA, FZD, HVCRE, FCRA, ELIG, TERR):
  cite a paragraph that the record holds, or add the authority to `pack/authorities.yaml` when its source is already pinned in the
  regime's `pack/sources` or `sources/`. When neither is possible, remove the citation from the wording and list it under "Record" as
  an open item (for example HVCRE `HVCRE-RECLASS-CONDITIONS` and 12 CFR 628.32, which has no pinned source). Do not fetch a source.
- After a change to a regime, its own checks still pass: `python3 scripts/check_regime_spec.py <key> --current`,
  `python3 scripts/check_wording.py <key> --marker`, and its evaluator test.
- List each regime file that changed under "Record", with the test that needed it.

## Do not change

- A regime specification, and the logic of an evaluator (a condition, a number, a result). A regime test file, except a regime test that reads a shared loan file or asserts a text that the decision below lets this step change.
- The protected checks.
- A file outside `touches`. The gate command. A file in `plans/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- The full suite passes.
- The "Record" names each expected result of a shared loan that changed, with the reason.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
