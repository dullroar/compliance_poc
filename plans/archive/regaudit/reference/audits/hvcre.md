---
gist: "Read me when: you work on a finding of the regulation audit of the regime `hvcre` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: hvcre (High volatility commercial real estate (12 CFR 628.2)), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. Findings: S1 = 1, S2 = 1, S3 = 9, S4 = 6. All 3 deferred issues are class 3.

The three that matter most:

1. HVCRE-F01 (S1). The case records that the institution reclassified the facility, and records that a condition of paragraph (6) is false. The evaluator gives HVCRE / Determined / Compliant, with no examiner finding and no referral. A condition that is not recorded gives Potential Issue. So a recorded failure is treated better than a missing fact.
2. Deferred issue "HVCRE-EXCL-CAPITAL Appendix A limit" (class 3). The evaluator accepts any limit with any source text. A probe with limit 100 and source "x" gave Non-HVCRE / Compliant. Appendix A (fetched) has no limit above 85 for a project category. Appendix A is a table of six rows and can be pinned.
3. HVCRE-F04 and HVCRE-F09 (S3). The question to the analyst for prong (1)(iii) leaves out "refinancing of such real property". A construction loan that a take-out loan repays can get the answer "false", and then the result is Non-HVCRE / Compliant.

The quotes, citations, thresholds and comparison operators are correct against the pinned text. The pin is current.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py hvcre`: `ok   hvcre: 9 requirements`.
- `.venv/bin/python scripts/trace_spec.py hvcre`: 27 FAIL lines, all from `ModuleNotFoundError: No module named 'evaluator_contract'`. The command needs `PYTHONPATH=tests`. This is a fault of the command line in the brief and in `docs/regimes.md`, not of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py hvcre`: `ok   hvcre: 9 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_hvcre_evaluator`: 28 tests, OK.
- Probes: `<audit work folder>/probe/hvcre/probe1.py` and `<audit work folder>/probe/hvcre/probe2.py`. Outputs are quoted in the findings.
- Currency (eCFR, fetched 2026-12-11, title 12 up to date as of 2026-12-09):
  - `versions/title-12.json?part=628&section=628.2`: the latest amendment of 12 CFR 628.2 is 2025-01-01.
  - `full/2026-12-08/title-12.xml?part=628&section=628.2`: sha256 `1c4edaa6...c156`. It is equal to the pinned file. The pin of 2026-10-07 is current.
  - `full/2026-12-08/title-12.xml?part=628&appendix=Appendix A to Part 628`: fetched. Table A: raw land 65, land development 75, construction of commercial, multifamily and other non-residential 80, construction of 1- to 4-family residential 85, improved property 85, owner-occupied 1- to 4-family and home equity 85 (footnote 2). Source note: "[89 FR 25130, Apr. 10, 2024, as amended at 91 FR 3029, Jan. 26, 2026]". The version list shows substantive versions of the appendix on 2026-01-26 and 2026-03-06.
  - 12 CFR 628.32 (risk weights): the fetch failed (HTTP 503). Not verified against current text.
- Annual numbers: the regime has none. The $500,000 amount, the 15 percent, the 50 percent and the date 2025-01-01 are fixed in the text.
- Repository: this audit changed no file. During the audit `git status` showed `memory/AGENTS.md` modified and `memory/claude-only-testing.md` untracked. `plans/archive/regaudit/` also became untracked. None is from this audit.

## Coverage table

Source: `compliance_mcp/hvcre/pack/sources/12-cfr-628-2.xml`, lines 175 to 203 (the HVCRE exposure definition). The other definitions of 12 CFR 628.2 hold no duty for one loan file at origination.

