---
gist: "Read me when: you work on a finding of the regulation audit of the regime `cev` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: cev (Collateral evaluation), specification revision 3
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 14 findings: 3 S1, 3 S2, 4 S3, 4 S4. Two deferred issues are in class 3.
The three that matter most:

1. CEV-F01. A staff appraiser who also made the credit decision on a loan above $250,000 with real property as primary security gets `Compliant`. 12 CFR 614.4255(c) forbids it. CEV-APPRAISER-INDEPENDENCE does not read the recorded part in the credit decision.
2. CEV-F02. The abundance of caution exception is met from one case flag, also when the same record says that the lien is statutorily required. 12 CFR 614.4240(a)(1) says that such a lien is not taken in an abundance of caution. Result: no appraisal required, `Compliant`.
3. CEV-F04. 12 CFR 614.4267 is part of subpart F and is not pinned. Its competency rule (b) has no requirement, no issue entry and no out-of-scope line.

The rest of the rule set reads the pinned text correctly. The pins are current. The thresholds and the comparison operators are right.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py cev`: `ok cev: 24 requirements`.
- `.venv/bin/python scripts/trace_spec.py cev` (as the brief gives it): FAIL. Its test subprocess cannot import `evaluator_contract`. With `PYTHONPATH=tests` in front: `ok cev: 24 requirements traced (stage code)`. This is a property of the command, not of the regime.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_cev_evaluator`: 48 tests, OK.
- Currency. I fetched each pinned section from the eCFR versioner at 2026-12-09 (title 12 `up_to_date_as_of` 2026-12-09). All seven are byte-equal to the pinned files. The eCFR version list for subpart F shows no version of 614.4240 to 614.4267 after its baseline of 2017-01-01. No number in this regime is adjusted each year.
- I fetched 12 CFR 614.4267 and 12 CFR 618.8430 (neither is pinned). Copies are in `<audit work folder>/probe/cev/fetch/`.
- Probes: `<audit work folder>/probe/cev/probe1.py`, `probe2.py`, `probe3.py`. They build on the helpers of the test module (`one`, `case`, `real`, `personal`). Each finding gives the input and the output.
- I changed no file in the repository. During the audit, another process added `plans/archive/regaudit/` and `memory/claude-only-testing.md` and changed `memory/AGENTS.md`. They are not from this audit.

## Coverage table

| Paragraph of the pinned text | Requirement, issue heading, out of scope, or GAP |
| --- | --- |
| 614.4240(a) abundance of caution, conditions (1) and (2) | GAP: CEV-APPRAISAL-REQUIRED reads one flag, not the conditions (CEV-F02) |
| 614.4240(b) appraisal: written, independent, market value, "as of a specific date(s)" | CEV-EVALUATION-WRITTEN, CEV-MARKET-VALUE; date of value: GAP (CEV-F06) |
| 614.4240(e) business loan | CEV-APPRAISAL-REQUIRED (case fact `business_loan`; definition not an authority, CEV-F07, CEV-F11) |
| 614.4240(g), (w) evaluation, valuation, "as of a given date" | CEV-EVALUATION-WRITTEN; date of value: GAP (CEV-F06) |
| 614.4240(h) fee appraiser | CEV-FEE-APPRAISER-ENGAGEMENT; issue "Staff evaluator of another institution as fee appraiser" |
| 614.4240(l) market value | CEV-MARKET-VALUE (case fact; definition not an authority) |
| 614.4240(m) personal property | CEV-PERSONAL-CONTENT |
| 614.4240(n) qualified evaluator | CEV-EVALUATOR-QUALIFIED |
| 614.4240(p) real estate-related financial transaction | CEV-APPRAISAL-REQUIRED (read as "real property is collateral") |
| 614.4240(s), (t) State certified, State licensed appraiser | issue "USPAP and Appraisal Subcommittee facts" |
| 614.4240(u)(1) transaction value, loans | CEV-APPRAISAL-REQUIRED |
| 614.4240(u)(2), (u)(3) transaction value, leases, purchases, pools | GAP (CEV-F05) |
| 614.4245(a), (b), (d) board policies | issue "Institution policies and standards"; out of scope |
| 614.4245(c) Federal land bank association | issue "Institution policies and standards" |
| 614.4250(a) first sentence | CEV-COVERAGE, CEV-EVALUATION-WRITTEN |
| 614.4250(a) second sentence, (a)(2) | CEV-EVALUATION-WRITTEN |
| 614.4250(a)(1) | CEV-MARKET-VALUE |
| 614.4250(a)(3) to (5) | CEV-REPORT-DESCRIPTION |
| 614.4250(a)(6) | CEV-REPORT-ANALYSIS |
| 614.4250(a)(7) | CEV-CERTIFICATION |
| 614.4250(b) | issue "Appraisal value under section 1.10(a) of the Act" |
| 614.4255(a)(1) | CEV-EVALUATOR-INTEREST; issue "CEV-EVALUATOR-INTEREST" |
| 614.4255(a)(2), (3) | CEV-DIRECTOR-ROLE; issue "CEV-DIRECTOR-ROLE" |
| 614.4255(b) | CEV-OFFICER-ROLE; issue "CEV-OFFICER-ROLE" |
| 614.4255(c) | CEV-APPRAISER-INDEPENDENCE (CEV-F01, CEV-F03) |
| 614.4255(d) | CEV-FEE-APPRAISER-ENGAGEMENT |
| 614.4255(e) | CEV-PURCHASE-APPRAISER-ROLE |
| 614.4260(a) | CEV-EVALUATOR-QUALIFIED |
| 614.4260(b)(1) | CEV-APPRAISAL-REQUIRED, CEV-APPRAISER-LICENSED |
| 614.4260(b)(2) | CEV-APPRAISER-CERTIFIED |
| 614.4260(c)(1) to (7) | CEV-APPRAISAL-REQUIRED |
| 614.4260(c) last paragraph | CEV-EXCEPTION-DOCUMENTED; issue "CEV-APPRAISAL-REQUIRED" (applied) |
| 614.4260(d) | issue "FCA-required appraisals" |
| 614.4260(e) | CEV-APPRAISER-INTERSTATE |
| 614.4265(a) | CEV-MARKET-VALUE |
| 614.4265(b)(1) to (3) | CEV-REAL-APPROACHES |
| 614.4265(c), (d) | CEV-REAL-INCOME-CAPACITY |
| 614.4265(e) | CEV-PERSONAL-CONTENT |
| 614.4265(f) | CEV-REAL-INFLUENCES |
| 614.4265(g) | issue "Periodic collateral inspections"; out of scope |
| 614.4266(a) | CEV-MARKET-VALUE |
| 614.4266(b) | CEV-PERSONAL-CONTENT |
| 614.4266(c) | CEV-INTANGIBLE-CONTENT |
| 614.4266(d) | issue "Periodic collateral inspections"; out of scope |
| 614.4266(e) | CEV-PERSONAL-APPRAISAL |
| 614.4267(a), (b) (not pinned, fetched) | GAP (CEV-F04) |

