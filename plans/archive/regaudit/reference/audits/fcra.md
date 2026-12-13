---
gist: "Read me when: you work on a finding of the regulation audit of the regime `fcra` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: fcra (Fair Credit Reporting Act: adverse action and risk-based pricing notices), specification revision 4
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. There are 17 findings: 3 of S1, 2 of S2, 8 of S3 and 4 of S4. Two deferred issues are in class 3. The three that matter most:

1. FCRA-F01. A credit score disclosure on the day of the first transaction of an open-end plan is `satisfied`. 12 CFR 1022.74(d)(3) and (e)(3) say "before the first transaction". The specification lost the word "before".
2. FCRA-F02. A recorded "no notice" fact gives `not_satisfied` and "Non-Compliant" when the file does not show that a notice was due. An approved loan with a complete risk-based pricing notice becomes "Non-Compliant" because `action_is_adverse` is not recorded and `adverse_action_notice.sent` is false. This is the recorded method of the product, so the owner must confirm it or change it.
3. The deferred issue "Tiered pricing with five or more tiers" is a wrong answer now. With ten tiers the text permits a top group of four tiers. The evaluator makes a notice due for tier 4 and gives "Non-Compliant" when there is none.

No pin is stale. No number of this regime is adjusted each year.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py fcra`: `ok   fcra: 22 requirements`.
- `.venv/bin/python scripts/trace_spec.py fcra` (as the brief gives it): FAILED. The test module cannot import `evaluator_contract` (`ModuleNotFoundError`). This is a fault of the command, not of the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py fcra`: `ok   fcra: 22 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_fcra_evaluator`: 46 tests, OK.
- Probes: `<audit work folder>/probe/fcra/probe1.py`, `probe2.py`, `probe3.py`. Each case is a builder of `tests/test_fcra_evaluator.py` with the changes that the finding names. Each probe ran with `.venv/bin/python` from the repository root.
- Currency, eCFR: `https://www.ecfr.gov/api/versioner/v1/versions/title-12.json?part=1022&section=<s>` for 1022.70 to 1022.75. Each section has `latest_amendment_date` 2017-01-01 (the start of the eCFR history). The latest `issue_date` is 2023-03-29 (2017-01-01 for 1022.71). No amendment is after the pins.
- Currency, statute: I fetched `USCODE-2024-title15-chap41-subchapIII-sec1681m.htm` from govinfo.gov. Its sha256 is `b487fb94…2acd`, equal to the manifest. A fetch of the current release point at uscode.house.gov gave HTTP 404. So 15 U.S.C. 1681m is verified against the 2024 edition and not verified against text after that edition. From knowledge, no later amendment of section 1681m exists.
- Fetched and not pinned, used as evidence below: 15 U.S.C. 1681g (2024 edition, govinfo.gov) and 15 U.S.C. 1681a (same). Subpart H of 12 CFR part 1022 is sections 1022.70 to 1022.75, so the pack pins the full subpart. Appendix H is not pinned (issue "Model forms").

## Coverage table