| Paragraph | Requirement, issue or line |
| --- | --- |
| (1) lead-in: "A credit facility secured by land or improved real property" | HVCRE-DEFINITION |
| (1) "prior to being reclassified ... pursuant to paragraph (6)" | HVCRE-RECLASSIFIED |
| (1)(i) primarily finances, has financed, or refinances ADC | HVCRE-DEFINITION (wording: F04, F09) |
| (1)(ii) purpose: income producing real property | HVCRE-DEFINITION |
| (1)(iii) dependent on future income, sales proceeds or refinancing | HVCRE-DEFINITION (wording: F04, F09) |
| (2)(i)(A) one- to four-family, dwelling at least 50 percent | HVCRE-EXCL-RESIDENTIAL |
| (2)(i)(A) second sentence: solely land improvements do not qualify | HVCRE-EXCL-RESIDENTIAL |
| (2)(i)(B) | Reserved in the text |
| (2)(i)(C) agricultural land (619.9025) or aquatic real estate | HVCRE-EXCL-AGRICULTURAL; issue "sections that are not pinned" |
| (2)(i)(C) only for needs of bona fide farmers under 613.3000 | HVCRE-EXCL-AGRICULTURAL; same issue |
| (2)(i)(C) not for farm property construction and land development | HVCRE-EXCL-AGRICULTURAL (reading: F13) |
| (2)(ii) acquisition or refinance of existing income-producing property | HVCRE-EXCL-EXISTING-INCOME |
| (2)(iii) improvements to existing income producing improved property | HVCRE-EXCL-EXISTING-IMPROVEMENTS |
| (2)(iv)(A) loan-to-value not more than the Appendix A limit | HVCRE-EXCL-CAPITAL; issue "Appendix A limit" |
| (2)(iv)(B) sentence 1: capital at least 15 percent of "as completed" value | HVCRE-EXCL-CAPITAL |
| (2)(iv)(B) sentence 2: "as is" appraisal where no "as completed" value | HVCRE-EXCL-CAPITAL; issue "use of the as-is value" (applied) |
| (2)(iv)(B) sentence 3: evaluation instead of appraisal if 614.4260(c) permits | Issue "appraisal and evaluation rules" (deferred). No fact in the case. |
| (2)(iv)(B)(1) to (4): forms of contribution | HVCRE-EXCL-CAPITAL ("unencumbered", "readily marketable": F09) |
| (2)(iv)(C) capital before advances; contract keeps it until reclassification | HVCRE-EXCL-CAPITAL |
| (2)(v) loans originated for less than $500,000 | HVCRE-EXCL-SMALL-LOAN (precedence: F02) |
| (3) no loan made prior to January 1, 2025 | HVCRE-EFFECTIVE |
| (4) reclassified facility is not HVCRE | HVCRE-RECLASSIFIED |
| (5) value of contributed real property | HVCRE-EXCL-CAPITAL (quote cut short: F10) |
| (6)(i) and (ii) conditions of reclassification | HVCRE-RECLASSIFIED (failed condition: F01) |
| (7) | Reserved in the text |
| "Corporate exposure" (6), line 50 | Out of scope ("The assignment of regulatory capital, a risk weight") |

Sections that are not pinned and that the Scope implies:

- Appendix A to part 628: deferred issue. Fetched for this audit (see Checks run).
- 12 CFR 619.9025 and 613.3000: deferred issue. 613.3000 is pinned in the `elig` pack. 619.9025 is pinned in no pack.
- 12 CFR 614.4260(c) and subpart F of part 614: deferred issue. 614.4260 is pinned in the `cev` pack.
- 12 CFR 628.32 (the risk weight of an HVCRE exposure): out-of-scope line. From knowledge, not verified against text: paragraph (j) assigns a 150 percent risk weight.

No silent gap of a whole paragraph was found.

## Findings

### HVCRE-F01 A recorded reclassification with a failed condition gives Compliant and no finding

- Severity / dimension / confidence: S1 / B and C / confirmed (behavior, by probe); likely (that the text makes this a finding).
- Regulation: 12 CFR 628.2, HVCRE exposure paragraph (6), `12-cfr-628-2.xml` lines 200 to 202: "a System institution may reclassify an HVCRE exposure as a non-HVCRE exposure upon: (i) The substantial completion of the development or construction ...; and (ii) Cash flow being generated by the real property being sufficient ...".
- Repository: `specs/regimes/hvcre.md:49` ("`does_not_apply` means that one of the two conditions is not met ... the facility is not treated as reclassified"); `compliance_mcp/hvcre/rules.py:249-254` and `:284`; `tests/test_hvcre_evaluator.py:77-82`.
- What is wrong: `reclassified_to_non_hvcre: true` is an act of the institution. When the record also shows a condition of paragraph (6) as false, the institution holds a facility as non-HVCRE that the text does not let it reclassify. The evaluator corrects the classification to HVCRE. But the result is Compliant, the status is Determined, and `does_not_apply` is not a finding outcome (`compliance_common/templates/examiner.py:20`). So the examiner report and the loan-officer sheet are empty. The less serious case, a condition that is not recorded, gives Potential Issue and a finding. The message also does not say which condition failed.
- Evidence (probe1.py P1; probe2.py): base test case plus `reclassified_to_non_hvcre: true`, `development_substantially_complete: false`, `property.cash_flow_sufficient_for_permanent: true`. Output: `HVCRE | Determined | Compliant`; `HVCRE-RECLASSIFIED does_not_apply :: The facility is not treated as reclassified: the development is not substantially complete or the cash flow is not sufficient (definition paragraph (6)).`; `EXAMINER: no findings`; `LO: {"needed_from_customer": [], "refer_to_compliance": []}`. The same message and result for (true, false) and (false, false). With the completion fact removed (P12): `HVCRE | Review Required | Potential Issue`.
- Fix:
  - Specification: make the failed condition a finding. One way: keep HVCRE-RECLASSIFIED for the classification, and add a requirement HVCRE-RECLASS-CONDITIONS (mark V, cite paragraph (6), same quote) with outcomes `satisfied`, `not_satisfied`, `unable_to_determine`. Decide it only when the case records a reclassification. `not_satisfied`: classification HVCRE, and a compliance result that is not Compliant. The owner decides between Non-Compliant and Potential Issue. Add the decision to `specs/regimes/issues/hvcre.md`. Increase the revision.
  - Code: `compliance_mcp/hvcre/rules.py`, `_reclassification` and the final mapping. The message must name the condition that failed.
  - Catalog: `compliance_common/templates/catalog/hvcre.yaml`, an entry for the new rule.
  - Tests: `tests/test_hvcre_evaluator.py:77-82` expects `("HVCRE", "Determined")`. Change it and assert the compliance result.