## Findings

### CEV-F01 An appraiser who made the credit decision passes the independence rule

- Severity / dimension / confidence: S1 / B and C / confirmed (probe). The case arises when two recorded facts disagree. The reading of (b) against (c) is for counsel.
- Regulation: 12 CFR 614.4255(c), `12-cfr-614-4255.xml`: "Except as provided in § 614.4260(c) of this subpart, all evaluations of real property that serve as the primary security for a loan shall be performed by a qualified real estate appraiser who ... is not engaged in the marketing, lending, collection, or credit decision processes of any of the following: (1) A Farm Credit System institution making or originating the loan". Paragraph (c) has no exception for paragraph (b).
- Repository: `compliance_mcp/cev/rules.py:380-397` (`_independence` reads only `in_marketing_lending_collection_or_credit`); `rules.py:360-377` (`_officer`); `specs/regimes/cev.md:482-489` and `:501-508`; `specs/regimes/issues/cev.md:81`; `tests/test_cev_evaluator.py:357`.
- What is wrong: The case has two facts for one thing. `evaluator.part_in_credit_decision` ("Voted on, approved or made, or will make, the credit decision") feeds CEV-OFFICER-ROLE. `evaluator.in_marketing_lending_collection_or_credit` feeds CEV-APPRAISER-INDEPENDENCE. A person who made the credit decision on the loan is engaged in the credit decision process of the originating institution. The evaluator does not connect them. CEV-OFFICER-ROLE then says `satisfied` (the dual role is permitted by internal controls) for real property where (c) does not permit the dual role at all. The issue file calls the extension of (b) to each transaction "the more restrictive reading". For this property class it is the less restrictive one.
- Evidence: probe1 P1. Input: `one(person={"is_officer_or_employee": True, "part_in_credit_decision": True, "fee_appraiser": False, "engaged_by": DROP})` (loan of $400,000, real property, primary security, State certified appraisal, `in_marketing_lending_collection_or_credit` false, internal controls true). Output: CEV-APPRAISAL-REQUIRED `applies`, CEV-OFFICER-ROLE `satisfied`, CEV-APPRAISER-INDEPENDENCE `satisfied`, result `Covered / Compliant`, no missing fact. With `in_marketing_lending_collection_or_credit` dropped (probe3 Q3) the result is `Potential Issue`, and CEV-OFFICER-ROLE is still `satisfied`. `test_officer` line 357 expects `satisfied` for this fact pattern and does not look at the result.
- Fix: Specification first. In CEV-APPRAISER-INDEPENDENCE add: an evaluator who is recorded with a part in the credit decision is engaged in the credit decision process; the outcome is `not_satisfied`. In CEV-OFFICER-ROLE and CEV-DIRECTOR-ROLE say that the rule is for personal property, intangible property and exempt real property (the classes of 614.4255(a)); for other real property that is the primary security, CEV-APPRAISER-INDEPENDENCE decides. Then `rules.py` (`_independence`, `_officer`, `_director`), `tests/test_cev_evaluator.py` (a new test of the P1 case that expects `not_satisfied` and `Non-Compliant`), the catalog entry CEV-OFFICER-ROLE. See also the known issues "CEV-DIRECTOR-ROLE" and "CEV-EVALUATOR-INTEREST" below.

### CEV-F02 The abundance of caution exception ignores the conditions of its definition