| Paragraph of the pinned text | Requirement, issue heading, "out of scope" or GAP |
| --- | --- |
| 15 U.S.C. 1681m(a), opening words | FCRA-COVERAGE-ADVERSE-ACTION; issues "Definitions that the pack does not pin", "No purpose limit for adverse action" |
| 1681m(a)(1) | FCRA-ADVERSE-NOTICE; issue "No deadline for the adverse action notice" |
| 1681m(a)(2)(A), (B) | FCRA-ADVERSE-SCORE; issue "Content of 15 U.S.C. 1681g(f)(1)" |
| 1681m(a)(3)(A), (B) | FCRA-ADVERSE-AGENCY (the second half of the (B) statement has no fact, see FCRA-F11) |
| 1681m(a)(4)(A), (B) | FCRA-ADVERSE-RIGHTS |
| 1681m(b)(1), first sentence | FCRA-THIRD-PARTY-DISCLOSURE, FCRA-THIRD-PARTY-NOTICE (coverage). The words "bearing upon the consumer's credit worthiness…": GAP (FCRA-F05) |
| 1681m(b)(1), second sentence | FCRA-THIRD-PARTY-NOTICE |
| 1681m(b)(2)(A)(i) | FCRA-AFFILIATE-NOTICE |
| 1681m(b)(2)(A)(ii) | FCRA-AFFILIATE-DISCLOSURE |
| 1681m(b)(2)(B) | GAP for "taken in connection with a transaction initiated by the consumer" (FCRA-F05) |
| 1681m(b)(2)(C)(i)(I), (C)(ii)(I), (C)(ii)(II) | FCRA-AFFILIATE-NOTICE |
| 1681m(b)(2)(C)(i)(II) | GAP (FCRA-F05) |
| 1681m(c), (h)(7) | issue "Liability defenses" |
| 1681m(d) | out of scope; issue "Written solicitations" |
| 1681m(e) to (g) | out of scope; issue "Persons and duties outside the scope" |
| 1681m(h)(1), (h)(5) | FCRA-RBP-REQUIRED and the notice rules, through 12 CFR 1022.72 and 1022.73 |
| 1681m(h)(2) | issue "Timing in the statute and in the regulation" |
| 1681m(h)(3) | FCRA-RBP-REQUIRED, through 12 CFR 1022.74(a) and (b) |
| 1681m(h)(4) | FCRA-ADVERSE-NOTICE |
| 12 CFR 1022.70(a)(1) | FCRA-COVERAGE-RISK-PRICING; the section 1029 exclusion: issue "Persons and duties outside the scope" |
| 1022.70(a)(2) | FCRA-COVERAGE-RISK-PRICING; issue "Business purpose and agricultural purpose" |
| 1022.71(a), (d), (f), (g), (l) | issue "Definitions that the pack does not pin" |
| 1022.71(b), (c), (e), (p) (terms of Regulation Z), (m), (n), (o) | GAP (FCRA-F04) |
| 1022.71(j), (k) | out of scope (credit card programs) |
| 1022.72(a) | FCRA-RBP-REQUIRED |
| 1022.72(b), opening words (direct comparison) | FCRA-RBP-REQUIRED; issue "Method rules of the cutoff score" |
| 1022.72(b)(1)(i)(A), (ii), (iii)(A), (B), (D) | issue "Method rules of the cutoff score" |
| 1022.72(b)(1)(i)(B), (b)(1)(iv) | FCRA-RBP-REQUIRED |
| 1022.72(b)(1)(iii)(C) | FCRA-RBP-CUTOFF-RECALCULATION |
| 1022.72(b)(2)(i) to (iii) | FCRA-RBP-REQUIRED; issue "Tiered pricing with five or more tiers" |
| 1022.72(c) | out of scope; issue "Credit card, automobile and contemporaneous purchase rules" |
| 1022.72(d), 1022.73(a)(2), (c)(1)(iii) | out of scope; issue "Account review" |
| 1022.73(a)(1)(i) to (viii) | FCRA-RBP-NOTICE-CONTENT |
| 1022.73(a)(1)(ix), (d)(1) | FCRA-RBP-NOTICE-SCORE |
| 1022.73(b)(1) | FCRA-RBP-NOTICE-FORM |
| 1022.73(b)(2), 1022.74(d)(5), (e)(5), (f)(5) | issue "Model forms" |
| 1022.73(c)(1)(i), (ii) | FCRA-RBP-NOTICE-TIMING |
| 1022.73(c)(2), (c)(3) | issue "Credit card, automobile and contemporaneous purchase rules" |
| 1022.74(a)(1) | FCRA-RBP-REQUIRED |
| 1022.74(b) | FCRA-RBP-REQUIRED |
| 1022.74(c)(1), (2) | FCRA-RBP-REQUIRED ((c)(1)(i) is not quoted, see FCRA-F07) |
| 1022.74(d)(1), (d)(4) | FCRA-RBP-REQUIRED, FCRA-CSD-CONTENT-RESIDENTIAL; issues "Section 609(g) disclosure", "Graphs of score distribution" |
| 1022.74(e)(1), (e)(4) | FCRA-RBP-REQUIRED, FCRA-CSD-CONTENT-OTHER; issue "Graphs of score distribution" |
| 1022.74(f)(1) | FCRA-CSD-NO-SCORE |
| 1022.74(d)(2), (e)(2), (f)(3) | FCRA-CSD-FORM |
| 1022.74(d)(3), (e)(3), (f)(4) | FCRA-CSD-TIMING (wrong for open-end credit, FCRA-F01) |
| 1022.75(a) | issue "One notice for each credit extension" |
| 1022.75(b)(1), (2) | FCRA-COVERAGE-RISK-PRICING |
| 1022.75(c)(1), (2) | FCRA-NOTICE-EACH-CONSUMER |

## Findings

### FCRA-F01 A credit score disclosure on the day of the first transaction is `satisfied`

- Severity / dimension / confidence: S1 / B and C / confirmed (probe).
- Regulation: 12 CFR 1022.74(d)(3), `12-cfr-1022-74.xml`: "at or before consummation in the case of closed-end credit or before the first transaction is made under an open-end credit plan". 1022.74(e)(3) has the same words. 1022.74(f)(4) differs: "not later than consummation … or when the first transaction is made".
- Repository: `specs/regimes/fcra.md:507` ("No notice can come after consummation or after the first transaction") and `:511`; `compliance_mcp/fcra/rules.py:440` (`failed = bool(sent and end and sent > end)`); `tests/test_fcra_evaluator.py:397-412` (no open-end case).
- What is wrong: for the (d) and (e) disclosures on an open-end plan, the text requires the notice before the first transaction. The specification says "not after". The code fails only a later date. A notice on the same day passes with no fact about the order. FCRA-RBP-NOTICE-TIMING handles the same words of 1022.73(c)(1)(ii) correctly: it needs `provided_before_consummation_or_first_transaction`.
- Evidence: `other_case(credit_type="open_end", consummation_date=DROP, first_transaction_date="2026-11-05")`, so `credit_score_disclosure.date` = 2026-11-05 = `first_transaction_date`. Output: `FCRA-CSD-TIMING: satisfied`, result `Compliant`, no missing fact. The same with `disclosure_case(...)` (residential): `satisfied`, `Compliant`. For comparison, the risk-based pricing notice with the same dates: `FCRA-RBP-NOTICE-TIMING: not_satisfied`.
- Fix: specification first. In FCRA-CSD-TIMING say: for the (d) and (e) disclosures on an open-end plan the notice must come before the first transaction, and a notice on that day is in time only when the case records that it came before the transaction. For the (f) notice, and for closed-end credit, the same day is in time. Increase `revision`. Then `rules.py` (`_disclosure_timing`), `pack/input.schema.json` (a fact such as `credit_score_disclosure.provided_before_first_transaction`), `compliance_common/templates/catalog/fcra.yaml` (the field entry), `tests/test_fcra_evaluator.py` (open-end cases for each kind), and the message of the rule (see FCRA-F11).

### FCRA-F02 A recorded "no notice" gives Non-Compliant when no duty is shown