### HVCRE-F02 An exclusion that the text makes decisive is not applied when a part of the definition is not recorded

- Severity / dimension / confidence: S2 / B and C / confirmed.
- Regulation: paragraph (2), `12-cfr-628-2.xml` line 180 and line 196: "An HVCRE exposure does not include a credit facility financing: ... (v) Loans originated for less than $500,000." The same holds for (2)(i)(C), line 184. An exclusion does not depend on the result of paragraph (1).
- Repository: `specs/regimes/hvcre.md:19` ("If the definition is `unable_to_determine`, the classification is Unable To Determine"); `compliance_mcp/hvcre/rules.py:273-274`.
- What is wrong: with a part of the definition not recorded, the evaluator stops before the exclusions. A loan of $100,000 is not an HVCRE exposure under (2)(v), whatever the definition facts are. The evaluator says Unable To Determine. The specification is also not consistent: on the path with a reclassification that is not decided, the exclusions do run with the same unknown definition, and the result is Non-HVCRE. This is not S1, because Unable To Determine is not a wrong statement of compliance. It is an exception of the text that one path does not apply, with no issue entry. For an association the effect is that each farm real estate loan needs the four definition facts before the agricultural exclusion can decide it.
- Evidence (probe1.py P2, P2b; probe2.py): base case, `credit_facility_amount: 100000`, `purpose_income_producing` removed. Output: `Unable To Determine | Unable To Determine | Unable To Determine`, only HVCRE-EFFECTIVE and HVCRE-DEFINITION in the rule results. Same input plus `reclassified_to_non_hvcre: true`: `Non-HVCRE Determined Compliant`. P2b: `agricultural_land_bona_fide_farmer: true`, `farm_property_construction_or_land_development: false`, `primarily_finances_adc` removed: `Unable To Determine`.
- Fix:
  - Specification: in "Scope", say that the exclusions are decided when the definition is `applies` or `unable_to_determine`. An exclusion that applies gives Non-HVCRE. Without one, an unknown definition stays Unable To Determine. Increase the revision.
  - Code: `compliance_mcp/hvcre/rules.py:270-284`.
  - Tests: add "definition not recorded, small loan" and "definition not recorded, agricultural exclusion" to `tests/test_hvcre_evaluator.py`. `test_each_part_of_the_definition_is_required` stays valid (no exclusion applies in its case).

### HVCRE-F03 "Compliant" is the result of each determined classification, also HVCRE

- Severity / dimension / confidence: S3 / D / confirmed (behavior); question (what the result must be: owner decision).
- Regulation: 12 CFR 628.2 is a definition. It holds no duty that a facility can comply with. The duty that follows from the classification is in 12 CFR 628.32 (not pinned; from knowledge, not verified against text).
- Repository: `compliance_mcp/hvcre/rules.py:246`, `:253`, `:271`, `:280`, `:284`; `tests/test_hvcre_evaluator.py:46` (`("HVCRE", "Compliant")`); `specs/regimes/hvcre.md:19` (the specification names classifications only, and does not define the compliance result).
- What is wrong: the case has no fact for the classification or the risk weight that the institution gave the facility. So "Compliant" is a legal conclusion that the evaluator cannot make. It reads as "the institution complied", and it means "the classification was determined". The `ybs` evaluator has the same problem and solves it in part (`compliance_mcp/ybs/rules.py:152-158`: "a program-eligibility classification, not a pass/fail test", with Not Applicable for Not Eligible). The specification does not say which compliance result each classification gets, so the code leads the specification here.
- Evidence: probe1.py, base case: `HVCRE | Determined | Compliant`. P5 (sample loan, made 2024-05-01): `Non-HVCRE | Determined | Compliant`.
- Fix:
  - Specification: add the mapping of classification to compliance result to "Scope", with one sentence that says what the result means for a definition. A possible mapping: Not Applicable when HVCRE-EFFECTIVE or HVCRE-DEFINITION is `does_not_apply`. The owner decides the result for HVCRE and for Non-HVCRE by exclusion. Record the decision in the issue file.
  - Code and tests: follow the mapping. `tests/test_agent_runner.py:385` also expects `("Non-HVCRE", "Compliant")`.

### HVCRE-F04 The catalog wording of the definition leaves out words of paragraph (1)

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: paragraph (1)(i), line 177: "Primarily finances, has financed, or refinances the acquisition, development, or construction of real property". Paragraph (1)(iii), line 179: "Is dependent upon future income or sales proceeds from, or refinancing of, such real property for the repayment of such credit facility."
- Repository: `compliance_common/templates/catalog/hvcre.yaml:23` (requirement), `:85` and `:92-95` (fields).
- What is wrong:
  - Line 23: "is HVCRE when it finances acquisition, development or construction, aims at income-producing property, and depends on future income for repayment". It drops "primarily", "has financed, or refinances", "sales proceeds" and "refinancing". It also says "is HVCRE when", which is a conclusion that paragraphs (2), (3) and (4) can reverse.
  - Line 95: "The credit analyst must record whether repayment depends on future income or sales." Label, line 94: "repayment from future income". Refinancing is missing. This sentence is the question that the analyst answers. A construction loan with a take-out loan as its repayment source can get "false". A recorded false gives `does_not_apply` and Non-HVCRE / Compliant.
  - Line 85: "whether the loan finances acquisition, development or construction". It drops "primarily" and "has financed, or refinances".
  - The rule messages in `rules.py:32-35` have the full words. The catalog does not agree with them.
