---
gist: "Read me when: you work on a finding of the regulation audit of the regime `elig` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: elig (Eligibility of the borrower and scope of financing), specification revision 2
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 23 findings: 6 of S1, 2 of S2, 11 of S3, 4 of S4. The three that matter most:

1. The three file rules of processing and marketing loans can drop a duty that the text keeps. ELIG-PM-INTEGRATION gives `does_not_apply` when the lender records another path and the facts meet only path 5 (F01, probe: Compliant). ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT give `does_not_apply` for a legal entity on path 1, and the text of 613.3010(d) speaks of "legal entities" with no such limit (F02, probe: Compliant with the documentation recorded as absent).
2. Two rules give Non-Compliant where the text has no breach yet or the fact is not recorded: documentation before the loan is made (F03) and a home above the 75th percentile with no recorded determination (F05).
3. No requirement ties a loan that finances a processing or marketing operation to 613.3010(a) "only if". With the basis `farmer`, such a loan is Compliant and the throughput condition is never read (F07).

The numbers of the pack agree with the pinned text. The pinned text is current (checked against eCFR on 2026-12-09). No quoted sentence is misquoted.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py elig`: `ok elig: 22 requirements`, exit 0.
- `.venv/bin/python scripts/trace_spec.py elig` (as the brief writes it): FAIL, exit 1. Cause: the test module cannot import `evaluator_contract` without `PYTHONPATH=tests`. This is not a defect of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py elig`: `ok elig: 22 requirements traced (stage code)`, exit 0.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_elig_evaluator`: 44 tests, OK.
- Probes: `<audit work folder>/probe/elig/probe1.py` and `probe2.py`. They build cases with the builders of `tests/test_elig_evaluator.py` (`farmer()`, `processing()`, `extension()`, `service()`, `rural()`) and call `evaluate_elig`, `examiner.render` and `loan_officer.render`. Each finding gives its probe.
- eCFR, title 12, `up_to_date_as_of` 2026-12-09. Version list of part 613: no amendment of 613.3000, 613.3005, 613.3010, 613.3020 or 613.3030 after the eCFR base date 2017-01-01. Full text of the five sections on 2026-12-09: identical to the five pinned files (diff, trailing blanks ignored). Pin issue date 2026-12-07 is current.
- eCFR, part 619 on 2026-12-09: fetched. It holds definitions that the pinned text uses (F08).
- uscode.house.gov, 12 U.S.C. 2015, 2019, 2075: fetch failed (page not found, site in a temporary format). Statements about sections 1.7(a) and 8.0 of the Act are "from knowledge, not verified against current text".
- No number in this regime is adjusted each year. The test dates (2026-06-01) and the sample loan date (2024-05-01) are inside the one threshold record (start 2008-05-28).
- The repository working tree had changes during the audit (`memory/AGENTS.md`, `memory/claude-only-testing.md`, `plans/archive/regaudit/`). This audit did not make them. It wrote only in the scratchpad.

## Coverage table

| Paragraph of the pinned text | Requirement, issue or status |
| --- | --- |
| 613.3000(a)(1) bona fide farmer or rancher | ELIG-FARMER. "Agricultural land" is defined in 12 CFR 619.9025, not pinned: F08, issue "Meaning of agricultural and aquatic terms" |
| 613.3000(a)(2) legal entity | ELIG-LEGAL-ENTITY |
| 613.3000(a)(3) person | ELIG-PERSON-STATUS; issue "ELIG-PERSON-STATUS for service businesses and rural homeowners" (applied) |
| 613.3000(a)(4) producer or harvester of aquatic products | ELIG-AQUATIC |
| 613.3000(b) eligible borrower, titles I or II | ELIG-COVERAGE, ELIG-BORROWER-CATEGORY; issues "Other financing institutions", "Similar-entity participations and title III" |
| 613.3005 sentence 1, "except for banks for cooperatives" | ELIG-COVERAGE |
| 613.3005 sentence 1, full credit to the extent of creditworthiness; conservative credit | Out of scope (creditworthiness, amount of credit); issue "Conservative and restricted credit" |
| 613.3005 sentence 1, "as long as the total credit results in being primarily an agricultural loan" | ELIG-TOTAL-AGRICULTURAL; issue "ELIG-TOTAL-AGRICULTURAL and the measure of primarily" |
| 613.3005 sentence 2, part-time farmer in the preferred position | ELIG-TOTAL-AGRICULTURAL. The limit to "mortgages, other agricultural purposes, and family needs" is a GAP: F04 |
| 613.3005 sentence 3, agricultural needs only | ELIG-NONFARM-PURPOSE; issue "ELIG-NONFARM-PURPOSE and the preferred part-time farmer" |
| 613.3005 sentence 4, speculative appreciation | ELIG-SPECULATION |
| 613.3010(a) lead-in, "only if the borrower" | ELIG-BORROWER-CATEGORY quotes it. No rule applies it to a loan that has another basis: GAP, F07 |
| 613.3010(a)(1) to (a)(5) | ELIG-PM-ELIGIBILITY; issue "ELIG-PM-ELIGIBILITY and the word or after path 4" |
| 613.3010(b)(1) to (b)(3) portfolio restrictions | Out of scope; issue "Portfolio limits" |
| 613.3010(c) reports | Out of scope; issue "Reports and policies of the institution" |
| 613.3010(d) lead-in, board policy | Out of scope; issue "Reports and policies of the institution". The wording of three rules hides this duty holder: F13 |
| 613.3010(d)(1)(i) | ELIG-PM-DOCUMENTATION; F02, F03 |
| 613.3010(d)(1)(ii) | ELIG-PM-INTENT; F02, F03 |
| 613.3010(d)(2), (d)(4), (d)(5) | Issue "Reports and policies of the institution" |
| 613.3010(d)(3)(i) to (iii) | ELIG-PM-INTEGRATION; F01, F13 |
| 613.3020(a) | ELIG-SERVICE-BORROWER, ELIG-LEGAL-ENTITY, ELIG-BORROWER-CATEGORY |
| 613.3020(b)(1), (b)(2) | ELIG-SERVICE-PURPOSE |
| 613.3020(c) | ELIG-SERVICE-LIMIT; issues "Section 1.7(a) and section 8.0 of the Act are not pinned", "ELIG-SERVICE-LIMIT with no fact about section 1.7(a)" |
| 613.3030(a)(1) rural homeowner | ELIG-RURAL-HOMEOWNER |
| 613.3030(a)(2) rural home | ELIG-RURAL-DWELLING (single-family, owned, occupied); ELIG-RURAL-AREA (located in a rural area, but (a)(2) is not in its authorities: F14); ELIG-RURAL-PRICE (moderately priced) |
| 613.3030(a)(3) rural area | ELIG-RURAL-AREA |
| 613.3030(a)(4)(i), (ii) moderately priced | ELIG-RURAL-PRICE; issue "ELIG-RURAL-PRICE above the 75th percentile"; F05 |
| 613.3030(b) sentence 1 | ELIG-BORROWER-CATEGORY, ELIG-RURAL-HOMEOWNER |
| 613.3030(b) sentence 2, one rural home | ELIG-RURAL-ONE-HOME; issue "ELIG-RURAL-ONE-HOME and a refinance" |
| 613.3030(c) purposes | ELIG-RURAL-PURPOSE |
| 613.3030(d)(1) to (d)(3) portfolio limits | Out of scope; issue "Portfolio limits" |

Sections that are not pinned and that the Scope leans on:

- 12 CFR 619.9025 (agricultural land), 619.9050 (associations), 619.9060 (bank for cooperatives), 619.9135 (direct lender), 619.9140 (Farm Credit bank(s)), 619.9146 (Farm Credit institutions). Fetched 2026-12-09. See F08.
- Sections 1.7(a) and 8.0 of the Act. Known issue. From knowledge, not verified against text: section 1.7(a) is the long-term real estate mortgage authority of title I (12 U.S.C. 2015(a)); section 8.0 holds the Farmer Mac definition of a qualified loan on a moderately priced rural home (12 U.S.C. 2279aa).
- 12 CFR part 613 subparts B and C, and the rules of other financing institutions in 12 CFR part 614 subpart P (from knowledge). Both are recorded as out of the claim of the regime.

## Findings

### ELIG-F01 ELIG-PM-INTEGRATION does not apply when the lender records another path and the facts meet only path 5

- Severity / dimension / confidence: S1 / C and B / confirmed.
- Regulation: 12 CFR 613.3010(d)(3), `12-cfr-613-3010.xml`: "Procedures for determining functional integration for loans made under paragraph (a)(5) of this section that require consideration of all relevant facts and circumstances".
- Repository: `specs/regimes/elig.md:256` ("ELIG-PM-INTEGRATION read that recorded path") and `:331` ("`does_not_apply`: the borrower is eligible under another path"); `compliance_mcp/elig/rules.py:220-225`.
- What is wrong: the code reads only `pm_relied_path`. When the recorded path is 1 to 4, the rule is `does_not_apply`, also when the facts meet no path but path 5. Then the loan is made under paragraph (a)(5) and the duty of (d)(3) stays. The specification text of `does_not_apply` ("the borrower is eligible under another path") is not true in this case, so the code also differs from line 331.
- Evidence: probe1 P2. Input: `extension(pm_relied_path=2)` with the three `integration_considered_*` facts removed. Output: `Covered | Compliant | Determined`, `ELIG-PM-ELIGIBILITY: satisfied`, `ELIG-PM-INTEGRATION: does_not_apply`, `processing_marketing_paths_met: [5]`. P2b: the same with `integration_considered_shared_resources=False` is also Compliant.
- Fix: specification first. ELIG-PM-INTEGRATION applies when the lender relies on path 5, or when path 5 is the only path that the recorded facts meet. `does_not_apply` only when the recorded path is 1 to 4 and path 5 is not the only path met. Delete the word "ELIG-PM-INTEGRATION" from the sentence at line 256 or make it agree. Optional: say what a recorded path that the facts do not meet gives (see the issue "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown"). Then `rules.py` (`_integration` gets the paths), then `tests/test_elig_evaluator.py` (`test_integration`: add the P2 case, expected `unable_to_determine`, and the P2b case, expected `not_satisfied`).

### ELIG-F02 ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT do not apply to a legal entity on path 1

- Severity / dimension / confidence: S1 / B / likely.
- Regulation: 12 CFR 613.3010(d), `12-cfr-613-3010.xml`: "each System institution making processing and marketing loans to legal entities under authority of this section must adopt a policy that addresses eligibility requirements for such entities"; (d)(1)(i): "Eligible borrower ownership, control, throughput, integration of operations and other factors, as applicable, sufficient to establish eligibility of legal entities at the time a loan is made under this section"; (d)(1)(ii): "Each legal entity's plan and intent for maintaining eligible borrower ownership, control, throughput, and integration of operations, as applicable". 613.3000(a)(3): "Person means a legal entity or an individual", so a legal entity can be a bona fide farmer under (a)(1).
- Repository: `specs/regimes/elig.md:282` ("For a legal entity, does the file document...") against `:287` and `:309` ("`does_not_apply`: the borrower is eligible under path 1"); `compliance_mcp/elig/rules.py:207-217`; `tests/test_elig_evaluator.py:296-300` (expects `does_not_apply` for `processing(**met)`, a legal entity).
- What is wrong: the text limits the duty to "legal entities" and "a loan ... made under this section". It does not say "legal entities under paragraphs (a)(2) to (a)(5)". The rule removes the duty by path, not by the kind of borrower. A farming corporation that is eligible under (a)(1) is a legal entity with a loan under the section, and "throughput ... as applicable" bears on it. The requirement question (line 282) and its `does_not_apply` outcome (line 287) disagree with each other. Counsel decides the reading.
- Evidence: probe1 P3. Input: `processing(pm_relied_path=1, borrower_regularly_produces_throughput=True, owns_agricultural_land=True, eligibility_documentation_in_file=False, maintenance_plan_in_file=False)`, dates and owner facts removed. Output: `Covered | Compliant | Determined`; ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT `does_not_apply`.
- Fix: specification first. `does_not_apply`: the borrower is an individual. A legal entity gets the rule on each path. `unable_to_determine` when the kind of borrower is not recorded. Record the reading in the issue file as a question for counsel. This also closes the issue "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown", because the two rules no longer read the path. Then `rules.py` (`_entity_record` reads `borrower_type`), `tests/test_elig_evaluator.py:289` and `:296-302`, and the catalog field `pm_relied_path` (`compliance_common/templates/catalog/elig.yaml:280-284`, rule becomes ELIG-PM-INTEGRATION).

### ELIG-F03 ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT give not_satisfied before the loan is made

- Severity / dimension / confidence: S1 / B / likely (the outcome is confirmed by probe; the reading is clear).
- Regulation: 12 CFR 613.3010(d)(1), `12-cfr-613-3010.xml`: "Procedures on how, at or before the time a loan is made, the institution will document".
- Repository: `specs/regimes/elig.md:282-285` and `:304-307` ("`not_satisfied`: the case records no documentation"); `compliance_mcp/elig/rules.py:187-189` (`exists is False` gives FAIL before the code reads `loan_closed`).
- What is wrong: the time limit is the time the loan is made. For a file with `loan_closed: false`, the limit has not passed. The evaluator gives `not_satisfied` and Non-Compliant. The text permits the documentation to arrive up to that time. No test has this case.
- Evidence: probe1 P4. Input: `processing(loan_closed=False, eligibility_documentation_in_file=False, maintenance_plan_in_file=False)` with `closing_date` and the two dates removed. Output: `Covered | Non-Compliant | Determined`; both rules `not_satisfied`. The examiner paragraph says "Not satisfied: the facts break the rule."
- Fix: specification first. With no closing and a record of no documentation, the outcome is `unable_to_determine` (result Potential Issue), with the documentation as the open fact. `not_satisfied` needs a closed loan. Fold in the issue "A loan that did not close": state that `loan_closed: false` is how the case records no closing. Then `rules.py` (`_dated`), then tests in `ProcessingFileTests`, then a fact-specific message (see Narrative facts).

### ELIG-F04 ELIG-TOTAL-AGRICULTURAL lets a preferred part-time farmer pass for any kind of other credit

- Severity / dimension / confidence: S1 / B / likely.
- Regulation: 12 CFR 613.3005, `12-cfr-613-3005.xml`: "shall have availability of credit for mortgages, other agricultural purposes, and family needs in the preferred position along with full-time farmers." Sentence 1 stays for other credit: "more restricted credit for other credit requirements ... as long as the total credit results in being primarily an agricultural loan."
- Repository: `specs/regimes/elig.md:203-205` ("`satisfied`: ... or the borrower is a preferred part-time farmer"); `compliance_mcp/elig/rules.py:144-147`; `compliance_mcp/elig/pack/input.schema.json:26-28`; `tests/test_elig_evaluator.py:213-216`.
- What is wrong: the text gives the preferred position for three kinds of credit: mortgages, other agricultural purposes, and family needs. The rule has no such condition. The case cannot carry the kind of the other credit. So credit for a need that is none of the three (for example a business that is not a farm) passes when the total credit is recorded as not primarily agricultural. The specification quotes the sentence (line 218) but its description of the preferred part-time farmer (line 203) leaves the three kinds out.
- Evidence: probe1 P5. Input: `farmer(full_time_farmer=False, includes_nonagricultural_credit=True, total_credit_primarily_agricultural=False, preferred_part_time_farmer=True)`. Output: `Covered | Compliant | Determined`, ELIG-TOTAL-AGRICULTURAL `satisfied`.
- Fix: specification first. Add a fact for the kinds of the other credit (a mortgage, family needs, another need). The preferred position satisfies the rule only when each kind is a mortgage or family needs. When the kinds are not recorded, that condition is not known. Record the reading in the issue file. Then `input.schema.json`, `rules.py`, the catalog (one field entry), tests. The same fact serves the issue "ELIG-NONFARM-PURPOSE and the preferred part-time farmer" (see Known issues review).

### ELIG-F05 ELIG-RURAL-PRICE gives not_satisfied when the determination of the lender is not recorded

- Severity / dimension / confidence: S1 / B and C / likely (the outcome is confirmed by probe).
- Regulation: 12 CFR 613.3030(a)(4)(ii), `12-cfr-613-3030.xml`: "Is otherwise determined to be moderately priced for housing values for the rural area where it is located, as documented by data ... Housing values at or below the 75th percentile of values reflected in such data will be deemed moderately priced." The 75th percentile is a deemed-compliant line. The text sets no cap.
- Repository: `specs/regimes/elig.md:461` ("the value is above the 75th percentile and the lender recorded no such determination"); `compliance_mcp/elig/rules.py:297`; `tests/test_elig_evaluator.py:376` (expects FAIL with the fact absent) and `:442` (the fact is taken out of the missing-fact check); no catalog field entry for `lender_determined_moderately_priced`.
- What is wrong: this is the one rule of the regime where a fact that is not recorded gives a failure. Above the line, the result depends on whether the home was "otherwise determined" to be moderately priced. With that fact absent, the evaluator gives Non-Compliant. The text does not say that a home above the line is not moderately priced. `not_satisfied` is right only when the case records `false`.
- Evidence: probe1 P6. Input: `rural(home_value=250001)` (75th percentile value 250000, source fact true, `lender_determined_moderately_priced` absent). Output: `Covered | Non-Compliant | Determined`, ELIG-RURAL-PRICE `not_satisfied`, `missing_facts: []`.
- Fix: specification first. Above the line: `review_required` when the determination is recorded as true, `not_satisfied` when it is recorded as false, `unable_to_determine` when it is not recorded. Then `rules.py:297`, `tests/test_elig_evaluator.py:376` and `:442`, and a field entry in the catalog (route `refer`, rule ELIG-RURAL-PRICE).

### ELIG-F06 ELIG-COVERAGE gives does_not_apply for an association or a Farm Credit Bank with title III recorded

- Severity / dimension / confidence: S1 / B / likely.
- Regulation: 12 CFR 613.3005, `12-cfr-613-3005.xml`: "each bank and association, except for banks for cooperatives". 613.3000(b), `12-cfr-613-3000.xml`: "Farm Credit institutions that operate under titles I or II of the Act". Both passages turn on the institution. 12 CFR 619.9060 (fetched 2026-12-09, not pinned): "A bank for cooperatives is a bank that is operating under section 3.0 of the Act." An association is not a bank. From knowledge: only a bank for cooperatives or an agricultural credit bank lends under title III.
- Repository: `specs/regimes/elig.md:62` ("`does_not_apply`: the loan is made under title III, or ..."); `compliance_mcp/elig/rules.py:109-110`; `tests/test_elig_evaluator.py:135` (`farmer(act_title="III")` with `lender_kind="association"`, expected `does_not_apply`).
- What is wrong: `act_title: III` alone removes the regime for each kind of lender. For an association (the user of this product) the record is in conflict, and the pinned text still reaches the institution. The evaluator gives Not Covered and Not Applicable and no other rule. One wrong value in `act_title` hides a recorded failure.
- Evidence: probe1 P1c. Input: `farmer(act_title="III", speculative_appreciation_primary_factor=True)` (lender is an association). Output: `Not Covered | Not Applicable | Determined`, rules `{ELIG-COVERAGE: does_not_apply}`. P1b: the same result for `lender_kind="farm_credit_bank"`.
- Fix: specification first. `does_not_apply` for title III needs a lender that is a bank for cooperatives or an agricultural credit bank. Title III with an association or a Farm Credit Bank is `unable_to_determine` (the record is in conflict), and the other rules run. In the same change, state the two points that the specification leaves open: an unrecorded `similar_entity_participation` is `unable_to_determine` (F20), and a similar-entity participation wins over title III (issue "ELIG-COVERAGE and a similar-entity participation under title III"). Then `rules.py:105-114`, `tests/test_elig_evaluator.py:134-140`. Pin 619.9060 with F08 if the requirement quotes it.

### ELIG-F07 No requirement applies 613.3010(a) "only if" to a loan with another basis

- Severity / dimension / confidence: S2 / A / likely (the missing fact is confirmed by probe).
- Regulation: 12 CFR 613.3010(a), `12-cfr-613-3010.xml`: "A borrower is eligible for financing for a processing or marketing operation under titles I and II of the Act only if the borrower: (1) Is a bona fide farmer, rancher, or producer or harvester of aquatic products who regularly produces some portion of the throughput". The same structure is in 613.3020(b) for the activities of a service business.
- Repository: `specs/regimes/elig.md:17` (Scope: "whether the purpose of the loan is inside the scope of financing for that borrower"), `:24` (the basis is the one category that the lender relies on), `:40-41`; `compliance_mcp/elig/rules.py:392` (the ELIG-PM rules run only for the basis `processing_marketing`); `compliance_mcp/elig/pack/input.schema.json` (no fact for what the loan finances when the basis is `farmer` or `aquatic`).
- What is wrong: the condition of 613.3010(a) is on the financing ("financing for a processing or marketing operation"), not on the category that the lender chose. A loan to a bona fide farmer that finances a processing plant, recorded with the basis `farmer`, gets no ELIG-PM rule. The throughput condition of (a)(1) is never read and the result can be Compliant. The specification has no requirement, no issue entry and no out-of-scope line for this.
- Evidence: the sample case (`sample_loan.json`, `elig_case`) and `farmer()` are Compliant with no fact about the financed operation. probe1 P8: the schema rejects a fact such as `finances_processing_or_marketing_operation` ("Additional properties are not allowed").
- Fix: specification first. Add a fact that records whether the loan finances a processing or marketing operation (and, if the owner wants the same guard, a farm-related service business). Add a requirement (for example ELIG-PM-BASIS, mark V, authority 613.3010(a) lead-in) for each basis that is not `processing_marketing`: `satisfied` when the loan finances no such operation, `not_satisfied` when it does, `unable_to_determine` when the fact is not recorded. If the owner does not want the rule, write an issue entry and an out-of-scope line. Then `input.schema.json`, `rules.py`, catalog, tests, `tests/fixtures/regimes/elig.json`, and the `elig_case` of `sample_loan.json` (it needs the new fact to stay Compliant).

### ELIG-F08 The definitions of part 619 that the pinned text uses are not pinned

- Severity / dimension / confidence: S2 / A / confirmed (fetched text).
- Regulation: 12 CFR 619.9025 (eCFR, 2026-12-09): "Agricultural land. Land improved or unimproved which is devoted to or available for the production of crops and other products such as but not limited to fruits and timber or for the raising of livestock." Also 619.9050 (associations), 619.9060 (bank for cooperatives), 619.9135 (direct lender: "authorized to lend to eligible borrowers identified in § 613.3000"), 619.9140 (Farm Credit bank(s) includes Farm Credit Banks, agricultural credit banks and banks for cooperatives), 619.9146 (Farm Credit institutions). 619.9330 defines "speculative purposes"; 613.3005 says "speculative appreciation", so that one is related, not the same term.
- Repository: `compliance_mcp/elig/pack/manifest.yaml:11-46` (five sources, all part 613); `specs/regimes/elig.md:145-161` (ELIG-FARMER reads "owns agricultural land" with no definition); `compliance_mcp/elig/pack/input.schema.json:19`; `compliance_common/templates/catalog/elig.yaml:230-234`; `specs/regimes/issues/elig.md:28-35`.
- What is wrong: the issue entry says that the pinned files do not define agricultural land. That is true, but the regulation defines it in part 619. ELIG-FARMER is `satisfied` on the fact `owns_agricultural_land` alone, and nothing tells the loan officer or the examiner which land counts (for example timber land and land "available for" production count). The lender terms of ELIG-COVERAGE ("Farm Credit bank", "association", "bank for cooperatives") are also defined there.
- Evidence: fetched part 619 on 2026-12-09; comparison with the manifest.
- Fix: pin 619.9025 (and 619.9050, 619.9060, 619.9140 for ELIG-COVERAGE) in `compliance_mcp/elig/pack/sources/`, `manifest.yaml` and `builders/sources.yaml`. Specification: add the 619.9025 quote as an authority of ELIG-FARMER and name the definition in the requirement text; update the issue entry (agricultural land is answered; agricultural products, aquatic products and "regularly produces" stay open). Then the schema description of `owns_agricultural_land` and the catalog `why` of that field.

### ELIG-F09 ELIG-COVERAGE wording says a fact is absent when the facts are recorded

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 613.3000(b), `12-cfr-613-3000.xml`: "Farm Credit institutions that operate under titles I or II of the Act". The text is silent on other financing institutions and on similar-entity participations (issues "Other financing institutions", "Similar-entity participations and title III").
- Repository: `compliance_mcp/elig/rules.py:106-107`, `:112-113`, `:317`; `compliance_common/templates/catalog/elig.yaml:7-10`.
- What is wrong: for a lender that is an other financing institution, or a similar-entity participation, each coverage fact is recorded. The finding says "Unable to determine: a fact is absent or conflicts" and the action says "Record the title of the Act, the kind of lender and whether this is a similar-entity participation." The real reason (the pinned text does not decide these loans) is not said. The message is the same sentence for `applies`, `does_not_apply` and `unable_to_determine`.
- Evidence: probe2 Q5 (`farmer(lender_kind="other_financing_institution")`) and Q6 (`farmer(similar_entity_participation=True)`): `missing: []`; examiner paragraph: "Condition: These eligibility rules apply to a loan of a Farm Credit bank or association under title I or II. Basis: Unable to determine: a fact is absent or conflicts. ... Action: Record the title of the Act, the kind of lender and whether this is a similar-entity participation."
- Fix: `rules.py`: a message for each reason (title III, bank for cooperatives, not a Farm Credit lender, other financing institution, similar-entity participation, fact not recorded). Catalog: the action and `refer` of ELIG-COVERAGE name the review of the two cases that the pinned text does not decide. Tests: assert the message for the two cases.

### ELIG-F10 The findings name the wrong missing fact or none

- Severity / dimension / confidence: S3 / C and D / confirmed.
- Regulation: none; this is the record against the specification line "A fact that is not recorded is never compliance" (`specs/regimes/elig.md:22`) and the brief's "misleading message".
- Repository: `compliance_mcp/elig/rules.py:217` and `:361-364`; `compliance_common/templates/catalog/elig.yaml:98` and the single `rule:` of the fields at `:200-201`, `:210-211`, `:230-254`, `:260-261`, `:280-281`, `:370-376`.
- What is wrong: three defects.
  1. When the lender relies on path 1 and a path 1 fact is recorded as false, `rules.py:217` reports `pm_relied_path` as a missing fact. The fact is recorded. The sheet tells the loan officer to record the path.
  2. A fact that two or more rules read has one rule in the catalog (`borrower_type`, the farmer and aquatic facts, `includes_nonagricultural_credit`, `pm_relied_path`, `loan_closed`, `closing_date`, `transaction_date`). The examiner paragraph of each other rule says "a fact is absent or conflicts" and names no fact. The loan-officer sheet lists the fact with no rule and adds a second line for the rule.
  3. The `refer` text of ELIG-PM-INTENT says "is not documented". It is also used for `unable_to_determine`, where the plan can be in the file. The other entries say "is not shown".
- Evidence: probe1 P7: `processing(pm_relied_path=1, borrower_regularly_produces_throughput=False, owns_agricultural_land=True)` gives `missing: [('pm_relied_path', 'needed for ELIG-PM-DOCUMENTATION')]`, and the sheet line "The plan of the legal entity to keep its eligibility during the loan is not documented." while `maintenance_plan_in_file` is true. probe2 Q1: `rural(owns_agricultural_land=DROP)` gives an ELIG-RURAL-HOMEOWNER paragraph with no "missing:" part, and the customer item has `rule_ids: []`. Q2, Q3, Q4 show the same for ELIG-PM-INTENT, ELIG-PM-INTEGRATION, ELIG-NONFARM-PURPOSE and ELIG-SERVICE-PURPOSE.
- Fix: `rules.py:217`: do not report a recorded fact as missing (F02 removes this path for two rules). Catalog: give each shared field a `rule` pattern that matches each rule that reads it (the catalog accepts a glob), and change line 98 to "is not shown". Tests: one test that each `unable_to_determine` paragraph with a missing fact names it.

### ELIG-F11 "Lawfully admitted foreign national" is wider than the definition of a person

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 613.3000(a)(3), `12-cfr-613-3000.xml`: "a foreign national who has been lawfully admitted into the United States either for permanent residency pursuant to 8 U.S.C. 1101(a)(20) or on a visa pursuant to a provision in 8 U.S.C. 1101(a)(15) that authorizes such individual to own property or operate or manage a business or a legal entity."
- Repository: `compliance_mcp/elig/rules.py:319`; `compliance_common/templates/catalog/elig.yaml:23`, `:26`, `:219`. The specification (`specs/regimes/elig.md:111`) and the schema are right.
- What is wrong: the message, the requirement sentence and the customer `why` say "a lawfully admitted foreign national" or "lawful admission as a foreign national". A foreign national who is lawfully admitted on a visa that does not give the named authority is not a person of the subpart. The wording states a wider class than the text.
- Evidence: comparison of the words. Examiner paragraph in probe1 N1.
- Fix: catalog and message: "a United States citizen, or a foreign national lawfully admitted for permanent residency or on a visa that authorizes the individual to own property or to operate or manage a business or a legal entity". Keep the 20-word limit of `why` with a shorter true form ("permanent residency or a qualifying visa").

### ELIG-F12 The catalog asks for the "main business" where the text says "essentially other than farming"

- Severity / dimension / confidence: S3 / D / likely.
- Regulation: 12 CFR 613.3005, `12-cfr-613-3005.xml`: full-time farmer is "one whose primary business and vocation is farming"; the other end is "the applicant whose business is essentially other than farming", reached "as the emphasis moves away from the full-time bona fide farmer". The text has two tests and a range between them.
- Repository: `compliance_common/templates/catalog/elig.yaml:72` ("Record the main business of the applicant"), `:278-279` (label "whether your main business is not farming", `why` "A business that is essentially not farming"), against `:258` ("whether farming is the primary business"); `compliance_mcp/elig/pack/input.schema.json:29` (no description).
- What is wrong: "main business is not farming" is the test of a less than full-time farmer, not the test of "essentially other than farming". With this label, each part-time farmer answers yes. Then ELIG-NONFARM-PURPOSE gives `not_satisfied` for each part-time farmer who has other credit, and ELIG-TOTAL-AGRICULTURAL can never help. The fact is also sent to the customer, and it is a judgment of the lender on a range.
- Evidence: comparison of the words; probe1 R1 shows the two rules fail together.
- Fix: catalog: use the words of the text ("whether the business is essentially other than farming"), route `refer`, action "Record the finding of the lender that the business of the applicant is essentially other than farming". Schema: add a description that separates the fact from `full_time_farmer`.

### ELIG-F13 Three rules state a policy duty of the board as a direct file duty, and "required factors" is narrower than the text

- Severity / dimension / confidence: S3 / B and D / likely.
- Regulation: 12 CFR 613.3010(d), `12-cfr-613-3010.xml`: "The board of directors ... must adopt a policy that ... ensures that the institution, at a minimum, develops and implements: (1) Procedures on how, at or before the time a loan is made, the institution will document: ..."; (d)(3): "Procedures ... that require consideration of all relevant facts and circumstances, which include the extent to which: (i) ... (ii) ... (iii) ...".
- Repository: `specs/regimes/elig.md:280-341` (mark V, no quote of the (d) lead-in); `compliance_mcp/elig/rules.py:327-329`; `compliance_common/templates/catalog/elig.yaml:87`, `:95`, `:103`.
- What is wrong: the text does not say "the institution must document". It says that the board must adopt a policy that makes the institution develop and implement procedures to document. The file check is evidence that the procedures are implemented. The wording gives the examiner a duty sentence that is not in the cited paragraph. For (d)(3), the three factors are examples ("which include") of "all relevant facts and circumstances". The message says "the required factors" and the rule is `satisfied` on the three alone. The specification also reads "the time a loan is made" as the closing date and does not record this as a reading.
- Evidence: comparison of the words; examiner paragraphs in probe1 P4.
- Fix: specification: add the (d) lead-in as an authority of the three requirements, say in each that the rule checks the file for the record that the required procedures produce, and record the closing-date reading in the issue file. Catalog and messages: "The file must show the documentation that the procedures of the institution require ..." and "consider all relevant facts and circumstances, including shared resources, coordination or reliance, and economic dependence".

### ELIG-F14 Rural home wording and citations differ from 613.3030(a)

- Severity / dimension / confidence: S3 / B and D / likely (item 1 is a question for counsel).
- Regulation: 12 CFR 613.3030(a)(1), `12-cfr-613-3030.xml`: "an individual who resides in a rural area"; (a)(2): "a single-family moderately priced dwelling located in a rural area that will be owned and occupied as the rural homeowner's principal residence"; (a)(4): "either: (i) Satisfies the criteria in section 8.0 of the Act ... or (ii) Is otherwise determined ...".
- Repository and what is wrong:
  1. `compliance_mcp/elig/pack/input.schema.json:59`, `specs/regimes/elig.md:403`, catalog `:429` say "resides or will reside". The text says "resides". The wider reading is not recorded in the issue file.
  2. `specs/regimes/elig.md:419-434`: ELIG-RURAL-AREA asks if the home is in a rural area and cites only (a)(3), the definition. The condition that the home is "located in a rural area" is in (a)(2). The examiner paragraph cites a paragraph that does not speak of a home.
  3. Catalog `:159`: the requirement of ELIG-RURAL-PRICE says "with data from a recognized source". It leaves out the alternative of (a)(4)(i), and it is the requirement sentence of the `review_required` finding for section 8.0 (probe2 Q7). "Recognized" stands for "credible, independent, and recognized national or regional source".
  4. Catalog `:458-459`: "whether you will live in the home" and "requires that you live in the home". The text says "principal residence". A second home passes this question.
  5. `compliance_mcp/elig/rules.py:334` and catalog `:143`: "small town or village" for "a population of not more than 2,500 persons".
- Evidence: comparison of the words; probe2 Q7.
- Fix: specification: add (a)(2) as an authority of ELIG-RURAL-AREA; write an issue entry for "or will reside" or delete the words. Catalog: the five wordings above, in the words of the text.

### ELIG-F15 Farm-related service wording: "the limited authority" and "a service borrower can finance"

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 613.3020(c), `12-cfr-613-3020.xml`: "Farm Credit banks and associations operating under section 1.7(a) of the Act"; 613.3020(b): "A Farm Credit Bank, agricultural credit bank, or direct lender association may finance".
- Repository: `compliance_mcp/elig/rules.py:332`; `compliance_common/templates/catalog/elig.yaml:119`, `:127`, `:418-419`; `specs/regimes/issues/elig.md:182-191` (applied entry that removed the citation).
- What is wrong: "a lender under the limited authority" is not a term of the text, and the wording gives no way to know which lender it means. The words "section 1.7(a) of the Act" are in the quoted authority of the rule itself (12 CFR 613.3020(c)), so they are not a citation from memory. In line 119 the borrower finances; in the text the lender finances.
- Evidence: comparison of the words.
- Fix: message, requirement and field `why`: "A lender that operates under section 1.7(a) of the Act, as 12 CFR 613.3020(c) names it, finances only necessary capital structures, equipment and initial working capital". If the citation guard rejects these words, the owner decides between a guard exception for words that are inside a quoted authority and a pin of the statute. Line 119: "The activities that the lender can finance for a service borrower depend on ...".

### ELIG-F16 ELIG-TOTAL-AGRICULTURAL shows the same citation twice

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 613.3005, one unnumbered paragraph.
- Repository: `specs/regimes/elig.md:212-218` (two authorities with the same cite); `compliance_common/templates/catalog/elig.yaml:62` ("12 CFR 613.3005; 12 CFR 613.3005").
- What is wrong: the examiner paragraph and the loan-officer label print "12 CFR 613.3005; 12 CFR 613.3005".
- Evidence: probe1 R1: "Requirement: ELIG-TOTAL-AGRICULTURAL, 12 CFR 613.3005; 12 CFR 613.3005: ...".
- Fix: specification: make one authority with one quote. The two sentences are adjacent in the source ("conservative credit to less than full-time farmers ... in the preferred position along with full-time farmers."), and the joined quote is under 1500 characters. Export the authorities, then set the catalog cite to "12 CFR 613.3005".

### ELIG-F17 The scope note and the prompt name fewer limits than the evaluator has

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 613.3010(d) (board policy), 613.3000(b) (lenders of titles I and II).
- Repository: `compliance_mcp/elig/regime.yaml:5`; `prompts/elig.md:40`.
- What is wrong: the note names creditworthiness, the amount of credit, portfolio limits and title III. It does not say that the review does not decide (1) a loan of an other financing institution or a similar-entity participation (the evaluator returns Unable To Determine), (2) whether the board adopted the policy and procedures of 613.3010(d) and the reports of 613.3010(c), (3) the meaning of the recorded findings of the lender (agricultural land, agricultural products, functional integration, the section 8.0 criteria). An examiner reads the note as the full list of limits.
- Evidence: comparison with `specs/regimes/elig.md:45-51` and the issue file.
- Fix: `regime.yaml` `scope_note`, then the last bullet of the prompt body (through `python3 -m builders.build body --domain elig`).

### ELIG-F18 thresholds.yaml marks regulatory values as institution policy

- Severity / dimension / confidence: S3 / B / confirmed.
- Regulation: the seven values are in 613.3010(a)(2) to (a)(5), 613.3020(b) and 613.3030(a)(3). Each agrees with the text (50, 25, 20, 20, 50, 50, 2,500).
- Repository: `compliance_mcp/elig/pack/thresholds.yaml:2` (`source_type: institution_policy`) against `:3` ("Each value is regulatory").
- What is wrong: the file contradicts itself. The packs `mla`, `respa` and `fcra` use `source_type: regulatory_values`.
- Evidence: the file; `grep source_type compliance_mcp/*/pack/thresholds.yaml`.
- Fix: `source_type: regulatory_values`. Run the evaluator tests.

### ELIG-F19 The wording says "agricultural" for a borrower whose basis is aquatic

- Severity / dimension / confidence: S3 / D / question.
- Regulation: 12 CFR 613.3000(b): "for any agricultural or aquatic purpose and for other credit needs". 613.3005 says "primarily an agricultural loan" and "agricultural needs only", and counts "producing or harvesting aquatic products" in the full-time farmer.
- Repository: `specs/regimes/elig.md:39` (both rules run for the basis `aquatic`); `compliance_mcp/elig/pack/input.schema.json:26` ("a need that is not agricultural"); `compliance_common/templates/catalog/elig.yaml:263`.
- What is wrong: for a harvester in open waters, the specification does not say if an aquatic purpose is "agricultural" for the two rules of 613.3005. A loan officer can record a boat loan as "credit for needs that are not agricultural". Then a loan that 613.3000(b) permits can fail.
- Evidence: comparison of the words. No probe: the fact is recorded by the lender.
- Fix: issue entry for counsel. Until it is decided, the schema description and the catalog label say "not agricultural and not aquatic".

### ELIG-F20 The specification does not state two things that the code does

- Severity / dimension / confidence: S4 / C / confirmed.
- Repository: `specs/regimes/elig.md:61-63` against `compliance_mcp/elig/rules.py:111-113` and `tests/test_elig_evaluator.py:143`; `compliance_mcp/elig/rules.py:372-377` and `:412-417`.
- What is wrong: (1) an unrecorded `similar_entity_participation` gives `unable_to_determine` in code. The specification lists it under no outcome. The code is right. (2) The specification has no statement of the classification and the compliance result (Covered, Compliant, Potential Issue, Non-Compliant, Unable To Determine). The code decides them. Example, probe1 C1: with `act_title` absent and speculation recorded as a primary factor, the result is Unable To Determine, not Non-Compliant. Other regime specifications also have no such section.
- Fix: add one sentence to ELIG-COVERAGE (with F06) and a short "Result" section to the specification.

### ELIG-F21 Facts that conflict are not checked

- Severity / dimension / confidence: S4 / C / confirmed for item 1; item 2 from knowledge.
- Repository: `compliance_mcp/elig/rules.py:172-174`; `tests/test_elig_evaluator.py:20` and `:73`.
- What is wrong: (1) probe1 B5: path 4 is met with `eligible_owner_regular_throughput_percent=20` while `eligible_owners_regularly_produce_throughput=False`. The result is Compliant. (2) From knowledge, not verified against text: section 1.7(a) is in title I. The test builder `service()` has `act_title="II"` with `lender_operates_under_section_1_7a=True`.
- Fix: decide in the specification if a conflict gives `unable_to_determine`. Low priority.

### ELIG-F22 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed.
- Repository: `tests/test_elig_evaluator.py`.
- Boundaries and cases with no test (the code is right in each; probe1 B1 to B4): ownership of exactly 50 percent (not path 2; path 3 with control); path 4 just under 25 percent ownership or just under 20 percent throughput; ELIG-PERSON-STATUS for the basis `aquatic` with a failing status; ELIG-LEGAL-ENTITY for a legal entity with the basis `farm_related_service`; a loan with `loan_closed=False` and no documentation (F03); a recorded path that the facts do not meet (F01); `loan_proceeds_uses=["capital_structures"]`.
- Tests that expect an answer that this audit disputes: `:135` (F06), `:213-216` for the preferred part-time farmer (F04), `:296-300` (F02), `:376` (F05).
- Fix: add the cases with the fixes above.

### ELIG-F23 Small notes

- Severity / dimension / confidence: S4 / D / confirmed unless marked.
- `compliance_mcp/elig/rules.py:322`: the ELIG-AQUATIC message leaves out "under uncontrolled conditions", the words that separate (a)(4) from "aquatic products under controlled conditions" in (a)(1).
- `compliance_mcp/elig/rules.py:324` and catalog `:63`: "must" for a sentence that states an "objective" with the condition "as long as" (613.3005, sentence 1). Question for counsel; the specification should record that it reads the objective as a condition.
- `prompts/elig.md:47`: the prompt defines "throughput"; the pinned text does not. `prompts/elig.md:44`: "the Farm Credit Act"; 12 CFR 619.9000 (fetched): "The Farm Credit Act of 1971".
- `specs/regimes/elig.md:74`: the 613.3005 quote of ELIG-COVERAGE stops at "to provide full credit". It reads as a credit rule in a coverage finding. A quote that ends after "except for banks for cooperatives," is not possible alone, so say in the requirement text why it is quoted.
- `docs/suite.md:24` says "none recorded"; `specs/regimes/elig.md:28` names AR-10 and AR-11 in prose and no requirement has a `los` field.
- `compliance_mcp/elig/regime.yaml:3` title "Borrower eligibility and scope of financing" against the specification title "Eligibility of the borrower and scope of financing".
- The case carries one borrower. The pinned text has no rule for a second borrower, so this is a limit to state in the Scope, not a gap.
- `tests/test_elig_evaluator.py:406`: the docstring says that the shared loan files get the sample cases "in a later step"; `sample_loan.json` has `elig_case`.

## Known issues review

- Other financing institutions | 1 | Stays open by owner decision; from knowledge the rules are in 12 CFR part 614 subpart P, not pinned; the wording defect is F09.
- Similar-entity participations and title III | 1 | Subparts B and C stay out of scope; no change.
- Meaning of agricultural and aquatic terms | 3 | "Agricultural land" is defined in 12 CFR 619.9025; pin it (F08). The other terms stay open.
- ELIG-TOTAL-AGRICULTURAL and the measure of "primarily" | 1 | The text gives no measure; the finding of the lender is the right fact.
- ELIG-NONFARM-PURPOSE and the preferred part-time farmer | 3 | The text is in conflict for counsel, but `not_satisfied` states a breach where sentence 2 says "shall have availability of credit for ... family needs"; with the fact of F04, give `review_required` when the borrower is a preferred part-time farmer and the other credit is a mortgage or family needs.
- Conservative and restricted credit | 1 | Underwriting; stays out of scope.
- ELIG-PM-ELIGIBILITY and the word "or" after path 4 | 2 | Alternatives: each of (a)(1) to (a)(5) starts with "Is", paragraphs (2) to (5) each say "not eligible under paragraph (a)(1)", so the five cannot be joint conditions; close the entry.
- Portfolio limits | 1 | Limits on institution totals; stays out of scope.
- Reports and policies of the institution | 1 | Stays out of scope; the wording of the file rules must show the policy basis (F13).
- Section 1.7(a) and section 8.0 of the Act are not pinned | 1 | Stays open until the statute is pinned; the fetch of the United States Code failed today; F15 covers the wording.
- ELIG-RURAL-PRICE above the 75th percentile | 1 | Question for counsel; `review_required` is right; the missing-fact case is F05.
- ELIG-RURAL-ONE-HOME and a refinance | 2 | The text counts homes ("on more than one rural home"), not loans; two loans on one home are one home; close the entry.
- ELIG-COVERAGE and a similar-entity participation under title III | 3 | The specification must say which outcome wins; one sentence, with F06.
- ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown | 3 | The specification must state the outcome; F02 removes the case, and F10 item 1 is its wrong missing fact.
- A need that is not agricultural and credit for other requirements | 1 | One fact for two phrases is a reading for a reviewer; the fact of F04 makes it exact.
- A loan that did not close | 3 | The specification must say that `loan_closed: false` records no closing and what an absent flag gives; F03 is the wrong outcome in the same branch.
- ELIG-SERVICE-LIMIT with no fact about section 1.7(a) | 2 | When each use is a permitted use, the limit is met if it applies and has no effect if it does not; `satisfied` agrees with 613.3020(c); close the entry.
- Effective start of the pack values | 1 | No effect at origination today; the eCFR version list shows no amendment after 2017-01-01; the effective date of 73 FR 30475 is not in a pinned or fetched text. Note: the values of 613.3020 and 613.3030 are older than 2008 (last amended 66 FR 28643, May 24, 2001).

## Narrative facts

1. Rule messages: 22 of 22 are one fixed sentence for every outcome (`compliance_mcp/elig/rules.py:316-339`, used at `:359`). 0 vary with the facts. No rule result carries a `value` or a `threshold`, so the examiner Condition never adds "the record shows X against Y". 2 messages are word for word the catalog requirement (ELIG-COVERAGE, ELIG-SERVICE-LIMIT). The other 20 are a paraphrase of it. So each Condition repeats its Requirement. Example (probe1 P6): "Requirement: ... The home must be moderately priced for its rural area, with data from a recognized source. Condition: The home must be moderately priced." The home value and the 75th percentile value are in the record and not in the finding.
2. Longest `cite` lists: ELIG-PM-ELIGIBILITY (5), ELIG-BORROWER-CATEGORY (4), then six rules with 2: ELIG-COVERAGE, ELIG-TOTAL-AGRICULTURAL (the same cite twice, F16), ELIG-PM-DOCUMENTATION, ELIG-PM-INTENT, ELIG-SERVICE-PURPOSE, ELIG-RURAL-PRICE.
3. Catalog `requirement` sentences: 11 to 20 words each. None explains the regulation at length. The longest are ELIG-RURAL-AREA (20), ELIG-COVERAGE (19) and ELIG-RURAL-HOMEOWNER (19).
4. Other facts for the tightening work: for `does_not_apply` and `applies` the fixed message of ELIG-COVERAGE still says "These eligibility rules apply ..."; 16 missing facts can be listed for one ELIG-PM-ELIGIBILITY finding (probe1 B1), and the examiner paragraph shows 3 "and others".

## Proposed plan steps

Each step leaves `check_regime_spec.py elig`, `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py elig` and `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_elig_evaluator` green. Inside a step, change the specification first and raise `revision`, then export with `check_regime_spec.py --export elig`.

1. Pin the part 619 definitions. Findings: F08. Files: `compliance_mcp/elig/pack/sources/` (new files for 619.9025, 619.9050, 619.9060, 619.9140), `pack/manifest.yaml`, `builders/sources.yaml`, `specs/regimes/elig.md` (ELIG-FARMER authority), `specs/regimes/issues/elig.md`, `pack/authorities.yaml` (export). Check: `check_regime_spec.py elig`.
2. Specification and evaluator: ELIG-COVERAGE. Findings: F06, F20 item 1, issue "ELIG-COVERAGE and a similar-entity participation under title III". Files: `specs/regimes/elig.md`, issue file, `compliance_mcp/elig/rules.py`, `tests/test_elig_evaluator.py`. Check: `CoverageTests`, with a new test that an association with title III is `unable_to_determine` and the other rules run.
3. Specification and evaluator: ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT by kind of borrower. Findings: F02, F10 item 1, issue "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown". Files: specification, issue file, `rules.py`, tests. Check: `ProcessingFileTests`, with a legal entity on path 1 and no documentation expected `not_satisfied`.
4. Specification and evaluator: documentation before the loan is made. Findings: F03, issue "A loan that did not close". Files: specification, issue file, `rules.py`, tests. Check: `ProcessingFileTests`, with `loan_closed=False` and no documentation expected `unable_to_determine`.
5. Specification and evaluator: ELIG-PM-INTEGRATION when only path 5 is met. Findings: F01. Files: specification, `rules.py`, tests. Check: `ProcessingFileTests.test_integration` with the P2 and P2b cases.
6. Specification and evaluator: ELIG-RURAL-PRICE with no recorded determination. Findings: F05. Files: specification, `rules.py`, tests (`:376`, `:442`), catalog (one field entry). Check: `RuralHomeTests.test_price`.
7. Specification and evaluator: the kinds of other credit. Findings: F04, issue "ELIG-NONFARM-PURPOSE and the preferred part-time farmer". Files: specification, issue file, `pack/input.schema.json`, `rules.py`, catalog (one field entry), tests. Check: `ProductionPurposeTests`.
8. Specification and evaluator: the processing or marketing purpose under another basis. Findings: F07. Files: specification (new requirement), `pack/input.schema.json`, `rules.py`, catalog (rule and field entries), tests, `tests/fixtures/regimes/elig.json`, `sample_loan.json` (`elig_case`). Check: `trace_spec.py elig` and the full unittest module; the sample case stays Compliant. Owner decision first: rule, or an issue entry and an out-of-scope line.
9. Specification wording and authorities. Findings: F13 (the (d) lead-in authority and the closing-date reading), F14 items 1 and 2, F16, F19, F20 item 2, F23 (coverage quote, objective reading, one-borrower limit). Close the three class 2 issue entries. Files: specification, issue file, `pack/authorities.yaml` (export). Check: `check_regime_spec.py elig`, `trace_spec.py elig`.
10. Pack label. Findings: F18. File: `pack/thresholds.yaml`. Check: the unittest module.
11. Rule messages that vary with the facts. Findings: F09, F23 (ELIG-AQUATIC message), Narrative facts 1. Files: `rules.py` (message for each outcome and reason; value and threshold for the rules that compare a number), tests. Check: a new test that no finding paragraph has a Condition equal to its Requirement, and that the OFI and similar-entity findings name their reason.
12. Catalog wording. Findings: F10 items 2 and 3, F11, F12, F13, F14 items 3 to 5, F15, F16 (cite). File: `compliance_common/templates/catalog/elig.yaml`. Check: `SampleCaseTests.test_the_catalog_text_is_short`, `trace_spec.py elig`, and a new test that each `unable_to_determine` paragraph with a missing fact names it.
13. Scope note and prompt. Findings: F17, F23 (prompt terms). Files: `compliance_mcp/elig/regime.yaml`, `prompts/elig.md` (through `python3 -m builders.build body --domain elig`), `docs/suite.md` (AR-10, AR-11 or the prose of the specification). Check: `python3 -m builders.build verify-prompts`.
14. Remaining tests. Findings: F21, F22. File: `tests/test_elig_evaluator.py`. Check: the unittest module.