- Severity / dimension / confidence: S1 / B / confirmed (probe) for the behaviour. The method is a recorded decision (issue "A recorded failure while the duty is open", status applied), so the change is a decision of the owner.
- Regulation: 15 U.S.C. 1681m(a), `15-usc-1681m.htm`: "If any person takes any adverse action with respect to any consumer that is based in whole or in part on any information contained in a consumer report, the person shall—". 12 CFR 1022.72(a), `12-cfr-1022-72.xml`: "a person must provide to a consumer a notice … if the person both:". Each duty has a condition. The text imposes no notice when the condition is not met.
- Repository: `specs/regimes/fcra.md:22`; `compliance_mcp/fcra/rules.py:115-121` (`verdict`), `:313-314`, `:435-436`, `:518-522`, `:702-703`.
- What is wrong: a fact such as `adverse_action_notice.sent: false` or `risk_based_pricing_notice.provided: false` is the normal record of a file on which no notice was due. When one coverage fact is not recorded, the evaluator turns that record into `not_satisfied` and "Non-Compliant". The regulation text does not support a finding of failure until the duty is shown. The record can also hold the status "Unable To Determine" and the result "Non-Compliant" together.
- Evidence:
  - Q1: `good_case()` (approved, complete risk-based pricing notice) with `action_is_adverse` and `action_based_on_consumer_report` removed and `adverse_action_notice={"sent": False}`. Output: `FCRA-COVERAGE-ADVERSE-ACTION: unable_to_determine`, `FCRA-ADVERSE-NOTICE: not_satisfied`, each risk-based pricing rule `satisfied`, result `Non-Compliant`.
  - Q2: the same with `primary_purpose="agricultural"`. Output: classification `Unable To Determine`, status `Unable To Determine`, result `Non-Compliant`.
  - P3: `pricing={"method": "direct_comparison"}` (no `terms_materially_less_favorable`), `risk_based_pricing_notice={"provided": False}`. Output: `FCRA-RBP-REQUIRED: unable_to_determine`, `FCRA-RBP-NOTICE-TIMING: not_satisfied`, result `Non-Compliant`.
- Fix: owner decision first. Proposed specification text for "Scope": a recorded failure gives `not_satisfied` only when the coverage rule of the duty is `applies`; when the coverage rule is `unable_to_determine`, the rule is `unable_to_determine` and the missing coverage fact is named. A smaller option: keep the rule outcome and give "Potential Issue" when each `not_satisfied` rule has an open coverage rule. Then `rules.py` (`verdict`, the three early returns, `_compliance_result`), the tests that expect `not_satisfied` on an open duty, and the issue entry.

### FCRA-F03 "No risk-based pricing notice" fails the timing rule also when a credit score disclosure is recorded

- Severity / dimension / confidence: S1 / C / confirmed (probe).
- Regulation: 12 CFR 1022.74(d)(1), `12-cfr-1022-74.xml`: "A person is not required to provide a risk-based pricing notice to a consumer under § 1022.72(a) or (c) if: … (ii) The person provides to each consumer described in paragraph (d)(1)(i) of this section a notice that contains the following:". The text needs no election of an "approach".
- Repository: `specs/regimes/fcra.md:203` ("or the case records that the consumer got no notice and no disclosure"); `compliance_mcp/fcra/rules.py:313-314` (reads only `risk_based_pricing_notice.provided`).
- What is wrong: the specification needs two recorded facts (no notice and no disclosure). The code needs one. The regulation agrees with the specification, so this is a code defect.
- Evidence:
  - P7b: `good_case()` with `notice_approach` removed, `risk_based_pricing_notice={"provided": False}` and the complete `credit_score_disclosure` object of `disclosure_case()`. Output: `FCRA-RBP-NOTICE-TIMING: not_satisfied`, `FCRA-CSD-TIMING: unable_to_determine`, result `Non-Compliant`.
  - P7: the same with `notice_approach="risk_based_pricing_notice"`. Output: `FCRA-RBP-NOTICE-TIMING: not_satisfied`, each disclosure rule `does_not_apply`, result `Non-Compliant`. The complete disclosure in the file is not tested.
- Fix: `rules.py` `_notice_timing`: fail on `provided is False` only when `credit_score_disclosure.provided` is also false; when it is true or not recorded, report the conflict or the missing fact. Decide in the specification what a recorded approach means when the other document is the one in the file. Add tests for both probes in `tests/test_fcra_evaluator.py`.

### FCRA-F04 Definitions of 12 CFR 1022.71 with no requirement, no issue and no out-of-scope line

- Severity / dimension / confidence: S2 / A / confirmed (text and issue file compared).
- Regulation: `12-cfr-1022-71.xml`. (n)(2): "In the case of closed-end credit, the annual percentage rate required to be disclosed under 12 CFR 1026.17(c) and 1026.18(e)". (o): "the cost of credit to the first consumer would be significantly greater than the cost of credit granted, extended, or otherwise provided to the other consumer". (e): "Consummation has the same meaning as in 12 CFR 1026.2(a)(13)". Also (b), (c), (p) (annual percentage rate, closed-end credit, open-end credit plan) and (m) (firm offer of credit).
- Repository: `specs/regimes/issues/fcra.md:9-17` names only "adverse action", "consumer", "consumer report", "consumer reporting agency" and "credit score". `compliance_mcp/fcra/pack/input.schema.json:22`, `:25`, `:34`, `:50` hold facts that depend on the other definitions and give no description.
- What is wrong: `pricing.terms_materially_less_favorable`, `credit_type`, `consummation_date` and `prescreened_firm_offer` are facts that these definitions decide. "Material terms" and "materially less favorable" are pinned and no artifact holds them. The Regulation Z terms are not pinned and no entry says so.
- Evidence: a search of the specification and the issue file for "material terms", "1026" and "firm offer" finds only the quotes of 1022.72 and 1022.74.
- Fix: `specs/regimes/issues/fcra.md`: extend "Definitions that the pack does not pin" (or add an entry) with 1022.71(b), (c), (e), (m), (n), (o), (p). `specs/regimes/fcra.md` "Scope": say that the case records these classifications and name 1022.71(n) and (o) as the meaning of the direct comparison fact. `pack/input.schema.json`: add descriptions that name the definitions. No code change.