- Evidence: probe1.py P11, loan-officer sheet: `"text": "The credit analyst must record whether repayment depends on future income or sales."`; examiner paragraph: "...and depends on future income for repayment."
- Fix: catalog lines 23, 84-85, 94-95. Use the words of the text: "primarily finances, has financed or refinances"; "future income or sales proceeds from the property, or refinancing of it". Change "is HVCRE when" to "meets the definition of paragraph (1) when". Check: `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py hvcre` and the catalog tests.

### HVCRE-F05 The agricultural fact goes to the customer, and two `who` values disagree with their sentences

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: paragraph (2)(i)(C), line 184: "Agricultural land, as defined in § 619.9025 of this chapter ... This provision applies only to financing for the agricultural and aquatic needs of bona fide farmers, ranchers, and producers and harvesters of aquatic products under § 613.3000 of this chapter."
- Repository: `compliance_common/templates/catalog/hvcre.yaml:106-110` (`route: customer`, "To check an exclusion, we need to know if the land is for the farmer's own farm needs."); `:41` (`who: loan officer`) against `:115` ("The credit analyst must record ..."); `:17` (`who: compliance reviewer`) against `:100` ("The credit analyst must record ..."); `tests/test_loan_officer_sheet.py:210` holds the customer sentence as golden text.
- What is wrong:
  - The fact `property.agricultural_land_bona_fide_farmer` holds three decisions of the institution: the land is agricultural land under 619.9025 (or aquatic real estate), the financing is for agricultural or aquatic needs, and the borrower is a bona fide farmer under 613.3000. The sheet sends it to the customer as one question about "the farmer's own farm needs". "Own" is not in the text. The question does not cover the land definition, the aquatic case or the eligibility decision.
  - For HVCRE-EXCL-AGRICULTURAL the referral says `"who": "loan officer"` and the text says "The credit analyst must record". For HVCRE-RECLASSIFIED the referral says `"who": "compliance reviewer"` and the text says "The credit analyst must record".
- Evidence (probe1.py P6): `"needed_from_customer": [{"field": "property.agricultural_land_bona_fide_farmer", "label": "farm use of the land", "text": "To check an exclusion, we need to know if the land is for the farmer's own farm needs.", ...}]`; `"refer_to_compliance": [{"field": "property.farm_property_construction_or_land_development", "text": "The credit analyst must record whether the loan is for farm construction or land development.", ..., "who": "loan officer"}]`. P12: `"text": "The credit analyst must record whether the development or construction is substantially complete.", ..., "who": "compliance reviewer"`.
- Fix: catalog. Set `route: refer` for the agricultural fact, with a sentence that names the three parts. Make each `who` agree with its `why` sentence. Update `tests/test_loan_officer_sheet.py:210`. See also the review of the deferred issue "sections that are not pinned" (split the fact).

### HVCRE-F06 Catalog requirement sentences that change a condition of the text

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: paragraph (2)(iv)(B), line 189: "at least 15 percent of the real property's appraised, “as completed” value". Paragraph (2)(iv)(C), line 195: "is contractually required to remain in the project until the HVCRE exposure has been reclassified". Paragraph (2)(iv)(A), line 188: "the applicable loan-to-value limit set forth in Appendix A to this part". Paragraphs (2)(ii), (2)(iii) and (6)(ii): "sufficient to support the debt service and expenses of the real property, in accordance with the System institution's applicable loan underwriting criteria for permanent financings".
- Repository: `compliance_common/templates/catalog/hvcre.yaml:63`, `:15`, `:47`, `:55`.
- What is wrong:
  - Line 63: "the borrower contributed 15 percent capital before advances and keeps it in the project". "15 percent capital" has no base (the text: of the appraised "as completed" value). "At least" is missing. "Keeps it" is a fact about conduct. The text needs a contract term. "The limit" does not name Appendix A.
  - Lines 15, 47, 55: "the cash flow supports permanent financing". The test of the text is debt service and expenses of the property under the institution's criteria for permanent financings.
- Evidence: probe1.py P8, examiner paragraph: "A commercial real property project is excluded when loan-to-value is within the limit and the borrower contributed 15 percent capital before advances and keeps it in the project."
- Fix: catalog lines 15, 47, 55, 63. Keep each sentence short and let the citation carry the detail: for example "A commercial real property project is excluded when it meets the loan-to-value, capital, timing and retention conditions of paragraph (2)(iv)." The examiner limit of 110 words must still hold (the paragraph in P8 has 100 words).

### HVCRE-F07 The record does not show the source of the limit, and three texts overstate what was checked

