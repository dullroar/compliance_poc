---
gist: "Read me when: you work on a finding of the regulation audit of the regime `vmi` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: vmi (Voluntary monitoring information (Regulation B)), specification revision 4
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 19 findings: 1 S1, 3 S2, 9 S3, 6 S4. One deferred issue is in class 3 (co-applicants).

The three that matter most:

1. VMI-F01 (S1). VMI-PROHIBITED gives `not_satisfied` and Non-Compliant when the case does not record the community property fact. The message then states "outside a community property context", which the record does not show.
2. VMI-F02 (S2). The official interpretation of 12 CFR 1002.13 (Supplement I) is not pinned. It holds five exceptions to the duty to request. The evaluator has no fact for them, so it gives Non-Compliant for an item that was not requested where the interpretation says there is no duty (applicant that is not a natural person, refinancing by the same creditor, loan-shopping service, construction-only financing).
3. The deferred issue "VMI co-applicants" (class 3). The text puts the first co-applicant in the duty. The evaluator can give "VMI Collected Properly / Compliant" for a joint application with no record for the co-applicant.

The readings of the pinned paragraphs that the rules use are otherwise correct. The pins are current. No number in this regime changes each year.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py vmi`: `ok vmi: 12 requirements`, exit 0.
- `.venv/bin/python scripts/trace_spec.py vmi` (as the brief gives it): FAIL for each outcome, exit 1. Cause: `ModuleNotFoundError: No module named 'evaluator_contract'`. The command needs `PYTHONPATH=tests`. This is a defect of the command, not of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py vmi`: `ok vmi: 12 requirements traced (stage code)`, exit 0.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_vmi_evaluator`: 28 tests, OK.
- Currency, eCFR versioner API, title 12 `up_to_date_as_of` 2026-12-09:
  - 12 CFR 1002.13 on 2026-12-09 is equal to the pin (diff with the `hierarchy_metadata` attribute removed: no difference).
  - 12 CFR 1002.5 on 2026-12-09 is equal to the pin.
  - 12 CFR 1002.5 on 2024-05-01 (the evaluation date of the tests and of the sample loan) against the pin: the only differences are in (a)(4)(vii) to (x) (small business collection) and in the amendment note. No paragraph that a rule quotes changed.
  - Version list of part 1002: last change of 1002.13 is 2023-08-29, of 1002.5 is 2026-06-30. Both are before the pin date 2026-10-07.
- Fetched and read, not pinned: Supplement I to part 1002 (comments on 1002.5 and 1002.13), 12 CFR 1002.4 and 12 CFR 1002.12, all as of 2026-12-09. Files: `<audit work folder>/probe/vmi/fetch/`.
- Probes: `<audit work folder>/probe/vmi/probe1.py` and `<audit work folder>/probe/vmi/probe2.py` (helper `probe1_lib.py` in the same folder). 22 cases. The findings give the inputs and outputs.
- Repository state: I changed no file. During the audit another process changed `memory/AGENTS.md` and added `memory/claude-only-testing.md` and `plans/archive/regaudit/` (file times 08:50 and 08:54). These are not from this audit.

## Coverage table

Pinned text, 12 CFR 1002.13 (`compliance_mcp/vmi/pack/sources/12-cfr-1002-13.xml`):

| Paragraph | Held by |
| --- | --- |
| (a)(1) stem: when the creditor "shall request as part of the application" | VMI-COVERAGE, VMI-REQUEST, VMI-REQUEST-* |
| (a)(1)(i), (A) and (B): ethnicity and race, two sets of categories | VMI-REQUEST-* (request only). Categories: issue "VMI categories for ethnicity and race" |
| (a)(1)(ii) sex | VMI-REQUEST-SEX. No authority quotes the paragraph (VMI-F07) |
| (a)(1)(iii) marital status, three categories | VMI-REQUEST-MARITAL-STATUS, VMI-MARITAL-TERMS |
| (a)(1)(iv) age | VMI-REQUEST-AGE. No authority quotes the paragraph (VMI-F07) |
| (a)(2) sentence 1: dwelling, one to four units | VMI-COVERAGE |
| (a)(2) sentence 2: condominium or cooperative unit, mobile or manufactured home | No line. The fact `secured_by_dwelling` carries it without a definition (VMI-F17) |
| (b) sentence 1: application form or separate form | Permission. No line (VMI-F17) |
| (b) sentence 2: asked but not required | Issue "VMI answer is optional" |
| (b) sentence 3: declination noted on the form | VMI-REQUEST-* |
| (b) sentence 4: note ethnicity, race and sex by observation or surname | VMI-OBSERVATION-*. Issue "VMI-OBSERVATION-* channel" |
| (b) sentence 5: appendix B restrictions | Issue "VMI-OBSERVATION-* appendix B restrictions" |
| (b) sentence 6: co-applicants | Issue "VMI co-applicants" |
| (c) sentences 1 and 2: disclosure | VMI-DISCLOSURE (one fact for both sentences) |
| (d) substitute program | VMI-SUBSTITUTE |

Pinned text, 12 CFR 1002.5 (`compliance_mcp/vmi/pack/sources/12-cfr-1002-5.xml`):

| Paragraph | Held by |
| --- | --- |
| (a)(1) general rule | VMI-INQUIRY-LIMIT (authority, cited as "(a)", VMI-F09) |
| (a)(2) sentence 1: 1002.13 collection "notwithstanding" (b) to (d) | Implied by rule order (the limits run only when collection is not required). Not quoted. No defect |
| (a)(2) sentence 2: information that a regulation, order or agreement requires | VMI-PERMITTED, VMI-INQUIRY-LIMIT |
| (a)(3) special purpose credit | VMI-INQUIRY-LIMIT `review_required`. No authority (VMI-F08) |
| (a)(4)(i) to (x) | Issue "VMI-PERMITTED excluded transactions". No authority (VMI-F08) |
| (b) stem: race, color, religion, national origin, sex; applicant "or any other person" | VMI-INQUIRY-LIMIT for ethnicity, race and sex of the applicant. Color, religion and other persons: no line (VMI-F17) |
| (b)(1) self-test, with the disclosure (i) to (iv) | VMI-INQUIRY-LIMIT `review_required`. Conditions not named, no authority (VMI-F08) |
| (b)(2) sentence 1: optional title | Decided in the requirement text and in issue "VMI-INQUIRY-LIMIT" |
| (b)(2) sentence 2: terms neutral as to sex | No line (VMI-F17) |
| (c) spouse or former spouse | Out of scope |
| (d)(1) sentence 1: individual unsecured credit | VMI-PROHIBITED (VMI-F01) |
| (d)(1) sentence 2: three terms | VMI-MARITAL-TERMS |
| (d)(1) sentence 3: may explain "unmarried" | No line (VMI-F17) |
| (d)(2), (d)(3), (e) | Out of scope |

Not pinned, text as of 2026-12-09, fetched 2026-12-11:

| Passage | Held by |
| --- | --- |
| Supplement I, comments 13(a)-1, -3, -5, -6 and 13(b)-5 (exceptions to the duty) | GAP (VMI-F02) |
| Supplement I, comments 13(b)-3 and 13(b)-4 (mail, telephone, video) | GAP (VMI-F03). The observation part is in issue "VMI-OBSERVATION-* channel" |
| Supplement I, comments 13(a)-7, 13(a)-8, 13(b)-1 (categories, more than one designation) | Issue "VMI categories for ethnicity and race" |
| Supplement I, comment 13(b)-6 (inadvertent notation) | No line. Bears on VMI-INQUIRY-LIMIT (VMI-F08, note) |
| 12 CFR 1002.4(c) written application for 1002.13 credit | GAP (VMI-F04) |
| 12 CFR 1002.4(d)(1) clear and conspicuous form of a written disclosure | GAP, small (VMI-F04) |
| 12 CFR 1002.12(b)(1)(i) retention of monitoring information for 25 months | Not at origination. No line needed for this regime |

## Findings

### VMI-F01 VMI-PROHIBITED gives Non-Compliant when the community property fact is not recorded

- Severity / dimension / confidence: S1 / B and C / likely (the behavior is confirmed by probe; the defect is that an unrecorded exception fact gives a definite violation).
- Regulation: 12 CFR 1002.5(d)(1), `compliance_mcp/vmi/pack/sources/12-cfr-1002-5.xml`: "a creditor shall not inquire about the applicant's marital status unless the applicant resides in a community property state or is relying on property located in such a state as a basis for repayment of the credit requested."
- Repository: `specs/regimes/vmi.md:214` ("the case does not record that the applicant resides in a community property state"); `compliance_mcp/vmi/rules.py:116-117` (`elif unsecured and not case.get("community_property")`); `compliance_mcp/vmi/pack/input.schema.json:36-38`; `tests/test_vmi_evaluator.py:43-46`.
- What is wrong: The exception is part of the rule. When the case is silent on it, the evaluator cannot know that the inquiry was prohibited. It gives `not_satisfied`, "Non-Compliant", no missing fact, and a message that states a fact that the record does not hold. If the applicant resides in a community property state, the text permits the inquiry. Each other unrecorded fact of this evaluator (`individual_unsecured`, `hmda_reportable`, `declination_noted`, `terms_valid`) gives `unable_to_determine`. The specification states the outcome, so this is a specification defect first. It is not recorded as a "more restrictive reading" and has no issue entry. The ECOA specification has the same convention (`specs/regimes/ecoa.md:212`).
- Evidence: probe P1. Input: `{"evaluation_date":"2024-05-01","primarily_purchase_or_refinance":true,"principal_residence":true,"secured_by_dwelling":false,"dwelling_units":1,"hmda_reportable":false,"individual_unsecured":true,"application_channel":"face_to_face","monitoring":{"items":{"marital_status":{"requested":true}}},"data_use":{"used_in_underwriting":false},"firewall":{"underwriting_access_restricted":true,"decision_makers_without_access":true,"audit_logging":true}}`. Output: `VMI-PROHIBITED not_satisfied | Marital status was requested for individual unsecured credit outside a community property context (1002.5(d)(1)).` Verdict `VMI Collection Deficiency | Determined | Non-Compliant`. `missing_facts: []`. Probe P1b (`community_property: false`) gives the same output. Probe P1c (`community_property: true`) gives no VMI-PROHIBITED result and "VMI Not Required".
- Fix: Specification: in VMI-PROHIBITED, `not_satisfied` only when the case records `community_property` as false; `unable_to_determine` when it is not recorded (missing fact `community_property`). Add an issue entry. If the owner keeps the present outcome, record it in the requirement as the more restrictive reading and change the message to "the case does not record a community property state". Code: `compliance_mcp/vmi/rules.py` (three states, missing fact). Catalog: `compliance_common/templates/catalog/vmi.yaml` (field entry `community_property`, route refer). Tests: `tests/test_vmi_evaluator.py` (three cases with `secured_by_dwelling=False`). The owner must decide if `specs/regimes/ecoa.md` follows.

### VMI-F02 Exceptions of the official interpretation to the duty to request are not held

- Severity / dimension / confidence: S2 / A / confirmed (fetched text; the schema rejects each fact).
- Regulation: Supplement I to 12 CFR part 1002, text as of 2026-12-09, fetched 2026-12-11, not pinned (`<audit work folder>/probe/vmi/fetch/supp-I.txt`, lines 302-325):
  - 13(a)-1: "Section 1002.13 applies only to applications from natural persons."
  - 13(a)-3: "An application for temporary financing to construct a dwelling is not subject to § 1002.13."
  - 13(a)-5: "An application for an open-end home equity line of credit is not subject to this section unless it is readily apparent to the creditor when the application is taken that the primary purpose of the line is for the purchase or refinancing of a principal dwelling."
  - 13(a)-6: "A creditor that receives an application to refinance an existing extension of credit made by that creditor for the purchase of the applicant's dwelling may request the monitoring information again but is not required to do so if it was obtained in the earlier transaction."
  - 13(b)-5: "When a creditor receives an application through an unaffiliated loan-shopping service, it does not have to request the monitoring information for purposes of the ECOA or subpart A of this Regulation B."
- Repository: `specs/regimes/vmi.md:47-55` (VMI-COVERAGE has four facts only); `specs/regimes/vmi.md:33` (two pinned sections); `compliance_mcp/vmi/pack/manifest.yaml:11-26`; `compliance_mcp/vmi/pack/input.schema.json:17-29`; `compliance_mcp/vmi/rules.py:38-44` and `65-66`. No issue entry and no out-of-scope line names the interpretation.
- What is wrong: For 13(a)-6, 13(b)-5 and 13(a)-1 the four coverage facts can all be true. The evaluator then gives `VMI-REQUEST-* not_satisfied` and Non-Compliant for an item that was not requested, where the interpretation says there is no duty. An ACA has many applicants that are not natural persons (corporation, partnership, trust). Appendix B to part 1003, paragraph 7, which the HMDA pack pins, says the same for a non-natural person. For 13(a)-3 and 13(a)-5 the answer depends on how the case mapper sets `primarily_purchase_or_refinance`; the schema has no description, so the reading is not controlled.
- Evidence: probe P18. `case(obtained_in_earlier_transaction=True)` gives `EvaluatorValidationError ... Additional properties are not allowed`. Probe P22 (the sample loan, marital status `requested: false`) gives `VMI-REQUEST-MARITAL-STATUS not_satisfied`, Non-Compliant. No input can state one of the five exceptions.
- Fix: Pin the comments on 1002.13 (and 1002.5) of Supplement I in `compliance_mcp/vmi/pack/sources/`, `manifest.yaml` and `builders/sources.yaml`. Specification: add to VMI-COVERAGE the fact `applicant_natural_person` (false gives `does_not_apply`; not recorded gives `unable_to_determine`) with a quote of 13(a)-1; state in the requirement text that construction-only temporary financing and a home equity line are not a purchase or refinancing unless 13(a)-3 and 13(a)-5 say so. Add one requirement, for example VMI-REQUEST-EXCEPTION, outcome `review_required`, for a claimed same-creditor refinancing (13(a)-6) or loan-shopping service (13(b)-5); like VMI-SUBSTITUTE it replaces the request, declination, observation and disclosure rules. Then code (`rules.py`, `input.schema.json`), catalog, tests.

### VMI-F03 Rules of the official interpretation for mail, telephone and video applications are not held

- Severity / dimension / confidence: S2 / A / confirmed (fetched text and probe).
- Regulation: Supplement I, text as of 2026-12-09, fetched 2026-12-11, not pinned. 13(b)-3.ii: "A creditor that accepts an application by mail need not make a special request for the monitoring information if the applicant has failed to provide it on the application form returned to the creditor." 13(b)-4.i: "If a creditor takes an application through an electronic medium that allows the creditor to see the applicant, the creditor must treat the application as taken in person." 13(b)-4.ii: "If an applicant applies through an electronic medium without video capability, the creditor treats the application as if it were received by mail."
- Repository: `compliance_mcp/vmi/pack/input.schema.json:60-67` (channel enum has no video value); `compliance_mcp/vmi/rules.py:85-87` and `94-95`; `compliance_common/templates/catalog/vmi.yaml:160-165`; `specs/regimes/vmi.md:96` and `123`.
- What is wrong: (1) For a mail or online application with an item left blank, the evaluator gives `unable_to_determine` and the loan-officer sheet tells the officer to ask the customer. The interpretation says no special request is necessary. (2) A video application must be treated as taken in person, so a missing note is a failure. The schema cannot say "video", so the evaluator gives `review_required` at most. The second point is part of the deferred issue "VMI-OBSERVATION-* channel"; the first is not in the issue file.
- Evidence: probe P8. Input: the full test case with `application_channel: "mail"` and `ethnicity: {"requested": true}`. Output: `VMI-REQUEST-ETHNICITY unable_to_determine | Neither an answer nor a declination is recorded for ethnicity.` Verdict `Potential Issue`. Sheet: `needed_from_customer: ethnicity, "We must ask for ethnicity. The applicant may decline; record the decline."` Probe Q6 (`online`, race declined and not noted): `VMI-OBSERVATION-RACE review_required`.
- Fix: After the pin of VMI-F02. Specification: VMI-REQUEST-* gives `satisfied` for a blank item when the channel is mail, or online without video, and the item was requested on the form (quote 13(b)-3.ii and 13(b)-4.ii). VMI-OBSERVATION-*: a video application counts as face to face (quote 13(b)-4.i). Schema: add the channel value `online_video` (or a fact `video`). Code, catalog route for the blank item (refer, not customer), tests.

### VMI-F04 The written application duty for 1002.13 credit is in no regime

- Severity / dimension / confidence: S2 / A / confirmed (fetched text; search of `specs/`).
- Regulation: 12 CFR 1002.4(c), text as of 2026-12-09, fetched 2026-12-11, not pinned: "A creditor shall take written applications for the dwelling-related types of credit covered by § 1002.13(a)." Also 1002.4(d)(1): a written disclosure must be "in a clear and conspicuous manner and, except for the disclosures required by §§ 1002.5 and 1002.13, in a form the applicant may retain." Supplement I 13(b)-2 says how a creditor satisfies the written application duty.
- Repository: `specs/regimes/vmi.md:11-43` (no requirement, no out-of-scope line); `specs/regimes/issues/vmi.md` (no entry); `specs/regimes/ecoa.md:31` sends 1002.13 to the VMI evaluator and has no rule for 1002.4(c). `grep -rn "1002.4(c)" specs/` finds nothing.
- What is wrong: The duty applies to exactly the applications for which VMI-COVERAGE gives `applies`. It is a duty at origination for one loan file. No regime holds it.
- Evidence: the search and the fetched text (`<audit work folder>/probe/vmi/fetch/cur-1002.4.xml`).
- Fix: The owner decides the regime (VMI is the natural one, because the trigger is VMI-COVERAGE). Pin 12 CFR 1002.4. Specification: new requirement VMI-WRITTEN-APPLICATION (applies when collection is required; fact `written_application`; `satisfied`, `not_satisfied`, `unable_to_determine`), or an out-of-scope line plus an issue entry that names the owner regime. Then schema, code, catalog, tests.

### VMI-F05 The classification "VMI Collection Deficiency" is wrong for a prohibited inquiry and for a policy failure

- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 1002.5(b): "A creditor shall not inquire about the race, color, religion, national origin, or sex of an applicant". That is a limit on asking. The pinned text holds no firewall duty (`specs/regimes/issues/vmi.md:132-139`).
- Repository: `compliance_mcp/vmi/rules.py:202-203`; `compliance_mcp/vmi/pack/decision-record.schema.json:24-32`; `specs/regimes/vmi.md:28`; `tests/test_vmi_evaluator.py:130` and `:106`.
- What is wrong: Each `not_satisfied` rule gives the classification "VMI Collection Deficiency". For VMI-PROHIBITED and VMI-INQUIRY-LIMIT the creditor collected what it must not collect. That is not a deficiency of collection. For VMI-USE and VMI-FIREWALL (mark S, made up for the demonstration) the collection can be complete, and the record still says "VMI Collection Deficiency / Non-Compliant", also when coverage is unknown. An examiner reads "Non-Compliant" as a breach of the regulation.
- Evidence: probe P13 (not required, not reportable, sex requested): `VMI-INQUIRY-LIMIT not_satisfied`, verdict `VMI Collection Deficiency | Determined | Non-Compliant`. Probe P15 (all five items collected, `audit_logging: false`): `VMI-FIREWALL not_satisfied`, same verdict. Probe Q5 (coverage unknown, `audit_logging: false`): same verdict with `VMI-COVERAGE unable_to_determine`.
- Fix: Specification, section "Scope": name the classifications. Use, for example, "Prohibited Information Request" when the failing rule is VMI-PROHIBITED or VMI-INQUIRY-LIMIT, and "Policy Exception" when only VMI-USE or VMI-FIREWALL fails. The owner decides if a failed mark-S rule alone gives "Non-Compliant" or "Potential Issue"; that convention may be suite-wide. Then `decision-record.schema.json`, `rules.py:200-217`, tests.

### VMI-F06 VMI-DISCLOSURE wording misstates paragraph (c), repeats its citation and repeats the rule as the condition

- Severity / dimension / confidence: S3 / D / confirmed (text and probe).
- Regulation: 12 CFR 1002.13(c): "if the applicant(s) chooses not to provide the information, the creditor is required to note the ethnicity, race and sex on the basis of visual observation or surname."
- Repository: `compliance_common/templates/catalog/vmi.yaml:78-79`; `compliance_mcp/vmi/rules.py:105-106`; `specs/regimes/vmi.md:169-174`.
- What is wrong: (1) The catalog says "a declination is noted by observation or surname". The text says that ethnicity, race and sex are noted by observation or surname. The declination is noted on the form (paragraph (b)). (2) The rule message says "the creditor must note it by observation or surname". "It" reads as all five items; the text names three. (3) The catalog cite is "12 CFR 1002.13(c); 12 CFR 1002.13(c)", because the requirement has two authorities with one cite. (4) The message is one fixed sentence for the three outcomes, so "Condition" repeats "Requirement".
- Evidence: probe P6, examiner paragraph (98 of 100 words): "Requirement: VMI-DISCLOSURE, 12 CFR 1002.13(c); 12 CFR 1002.13(c): The applicant must be told ... and that a declination is noted by observation or surname. Condition: The applicant must be told the information is requested by the Federal Government to monitor compliance and that, if declined, the creditor must note it by observation or surname (1002.13(c)). ..."
- Fix: Specification: make the two authorities one (the two sentences are adjacent; one quote of both is under 1500 characters). Catalog requirement: "... and that, if the applicant does not provide it, the creditor must note ethnicity, race and sex by visual observation or surname." Code: one message for each outcome ("The case records that the disclosure of 1002.13(c) was not given.", and so on).

### VMI-F07 VMI-REQUEST-* cites paragraphs that are not about the item, and no authority names sex or age

- Severity / dimension / confidence: S3 / B and D / confirmed (text and probe).
- Regulation: 12 CFR 1002.13(a)(1)(i) to (iv): "(i) Ethnicity and race using either: (A) ... or (B) The categories and subcategories ... set forth in appendix B to 12 CFR part 1003. (ii) Sex; (iii) Marital status, using the categories married, unmarried, and separated; and (iv) Age."
- Repository: `specs/regimes/vmi.md:101-113`; `compliance_common/templates/catalog/vmi.yaml:54`.
- What is wrong: One wildcard requirement has the authorities (a)(1), (a)(1)(i)(A), (a)(1)(iii) and (b). So a finding on age or sex cites the ethnicity and race categories and the marital status paragraph. No authority holds the words "Sex" or "Age". The cite (a)(1)(i)(A) alone also reads as if the aggregate categories were required; (B) is an equal choice, and the rule does not test categories.
- Evidence: probe P6: "Requirement: VMI-REQUEST-AGE, 12 CFR 1002.13(a)(1); 12 CFR 1002.13(a)(1)(i)(A); 12 CFR 1002.13(a)(1)(iii); 12 CFR 1002.13(b): The creditor must request age ...". Probe P23: the normalized pinned text joins the paragraphs, so a quote from "(i) Ethnicity and race using either:" to "(iv) Age." is one string that the checker can find.
- Fix: Specification: replace the authorities (a)(1)(i)(A) and (a)(1)(iii) of VMI-REQUEST-* with one authority, cite "12 CFR 1002.13(a)(1)(i) to (iv)" (or the form that the checker accepts), quote the list from "(i) Ethnicity and race using either:" to "(iv) Age." Keep (a)(1) and (b). Export the authorities. Catalog cite follows.

### VMI-F08 VMI-INQUIRY-LIMIT names four permissions, quotes one, and does not tell the reviewer the conditions

- Severity / dimension / confidence: S3 / B and D / confirmed (text and probe).
- Regulation: 12 CFR 1002.5(b)(1): "A creditor that makes such an inquiry shall disclose orally or in writing, at the time the information is requested, that: (i) The applicant will not be required to provide the information; ..." (to (iv)). 12 CFR 1002.5(a)(3): "A creditor may obtain information that is otherwise restricted to determine eligibility for a special purpose credit program, as provided in § 1002.8(b), (c), and (d)." 12 CFR 1002.5(a)(4) stem: "Notwithstanding paragraph (b) of this section, a creditor may collect information under the following circumstances ...".
- Repository: `specs/regimes/vmi.md:233` and `:242-254`; `compliance_mcp/vmi/rules.py:125`; `compliance_common/templates/catalog/vmi.yaml:30-34`.
- What is wrong: The permissions are a self-test ((b)(1)), a special purpose credit program ((a)(3)), a court or agency requirement ((a)(2)) and (a)(4). Only (a)(2) is an authority. The message cites the parents "1002.5(a) and (b)". The self-test disclosure duty of (b)(1)(i) to (iv) is a duty at origination; it has no requirement text and no issue entry, and the reviewer is not told to check it. The authority (b)(2) (title) is cited in each finding, though the rule does not test a title. The catalog action for a `review_required` finding says "stop a request that has none", which does not fit a claimed permission. Note: the stem of (a)(4) and comment 5(a)(4)-1 ("may nevertheless be collected ... without violating § 1002.5(b)") support the recorded reading that (b) covers ethnicity.
- Evidence: probe Q4 (self-test claimed): "Requirement: VMI-INQUIRY-LIMIT, 12 CFR 1002.5(b); 12 CFR 1002.5(a)(2); 12 CFR 1002.5(b)(2); 12 CFR 1002.5(a): ... Condition: Ethnicity, race or sex was requested under a recorded permission; a reviewer must confirm its conditions (1002.5(a) and (b)). ... Action: Record whether the loan is reportable under Regulation C and any other permission, and stop a request that has none."
- Fix: Specification: add authorities with quotes for (b)(1), (a)(3) and the stem of (a)(4); remove (b)(2) and the parent (a) from this requirement (keep the title decision in prose and in the issue file); say in the `review_required` outcome which conditions the reviewer confirms (for a self-test: the four disclosures at the time of the request, and 12 CFR 1002.15, not pinned). Code: the message names the permission that the case records and cites its paragraph. Catalog: action for review. Add a deferred issue entry for the self-test disclosure if the owner does not want a rule.

### VMI-F09 Two authorities carry a parent citation for a quote of a child paragraph

- Severity / dimension / confidence: S3 / B / confirmed (text).
- Regulation: The sentence "A creditor that receives an application for credit primarily for the purchase or refinancing ..." is 12 CFR 1002.13(a)(1). The sentence "Except as provided in paragraphs (b) through (d) of this section, a creditor may request any information ..." is 12 CFR 1002.5(a)(1).
- Repository: `specs/regimes/vmi.md:67-69` (cite "12 CFR 1002.13(a)", the same sentence as the first authority with the heading in front); `specs/regimes/vmi.md:252-254` (cite "12 CFR 1002.5(a)"); `compliance_mcp/vmi/rules.py:41` (reason "(1002.13(a))"); `compliance_common/templates/catalog/vmi.yaml:6`; `specs/regimes/issues/vmi.md:168-177` (the step that added them).
- What is wrong: The authorities were added so that code wording with a parent citation has an authority. The quote of each is the text of the child paragraph. The VMI-COVERAGE catalog cite is now "12 CFR 1002.13(a)(1); 12 CFR 1002.13(a)(2); 12 CFR 1002.13(a)", which cites one sentence two times.
- Evidence: comparison of the three authorities of VMI-COVERAGE with the pinned text.
- Fix: Code: change the missing-fact reason to "(1002.13(a)(1) and (a)(2))" and the VMI-INQUIRY-LIMIT message to the exact paragraphs. Specification: remove the two parent authorities, or change the second cite to "12 CFR 1002.5(a)(1)". Export. Catalog cite follows.

### VMI-F10 The catalog requirement of VMI-REQUEST states a recording duty that the cited paragraph does not hold

- Severity / dimension / confidence: S3 / D / confirmed (text).
- Regulation: 12 CFR 1002.13(a)(1) says the creditor "shall request as part of the application" the information. It does not say that the request must be recorded. Retention is 12 CFR 1002.12(b), not pinned.
- Repository: `compliance_common/templates/catalog/vmi.yaml:46-47` ("Where collection is required, the request for each item must be recorded.").
- What is wrong: "must be recorded" with the cite 12 CFR 1002.13(a)(1) is a duty that the text does not have. The true statement is that the creditor must request each item, and the file holds no record of a request.
- Evidence: the catalog line against the quote of the requirement (`specs/regimes/vmi.md:86`).
- Fix: Catalog: "Where collection is required, the creditor must request each item as part of the application." The rule message already says "no record of the request was supplied".

### VMI-F11 VMI-OBSERVATION-* states "non-face-to-face application" when the channel is not recorded

- Severity / dimension / confidence: S3 / C and D / confirmed (probe).
- Regulation: 12 CFR 1002.13(b): "The creditor shall then also note on the form, to the extent possible, the ethnicity, race, and sex of the applicant(s) on the basis of visual observation or surname." The text names no channel.
- Repository: `compliance_mcp/vmi/rules.py:94-95`; `specs/regimes/vmi.md:123`.
- What is wrong: When `application_channel` is absent, the message says "observation may not be possible for a non-face-to-face application". The record does not say that the application was not face to face. No missing fact is added, so no one is asked for the channel. The message also names only observation; the text also has "or surname", and a surname is known in each channel.
- Evidence: probe P17 (sex declined, `observation_or_surname_noted: false`, no channel): `VMI-OBSERVATION-SEX review_required | Sex was not noted by visual observation or surname (1002.13(b)); observation may not be possible for a non-face-to-face application, so a reviewer must judge it.` `missing: []`.
- Fix: Specification: split the outcome. Channel recorded and not face to face: `review_required`. Channel not recorded: `unable_to_determine` with the missing fact `application_channel`. Code and a catalog field entry for `application_channel` follow. Message for the first case: "a reviewer must judge whether a note by observation or surname was possible."

### VMI-F12 The loan-officer sheet sends record conflicts and settled facts to the customer, and understates a recorded failure

- Severity / dimension / confidence: S3 / D / confirmed (probe).
- Regulation: 12 CFR 1002.13(b): the creditor notes the declination on the form. The record of the form is a duty of the creditor.
- Repository: `compliance_mcp/vmi/rules.py:72-74` and `:38-44`; `compliance_common/templates/catalog/vmi.yaml:160-165`, `:100-104` and `:58`.
- What is wrong: (1) When a case records both an answer and a declination, the missing field is `monitoring.items.<item>`, the same key as "neither is recorded". The catalog routes it to the customer: "We must ask for race." The applicant was asked. The conflict is in the record of the institution. (2) When one coverage fact is false, collection is not required, but each other absent coverage fact stays in `missing_facts` and goes to the customer list. (3) For `not_satisfied` (the case records `requested: false`) the `refer` text says "The record does not show that marital status was requested and answered". The record shows more: it shows that the item was not requested.
- Evidence: probe P8b: `VMI-REQUEST-RACE unable_to_determine | Both an answer and a declination are recorded for race.` Sheet `needed_from_customer: race, "We must ask for race. The applicant may decline; record the decline."` Probe Q2 (`dwelling_units: 5`, purpose absent): verdict `VMI Not Required | Not Applicable`, sheet `needed_from_customer: purchase or refinance`. Probe P22 (sample loan): refer text as quoted.
- Fix: Code: use a separate missing field for the conflict (for example `monitoring.items.<item>.answer_or_declination`) and do not add coverage facts to `missing_facts` when the result is `does_not_apply`. Catalog: route the new field to refer; add a second `refer` sentence for the recorded failure, or word it for both ("The record does not show a compliant request for {1}").

### VMI-F13 The scope note does not state the real limits of the evaluator

- Severity / dimension / confidence: S3 / D / confirmed (comparison).
- Regulation: not applicable (wording against the evaluator).
- Repository: `compliance_mcp/vmi/regime.yaml:5`: "This review does not check the form wording against Appendix B to part 1003, co-applicants, or system conversions and data migrations."
- What is wrong: "system conversions and data migrations" is not a limit of any rule of this regime. The note leaves out limits that an examiner must know: the evaluator takes Regulation C reportability as a fact; it does not confirm a substitute program or a claimed permission; it does not test that an answer is optional or which categories the form uses; the non-use and firewall rules are demonstration policy, not regulation.
- Evidence: the specification sections "Scope" and "Out of scope" and the six deferred issues against the note.
- Fix: `regime.yaml`: for example "This review covers one applicant. It does not check a co-applicant, the categories or wording of the form, whether the loan is reportable under Regulation C, or the conditions of a substitute program or other permission. The non-use and firewall rules are institution policy."

### VMI-F14 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed (reading of the tests).
- Regulation: 12 CFR 1002.5(d)(1) and 1002.13(b), as quoted above.
- Repository: `tests/test_vmi_evaluator.py:43-46`, `:153-155`, `:163`, `:73-80`.
- What is wrong: No expected answer contradicts the pinned text, with one remark. Each test that produces `VMI-PROHIBITED not_satisfied` uses a case with `secured_by_dwelling=True` and `individual_unsecured=True`. These facts contradict each other. The result rests on the owner decision in the issue "VMI-PROHIBITED facts that contradict each other" (status applied), not on the regulation. An examiner can object that the record itself shows secured credit (probe Q1). No test has the clean case (`secured_by_dwelling=False`). Not tested: `community_property=False`; an item object that is absent, and `requested: null` (`rules.py:61-64`, `:68-71`); VMI-OBSERVATION-* with channel absent, `mail` or `online`; VMI-COVERAGE with only `dwelling_units` absent; the determination status of each classification; VMI-MARITAL-TERMS when coverage is unknown. The boundary of four and five units is tested.
- Evidence: reading; probes P20, P17, Q1.
- Fix: add the cases to `tests/test_vmi_evaluator.py`. Proof: the unittest command.

### VMI-F15 "VMI Permitted / Compliant" when nothing was collected

- Severity / dimension / confidence: S4 / C / confirmed (probe).
- Regulation: 12 CFR 1002.5(a)(2) is a permission ("may obtain"). It is not a duty.
- Repository: `compliance_mcp/vmi/rules.py:214-215`.
- What is wrong: A loan that is reportable, with collection not required and no monitoring record, gets "Compliant". No duty of this regime was tested. "Not Applicable" says that better. Whether Regulation C data was collected is for the HMDA evaluator.
- Evidence: probe P4: rules `VMI-COVERAGE does_not_apply`, `VMI-PERMITTED applies`, policy rules satisfied; verdict `VMI Permitted | Determined | Compliant`.
- Fix: Specification "Scope": state the result for this case. Code follows.

### VMI-F16 Input schema: no definitions, loose fields, date not used

- Severity / dimension / confidence: S4 / C / confirmed (reading).
- Regulation: 12 CFR 1002.13(a)(1) "as part of the application"; (a)(2) sentence 2; 12 CFR 1002.5(d)(1) (two separate conditions: "resides in a community property state" or "is relying on property located in such a state").
- Repository: `compliance_mcp/vmi/pack/input.schema.json` (whole file; `:36-38`, `:60-67`, `:110-112`, `:203-212`, `:236-245`).
- What is wrong: No field has a description. So "requested" does not say "as part of the application, on the form or on a separate form that refers to it"; `secured_by_dwelling` does not say that a mobile or manufactured home and a condominium or cooperative unit count; `primarily_purchase_or_refinance` does not say how construction financing counts. `terms_valid` and `observation_or_surname_noted` exist on each item, though they have a meaning only for marital status and for ethnicity, race and sex. `community_property` is one fact for two conditions. `evaluation_date` is stored but no rule uses it, and nothing checks it against the issue date of the pins (the check in "Checks run" shows no effect for 2024-05-01).
- Evidence: reading of the schema and of `rules.py`.
- Fix: add `description` to each field from the regulation words; remove the two fields from the items where they have no meaning.

### VMI-F17 Passages of the pinned text with no line in the specification

- Severity / dimension / confidence: S4 / A / confirmed (text).
- Regulation: 12 CFR 1002.5(b) (color, religion, "any other person"); 1002.5(b)(2) sentence 2 ("An application form shall otherwise use only terms that are neutral as to sex."); 1002.5(d)(1) sentence 3 ("A creditor may explain that the category unmarried includes single, divorced, and widowed persons."); 1002.13(a)(2) sentence 2; 1002.13(b) sentence 1.
- Repository: `specs/regimes/vmi.md:37-43` (Out of scope); `specs/regimes/vmi.md:136-142` (VMI-MARITAL-TERMS).
- What is wrong: None of these is a wrong result. Each is a passage that an examiner will look for. The explanation of "unmarried" bears on the fact `terms_valid`: a form with that explanation is still valid. Also: the owner decided that the optional title is "a property of the form ... and not a fact of one loan file" (`specs/regimes/vmi.md:231`). The marital status terms are the same kind of property, but VMI-MARITAL-TERMS tests them for each loan file, and the catalog tells the loan officer to "correct the form" (`compliance_common/templates/catalog/vmi.yaml:72-73`). That is not consistent.
- Evidence: the coverage table.
- Fix: Specification: add out-of-scope lines for color, religion, other persons and sex-neutral terms; add the sentence about "unmarried" to VMI-MARITAL-TERMS; add the dwelling examples to VMI-COVERAGE. Catalog: `who` of VMI-MARITAL-TERMS to "compliance reviewer", or the owner records why this form property stays a loan-file rule.

### VMI-F18 Two regimes decide 12 CFR 1002.5(d)(1) with different readings

- Severity / dimension / confidence: S4 / B / confirmed (reading of both specifications).
- Regulation: 12 CFR 1002.5(d)(1), sentences 1 and 2.
- Repository: `specs/regimes/vmi.md:138` and `compliance_mcp/vmi/rules.py:195`; `specs/regimes/ecoa.md:208-227`; `specs/regimes/issues/ecoa.md:137-144`.
- What is wrong: For individual unsecured credit in a community property state, ECOA-MARITAL-INQUIRY tests the three terms ("the more restrictive reading"). VMI-MARITAL-TERMS does not run. VMI follows the words of the text. One loan file can get two answers on the same paragraph.
- Evidence: probe P1c: no VMI-MARITAL-TERMS result. The ECOA issue entry says `terms_valid: false` gives `not_satisfied` for each credit type.
- Fix: the owner decides one reading for both regimes, or the auditor regime checks the pair. No change in VMI until then.

### VMI-F19 Prompt and term notes

- Severity / dimension / confidence: S4 / D / confirmed (reading).
- Regulation: heading of 12 CFR 1002.13: "Information for monitoring purposes." The pinned text does not use "voluntary".
- Repository: `prompts/vmi.md:31` and `:36`; `specs/regimes/vmi.md:21`.
- What is wrong: The prompt purpose says "how marital status was recorded". The specification says "whether marital status used only the permitted terms". The rule is about the terms of the question, not about the recorded status. The term "voluntary monitoring information" is not in the regulation; the prompt explains it correctly (the request is a duty, the answer is voluntary), so the classification "VMI Required" is understandable but reads badly ("voluntary ... required").
- Evidence: reading.
- Fix: prompt body: "whether the marital status question used only the permitted terms". Rebuild with `python3 -m builders.build body --domain vmi`. No other change is necessary.

## Known issues review

- VMI-PERMITTED excluded transactions | class 1 | Stay open: the conditions of 1002.5(a)(4) are facts of the institution (its HMDA status in the five years before), and `review_required` is a safe result; add the authority (VMI-F08).
- VMI-OBSERVATION-* channel | class 2 | Answerable when Supplement I is pinned: 13(b)-4.i makes a video application an in-person application, 13(b)-4.ii makes other electronic applications mail applications; the text still gives no bright line for surname by mail or telephone, so `review_required` stays for those (VMI-F03, VMI-F11).
- VMI-OBSERVATION-* appendix B restrictions | class 2 | The text is already pinned in the HMDA pack (`compliance_mcp/hmda/pack/sources/12-cfr-1003-appendix-b.xml`, paragraphs 10 and 11): observation or surname only for an application taken in person, and only with the aggregate categories; pin the same file here, add the fact "categories used", and limit `not_satisfied` as the appendix says.
- VMI co-applicants | class 3 | The text is clear that the first co-applicant is in the duty ("applicant(s)"; only "a second or additional co-applicant" is optional), and the evaluator can give "Compliant" for a joint application with no co-applicant record (the schema rejects a co-applicant fact, probe P19); add at least a fact "co-applicant present" that gives `unable_to_determine` until the co-applicant items exist.
- VMI answer is optional | class 2 | The duty is in the pinned text, and it is a property of the form like the optional title; write the same decision (an out-of-scope line that sends it to the form review), or add one fact; do not leave it without a decision.
- VMI categories for ethnicity and race | class 2 | The text and comments 13(a)-7, 13(a)-8 and 13(b)-1 answer it: either set of categories is permitted for each application, and the applicant must be able to select more than one; it is a property of the form, so an out-of-scope line with the same reasoning as the title is enough; correct the cite (VMI-F07).

## Narrative facts

- Messages: the evaluator has 30 message variants for 12 requirements. Three requirements use one fixed sentence that restates the rule for each outcome: VMI-DISCLOSURE, VMI-USE and VMI-FIREWALL (`rules.py:105-106`, `:150-151`, `:156-157`). VMI-MARITAL-TERMS `not_satisfied` also restates the rule ("Marital status must use only married, unmarried and separated."). So 4 of 30 variants restate the rule, and 26 say what the record showed.
- Of the 26, these do not name the deciding fact: VMI-COVERAGE `does_not_apply` (does not say which of the four facts is false), VMI-INQUIRY-LIMIT (does not say which item was requested or which permission is claimed), VMI-FIREWALL (does not say which control). VMI-REQUEST-* and VMI-OBSERVATION-* name the item and the state.
- Longest `cite` lists in the catalog: VMI-REQUEST-* (4), VMI-INQUIRY-LIMIT (4), VMI-COVERAGE (3). After VMI-F07, VMI-F08 and VMI-F09 they can be 3, 4 and 2. VMI-DISCLOSURE has 2 cites that are equal.
- Longest `requirement` sentences in the catalog: VMI-COVERAGE (34 words), VMI-DISCLOSURE (30 words), VMI-PROHIBITED (28 words). Each paraphrases its quote where the citation would do.
- Paragraph length against the limit of 100 words: VMI-DISCLOSURE 98, VMI-INQUIRY-LIMIT 90 and 86, VMI-PROHIBITED 80, VMI-OBSERVATION 78, VMI-FIREWALL 78, VMI-REQUEST-* 71 to 77.
- The `refer` sentences of the catalog are written for "the record does not show". They are also used when the record shows a failure (VMI-F12).

## Proposed plan steps

1. Pin the missing text. Findings: VMI-F02, VMI-F03, VMI-F04, issue "VMI-OBSERVATION-* appendix B restrictions". Files: `compliance_mcp/vmi/pack/sources/` (Supplement I comments on 1002.5 and 1002.13, 12 CFR 1002.4, appendix B to part 1003), `compliance_mcp/vmi/pack/manifest.yaml`, `builders/sources.yaml`. Check: `python3 scripts/check_regime_spec.py vmi`.
2. Specification revision 5, VMI-PROHIBITED: three states for the community property fact, and an issue entry. Finding: VMI-F01. Files: `specs/regimes/vmi.md`, `specs/regimes/issues/vmi.md`, `compliance_mcp/vmi/pack/authorities.yaml` (export). Check: `check_regime_spec.py vmi`.
3. Specification: coverage conditions and exceptions of the interpretation (natural person, construction-only financing, home equity line, same-creditor refinancing, loan-shopping service). Finding: VMI-F02. Files: the same as step 2. Check: `check_regime_spec.py vmi`.
4. Specification: mail, electronic and video applications in VMI-REQUEST-* and VMI-OBSERVATION-*; the channel that is not recorded. Findings: VMI-F03, VMI-F11. Files: the same. Check: `check_regime_spec.py vmi`.
5. Specification: written application (new requirement or out-of-scope line with the owner regime). Finding: VMI-F04. Files: the same. Check: `check_regime_spec.py vmi`.
6. Specification: authorities. One authority for 1002.13(c); the list (a)(1)(i) to (iv) for VMI-REQUEST-*; (b)(1), (a)(3) and (a)(4) for VMI-INQUIRY-LIMIT; remove the parent cites. Findings: VMI-F06, VMI-F07, VMI-F08, VMI-F09. Files: the same. Check: `check_regime_spec.py vmi` and `check_regime_spec.py --export vmi`.
7. Specification: classifications in "Scope"; out-of-scope lines; the sentence about "unmarried"; decisions for the three class 2 issues; a first co-applicant fact. Findings: VMI-F05, VMI-F15, VMI-F17, issues "VMI co-applicants", "VMI answer is optional", "VMI categories for ethnicity and race". Files: `specs/regimes/vmi.md`, `specs/regimes/issues/vmi.md`. Check: `check_regime_spec.py vmi`.
8. Evaluator: VMI-PROHIBITED three states. Finding: VMI-F01. Files: `compliance_mcp/vmi/rules.py`, `tests/test_vmi_evaluator.py`, catalog field `community_property`. Check: a new test `test_unrecorded_community_property_is_unable_to_determine` and `PYTHONPATH=tests python scripts/trace_spec.py vmi`.
9. Evaluator: coverage facts and the exception rule. Finding: VMI-F02. Files: `rules.py`, `pack/input.schema.json`, tests, catalog. Check: new tests for each exception and `trace_spec.py vmi`.
10. Evaluator: channel rules (blank item by mail, video, channel not recorded). Findings: VMI-F03, VMI-F11. Files: `rules.py`, `input.schema.json`, tests, catalog. Check: new tests and `trace_spec.py vmi`.
11. Evaluator: written application rule, if step 5 added a requirement. Finding: VMI-F04. Files: `rules.py`, `input.schema.json`, tests, catalog. Check: `trace_spec.py vmi`.
12. Evaluator: first co-applicant fact. Issue "VMI co-applicants". Files: `rules.py`, `input.schema.json`, tests, catalog, `sample_loan.json` if the owner wants the sample to carry it. Check: new test and `trace_spec.py vmi`.
13. Evaluator: classifications and the result for "permitted, nothing collected". Findings: VMI-F05, VMI-F15. Files: `rules.py`, `pack/decision-record.schema.json`, tests. Check: the unittest command.
14. Evaluator: messages. One message for each outcome of VMI-DISCLOSURE, VMI-USE and VMI-FIREWALL (name the control); name the false fact in VMI-COVERAGE; name the item and the permission in VMI-INQUIRY-LIMIT; exact paragraph cites; a separate missing field for an answer with a declination; no coverage facts in `missing_facts` after `does_not_apply`. Findings: VMI-F06, VMI-F08, VMI-F09, VMI-F12. Files: `rules.py`, tests. Check: the unittest command and `trace_spec.py vmi`.
15. Tests: the gaps of VMI-F14. Files: `tests/test_vmi_evaluator.py`. Check: the unittest command.
16. Input schema: descriptions; remove fields with no meaning. Finding: VMI-F16. Files: `pack/input.schema.json`. Check: the unittest command.
17. Catalog: wording of VMI-DISCLOSURE and VMI-REQUEST; action of VMI-INQUIRY-LIMIT for a review; routes for the conflict field and the blank item; `refer` sentences; `who` of VMI-MARITAL-TERMS. Findings: VMI-F06, VMI-F08, VMI-F10, VMI-F12, VMI-F17. Files: `compliance_common/templates/catalog/vmi.yaml`. Check: `trace_spec.py vmi`.
18. Scope note. Finding: VMI-F13. Files: `compliance_mcp/vmi/regime.yaml`. Check: the unittest command (contract tests) and `python3 -m builders.build verify-prompts`.
19. Prompt body. Finding: VMI-F19. Files: the body file and `prompts/vmi.md` through `python3 -m builders.build body --domain vmi`. Check: `python3 -m builders.build verify-prompts`.
20. Owner decision, no file: one reading of 1002.5(d)(1) for VMI and ECOA. Finding: VMI-F18.