### FCRA-F05 Conditions of 15 U.S.C. 1681m(b) that the affiliate and third party rules do not have

- Severity / dimension / confidence: S2 / A and B / likely (clear text, the schema has no fact to probe).
- Regulation: `15-usc-1681m.htm`. (b)(2)(B): "An action referred to in subparagraph (A) is an adverse action described in section 1681a(k)(1)(A) of this title, taken in connection with a transaction initiated by the consumer". (b)(2)(C)(i)(II): "bears on the credit worthiness, credit standing, credit capacity, character, general reputation, personal characteristics, or mode of living of the consumer". (b)(1): "information obtained from a person other than a consumer reporting agency bearing upon the consumer's credit worthiness, credit standing, credit capacity, character, general reputation, personal characteristics, or mode of living".
- Repository: `specs/regimes/fcra.md:734-759` (FCRA-AFFILIATE-NOTICE) and `:688-710` (FCRA-THIRD-PARTY-NOTICE); `compliance_mcp/fcra/rules.py:634-641` and `:580-585`; `pack/input.schema.json:205`, `:221-224`.
- What is wrong: the rules apply the duties without these conditions. This is a more restrictive reading and no artifact records it as one. FCRA-AFFILIATE-NOTICE can give `not_satisfied` for an action in a transaction that the consumer did not start, where the text imposes no duty. The rule also has no quote of (b)(2)(B) or of (C)(ii)(II), although it reads `in_consumer_report`.
- Evidence: comparison of the three passages with the `facts` table at `rules.py:634-641`.
- Fix: `specs/regimes/fcra.md`: add the condition "in a transaction that the consumer started" and the "bears on" condition to FCRA-AFFILIATE-NOTICE, with quotes of (b)(2)(B), (C)(i)(II) and (C)(ii)(II); add the "bearing upon" words to the reading of FCRA-THIRD-PARTY-NOTICE, or record the more restrictive reading in `specs/regimes/issues/fcra.md`. Then `pack/input.schema.json` (a fact such as `affiliate_information.transaction_initiated_by_consumer`), `rules.py`, the catalog field entry and tests.

### FCRA-F06 A lender that relies on the credit score disclosure and has no pricing method cannot be recorded

- Severity / dimension / confidence: S3 / C / confirmed (probe).
- Regulation: 12 CFR 1022.72(b)(1)(iii)(C), `12-cfr-1022-72.xml`: "A person using the credit score proxy method must recalculate its cutoff score(s)". 1022.74(d)(1) and (e)(1) need no method.
- Repository: `specs/regimes/fcra.md:174` ("`does_not_apply`: the lender does not use the credit score proxy method for this credit") and `:127`; `pack/input.schema.json:33` (`method` has three values and no value for "none"); `compliance_mcp/fcra/rules.py:246-251`.
- What is wrong: the specification reads a fact that the schema cannot carry. A lender with no method leaves `pricing.method` empty, and FCRA-RBP-CUTOFF-RECALCULATION is then `unable_to_determine` for each of its loans.
- Evidence: P4: `disclosure_case(pricing=DROP, cutoff=DROP)`. Output: `FCRA-RBP-REQUIRED: applies`, the three disclosure rules `satisfied`, `FCRA-RBP-CUTOFF-RECALCULATION: unable_to_determine`, result `Potential Issue`, missing `pricing.method`, `cutoff.source`. Question for counsel (P4b): `disclosure_case()` with a cutoff of 2020-01-01 gives `not_satisfied` and `Non-Compliant`, although the lender meets the duty with the disclosure and does not use the proxy method to find who gets a notice.
- Fix: `specs/regimes/fcra.md`: name the fact "the lender uses no method to find who is due a notice". `pack/input.schema.json`: add a value such as `none` to `pricing.method`. `rules.py` `_cutoff` and `_method_due`: `does_not_apply` for that value when the approach is the disclosure. Tests. Add the P4b question to the issue file.

### FCRA-F07 The prescreened exception is one fact and can cover a later use of a consumer report

- Severity / dimension / confidence: S3 / B / question.
- Regulation: 12 CFR 1022.74(c)(1), `12-cfr-1022-74.xml`: "(i) Obtains a consumer report that is a prescreened list as described in section 604(c)(2) of the FCRA; and (ii) Uses the consumer report for the purpose of making a firm offer of credit to the consumer." (c)(3): "use of a consumer report to make a firm offer of credit does not trigger the risk-based pricing notice requirement".
- Repository: `specs/regimes/fcra.md:119`, `:154-156` (only (c)(1)(ii) is quoted); `compliance_mcp/fcra/rules.py:210-211`; `pack/input.schema.json:50`; `tests/test_fcra_evaluator.py:249`, `:268`.
- What is wrong: the rule has one of the two conditions of the text as a quote, and one fact for both. The fact removes the notice also when the lender later gets a full consumer report and sets the terms from it. The example in (c)(3) ties the exception to the use of the report "to make a firm offer". From knowledge, not verified against text: the agencies read the exception as limited to that use. Counsel decides.
- Evidence: P5: `good_case()` (score 640, cutoff 720, terms set from the score) with `prescreened_firm_offer=True` and `risk_based_pricing_notice={"provided": False}`. Output: `FCRA-RBP-REQUIRED: does_not_apply`, result `Compliant`.
- Fix: `specs/regimes/fcra.md`: add the quote of (c)(1)(i) and say what the fact means. `specs/regimes/issues/fcra.md`: add the question as a deferred entry. `pack/input.schema.json`: a description for `prescreened_firm_offer`. A code change only after the answer.