- Severity / dimension / confidence: S3 / D and C / confirmed.
- Regulation: paragraph (2)(iv)(A), line 188: "the applicable loan-to-value limit set forth in Appendix A to this part".
- Repository: `compliance_mcp/hvcre/rules.py:152-155` (the source is tested for presence only, and is not written to the record); `compliance_mcp/hvcre/regime.yaml:5` (`scope_note`); `prompts/hvcre.md:35`; `specs/regimes/hvcre.md:139` ("The case supplies the limit and its source").
- What is wrong:
  - The specification requires the source because "a limit without a source cannot show that it is the Appendix A limit" (issue file, line 88). But the decision record holds neither the source nor a statement that the limit was supplied and not checked. An examiner who reads the record or the narrative cannot see where the limit came from.
  - The message says "is within the limit". It does not say "the supplied limit".
  - The scope note says the review does not "apply the Appendix A loan-to-value limit unless one is supplied". When one is supplied, the review applies the supplied number, not the Appendix A limit. The note also does not name the other facts that are supplied and not checked: agricultural land and bona fide farmer status, the basis of the value (appraisal or evaluation), the sufficiency of cash flow.
  - The prompt says "Say which facts the case supplied and the evaluator did not check, when the record says so." The record never says so. The bullet has no effect.
- Evidence (probe2.py): record keys are `authorities, case_id, compliance_result, decision_id, determination_status, evaluation_date, evaluation_timestamp, evaluator, evidence_references, facts_used, final_classification, hvcre_evaluation, llm_contract, missing_facts, rule_pack, rule_results, subject_results`. `ltv_limit_source in record text: False`. Message: "Project exclusion (2)(iv) met: LTV 99% is within the limit 100%; contributed capital 150000 meets 15% of value = 150000.00."
- Fix: specification, HVCRE-EXCL-CAPITAL: the record must carry the supplied limit, its source and the words "supplied, not checked" (until Appendix A is pinned). Code: write them to `hvcre_evaluation` and to the message ("the supplied limit 80% (source: ...)"). `regime.yaml`: rewrite the scope note. Prompt: keep the bullet only if the record gets the field.

### HVCRE-F08 A missing cash flow fact under HVCRE-RECLASSIFIED has no catalog entry for that rule

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: paragraph (6)(ii), line 202.
- Repository: `compliance_common/templates/catalog/hvcre.yaml:121-125` (`property.*` belongs to `HVCRE-EXCL-*` only); `compliance_mcp/hvcre/rules.py:214-216`; `docs/regimes.md:36` ("one entry for each fact that the evaluator can report as missing").
- What is wrong: `property.cash_flow_sufficient_for_permanent` can be missing for HVCRE-RECLASSIFIED. The only entry that matches is the wildcard of the exclusion rules. So the examiner paragraph of HVCRE-RECLASSIFIED does not name the missing fact. The loan-officer sheet shows the raw field name with no rule, and then a second referral for the same finding.
- Evidence (probe1.py P7): examiner Condition: "The facility is not treated as reclassified: substantial completion or sufficient cash flow is not recorded (definition paragraph (6))." with no "missing:" part. Sheet: `{"field": "property.cash_flow_sufficient_for_permanent", "label": "property fact", "text": "The credit analyst must record this property fact: cash flow sufficient for permanent.", "rule_ids": [], "who": "compliance reviewer"}` and `{"field": null, "label": "12 CFR 628.2, HVCRE exposure paragraph (4); 12 CFR 628.2, HVCRE exposure paragraph (6)", "text": "A reclassification of the facility needs a reviewer check.", "rule_ids": ["HVCRE-RECLASSIFIED"]}`.
- Fix: catalog: add a field entry `property.cash_flow_sufficient_for_permanent` with a rule pattern that covers HVCRE-RECLASSIFIED and the two "existing" exclusions, a label ("cash flow of the property") and a full sentence. Also give `property.existing_income_producing`, `property.one_to_four_family_residential` and the other property facts their own labels, because "property fact" and a raw field name are not examiner wording.

### HVCRE-F09 The input contract does not define the supplied facts, and five field names drop a condition of the text

- Severity / dimension / confidence: S3 / C and D / confirmed.
- Regulation: paragraph (2)(iv)(B)(2), line 191: "Unencumbered readily marketable assets". (2)(iv)(B)(4), line 194: "Contributed real property or improvements". (1)(iii), line 179: "or refinancing of". (1)(i), line 177: "Primarily finances, has financed, or refinances". (2)(v), line 196: "Loans originated for less than $500,000". (3), line 197: "any loan made prior to".
- Repository: `compliance_mcp/hvcre/pack/input.schema.json` (no property has a `description`; probe2.py: `schema properties with a description: []`); field names at `:156` (`marketable_assets`), `:164` (`contributed_real_property_appraised`), `:45` (`dependent_on_future_income_or_sales`), `:33` (`primarily_finances_adc`), `:17` (`credit_facility_amount`), `:13` (`loan_date`), `:137-143` (`ltv_ratio`, `ltv_limit`: unit not stated; the messages print "%"); catalog `:72-74` and `:101-105` ("the amount of the credit facility").
- What is wrong: the specification says that a fact which the evaluator cannot test "is a supplied fact of the case". The only definitions of those facts are the field names and the catalog sentences, and both are shorter than the text. An encumbered asset can be entered as `marketable_assets`. The amount that (2)(v) measures is the amount the loan was originated for. The catalog and the field call it the amount of the credit facility, and the rule message then says "Loan originated for". These are two terms for one thing. The specification names no field at all, except in the issue file.
- Evidence: comparison above; probe2.py.
- Fix: specification: add a section "Facts of the case" that gives each field its definition in the words of the text (one line each), and name the field in each requirement. Schema: add a `description` to each property from that section, and state the unit of `ltv_ratio` and `ltv_limit` (percent). Catalog: line 72 "Record the amount for which the loan was originated." No field rename is needed.