- Severity / dimension / confidence: S1 / B and C / confirmed (probe) for the statutory lien. `question` for the case with two real property items.
- Regulation: 12 CFR 614.4240(a), `12-cfr-614-4240.xml`: "Abundance of caution ... means that the collateral is taken in circumstances in which: (1) It is not required by statute, regulation, or the institution's policies; and (2) A prudent lender would extend credit based on a borrower's income and/or other collateral, absent the real estate, and the decision to extend credit was, in fact, based on other sources of revenue or collateral." 12 CFR 614.4260(c)(3), `12-cfr-614-4260.xml`.
- Repository: `rules.py:140-141`; `pack/input.schema.json:17-18` (two case-level booleans, no description); `specs/regimes/cev.md:79` (exception 3); no quote of 614.4240(a) in the specification.
- What is wrong: The exception is met when `lien_taken_in_abundance_of_caution` and `five_credit_factors_support_without_real_estate` are true. The evaluator does not test them against `collateral.lien_statutorily_required`, which the same case carries for 614.4260(c)(4) and 614.4265(c)(2). A lien that statute requires cannot be taken in an abundance of caution. An association must take a first lien on real estate for a long-term real estate loan (from knowledge, section 1.10(a) of the Act, not pinned), so this conflict is a real one for the first audience. Second point: the flags are on the case, not on the lien. With two real property items, one flag exempts both. The exception for a lien not statutorily required (c)(4) is tested for each item (`rules.py:142-143`). The two exceptions are not read the same way and no issue entry says why.
- Evidence: probe1 P2. Input: `one(transaction_value=600000, lien_taken_in_abundance_of_caution=True, five_credit_factors_support_without_real_estate=True, exception_justification_in_file=True, item={"lien_statutorily_required": True}, evaluation={"kind": "valuation"}, person={"credential": "none"})`. Output: CEV-APPRAISAL-REQUIRED `does_not_apply`, `exceptions_met: ['abundance_of_caution']`, CEV-APPRAISER-LICENSED `does_not_apply`, CEV-APPRAISER-INDEPENDENCE `does_not_apply`, result `Covered / Compliant`. The same record has `primary_security: true` and `supports_principal_repayment: true`. probe1 P5: two real items (one primary security), $900,000, the two flags true, both with a valuation by a person with no credential: `does_not_apply`, `Compliant`.
- Fix: Specification: add the quote of 614.4240(a) to CEV-APPRAISAL-REQUIRED. State that the exception is not met when a real property item has `lien_statutorily_required: true`. Move the two facts to the collateral item and require them for each real property item, as for exception 4, or record in the issue file why one flag covers each lien (question for counsel). Then `pack/input.schema.json`, `rules.py` (`_exceptions`), tests (P2 expects `applies`), `sample_loan.json` and `tests/fixtures/regimes/cev.json` if the fact moves.

### CEV-F03 CEV-APPRAISER-INDEPENDENCE reports a failure when it is not known that the rule applies

- Severity / dimension / confidence: S1 / B (specification defect first) / confirmed (probe).
- Regulation: 12 CFR 614.4255(c): the duty is for "real property that serve as the primary security for a loan" and starts "Except as provided in § 614.4260(c)". For exempt real property only 614.4255(a) and (b) apply. They do not bar an employee who is engaged in lending.
- Repository: `specs/regimes/cev.md:35` ("CEV-APPRAISER-INDEPENDENCE keeps a recorded failure as `not_satisfied`"); `specs/regimes/issues/cev.md:152-159` ("Text: not a regulation question"); `rules.py:380-397`.
- What is wrong: When the transaction value or `primary_security` is not recorded, it is not known whether (c) applies. The evaluator still gives `not_satisfied` and `Non-Compliant` for an appraiser who is engaged in lending or who is not a qualified real estate appraiser. With the missing fact supplied, the same person facts can be `does_not_apply` and `Compliant`. The applied issue entry says that this is not a regulation question. It is one: the first words of (c) decide it. (A recorded interest is different: 614.4255(a)(1) bars it for exempt property and (c) bars it for the primary security, and CEV-EVALUATOR-INTEREST reports it in each case.)
- Evidence: probe1 P3b. Input: `one(transaction_value=DROP, person={"in_marketing_lending_collection_or_credit": True})`. Output: CEV-APPRAISAL-REQUIRED `unable_to_determine`, CEV-APPRAISER-INDEPENDENCE `not_satisfied`, `Covered / Non-Compliant`. P3c: the same with `transaction_value=200000`: `does_not_apply`, `Compliant`. P3a: `one(item={"primary_security": DROP}, person={"in_marketing_lending_collection_or_credit": True})`: `not_satisfied`, `Non-Compliant`, no missing fact (`primary_security` is not listed as missing). P3d: `primary_security` dropped and no evaluation: `not_satisfied`.
- Fix: Specification: in "Terms and order of the rules" and in CEV-APPRAISER-INDEPENDENCE, a recorded lending role or a missing qualification is `unable_to_determine` when the need for the appraisal or the primary security fact is not recorded. A recorded interest can stay `not_satisfied` here, or the rule can leave it to CEV-EVALUATOR-INTEREST; say which. Change the applied issue entry "Appraiser rules when the need for the appraisal is not known". Then `rules.py` (`_independence`), tests for P3a and P3b.

### CEV-F04 12 CFR 614.4267 is not pinned; its competency rule has no requirement