### FCRA-F08 Each rule message is a sentence of compliance, also in a finding of failure

- Severity / dimension / confidence: S3 / D / confirmed (rendered paragraphs).
- Regulation: for example 12 CFR 1022.73(a)(1), `12-cfr-1022-73.xml`: "The risk-based pricing notice required by § 1022.72(a) or (c) must include:".
- Repository: `compliance_mcp/fcra/rules.py:327`, `:337`, `:361`, `:396`, `:401`, `:406`, `:431`, `:459`, `:473`, `:514`, `:527`, `:541`, `:566`, `:579`, `:601`, `:651`, `:309`, `:222`; `compliance_common/templates/examiner.py:76-77` puts the message in "Condition".
- What is wrong: 18 of the 22 messages state the duty as a fact that is true ("The notice has each general item"). The examiner paragraph of a failed rule then says the opposite of the record.
- Evidence: P17, the fixture `tests/fixtures/regimes/fcra.json` case `fails`: "Condition: The notice has each general item (1022.73(a)(1)(i) to (viii)). Basis: Not satisfied: the facts break the rule." And: "Condition: The notice shows the credit score that set the terms and its information (1022.73(a)(1)(ix) and (d)). Basis: Not satisfied".
- Fix: `rules.py`: give each rule a message for each outcome that says what the record showed (which item is absent, which date is late, which fact is missing). The requirement sentence stays in the catalog. Update `tests/test_fcra_evaluator.py` and `scripts/trace_spec.py` expectations only if they compare message text.

### FCRA-F09 Citations in wording that are not an authority of the rule, and authorities that cite a parent paragraph

- Severity / dimension / confidence: S3 / B and D / confirmed (comparison).
- Regulation: the quoted passages are in `12-cfr-1022-73.xml`, `12-cfr-1022-75.xml` and `15-usc-1681m.htm` at the child paragraphs named below.
- Repository, messages: `rules.py:166` "(1022.70)" (a whole section; the authorities are 1022.70(a)(1)(i) and (a)(2)); `:222` "(1022.72 and 1022.74)" (two whole sections); `:396` "(1022.74(d)(1)(ii))" and `:401` "(1022.74(e)(1)(ii))" (authorities of FCRA-RBP-REQUIRED, not of the content rules); `:541` "(1681m(a)(3))"; `:566` "(1681m(a)(4))"; `:632` "(1681m(b)(2))". Repository, authorities: `specs/regimes/fcra.md:220-221` cites "12 CFR 1022.73(c)" for the words of (c)(1); `:307-308` cites "12 CFR 1022.73(d)" for the words of (d)(1); `:584-585` cites "12 CFR 1022.75(c)" for the words of (c)(1); `:756-757` cites "15 U.S.C. 1681m(b)(2)(C)(ii)" for the words of (C)(ii)(I).
- What is wrong: the prompt contract (`prompts/fcra.md:73-74`) forbids "a whole section, a parent paragraph". The messages do both. A parent cite claims paragraphs that the rule does not apply: 1022.73(c) includes (c)(1)(iii), (c)(2) and (c)(3); 1022.75(c) includes (c)(3).
- Evidence: the list above against the authority table of each requirement.
- Fix: `specs/regimes/fcra.md`: change the four cites to the child paragraph and remove the duplicate authorities that step r04 added for the parent cites. `rules.py`: make each message cite only cites of its own requirement. Run `scripts/check_regime_spec.py --export fcra`, then both checkers. The catalog `cite` lists follow the export.

### FCRA-F10 "Closing" is used for consummation

- Severity / dimension / confidence: S3 / D / confirmed (text).
- Regulation: 12 CFR 1022.71(e), `12-cfr-1022-71.xml`: "Consummation has the same meaning as in 12 CFR 1026.2(a)(13)." 1022.73(c)(1)(i): "before consummation of the transaction".
- Repository: `compliance_common/templates/catalog/fcra.yaml:40` ("closing or first transaction dates"), `:348-349` (label "the closing date", why "Closing staff must record the date of consummation").
- What is wrong: two terms name one date. The regulation defines consummation and does not use "closing". From knowledge: under Regulation Z, consummation is the time the consumer becomes obligated on the credit, which is not always the closing.
- Evidence: the three catalog lines.
- Fix: `compliance_common/templates/catalog/fcra.yaml`: use "consummation" in the action and the label. The `who` value "closing staff" can stay.

### FCRA-F11 Loose words in messages, catalog and schema against the text

- Severity / dimension / confidence: S3 / D / confirmed (text).
- Regulation and repository, each pair:
  - 12 CFR 1022.73(c)(1)(i): "not earlier than the time the decision to approve … is communicated". `rules.py:309` and `catalog/fcra.yaml:39`: "comes after the approval message". The code accepts the same day (`rules.py:318`).
  - 15 U.S.C. 1681m(b)(1): "at the time such adverse action is communicated to the consumer". `rules.py:579`: "at the time of the action".
  - 12 CFR 1022.74(d)(3): "or before the first transaction is made under an open-end credit plan". `rules.py:431`: "never after consummation" (no word about the first transaction).
  - 15 U.S.C. 1681m(a)(3)(B): "did not make the decision to take the adverse action and is unable to provide the consumer the specific reasons why the adverse action was taken". `pack/input.schema.json:195` `agency_did_not_decide_statement`, `specs/regimes/fcra.md:644` and `catalog/fcra.yaml:499` name only the first half.
  - 15 U.S.C. 1681m(a)(4)(A): "an indication of the 60-day period". `catalog/fcra.yaml:143`: "the free report with its period" (the period is not named).
