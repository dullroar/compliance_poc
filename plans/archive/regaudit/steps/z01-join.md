---
id: z01-join
status: done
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
gate: python3 scripts/check_regime_spec.py --all --current && PYTHONPATH=tests python3 scripts/trace_spec.py --all && python3 scripts/check_wording.py --all --marker && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R9]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T08:25:21Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The shared loan files and the shared tests follow the changed regimes

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/shared-work.md`: the shared work that the audit and the plan author found before the run.
- The "Record" and "Resume notes" of each step file in `plans/archive/regaudit-*/steps/`: the shared tests and the shared files that the regime workers named.
- `plans/archive/regaudit/reference/regime-decisions.md`, part "Findings with no step".

## Change

- Run the full suite first (`python3 plans/archive/regaudit/tools/plan_tool.py suite`) and list each failing test.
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
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- The full suite passes.
- The "Record" names each expected result of a shared loan that changed, with the reason.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate (2026-12-13): `check_regime_spec --all --current` ok (19 regimes); `trace_spec --all` ok (19 regimes); `check_wording --all --marker` ok; suite: 2132 tests in 68 modules, failed: none.

Expected results of the shared loans that changed (see the first attempt notes below): `hvcre` Non-HVCRE with Not Applicable (the loan closed before the effective date); `atr` Compliant (the amounts of 2024 are in the pack); `fcra` Compliant (the rules of the disclosure are reached); `fzd` Flood Insurance Required with Compliant (the sample is a designated loan).

The HVCRE cite conflict is resolved: the cite of `HVCRE-RECLASS-CONDITIONS` is the traced text, and FR-adopted sections count as pinned. Open items (no pinned source): 12 CFR 613.3010(c) and (d) in the ELIG scope note, 12 CFR 614.4070(d) in the TERR scope note, 12 CFR 614.4260(c) in the HVCRE scope note, section 609(g) in FCRA wording. Regime wording files that changed are listed in the notes of the second attempt.

## Resume notes (fourth attempt, 2026-12-13)

State: blocked on one conflict between two gate parts. `elig/messages.py` is fixed. `check_regime_spec --all --current`, `check_wording --all --marker` and the suite (68 modules) pass, and `trace_spec --all` passes for 18 of 19 regimes (the YBS catalog cite is now the traced text).

The conflict: `trace_spec` requires the cite of `HVCRE-RECLASS-CONDITIONS` in `compliance_common/templates/catalog/hvcre.yaml` to be `12 CFR 628.2, HVCRE exposure paragraph (6); 89 FR 25117, 25130, 12 CFR 628.32(j) as adopted`. `tests/test_response_catalog.py` (regulation entries cite a pinned section) rejects 12 CFR 628.32, which has no pinned source. The catalog holds the cite without 628.32(j), so the suite passes and `trace_spec` fails for `hvcre`. Both cannot pass without a change to a protected check, to the HVCRE specification, or a pinned source for 12 CFR 628.32.

- Failing command: `python3 scripts/trace_spec.py --all` (exit 1, `FAIL hvcre: catalog entry HVCRE-RECLASS-CONDITIONS: 'cite' must be '... 12 CFR 628.32(j) as adopted'`)
- Working revision: the commit of this step file
- Observed phase: gate
- Saved work: this commit
- Missing permission or path: a decision. Either pin a source for 12 CFR 628.32 (adds `628.32` to the pinned set), or change the HVCRE specification so that the cite omits 628.32(j).
- Next verification: `python3 scripts/trace_spec.py --all`, then `python3 plans/archive/regaudit/tools/plan_tool.py suite`

Expected results of the shared loans: no change in this attempt.

## Resume notes (third attempt, 2026-12-13)

State: blocked. The one remaining fix is in `compliance_mcp/elig/messages.py` line 309, which is outside `touches`. No other file holds the string. The orchestrator must add `compliance_mcp/elig/messages.py` to `touches`. Then a worker changes the line to "The lender relies on the criteria of the Act for rural home loans; a reviewer judges whether the home meets them." and runs the suite and `trace_spec`.

- Failing command: `python3 plans/archive/regaudit/tools/plan_tool.py suite` (exit 1, `test_code_wording_citations`, `ELIG-RURAL-PRICE`)
- Working revision: the commit of this step file
- Observed phase: scope
- Saved work: earlier commits on this branch
- Missing permission or path: `compliance_mcp/elig/messages.py` in `touches`
- Next verification: `python3 plans/archive/regaudit/tools/plan_tool.py suite`

## Resume notes (second attempt, 2026-12-13)

State: partial. One suite failure remains: `test_code_wording_citations` for `elig`. All other parts of the gate pass (`check_regime_spec --all --current`, `check_wording --all --marker`, and 67 of 68 suite modules). `trace_spec` was not run in this attempt (the shell denied it once); run it again.

- Failing command: `python3 plans/archive/regaudit/tools/plan_tool.py suite` (exit 1, `test_code_wording_citations`: `ELIG-RURAL-PRICE: section 8.0 | The lender relies on the section 8.0 criteria; a reviewer judges whether the home meets them.`)
- Working revision: the commit of this step file
- Observed phase: gate
- Saved work: this commit (catalogs, scope notes, rule messages, shared catalog code, `test_response_catalog.py`, `test_elig_evaluator.py`)
- Missing permission or path: `compliance_mcp/elig/messages.py` is not in `touches`. The string is at `_price` (line about 309). `rules.py` does not hold it. Decision needed: add `compliance_mcp/elig/messages.py` to `touches`, so that a worker can write "The lender relies on the criteria of the Act for rural home loans; a reviewer judges whether the home meets them." (no section number). A new authority in `pack/authorities.yaml` is not possible: that file is an export of `specs/regimes/elig.md`, and `check_regime_spec` rejects a hand edit.
- Next verification: `python3 plans/archive/regaudit/tools/plan_tool.py suite`, then `PYTHONPATH=tests python3 scripts/trace_spec.py --all`

### Record of the second attempt (regime wording changes, by test that needed them)

Shared code and tests:
- `compliance_common/templates/catalog.py` and `loan_officer.py`: a field entry `rule` may list rule IDs with `|` (needed by YBS `annual_gross_cash_farm_income`, which serves a person rule and an entity rule). `tests/test_response_catalog.py` treats a `|` list as a family. `tests/test_elig_evaluator.py`: the scope note check expects "policy and procedures" in place of the removed citation `613.3010(d)`.

Regime files that changed:
- `catalog/hmda.yaml`: field entries `subject_to_reg_z`, `assumption`, `reverse_mortgage` (rule `HMDA-RATE-SPREAD`); active voice for `lar.manufactured_home_secured_property_type` (`test_response_catalog`, `test_loan_officer_sheet`, `test_floor_bar`).
- `catalog/ybs.yaml`: `primary_obligor_ids` route is `refer`; new rule entry `YBS-ENTITY-SMALL-ATTRIBUTION`; the income field serves both small-income rules.
- `catalog/elig.yaml`: `lender_kind` referral is one sentence. `catalog/fzd.yaml`: two coverage texts in active voice. `catalog/brr.yaml`: "borrower" removed from customer text.
- `catalog/hvcre.yaml`: citation `12 CFR 628.32(j)` removed from `HVCRE-RECLASS-CONDITIONS`.
- Scope notes (`regime.yaml`) with citations removed or made specific: `hpml`, `ecoa`, `hvcre`, `fcra`, `elig`, `terr`. Messages: `hpml/rules.py` (two reasons), `fzd/rules.py` (`transaction_date` reason), `fcra/rules.py` (section 609(g) wording becomes "credit score notice"; helper `_plain`).

Open items (citation removed, no pinned source or no authority in the record): 12 CFR 628.32 (HVCRE reclassification), 12 CFR 613.3010(c) and (d) in the ELIG scope note, 12 CFR 614.4070(d) in the TERR scope note, 12 CFR 614.4260(c) in the HVCRE scope note, section 609(g) in FCRA wording, section 8.0 in ELIG wording (still in `messages.py`).

Expected results of the shared loans: no change in this attempt.

## Resume notes (first attempt)

State: partial. The gate parts `check_regime_spec`, `trace_spec` and `check_wording` pass. The suite fails in 4 of 68 modules (`test_code_wording_citations`, `test_floor_bar`, `test_loan_officer_sheet`, `test_response_catalog`). Each remaining failure needs a change to a file that this step must not change: a catalog, a scope note in `regime.yaml`, or an evaluator message.

- Failing command: `python3 plans/archive/regaudit/tools/plan_tool.py suite` (exit 1, first error: `test_response_catalog` field `hmda:assumption` has only the generic entry)
- Working revision: the commit of this step file
- Observed phase: gate
- Saved work: the commit of this step file (shared loans, shared tests, shared code, `sample_loan_results.json`)
- Missing permission or path: none. A decision is missing: who changes the regime files below.
- Next verification: `python3 plans/archive/regaudit/tools/plan_tool.py suite`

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