- Severity / dimension / confidence: S2 / A / confirmed (fetched text).
- Regulation: 12 CFR 614.4267 (eCFR, 2026-12-09, not in the pack): "(b) Competency. All staff and fee evaluators, including appraisers, performing evaluations in connection with real, personal, or intangible property taken as collateral in connection with extensions of credit must meet the qualification requirements of this subpart. However, an evaluator (as defined in § 614.4240(n)) may not be considered competent solely by virtue of being certified, licensed, or accredited. Any determination of competency shall be based on the individual's experience and educational background as they relate to the particular evaluation assignment". Also "(a) ... A State certified appraiser or a State licensed appraiser may not be excluded from consideration for an assignment for a real estate-related transaction solely by virtue of membership or lack of membership in any particular appraisal organization." The pinned 614.4245(b) names the range "§§ 614.4250 through 614.4267".
- Repository: `specs/regimes/cev.md:23` (list of pinned sources stops at 614.4266); `compliance_mcp/cev/pack/manifest.yaml:11-67`; `builders/sources.yaml:240-246`; `compliance_mcp/cev/server.py:6` ("12 CFR 614 subpart F"). No file of the regime names 614.4267.
- What is wrong: One section of the subpart is absent. Paragraph (b) is a duty for each evaluation in a loan file. No requirement, no issue entry and no out-of-scope line holds it. The evaluator already behaves as (b) wants: CEV-EVALUATOR-QUALIFIED reads `qualified_for_property_type` and does not take a credential as qualification (`one(person={"qualified_for_property_type": DROP})` gives `unable_to_determine`, test line 249). The text that supports this is not in the pack, so the narrator cannot cite it. Paragraph (a) is a rule for the selection of appraisers. One loan file cannot show it, and nothing says so.
- Evidence: `grep 4267` in the specification, the issue file, the catalog, the prompt and the pack finds only the range in the pinned 614.4245(b).
- Fix: Pin `12-cfr-614-4267.xml` (manifest, `builders/sources.yaml`). Specification: add 614.4267 to line 23; add a quote of 614.4267(b) to CEV-EVALUATOR-QUALIFIED and one sentence ("a State license or certificate alone is not qualification"); add 614.4267(a) to "Out of scope" or to the issue file. Export the authorities. Catalog: cite of CEV-EVALUATOR-QUALIFIED. Schema: description of `qualified_for_property_type`.

### CEV-F05 Transaction value is defined only for loans

- Severity / dimension / confidence: S2 / A and B / confirmed (text and probe).
- Regulation: 12 CFR 614.4240(u), `12-cfr-614-4240.xml`: "(2) For sales, leases, purchases, investments in, or exchanges of real property, the market value of the property interest involved; and (3) For the pools of loans or interests in real property, the transaction value of the individual loans or the market value of the real property interests comprising the pool." 614.4240(p)(1) puts the lease of real property in "real estate-related financial transactions".
- Repository: `specs/regimes/cev.md:13` (scope: "one loan or lease"), `:29` ("The transaction value is the amount of the loan, loan commitment or other extension of credit"), `:107-109` (only (u)(1) is quoted); `pack/input.schema.json:13-14` (`transaction_type` has `lease` and `loan_purchase`; `transaction_value` is "Amount of the loan ..."); `prompts/cev.md:43` ("It is not the value of the collateral"); `rules.py:135`.
- What is wrong: For a lease of real property the transaction value is the market value of the property interest. The specification, the schema and the prompt give one definition for each transaction type. The prompt sentence is false for a lease of real property. A file that records the lease amount gets the $250,000 and $1,000,000 tests against the wrong number. No issue entry and no out-of-scope line covers (u)(2) or (u)(3).
- Evidence: probe1 P4. Input: `one(transaction_type="lease", transaction_value=200000, exception_justification_in_file=True, evaluation={"kind": "valuation"}, person={"credential": "none"})`. Output: `exceptions_met: ['transaction_value']`, CEV-APPRAISAL-REQUIRED `does_not_apply`, `Compliant`. The case cannot carry the market value of the leased property. No test uses `transaction_type="lease"`.
- Fix: Specification: in "Terms", define the transaction value by transaction type with quotes of (u)(2) and (u)(3) in CEV-APPRAISAL-REQUIRED. Or: put leases of real property and pools in the issue file and in "Out of scope", and make CEV-APPRAISAL-REQUIRED `unable_to_determine` for `transaction_type: lease` with real property. Then the schema description of `transaction_value`, the prompt terminology line (through the builder), the catalog `why` of `transaction_value` (line 200-201), one lease test.

### CEV-F06 No rule reads the date of value of a real or intangible property evaluation

- Severity / dimension / confidence: S2 / A / likely.
- Regulation: 12 CFR 614.4240(b): an appraisal sets forth "an opinion as to the market value of an adequately described property as of a specific date(s)". 614.4240(w): a valuation estimates a value "as of a given date". 614.4240(l): market value implies "the consummation of a sale as of a specified date".
- Repository: `pack/input.schema.json:83` (`date_stated`); `rules.py:34` and `:297-302` (read only for personal property); `specs/regimes/cev.md:264-270` (CEV-REPORT-DESCRIPTION, four items, no date); `specs/regimes/issues/cev.md:26` (the decision covers the age of an evaluation, not the presence of a date).
- What is wrong: A date of value is part of what an appraisal and a valuation are. The evaluator asks for a date only in a personal property evaluation (614.4266(b)). A real property appraisal with no date of value can be `Compliant`. No requirement, issue entry or out-of-scope line records the choice.
- Evidence: the default test case `case()` and the `cev_case` of `sample_loan.json` have no date fact on the real property evaluation and are `Compliant` (probe1 P13).
- Fix: Specification: add a fifth item "the date of value" to CEV-REPORT-DESCRIPTION with a quote of 614.4240(b) or (w), or add an issue entry that says why it is left out. If added: schema (`value_date_stated`), `rules.py` (`_DESCRIPTION`), catalog field entry, tests, sample case and fixture.