- What is wrong: each wording is wider or narrower than the passage that it cites.
- Evidence: the pairs above.
- Fix: `rules.py` messages (with FCRA-F08), `catalog/fcra.yaml` requirement and `why` lines, a description for `agency_did_not_decide_statement` in `pack/input.schema.json`, and the sentence at `specs/regimes/fcra.md:644`.

### FCRA-F12 The scope note does not give the real limits of the evaluator

- Severity / dimension / confidence: S3 / D / confirmed (comparison).
- Regulation: 15 U.S.C. 1681m(b)(1) "within a reasonable period of time"; 12 CFR 1022.74(e)(3) "as soon as reasonably practicable"; 15 U.S.C. 1681m(a)(2)(B) "the information set forth in subparagraphs (B) through (E) of section 1681g(f)(1)"; 1681m(d).
- Repository: `compliance_mcp/fcra/regime.yaml:5`; `prompts/fcra.md:40`.
- What is wrong: the note names four limits. The evaluator also does not test when the adverse action notice was given, does not judge a reasonable period, does not test the items of section 1681g(f)(1) or of section 609(g), does not test written solicitations, applies no model form safe harbor, and takes the classifications "consumer" and "adverse action" from the case.
- Evidence: the issue entries "No deadline for the adverse action notice", "Reasonable periods have no policy value", "Content of 15 U.S.C. 1681g(f)(1)", "Section 609(g) disclosure", "Written solicitations", "Model forms".
- Fix: `compliance_mcp/fcra/regime.yaml` `scope_note` and the last bullet of the Purpose in `prompts/fcra.md` (through `builders.build body`).

### FCRA-F13 The specification says "Not Applicable" for a covered loan with no notice due; the code can say "Compliant"

- Severity / dimension / confidence: S3 / C / confirmed (probe).
- Regulation: none on the form of the result. 12 CFR 1022.72(b)(1)(iii)(C) is the duty that is satisfied.
- Repository: `specs/regimes/fcra.md:24` ("A covered loan on which no notice is due also has the result `Not Applicable`"); `compliance_mcp/fcra/rules.py:708-709`; `sample_loan.json` object `fcra_case`.
- What is wrong: with the credit score proxy method and a current cutoff score, a loan with no notice due is "Compliant", because FCRA-RBP-CUTOFF-RECALCULATION is `satisfied`.
- Evidence: P6, the `fcra_case` of `sample_loan.json` (score 720, cutoff 720). Output: `FCRA-RBP-REQUIRED: does_not_apply`, each notice and disclosure rule `does_not_apply`, `FCRA-RBP-CUTOFF-RECALCULATION: satisfied`, result `Compliant`. The sample loan records a complete credit score disclosure and no rule tests it.
- Fix: `specs/regimes/fcra.md:24`: say that the result is `Not Applicable` when no rule is `satisfied`, `not_satisfied` or open. Consider a sample case with a score below the cutoff, so that the sample exercises the disclosure rules (`sample_loan.json`, with the every-regime test loan).

### FCRA-F14 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed.
- Regulation: 12 CFR 1022.74(d)(3), (e)(3), (f)(4); 15 U.S.C. 1681m(b)(1) "within sixty days"; 1681m(b)(2)(A)(ii) "within 60 days"; 12 CFR 1022.72(b)(1)(iii)(C) "within two years".
- Repository: `tests/test_fcra_evaluator.py:397-412`, `:501-513`, `:528-540`, `:284-294`, `:233-241`, `:249`.
- What is wrong: no test has a credit score disclosure for open-end credit or on the day of consummation. No test has a request on day 60 (third party, affiliate). No test has the two-year boundary of an external cutoff score. `test_tiered_pricing` fixes the deferred reading for 10 and 20 tiers, and `test_exceptions` fixes the one-fact prescreened exception.
- Evidence: probes P10, P11 and Q7 show that the code is right at day 60 and at two years (day 60 `satisfied`, day 61 `does_not_apply`; first use 2024-11-02 `satisfied`, 2024-11-01 `not_satisfied` for a decision on 2026-11-02). P9 shows `satisfied` on the consummation date, which agrees with "at or before consummation".
- Fix: add the boundary cases to `tests/test_fcra_evaluator.py`. Change the tier and prescreened tests with their findings.

### FCRA-F15 The start date of the pack values and the words "issued on 2026-12-07"

- Severity / dimension / confidence: S4 / A / confirmed (fetched eCFR version list).
- Regulation: eCFR version history of 12 CFR 1022.70 to 1022.75: `latest_amendment_date` 2017-01-01 for each section.
- Repository: `specs/regimes/issues/fcra.md:233` ("the pinned sections were issued on 2026-12-07"); `compliance_mcp/fcra/pack/thresholds.yaml` (`effective_start: "2026-01-01"`); `pack/manifest.yaml` (`issue_date: '2026-12-07'`).
- What is wrong: 2026-12-07 is the date of the eCFR snapshot, not the date of issue of the text. The numbers of the pack did not change from 2017-01-01 to the pin. A review date before 2026-01-01 gives `unable_to_determine`.
- Evidence: P13: `good_case()` with `review_date="2025-12-31"` gives `FCRA-RBP-CUTOFF-RECALCULATION` and `FCRA-RBP-NOTICE-SCORE` `unable_to_determine`, result `Potential Issue`. The sample loan has a decision in 2024 and a review date in 2026, so it is not affected.
- Fix: correct the sentence in the issue file. The owner can move `effective_start` to 2017-01-01 with the eCFR version list as evidence. No defect if it stays.