### HVCRE-F10 The quote of paragraph (5) stops before the last condition of the sentence

- Severity / dimension / confidence: S3 / B / confirmed.
- Regulation: paragraph (5), line 199: "... the appraised value of the property as determined under standards prescribed in accordance with FCA regulations at subpart F of part 614 of this chapter, in connection with the extension of the credit facility or loan to such borrower."
- Repository: `specs/regimes/hvcre.md:160-162` (the quote ends at "of this chapter"); `:141` ("Contributed real property has its appraised value.").
- What is wrong: the text ties the appraised value to the appraisal made in connection with this extension of credit. The quote and the requirement text leave that out. An old appraisal or a purchase price is then not excluded by the wording. The evaluator cannot test it (deferred issue "appraisal and evaluation rules"), but the supplied fact must be defined with the full condition.
- Evidence: comparison of the two texts.
- Fix: specification: extend the quote to the end of the sentence and add the condition to the bullet at line 141. Run `scripts/check_regime_spec.py --export hvcre`. Catalog and tests: no change, except the definition of `contributed_real_property_appraised` (F09).

### HVCRE-F11 Two missing-fact entries name the wrong field

- Severity / dimension / confidence: S3 / C / confirmed.
- Regulation: paragraph (2)(iv)(B), line 189: "The use of an “as is” appraisal is allowed in instances where an “as completed” value appraisal is not available."
- Repository: `compliance_mcp/hvcre/rules.py:159-164` and `:148-149`.
- What is wrong:
  - When the case records `as_completed_value_not_available: false` (a value is available) and gives only an as-is value, the missing fact is `capital.as_completed_value`. The evaluator reports `capital.as_completed_value_not_available`, which is recorded. The outcome (`unable_to_determine`) is right. The request to the analyst is wrong.
  - When one of `ltv_ratio` and `ltv_limit` is missing, the entry is always the combined name `capital.ltv_ratio / capital.ltv_limit`. It does not say which one is missing.
- Evidence (probe2.py): input `as_is_value: 900000`, `as_completed_value_not_available: false`, no `as_completed_value`. Output: `('unable_to_determine', 'Project exclusion (2)(iv) cannot be tested: necessary facts are not recorded.')`, missing `['capital.as_completed_value_not_available']`.
- Fix: code only (the specification is right): test `is None` for the flag, and report the single missing field. Tests: one case for each. Catalog: the patterns `capital.ltv_ratio**` and `capital.as_completed_value**` must still match.

### HVCRE-F12 A value of zero passes the capital test

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: paragraph (2)(iv)(B), line 189.
- Repository: `compliance_mcp/hvcre/pack/input.schema.json:123-130` (`minimum: 0`); `compliance_mcp/hvcre/rules.py:168-177`.
- What is wrong: `as_completed_value: 0` with `contributions: {"cash": 0}` meets "at least 15 percent" and the exclusion applies.
- Evidence (probe1.py P4): `Non-HVCRE | Determined | Compliant`; "contributed capital 0 meets 15% of value = 0.00".
- Fix: schema: `exclusiveMinimum: 0` for `as_completed_value`, `as_is_value`, `ltv_limit`. One test.

### HVCRE-F13 Readings and open questions that the issue file does not record

- Severity / dimension / confidence: S4 / B / question.
- Regulation: paragraph (2)(i)(C), line 184: "does not apply to loans for farm property construction and land development purposes". Paragraph (3), line 197: "any loan made prior to January 1, 2025".
- Repository: `specs/regimes/hvcre.md:95` ("farm property construction or land development"); `:35`.
- What is wrong: the specification reads "and" as "or" (each purpose alone defeats the exclusion). This is the more restrictive reading and a natural one, but it is not recorded as a reading. The text also does not say what "made" means for a loan that was made before 2025 and renewed, increased or refinanced after it, or which date is the date "made" (the auditor compares `loan_date` with the consummation date, `compliance_mcp/auditor/rules.py:177`).
- Evidence: comparison of the texts.
- Fix: two entries in `specs/regimes/issues/hvcre.md` (kind unclear, status deferred, for counsel). No code change.