### CEV-F07 Citations and quotes that do not match the rule

- Severity / dimension / confidence: S3 / B and D / confirmed.
- Regulation and repository:
  1. `specs/regimes/cev.md:101-103`: cite "12 CFR 614.4260(c)(5)-(7)". The quote holds only paragraph (c)(5). The next authority (`:104-106`) is "(c)(6)-(7)". The catalog prints both (`compliance_common/templates/catalog/cev.yaml:14`). The right cite is "12 CFR 614.4260(c)(5)".
  2. `cev.md:129-134` and `:535-540`: two authorities with the same cite for two sentences that follow each other in the text. The examiner paragraph prints the cite two times: "CEV-EXCEPTION-DOCUMENTED, 12 CFR 614.4260(c); 12 CFR 614.4260(c)" and "CEV-FEE-APPRAISER-ENGAGEMENT, 12 CFR 614.4255(d); 12 CFR 614.4255(d)" (probe2 output; catalog lines 22 and 182).
  3. `cev.md:516`: the quote of 614.4255(c) starts at "all evaluations of real property". It leaves out "Except as provided in § 614.4260(c) of this subpart,". These words are the basis of the outcome `does_not_apply` for an exempt transaction.
  4. `cev.md:497`: the quote of 614.4255(b) stops after "(1) ...; or". The rule also reads "will make the credit decision", which is (b)(2): "Perform a collateral evaluation in connection with a transaction on which they have made or will be required to make a credit decision."
  5. `cev.md:100`: exception 2 turns on "business loan as defined in § 614.4240(e)". The definition is not an authority, so the record cannot show it. The same is true for 614.4240(a) (CEV-F02).
  6. `cev.md:228-230`: CEV-EVALUATOR-QUALIFIED cites 614.4245(a)(3) first. That paragraph is a duty of the board to adopt policies. The duties for one evaluation are 614.4260(a), 614.4260(b) ("a qualified appraiser") and 614.4267(b).
- What is wrong: wrong sub-paragraph (1), repeated cite in examiner text (2), quotes that leave out the words the rule depends on (3, 4, 5), a policy paragraph as the lead authority of a file-level duty (6).
- Evidence: comparison of the quotes with the pinned files; probe2 for the printed cites.
- Fix: Specification: correct cite 1; make one authority with one quote for each pair of 2; lengthen quotes 3 and 4; add quotes of 614.4240(e) and (a); put 614.4260(a) first in CEV-EVALUATOR-QUALIFIED. Export. Catalog: the `cite` lines 14, 22, 62 and 182.

### CEV-F08 Wording that departs from the terms of the text

- Severity / dimension / confidence: S3 / D / confirmed (1, 2), likely (3).
- Regulation and repository:
  1. 614.4260(b)(2): "transaction values of more than $1,000,000". `cev.md:159`: "When a required appraisal is for more than $1,000,000". `rules.py:452`: "A required appraisal above the certification threshold needs a State certified appraiser." Catalog line 39: the same. These read as if the appraised value is tested. The prompt (`prompts/cev.md:43`) says that the transaction value is not the value of the collateral. The message and the prompt disagree.
  2. 614.4260(b)(1) and (c): the term is "real estate-related financial transaction", and what is not required is "An appraisal performed by a State certified or State licensed appraiser". `rules.py:449`: "A real estate transaction above the threshold needs an appraisal unless an exception is met." The catalog (line 15) says "needs a State licensed or certified appraiser". Two wordings for one requirement, and the message drops the words that make it exact: an evaluation is always necessary (614.4250(a)).
  3. 614.4255(b): "officers and employees may". Catalog line 167: "An officer or employee can evaluate and decide only when internal controls require a prior approval or a post-review." `rules.py:468`: the same with "only". The text gives a permission with a condition. The word "only" is an inference. The sentence is also false for real property under 614.4255(c) (CEV-F01).
- What is wrong: a term used against its definition (1), two terms for one thing (2), "only" where the text says "may" (3).
- Fix: `rules.py:449, 452, 468`; catalog lines 15, 39, 167; `cev.md:159` ("When an appraisal is required and the transaction value is more than $1,000,000"). The messages can take the amounts from the threshold record.

### CEV-F09 More restrictive readings that the wording gives as regulation text

- Severity / dimension / confidence: S3 / B and D / likely (1), confirmed that it is not recorded (2), question (3).
- Regulation and repository:
  1. 614.4266(b): "and, where applicable, quantity, species/variety, measure/weight, value per unit and in total, type of identification (...), quality, condition, and date." The owner decided that quality, condition and date are always necessary (issue "CEV-PERSONAL-CONTENT items that are where applicable", applied, with "counsel must say"). The catalog (line 127) states it as the rule: "must give ... quality, condition, date and, where applicable, the other items". `cev.md:386` does not use the words "more restrictive reading". Probe3 Q5: `quality: false` gives `not_satisfied`, `Non-Compliant`, basis `regulatory`.
  2. 614.4250(a)(6): "Analyze and report, as appropriate". `cev.md:286`: a subject counts as present only when the report records it as not appropriate "with the reason". The schema value is `not_appropriate_with_reason` (`input.schema.json:62-66`). The text does not ask the report to give a reason. A report that leaves out a subject that is not appropriate, with no reason, can only be recorded as `absent`, which is `not_satisfied`. No issue entry records this reading.
  3. 614.4265(b)(3): "Reconciles the market values of the applicable approaches". With one applicable approach there is nothing to reconcile. `values_reconciled` is a boolean with no "not applicable" value (`input.schema.json:70`). Probe1 P11: `false` gives `not_satisfied`.