### FCRA-F16 Choices of the product inside rules with the mark V

- Severity / dimension / confidence: S4 / B and C / confirmed.
- Regulation: 12 CFR 1022.74(e)(3) "as soon as reasonably practicable after the credit score has been obtained"; 1022.73(c)(1)(i); 1022.72(b)(1)(i) "A person that sets the material terms of credit … based in whole or in part on a credit score, may comply"; 1022.72(b)(2)(iii) "the top two tiers".
- Repository: `specs/regimes/fcra.md:507` and `rules.py:452` (a notice on the day of the score meets the standard); `rules.py:254-263` (the cutoff score is tested on the decision date); `rules.py:318` against `:320-321` (the approval day passes with no fact about the order, the consummation day does not); `rules.py:197-199` (the number 2 is in the code, not in `thresholds.yaml`); `rules.py:341-343`.
- What is wrong: these are reasonable choices, and the text does not state them. The specification does not mark them as choices. One conflict is not detected: the proxy method with `credit_score_used_in_terms: false`.
- Evidence: P14: `good_case()` with `credit_score_used_in_terms=False` and no score items gives `FCRA-RBP-NOTICE-SCORE: does_not_apply` and `Compliant`, although the method is the credit score proxy and the score is 640. P8: a notice on the approval day is `satisfied`.
- Fix: `specs/regimes/fcra.md`: name each choice as a choice of the product. `rules.py`: report `credit_score_used_in_terms` as a conflict when the method is the proxy and a score is recorded. `thresholds.yaml`: add `top_group_minimum_tiers: 2`.

### FCRA-F17 The definition of adverse action for 15 U.S.C. 1681m(a) is wider than the two cases of the institution

- Severity / dimension / confidence: S4 / A / question.
- Regulation: 15 U.S.C. 1681a(k)(1) (fetched from govinfo.gov, 2024 edition, not pinned): "(A) has the same meaning as in section 1691(d)(6) of this title; and (B) means— … (iv) an action taken or determination that is— (I) made in connection with an application that was made by, or a transaction that was initiated by, any consumer … and (II) adverse to the interests of the consumer." 12 CFR 1022.71(a) uses only (k)(1)(A), and only for subpart H. 1681a(c): "The term "consumer" means an individual."
- Repository: `specs/regimes/fcra.md:31-34`; `specs/regimes/issues/fcra.md:9-17`.
- What is wrong: nothing in the evaluator, which reads `action_is_adverse` from the case. The classification rule of the institution names a denial, a counteroffer that is not accepted and an incomplete application. It does not name clause (B)(iv). The reading "a natural person is a consumer" agrees with the fetched 1681a(c).
- Evidence: the fetched text against the Scope section.
- Fix: add the question to the entry "Definitions that the pack does not pin". Pin 15 U.S.C. 1681a if the owner wants the classifications to have quotes.

## Known issues review

- Business purpose and agricultural purpose | class 1 | The pinned text does not name agriculture; for an association this reading decides most loans, so counsel must answer it.
- Content of 15 U.S.C. 1681g(f)(1) | class 3 | The fetched section 1681g(f)(1)(B) to (E) holds four items (range, key factors "shall not exceed 4, subject to paragraph (9)", date, name of the provider); pin section 1681g and test each item in FCRA-ADVERSE-SCORE, as FCRA-RBP-NOTICE-SCORE does.
- No deadline for the adverse action notice | class 2 | The pinned 1681m(a) sets no time, so the entry is correct and can close; name the limit in the scope note (FCRA-F12).
- Section 609(g) disclosure | class 1 | The pinned 1022.74(d)(1)(ii)(D) needs only the one fact; the entry can close when section 1681g is pinned for the entry above.
- Tiered pricing with five or more tiers | class 3 | The text permits each top group from 30 to 40 percent; the evaluator permits only the smallest. Probe P2: 10 tiers, tier 4, `risk_based_pricing_notice.provided: false` gives `FCRA-RBP-REQUIRED: applies` and `Non-Compliant`, where a top group of four tiers (40 percent) is in the text. The same holds for 13, 15 and 20 tiers. Read the top group of the lender as a fact and test that it is in the range. Seven tiers (no whole number in the range) stays a question for counsel.
- Model forms | class 1 | Appendix H is not pinned; the institution decides whether to record the use of a model form.
- Graphs of score distribution | class 2 | The pinned text permits a bar graph, "other clear and readily understandable graphical means", or a statement; one fact is correct, but the quote stops at "a minimum of six bars", so extend the quote or describe the fact.
- Account review | class 1 | Out of scope by design; it stays.
- Credit card, automobile and contemporaneous purchase rules | class 1 | A product decision of the institution; it stays.
- Method rules of the cutoff score | class 1 | Duties of the method, not of one file; it stays. The recalculation rule is also a duty of the method, and the specification holds it.
- One notice for each credit extension | class 2 | 1022.75(a) limits what the consumer is entitled to; no requirement is necessary and the entry can close.
- Written solicitations | class 1 | Out of scope, with a line in "Out of scope"; it stays.
- Persons and duties outside the scope | class 1 | Section 1029 is not pinned, so the exclusion cannot be answered from the pack.
- Liability defenses | class 1 | A question for counsel.
- Timing in the statute and in the regulation | class 2 | 1681m(h)(2) says "except as provided in the regulations prescribed under paragraph (6)", so the regulation governs and the specification is correct.
- Pointers to the loan origination specification | class 1 | A project question, not a regulation question.

## Narrative facts

