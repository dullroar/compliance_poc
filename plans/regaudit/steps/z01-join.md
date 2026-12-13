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

## Do not change

- A regime specification, an evaluator, a catalog and a regime test file, except a regime test that reads a shared loan file.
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

State: partial. The gate parts `check_regime_spec`, `trace_spec` and `check_wording` pass. The suite fails in 4 of 68 modules (`test_code_wording_citations`, `test_floor_bar`, `test_loan_officer_sheet`, `test_response_catalog`). Each remaining failure needs a change to a file that this step must not change: a catalog, a scope note in `regime.yaml`, or an evaluator message.

- Failing command: `python3 plans/regaudit/tools/plan_tool.py suite` (exit 1, first error: `test_response_catalog` field `hmda:assumption` has only the generic entry)
- Working revision: the commit of this step file
- Observed phase: gate
- Saved work: the commit of this step file (shared loans, shared tests, shared code, `sample_loan_results.json`)
- Missing permission or path: none. A decision is missing: who changes the regime files below.
- Next verification: `python3 plans/regaudit/tools/plan_tool.py suite`

Done in this step:

- `sample_loan.json`: the score cutoff of `fcra_case` is 740 (the score 720 is below it); two consumers with notice facts; `elig_case` and `cev_case` `transaction_date` is 2024-04-10 (the credit decision); `fzd_case` is a designated loan (zone AE, NFIP policy, notice, escrow); `collateral_information` says zone AE and that only the dwelling is in the area; the flood premium (100 a month) is in the `respa_case` escrow (annual 6600, monthly 550) and in `atr_case` (a second obligation, total 4720, DTI 39.33, also in `hmda_case`).
- `tests/fixtures/loan_every_regime_fails.json`: zone AE, the same DTI as the sample, `hvcre_case` closing date 2026-01-01.
- `sample_loan_results.json`: written again from a run with code-written text, for the 18 regimes and the auditor.
- Expected results of the sample loan that changed in `tests/test_agent_runner.py`: `hvcre` Non-HVCRE with Not Applicable (the loan closed before the effective date); `atr` Compliant (the amounts of 2024 are in the pack); `fcra` Compliant (the rules of the disclosure are reached); `fzd` Flood Insurance Required with Compliant (the sample is a designated loan). `test_agent_parity.py` gives `hvcre` a good-order case, as for `hpml`, `fzd`, `mla` and `esign`.
- Shared code: `narrative.py` keeps the scope note only when the narrative stays within the sentence limit; `examiner.findings` and `loan_officer._findings` include a rule of the whole case (the YBS obligor rules) and a rule that only a subject holds; `compress_citations` names the title of each statute section (a bare statute section is not a citation that the checker can read); `benchmarks/floor_sweep.py` skips a referral with no `refer` text (the tight form).
- Shared tests repaired: old YBS fields and rule IDs, the golden texts, the decline wording, the glob rules of the field entries, the tight form (no `refer`), "U.S.C." in the sentence split, the Supplement I citations, the YBS, E-SIGN and auditor rule ID families of `response_fixtures.py`, the HMDA, YBS and floor tests.

Left, each needs a decision of the regime owner (do not weaken the test):

- `test_response_catalog`: (1) `compliance_common/templates/catalog/hmda.yaml` has no field entry for `assumption`, `reverse_mortgage` and `subject_to_reg_z`; (2) `catalog/ybs.yaml`: the field `primary_obligor_ids` has route `customer`, and its rule family `YBS-CASE-*-OBLIGORS` has kind R; (3) `catalog/hvcre.yaml`: `HVCRE-RECLASS-CONDITIONS` cites 12 CFR 628.32, which has no pinned source.
- `test_loan_officer_sheet` and `test_floor_bar`: customer text in the passive voice or with the word "borrower": `hmda` `lar.manufactured_home_secured_property_type`, `fzd` `insurance.coverage_amount` and `insurance.personal_property_coverage_amount`, `brr` `borrower_farmer_rancher_or_aquatic`; `elig` `lender_kind` has a referral of two sentences; `ybs` `annual_gross_cash_farm_income` of an entity has no rule: the field entry names `YBS-PERSON-SMALL-INCOME`, and the entity gives `YBS-ENTITY-SMALL-ATTRIBUTION`.
- `test_code_wording_citations`: a citation in the scope note (`regime.yaml`) or in a message is not an authority of the record for `hpml`, `ecoa`, `fzd`, `hvcre`, `fcra`, `elig` and `terr`.