### HVCRE-F14 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed.
- Regulation: not applicable.
- Repository: `tests/test_hvcre_evaluator.py`.
- What is wrong: no test expects an answer that the text contradicts, except the two that hold F01 (`:77-82`) and F03 (`:46`). The boundaries are tested (2024-12-31 and 2025-01-01; 50 and 49.99; 499999.99 and 500000; 150000 and 149999.99; LTV 80 and 80.01). Not exercised:
  - the compliance result of Review Required and of Unable To Determine cases other than the definition test (most tests assert the classification only);
  - the capital rule with `contributions` missing, with `contributed_before_advances` or `contractually_retained_until_reclassified` missing, and with `as_completed_value_not_available: false`;
  - a failed test together with a missing fact in the capital rule (failure must win);
  - the residential rule with the property type not recorded and the dwelling under 50 percent;
  - the definition not recorded together with an exclusion that applies (F02);
  - the reason text of each `does_not_apply` (which condition failed).
  - `sample_loan.json` has `loan_date: 2024-05-01`, so the sample run stops at HVCRE-EFFECTIVE and shows no other rule. `hvcre_information` describes an existing farm, but `hvcre_case` has no agricultural fact.
- Fix: add the cases above. Consider a second sample case dated after 2025-01-01 (owner decision, because other regimes share the sample dates).

### HVCRE-F15 Hard-coded numbers and pack typing

- Severity / dimension / confidence: S4 / C / confirmed.
- Regulation: paragraph (2)(iv)(B).
- Repository: `compliance_mcp/hvcre/rules.py:164`, `:167`, `:175`, `:177` ("15%" as text; the arithmetic uses `minimum_capital_fraction` of the pack); `compliance_mcp/hvcre/pack/manifest.yaml:23-27` and `thresholds.yaml:2` (`type: institution_policy` for four numbers that are all in the regulation text).
- What is wrong: a change of the pack value would leave "15%" in the messages. The four pack values are regulatory numbers, and the manifest calls their file institution policy. Other packs use the same type for their value files, so this can be a convention of the suite.
- Fix: build the percent text from the pack value. Owner decision on the type name.

### HVCRE-F16 `facts_used` holds only the four definition facts

- Severity / dimension / confidence: S4 / C / confirmed.
- Repository: `compliance_mcp/hvcre/rules.py:255-256`.
- What is wrong: the facts that decide an exclusion or a reclassification are not written to `facts_used`. When an exclusion decides the classification, the record does not list the facts that decided it, except inside a message.
- Evidence (probe2.py): capital exclusion applies; `facts_used` has `secured_by_land_or_improved_real_property`, `primarily_finances_adc`, `purpose_income_producing`, `dependent_on_future_income_or_sales` only.
- Fix: add each recorded fact that a rule read to `facts_used`.

### HVCRE-F17 One schema type is not nullable where its neighbors are

- Severity / dimension / confidence: S4 / C / confirmed.
- Repository: `compliance_mcp/hvcre/pack/input.schema.json:64-68`.
- What is wrong: each boolean fact accepts `null` for "not recorded". `dwelling_percent_of_collateral_value` (and each number of `capital`) does not. A caller that sends `null` for an unknown number gets a validation error and no record.
- Evidence (probe1.py P9): `EvaluatorValidationError Invalid canonical HVCRE input at property.dwelling_percent_of_collateral_value: None is not of type 'number'`.
- Fix: allow `null` for the number facts, or say in the specification that an unknown number is left out.

## Known issues review

- HVCRE-EXCL-AGRICULTURAL sections that are not pinned | class 3 | The one fact `agricultural_land_bona_fide_farmer` holds three conditions of the text and goes to the customer (F05); split it into three supplied facts now (land or aquatic real estate, agricultural or aquatic needs, bona fide farmer under 613.3000), pin 12 CFR 619.9025 (613.3000 is already pinned in the `elig` pack), and let the auditor compare the farmer fact with the `elig` result.
- HVCRE-EXCL-CAPITAL appraisal and evaluation rules | class 3 | The condition is in the pinned text ("allowed if § 614.4260(c) of this chapter permits"), and no fact carries it, so the exclusion can apply on a value from an evaluation that the text does not allow; add supplied facts for the basis of the value (appraisal or evaluation) and for the 614.4260(c) permission (614.4260 is pinned in the `cev` pack), with `unable_to_determine` when they are not recorded.
- HVCRE-EXCL-CAPITAL Appendix A limit | class 3 | Probe P3: `ltv_ratio: 99`, `ltv_limit: 100`, `ltv_limit_source: "x"` gives `HVCRE-EXCL-CAPITAL applies` and `Non-HVCRE | Determined | Compliant`; the fetched Appendix A has six categories (65, 75, 80, 85, 85, 85) and no such limit; pin the appendix (source note "as amended at 91 FR 3029, Jan. 26, 2026"), add a fact for the loan category, and take or check the limit from the pinned table, with the appendix rule for a loan that funds more than one phase ("the limit applicable to the final phase").

## Narrative facts

1. Messages. No rule has one fixed sentence for every outcome. There are 33 message forms in `rules.py` (the two "existing" rules share one function and are counted twice). 8 carry a value of the record: HVCRE-EFFECTIVE (2), HVCRE-DEFINITION `does_not_apply` (1, the parts that failed), HVCRE-EXCL-RESIDENTIAL (2, the dwelling percent), HVCRE-EXCL-CAPITAL (2), HVCRE-EXCL-SMALL-LOAN (1). 25 are fixed sentences. The only finding outcome that the regime produces is `unable_to_determine`, in 8 rules. All 8 of those messages are fixed sentences that do not name the fact that is missing ("a necessary fact is not recorded", "necessary facts are not recorded", "cannot be tested from the facts supplied"). The examiner template adds the catalog labels after "missing:". Other facts for the tightening work:
   - HVCRE-RECLASSIFIED `does_not_apply` and `unable_to_determine` say "A or B" and do not say which (F01).
   - HVCRE-EXCL-RESIDENTIAL uses the same sentence for `applies` and for `does_not_apply` on the percent ("Dwelling is X% ...; the exclusion needs at least 50%").
   - HVCRE-EXCL-SMALL-LOAN uses the same sentence for `applies` and `does_not_apply`.
   - HVCRE-EXCL-CAPITAL says "15% of value" and does not say which value (as completed or as is) in the failure message.