- What is wrong: `Non-Compliant` with basis `regulatory` and mark V for readings that are stricter than the words, and the specification or the catalog does not say so in each place.
- Fix: Specification: name each reading as the more restrictive reading in the requirement text. Add issue entries for 2 and 3. Catalog line 127: "The institution reads quality, condition and date as always necessary." Owner decision for 2 and 3: keep the reading, or add the values `not_appropriate` and `one_approach`.

### CEV-F10 The scope note leaves out limits that the issue file records

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 614.4260(d) ("The FCA reserves the right to require an appraisal under this subpart"); 614.4240(s), (t); 614.4250(b).
- Repository: `compliance_mcp/cev/regime.yaml:5`: "This review does not decide whether a collateral value is correct, evaluation after the loan closes, or the content of the institution's evaluation policies."
- What is wrong: The note gives three limits. The evaluator has more, and each can change what a reader takes from `Compliant`: it does not read a report (each content fact is a recorded conclusion of a reviewer, `cev.md:21`); it does not check a credential against 614.4240(s) and (t) or an appraisal against USPAP; it does not know if the FCA required an appraisal under 614.4260(d), so an exception can show `does_not_apply` when an appraisal is required; it does not test the appraisal value for the loan-to-value limit (614.4250(b)). The sentence also does not parse: "does not decide ... evaluation after the loan closes".
- Fix: `regime.yaml` `scope_note`. Keep it short; name the FCA-required appraisal, the credential and USPAP checks and the loan-to-value limit.

### CEV-F11 The business loan fact of the sample loan

- Severity / dimension / confidence: S4 / B / question (for counsel, not a defect).
- Regulation: 614.4240(e): "Business loan means a loan or other extension of credit to any corporation, ... sole proprietorship, or other business entity (including entities and individuals engaged in farming enterprises)." The definition names the borrower, not the purpose.
- Repository: `sample_loan.json`, `cev_case.business_loan: false`; the same file has `borrower_information` with `years_farming: 4`, `gross_farm_sales_prior_year: 185000`, and 240 acres; `pack/input.schema.json:15` (description gives only the cite); issue "No consumer purpose exemption".
- What is wrong: The sample borrowers are individuals engaged in a farming enterprise, and the loan is recorded as not a business loan. The specification does not say how to record a consumer-purpose loan to a farmer. With `business_loan: true` and the recorded `repayment_depends_on_real_estate_income: false`, exception (c)(2) is met and CEV-APPRAISAL-REQUIRED changes from `applies` to `does_not_apply` (probe1 P13, P13b). The result stays `Compliant`, because the file has a State certified appraisal.
- Fix: Issue file: one entry "Business loan to an individual engaged in farming" with the question for counsel. Specification: one sentence in CEV-APPRAISAL-REQUIRED on how the case records it. Schema: description of `business_loan` with the words of 614.4240(e). `sample_loan.json` after the decision.

### CEV-F12 Rule messages do not say what the record showed

- Severity / dimension / confidence: S4 / D / confirmed.
- Repository: `rules.py:447-472` (`_MESSAGES`), `:494`, `:51-56` (`_check` returns no detail on a failure), `:500-502` (a missing fact is listed once, for the first rule that needs it).
- What is wrong: Each rule has one fixed sentence for each outcome. A `not_satisfied` result does not name the collateral item or the condition that failed. Probe3 Q6: `marketing_period: "absent"` on the personal item of three gives the rule result `{'rule_id': 'CEV-REPORT-ANALYSIS', 'outcome': 'not_satisfied', 'message': 'Each report must analyze the required subjects as appropriate for the property.'}`, and the examiner paragraph has "Condition: Each report must analyze the required subjects as appropriate for the property." An `unable_to_determine` result that follows from another rule names no missing fact. Probe3 Q7 (`transaction_value` dropped): the paragraphs of CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED and CEV-REAL-INCOME-CAPACITY have a Condition with no "missing:" part, because the fact is listed under CEV-APPRAISAL-REQUIRED only.
- Fix: `rules.py`: let a verdict carry the item ID and the name of the failed condition, and add them to the message; give the transaction value and the threshold as `value` and `threshold`. Catalog `fields`: no change. Tests: assert the item ID in one message.

### CEV-F13 Tests: paths and boundaries with no test

- Severity / dimension / confidence: S4 / E / confirmed.
- Repository: `tests/test_cev_evaluator.py`.
- What is missing: no test uses `transaction_type="lease"`; exception (c)(5)(i) alone (no new funds, with a recorded material change) is not tested (probe3 Q2 gives the right answer, `does_not_apply`); a business loan just above $1,000,000 with repayment not from real estate (probe1 P12: `applies`, right); CEV-REAL-INCOME-CAPACITY just above $250,000 (P12b: right); each "where applicable" item of CEV-PERSONAL-CONTENT as `not_applicable` and `quality`, `condition`, `date_stated` as false; `test_officer` (line 357) and `test_fee_appraiser` do not assert the compliance result. The `fails` fixture (`tests/fixtures/regimes/cev.json`) gives one evaluator `is_director`, `is_officer_or_employee` and `fee_appraiser` all true. A fee appraiser "is not an employee of the party contracting" (614.4240(h)).
- No test expects an answer that the text contradicts for the rule it checks. Line 357 is the nearest case (CEV-F01).
- Fix: add the tests; correct the fixture person.