- Rule messages: 22 of 22 are one fixed sentence for every outcome. 0 vary with the facts. 18 state compliance as a fact, 2 state the requirement (`FCRA-RBP-CUTOFF-RECALCULATION`, `FCRA-AFFILIATE-NOTICE`), 2 are phrases with no verb (the two coverage rules). In each examiner paragraph the Condition repeats the Requirement.
- Longest `cite` lists in the catalog: `FCRA-CSD-CONTENT-OTHER` 14, `FCRA-CSD-NO-SCORE` 12, `FCRA-CSD-CONTENT-RESIDENTIAL` 11. Next: `FCRA-RBP-REQUIRED` 10, `FCRA-RBP-NOTICE-SCORE` 9.
- Repeated cites in one list: `FCRA-RBP-CUTOFF-RECALCULATION` (one cite three times), `FCRA-RBP-NOTICE-FORM`, `FCRA-THIRD-PARTY-NOTICE` (one cite twice), `FCRA-NOTICE-EACH-CONSUMER` (1022.75(c)(1) twice).
- Catalog `requirement` sentences that explain the regulation at length: 0. The longest has 19 words.
- The catalog has 22 rule entries and 69 field entries. Each field routes to `refer`; none routes to the customer.

## Proposed plan steps

1. Owner decision on a recorded failure with an open duty (FCRA-F02). Files: `specs/regimes/fcra.md` (Scope, revision), `specs/regimes/issues/fcra.md`. Check: `scripts/check_regime_spec.py fcra`.
2. Specification of FCRA-CSD-TIMING for open-end credit (FCRA-F01). Files: `specs/regimes/fcra.md`, `specs/regimes/issues/fcra.md`. Check: `scripts/check_regime_spec.py fcra`.
3. Specification of the top group of the tiered method as a fact of the lender (deferred issue "Tiered pricing with five or more tiers"). Files: `specs/regimes/fcra.md`, `specs/regimes/issues/fcra.md`. Check: `scripts/check_regime_spec.py fcra`.
4. Specification of FCRA-AFFILIATE-NOTICE and FCRA-THIRD-PARTY-NOTICE conditions, with quotes (FCRA-F05), and the child cites (FCRA-F09, specification part). Files: `specs/regimes/fcra.md`, `pack/authorities.yaml` (export). Check: `scripts/check_regime_spec.py --export fcra`, then `scripts/check_regime_spec.py fcra`.
5. Issue entries and schema descriptions for the definitions and the open questions (FCRA-F04, FCRA-F07, FCRA-F17, FCRA-F15 sentence), and the Scope sentence on "Not Applicable" (FCRA-F13). Files: `specs/regimes/issues/fcra.md`, `specs/regimes/fcra.md`, `compliance_mcp/fcra/pack/input.schema.json`. Check: `scripts/check_regime_spec.py fcra` and `tests.test_fcra_evaluator`.
6. Pin 15 U.S.C. 1681g and split FCRA-ADVERSE-SCORE into its items (deferred issue "Content of 15 U.S.C. 1681g(f)(1)"). Files: `compliance_mcp/fcra/pack/sources/`, `pack/manifest.yaml`, `builders/sources.yaml`, `specs/regimes/fcra.md`, `pack/input.schema.json`, `rules.py`, catalog, tests. Check: both checkers and `AdverseTests.test_score`.
7. Evaluator: credit score disclosure before the first transaction (FCRA-F01). Files: `compliance_mcp/fcra/rules.py`, `pack/input.schema.json`, `compliance_common/templates/catalog/fcra.yaml`, `tests/test_fcra_evaluator.py`. Check: a new test `DisclosureTests.test_timing_open_end`, then `PYTHONPATH=tests scripts/trace_spec.py fcra`.
8. Evaluator: the result of step 1 (FCRA-F02) and "no notice and no disclosure" (FCRA-F03). Files: `rules.py`, `tests/test_fcra_evaluator.py`. Check: new tests for probes Q1, P3, P7 and P7b.
9. Evaluator: top group of the lender in the tiered method (step 3). Files: `rules.py`, `pack/input.schema.json`, `pack/thresholds.yaml`, catalog, tests. Check: `RequiredTests.test_tiered_pricing` with 10, 13, 15 and 20 tiers.
10. Evaluator: a lender with no pricing method, and the conflict of the proxy method with `credit_score_used_in_terms` (FCRA-F06, FCRA-F16). Files: `rules.py`, `pack/input.schema.json`, `specs/regimes/fcra.md`, tests. Check: a new test for probe P4 that expects `does_not_apply` and `Compliant`.
11. Evaluator: the affiliate and third party conditions of step 4 (FCRA-F05). Files: `rules.py`, `pack/input.schema.json`, catalog, tests. Check: `AffiliateTests`, `ThirdPartyTests`.
12. Evaluator: a message for each outcome, with cites of the rule only (FCRA-F08, FCRA-F09, FCRA-F11). Files: `rules.py`, tests. Check: `SampleCaseTests.test_the_failing_case` and `PYTHONPATH=tests scripts/trace_spec.py fcra`.
13. Tests: the boundary cases (FCRA-F14). File: `tests/test_fcra_evaluator.py`. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_fcra_evaluator`.
14. Catalog: "consummation", the loose requirement lines, no repeated cites (FCRA-F10, FCRA-F11, narrative facts). File: `compliance_common/templates/catalog/fcra.yaml`. Check: `PYTHONPATH=tests scripts/trace_spec.py fcra`.
15. Scope note and prompt body (FCRA-F12). Files: `compliance_mcp/fcra/regime.yaml`, `prompts/fcra.md` through `python3 -m builders.build body --domain fcra`. Check: `python3 -m builders.build verify-prompts`.
16. Sample loan with a score below the cutoff score (FCRA-F13). Files: `sample_loan.json`, the every-regime test loan. Check: the sample loan tests of the suite.