2. Longest `cite` lists in the catalog: HVCRE-EXCL-CAPITAL (4 citations, 28 words of each examiner paragraph), HVCRE-RECLASSIFIED (2 citations), then each other rule with 1.
3. Longest `requirement` sentences: HVCRE-EXCL-AGRICULTURAL (33 words), HVCRE-EXCL-RESIDENTIAL (32 words), HVCRE-DEFINITION (29 words), HVCRE-EXCL-CAPITAL (28 words). Each one restates the paragraph that the citation names, and three of them restate it loosely (F04, F06). The examiner paragraph of HVCRE-EXCL-CAPITAL with one missing fact has 100 words against a limit of 110.

## Proposed plan steps

1. Specification revision 3, reclassification. Covers F01. Files: `specs/regimes/hvcre.md`, `specs/regimes/issues/hvcre.md`, `compliance_mcp/hvcre/pack/authorities.yaml` (by export). Needs the owner decision: Non-Compliant or Potential Issue. Check: `scripts/check_regime_spec.py --export hvcre`, then `scripts/check_regime_spec.py hvcre`.
2. Specification, precedence of the exclusions and the mapping to the compliance result. Covers F02, F03. Files: `specs/regimes/hvcre.md` ("Scope"), issue file. Needs the owner decision of F03. Check: `scripts/check_regime_spec.py hvcre`.
3. Specification, facts and quotes. Covers F07 (record must carry the supplied limit and its source), F09 (section "Facts of the case"), F10 (full quote of paragraph (5)), F13 (two issue entries). Files: `specs/regimes/hvcre.md`, issue file, `authorities.yaml` by export. Check: `scripts/check_regime_spec.py --export hvcre` and `scripts/check_regime_spec.py hvcre`.
4. Pin Appendix A to part 628 and specify the limit by loan category. Covers the deferred issue "Appendix A limit" and part of F07. Files: `compliance_mcp/hvcre/pack/sources/` (new file), `pack/manifest.yaml`, `builders/sources.yaml`, `specs/regimes/hvcre.md`, issue file. Check: `scripts/check_regime_spec.py hvcre` (hash and quote).
5. Specification, the two other deferred issues. Split the agricultural fact into three; add the facts for appraisal or evaluation. Pin 12 CFR 619.9025; reuse the text of 613.3000 and 614.4260. Files: as step 4. Check: `scripts/check_regime_spec.py hvcre`.
6. Evaluator and tests, reclassification. Covers F01. Files: `compliance_mcp/hvcre/rules.py`, `tests/test_hvcre_evaluator.py`. The decision-record schema already allows `satisfied`, `not_satisfied`, Non-Compliant and Not Applicable. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_hvcre_evaluator` and `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py hvcre`.
7. Evaluator and tests, precedence and compliance result. Covers F02, F03. Files: `rules.py`, `tests/test_hvcre_evaluator.py`, `tests/test_agent_runner.py:385`. Check: the same two commands and `tests.test_agent_runner`.
8. Evaluator, schema and tests, capital rule. Covers F07 (record fields and message), F11, F12, F15, F16, F17, and the new facts of steps 4 and 5. Files: `rules.py`, `pack/input.schema.json` (descriptions of F09, `exclusiveMinimum`, nullable numbers), `pack/decision-record.schema.json`, `tests/test_hvcre_evaluator.py`. Check: the unit tests and `trace_spec.py hvcre`.
9. Tests, the gaps. Covers F14. Files: `tests/test_hvcre_evaluator.py`; `sample_loan.json` only if the owner wants a case after 2025-01-01. Check: the unit tests.
10. Catalog. Covers F04, F05, F06, F08, the label part of F09, and entries for each new rule and fact. Files: `compliance_common/templates/catalog/hvcre.yaml`, `tests/test_loan_officer_sheet.py:210`, `compliance_mcp/hvcre/regime.yaml` (scope note of F07; the examiner limit if a paragraph grows). Check: `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py hvcre`, `tests.test_loan_officer_sheet`, `tests.test_every_regime_fixture`.
11. Rule messages. Covers the narrative facts: each `unable_to_determine` message names the missing fact, each `does_not_apply` names the failed condition, the capital message names the value basis. Files: `rules.py`, tests that assert message text. Check: the unit tests.
12. Prompt. Covers the prompt part of F07 (keep or remove the bullet at `prompts/hvcre.md:35`). Use the builder: `python3 -m builders.build body --domain hvcre --file <body file>`. Check: `python3 -m builders.build verify-prompts`.