### CEV-F14 Small differences between code, schema and specification

- Severity / dimension / confidence: S4 / C / confirmed (probes).
  1. `evaluation.kind: "not_identified"` gives CEV-APPRAISER-LICENSED `not_satisfied` (probe1 P6). `cev.md:144` lists a valuation, a missing credential or no evaluation. Add the case to the specification.
  2. `exceptions_met` lists `transaction_value` for a loan with no real property (probe3 Q1: personal property, $90,000). The exceptions are for a real estate-related financial transaction. The narrator can then speak of an exception that has no object. `rules.py:134-136`.
  3. CEV-EXCEPTION-DOCUMENTED is `does_not_apply` when each real item has an appraisal and another item has no recorded kind (probe1 P7). `cev.md:33` says `unable_to_determine`. `rules.py:185`.
  4. The States are compared as text: "Iowa" against "IA" opens the interstate conditions (probe1 P8). `input.schema.json:40` has no pattern.
  5. `fee_appraiser: true` with `is_officer_or_employee: true` is accepted (probe1 P9). 614.4240(h) excludes it.
  6. The schema has one evaluation for each item. `cev.md:32` speaks of more than one evaluation.
  7. `pack/thresholds.yaml:2` says `source_type: institution_policy`; its note says "Each value is regulatory".
  8. `sample_loan.json` `cev_case.transaction_date` is 2024-05-01 (the consummation date). The schema says "Date of the credit decision" (`loan_information.decision_date` is 2024-04-10). No threshold changes between the two dates.
  9. `cev.md:36`: the thresholds start on 2010-06-24. The amendment note of the pinned 614.4260 ends at "60 FR 2687, Jan. 11, 1995", so the $250,000 and $1,000,000 values of that section are older. Only 614.4265 has the 2010 note. The outcome for an earlier date is `unable_to_determine`, which is safe.
  10. `cev.md:13` says "at origination", and `:41` puts loan servicing out of scope. Exception 5 and `transaction_type: subsequent_transaction` are servicing actions. Say in the Scope that a subsequent transaction is reviewed only for the need of an appraisal.
- Fix: specification sentences for 1, 3, 6, 9, 10; `rules.py` for 2 and 3; schema for 4 and 5; `thresholds.yaml` for 7; `sample_loan.json` for 8.

## Known issues review

- No consumer purpose exemption | class 2 | The pinned text answers it: 614.4250(a) has no purpose condition, and the specification already says so (`cev.md:51`); close the entry and keep only the question of CEV-F11.
- Institution policies and standards | class 1 | The criteria of 614.4245(a)(2) are the institution's own; the owner decision of 2026-12-10 holds for the demonstration.
- Periodic collateral inspections | class 1 | Content of the standards and after closing; the out-of-scope line covers it. (The text refers to "§ 614.4240(g)" for the fee appraiser; the definition is now in (h). The error is in the regulation.)
- FCA-required appraisals | class 1 | A fact about an FCA action that the institution must say how it records; until then the scope note must name the limit (CEV-F10).
- Appraisal value under section 1.10(a) of the Act | class 1 | The Act is not pinned and no regime holds the loan-to-value limit; the owner must decide where it goes.
- CEV-EVALUATOR-INTEREST | class 3 | The rule gives `not_satisfied` with the cite 614.4255(a)(1) for real property that (a) does not cover; cite 614.4255(c) for the primary security and decide the rest (`does_not_apply`, or a policy requirement with mark P).
- CEV-DIRECTOR-ROLE | class 3 | Probe3 Q4: a director who appraised real property that is not exempt and not the primary security, and voted, gets `not_satisfied` with the cite 614.4255(a)(2)-(3), whose first words limit it to personal, intangible and exempt real property; and the extension of (b) is the less restrictive reading for the primary security (CEV-F01).
- CEV-OFFICER-ROLE | class 2 | I fetched 12 CFR 618.8430: it requires an internal control policy with loan and appraisal review standards and does not name a prior approval or a post-review, so the case fact is the right place; pin the section so that the cite resolves, and close the entry.
- USPAP and Appraisal Subcommittee facts | class 1 | The criteria are outside the CFR text; the credential stays a case fact, and the scope note must say so (CEV-F10).
- Staff evaluator of another institution as fee appraiser | class 2 | The text answers it: under joint management that person is not a fee appraiser; put the sentence in the schema description of `fee_appraiser` and close the entry.

## Narrative facts

1. Rule messages: 24 of 24 are one fixed sentence for each outcome. 0 vary with the facts. No message has an amount, an item ID or the name of a failed condition. Each message restates the catalog `requirement` in other words, so "Condition" repeats "Requirement" in each examiner paragraph.
2. Longest `cite` lists in the catalog: CEV-APPRAISAL-REQUIRED (5 cites, 2 of them overlap, see CEV-F07); CEV-EVALUATOR-QUALIFIED (3); CEV-MARKET-VALUE (3). Two rules print one cite two times (CEV-EXCEPTION-DOCUMENTED, CEV-FEE-APPRAISER-ENGAGEMENT).
3. Catalog `requirement` sentences that explain the regulation at length: none. The longest are CEV-PERSONAL-CONTENT (23 words), CEV-APPRAISER-INDEPENDENCE (23) and CEV-REAL-INCOME-CAPACITY (22). Each is one sentence.
4. An `unable_to_determine` paragraph names a missing fact only for the first rule that needs the fact. With the transaction value missing, 3 of 4 paragraphs name no missing fact (probe3 Q7).

## Proposed plan steps

1. Pin 12 CFR 614.4267 and hold it in the specification. Findings: CEV-F04. Files: `compliance_mcp/cev/pack/sources/12-cfr-614-4267.xml` (new), `pack/manifest.yaml`, `builders/sources.yaml`, `specs/regimes/cev.md` (line 23, CEV-EVALUATOR-QUALIFIED, Out of scope), `specs/regimes/issues/cev.md`, `pack/authorities.yaml` (export). Check: `scripts/check_regime_spec.py cev`.
2. Specification revision 4, independence rules. Findings: CEV-F01, CEV-F03, known issues CEV-EVALUATOR-INTEREST and CEV-DIRECTOR-ROLE. Files: `specs/regimes/cev.md` ("Terms and order", CEV-EVALUATOR-INTEREST, CEV-DIRECTOR-ROLE, CEV-OFFICER-ROLE, CEV-APPRAISER-INDEPENDENCE, with the longer quotes of CEV-F07 items 3 and 4), `specs/regimes/issues/cev.md`. Needs one owner decision first: the outcome for real property that is not exempt and not the primary security. Check: `scripts/check_regime_spec.py cev`.
3. Specification revision 4, exceptions and terms. Findings: CEV-F02, CEV-F05, CEV-F06, CEV-F07 (items 1, 2, 5, 6), CEV-F09, CEV-F11, CEV-F14 (items 1, 6, 9, 10). Files: `specs/regimes/cev.md`, `specs/regimes/issues/cev.md`, `pack/authorities.yaml` (export). Check: `scripts/check_regime_spec.py cev`.
4. Evaluator: CEV-APPRAISER-INDEPENDENCE reads the part in the credit decision and is `unable_to_determine` when it is not known that the rule applies. Findings: CEV-F01, CEV-F03. Files: `compliance_mcp/cev/rules.py`, `tests/test_cev_evaluator.py`. Check: new tests for probes P1, P3a and P3b; `PYTHONPATH=tests python -m unittest tests.test_cev_evaluator`.
5. Evaluator: CEV-EVALUATOR-INTEREST, CEV-DIRECTOR-ROLE and CEV-OFFICER-ROLE follow the property classes of the revised specification. Findings: CEV-F01, the two class 3 issues. Files: `rules.py`, `tests/test_cev_evaluator.py`, `tests/fixtures/regimes/cev.json`. Check: new test for probe Q4; `PYTHONPATH=tests scripts/trace_spec.py cev`.
6. Evaluator and schema: abundance of caution. Findings: CEV-F02. Files: `pack/input.schema.json`, `rules.py` (`_exceptions`), `tests/test_cev_evaluator.py`, `sample_loan.json` and the fixture if the fact moves to the item. Check: new tests for probes P2 and P5.
7. Schema and tests: transaction value by transaction type; date of value. Findings: CEV-F05, CEV-F06. Files: `pack/input.schema.json`, `rules.py`, `tests/test_cev_evaluator.py`, `sample_loan.json`, fixture. Check: a lease test; `PYTHONPATH=tests scripts/trace_spec.py cev`.
8. Evaluator: small corrections. Findings: CEV-F14 (items 2, 3, 4, 5, 7, 8). Files: `rules.py`, `pack/input.schema.json`, `pack/thresholds.yaml`, `sample_loan.json`, tests. Check: tests for probes Q1 and P7.
9. Tests: missing paths and boundaries. Findings: CEV-F13. Files: `tests/test_cev_evaluator.py`, `tests/fixtures/regimes/cev.json`. Check: the unittest module.
10. Rule messages carry the item, the failed condition and the amounts. Findings: CEV-F12, CEV-F08. Files: `rules.py` (`_check`, `_combine`, `_MESSAGES`, `add`), `tests/test_cev_evaluator.py`. Check: a test that asserts the item ID and the amount in a message; `SampleCaseTests.test_the_failing_case` (word limit 130).
11. Catalog: cites and wording. Findings: CEV-F07, CEV-F08, CEV-F09, CEV-F04. Files: `compliance_common/templates/catalog/cev.yaml`. Check: `PYTHONPATH=tests scripts/trace_spec.py cev`; `SampleCaseTests.test_the_catalog_text_is_short`.
12. Scope note. Findings: CEV-F10. Files: `compliance_mcp/cev/regime.yaml`. Check: `tests/test_regime_registry.py`.
13. Prompt body: the transaction value line and the scope line. Findings: CEV-F05, CEV-F10. Files: `prompts/cev.md` through `python3 -m builders.build body --domain cev`. Check: `python3 -m builders.build verify-prompts`.
14. Issue file: close the three class 2 entries and update `specs/regimes/README.md` (count of deferred issues). Findings: known issues review. Files: `specs/regimes/issues/cev.md`, `specs/regimes/README.md`. Check: `python3 scripts/check_context.py`.
