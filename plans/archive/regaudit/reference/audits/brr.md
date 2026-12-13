---
gist: "Read me when: you work on a finding of the regulation audit of the regime `brr` (2026-12-11), or you review what the audit found."
---

> Audit record of 2026-12-11, model Claude Fable 5.2 at high effort, read-only. It is the reading of a model, not a legal review. `<audit work folder>` is the work folder of the auditor: the probe scripts and the fetched regulation text are not kept in the repository. Each probe input and output that a finding needs is in the finding. The brief of the audit is [audit-brief.md](../audit-brief.md).

# Audit: brr (Farm Credit borrower rights at origination), specification revision 3
Auditor: Claude Fable 5.2, effort high, 2026-12-11. Method: brief of 2026-12-11.

## Verdict

NEEDS WORK. 15 findings: 4 of S1, 4 of S2, 5 of S3, 2 of S4. 7 deferred issues are in class 3.
The three that matter most:

1. BRR-F01. BRR-WAIVER-FORM demands the legal counsel statement for a paragraph (b) waiver when the loan is also a syndication. The text demands it only for a paragraph (c) waiver. The evaluator gives Non-Compliant where the text permits (probe).
2. BRR-F02. A recorded "no notice" is `not_satisfied` before a decision exists. A review whose committee meeting is in the future gets Non-Compliant on BRR-CRC-DECISION (probe). A pending application gets five `not_satisfied` rules (probe).
3. BRR-F03. BRR-RATE-REVIEW-NOTICE is `satisfied` on a date alone. 12 CFR 617.7120(a) requires the information of subpart C in writing and in a form the borrower may keep. The input schema cannot carry that fact.

No finding is about a stale pin or a stale number. The regime has no number that changes each year.

I changed no file of the repository. Probe scripts and fetched text are in `<audit work folder>/probe/brr/`.

## Checks run

- `.venv/bin/python scripts/check_regime_spec.py brr`: `ok brr: 25 requirements`.
- `.venv/bin/python scripts/check_regime_spec.py --current brr`: `ok brr: 25 requirements`. `authorities.yaml` is equal to a new export.
- `.venv/bin/python scripts/trace_spec.py brr` (the command of the brief): FAIL for each outcome, because the test module does not import (`No module named 'evaluator_contract'`). This is the command, not the regime.
- `PYTHONPATH=tests .venv/bin/python scripts/trace_spec.py brr`: `ok brr: 25 requirements traced (stage code)`.
- `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_brr_evaluator`: 39 tests, OK.
- Probes `probe1.py` and `probe4.py` (31 evaluator cases, labels P1 to P24), `probe2.py` and `probe3.py` (examiner and loan officer rendering). Results are in the findings.
- Fetch of 12 CFR part 617 from the eCFR versioner API at 2026-12-07 (`fetch/part617.xml`). It gives the subpart headings and the text of 617.7015 and 617.7135.
- Fetch of the eCFR version list of part 617: 38 versions, latest amendment date 2017-01-01 (the start of the eCFR history), title 12 up to date as of 2026-12-09. The latest amendment note in the pinned sections is 74 FR 67972, Dec. 22, 2009. The pins of 2026-12-07 are current.
- Fetch of 12 U.S.C. 2199 and 2202 from govinfo (USCODE 2023 edition), for sections 4.13 and 4.14 of the Act. The uscode.house.gov fetch gave no text. I did not try it again.
- `git status --short` after the checks: `memory/AGENTS.md` changed, and `memory/claude-only-testing.md` and `plans/archive/regaudit/` not tracked. These are not from this audit. The status at the first check was clean, and the audit wrote only to the scratchpad.

## Coverage table

| Paragraph of the pinned text | Held by |
| --- | --- |
| 617.7000 Adjustable rate loan | BRR-EIR-ADJUSTABLE |
| 617.7000 Adverse credit decision (1)-(2) | BRR-ADVERSE-DECISION |
| 617.7000 Adverse credit decision (3) | out of scope (line 42); issue "Distressed loan rights" |
| 617.7000 Applicant, Loan application | issue "BRR-ADVERSE-DECISION incomplete applications and other terms" |
| 617.7000 Effective interest rate ("expressed as an annual percentage rate") | out of scope (line 45, the value of the rate) |
| 617.7000 Independent evaluator | BRR-CRC-EVALUATION reads a count only. The tests of the definition are not read: GAP (BRR-F08) |
| 617.7000 Interest rate | BRR-EIR-CONTENT |
| 617.7000 Loan, Qualified lender | BRR-COVERAGE; issue "BRR-COVERAGE for a borrower that is not a farmer or rancher" (applied) |
| 617.7000 Distressed loan, Application for restructuring, Foreclosure proceeding, Restructure | out of scope (lines 42-43) |
| 617.7005 sentence 1 (agreement of the parties) | BRR-ELECTRONIC-DELIVERY |
| 617.7005 sentence 2 (part 609 says when) | GAP (BRR-F08) |
| 617.7005 sentences 4-5 (paper notices) | issue "Paper notices for a primary residence"; out of scope (line 43) |
| 617.7010(a) | BRR-WAIVER-PERMITTED |
| 617.7010(b) | BRR-WAIVER-PERMITTED, BRR-WAIVER-FORM; issue "Section 617.7015 is not pinned" |
| 617.7010(c) | BRR-WAIVER-PERMITTED, BRR-WAIVER-FORM (BRR-F01); issue "Section 4.14A(a)(6) of the Act is not pinned" |
| 617.7015 (not pinned) | issue "Section 617.7015 is not pinned"; three items with no line: GAP (BRR-F05) |
| 617.7100(a) | BRR-EIR-COVERAGE; issue "BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act" |
| 617.7100(b) | BRR-EIR-RECIPIENT |
| 617.7105(a) | BRR-EIR-TIMING |
| 617.7105(b)(1) | BRR-EIR-TIMING; issue "BRR-EIR-TIMING for an existing borrower with no recorded event" |
| 617.7105(b)(2) | BRR-EIR-TIMING (`does_not_apply`) |
| 617.7110 | BRR-EIR-CALCULATION |
| 617.7115 | BRR-EIR-CALCULATION |
| 617.7120(a), for subpart B | BRR-EIR-FORM |
| 617.7120(a), for subpart C | GAP (BRR-F03) |
| 617.7120(b) | BRR-EIR-FORM; issue "Section 617.7135 is not pinned" |
| 617.7125(a)-(b) | BRR-EIR-CALCULATION |
| 617.7125(c) | issue "Effective interest rate policies" |
| 617.7130(a)(1)-(4) | BRR-EIR-CONTENT |
| 617.7130(a)(5) | BRR-EIR-STOCK-RISK (BRR-F06) |
| 617.7130(a)(6) | BRR-EIR-LOAN-OPTIONS |
| 617.7130(b)(1)-(6) | BRR-EIR-ADJUSTABLE |
| 617.7135 (not pinned) | issue "Section 617.7135 is not pinned" |
| 617.7200 first sentence | BRR-RATE-REVIEW-NOTICE; "each borrower": GAP (BRR-F08) |
| 617.7200(a)-(c) | issue "Rate review and explanation on request" |
| 617.7300 sentence 1 (decide as quickly as possible) | issue "BRR-DECISION-NOTICE period for prompt notice" (no rule) |
| 617.7300 sentence 2 | BRR-DECISION-NOTICE |
| 617.7300 sentences 3-4 | BRR-DECISION-RECIPIENT |
| 617.7300(a) | BRR-ADVERSE-REASONS |
| 617.7300(b)-(c) | BRR-ADVERSE-REVIEW-RIGHT |
| 617.7300(d) | BRR-ADVERSE-REVIEW-PROCESS |
| 617.7305 sentences 1-3 | issue "Other CRC duties" |
| 617.7305 sentences 4-5 | BRR-CRC-MEMBERS |
| 617.7310(a) | BRR-CRC-MEETING-NOTICE |
| 617.7310(b)-(c) | issue "Other CRC duties" |
| 617.7310(d) first paragraph | BRR-CRC-EVALUATION (BRR-F07) |
| 617.7310(d)(1) | BRR-CRC-EVALUATION (list, number, copy) |
| 617.7310(d)(2)-(3) | issue "Other CRC duties" |
| 617.7310(e) sentences 1 and 3 | BRR-CRC-DECISION |
| 617.7310(e) sentence 2 (every reasonable effort) | GAP (BRR-F08) |
| 617.7315 request, minutes, disposition | BRR-CRC-RECORD |
| 617.7315 "including participation in state mediation programs" | GAP (BRR-F08) |

## Findings

### BRR-F01 BRR-WAIVER-FORM demands the legal counsel statement for a paragraph (b) waiver

- Severity / dimension / confidence: S1 / B and C / confirmed.
- Regulation: 12 CFR 617.7010(c), `12-cfr-617-7010.xml`: "Waivers obtained pursuant to this paragraph must be voluntary and in writing. The document evidencing the waiver must clearly disclose the rights the borrower is waiving. Additionally, the borrower's written waiver must contain a statement that the borrower was represented by legal counsel". Paragraph (b) has its own sentence, "Waivers obtained pursuant to this paragraph must be voluntary and in writing", and no counsel statement.
- Repository: `specs/regimes/brr.md:330` ("for a syndication, whether it states that legal counsel represented the borrower"); `compliance_mcp/brr/rules.py:356-364` (the test is `syndication.with_non_system_lenders is True`, not the paragraph that permits the waiver).
- What is wrong: the counsel statement is a condition of a waiver "obtained pursuant to" paragraph (c). The rule applies it to each waiver on a loan that is a syndication with non-System lenders. A waiver of the three rights on a loan with an SBA guarantee rests on paragraph (b). The text asks no counsel statement for it.
- Evidence: probe P2b. `case(waiver_obtained=True, waiver=waiver(states_legal_counsel=False), sba_guaranteed=True, syndication=syndication(created_to_avoid_borrower_rights=True))`. Paragraph (c) cannot permit this waiver. Output: `BRR-WAIVER-PERMITTED: satisfied`, `BRR-WAIVER-FORM: not_satisfied`, result Non-Compliant. Probe P2 (a syndication that does qualify, plus SBA) gives the same.
- Second part, citation: for a syndication waiver the rule cites the paragraph (b) sentence for "voluntary and in writing" (`specs/regimes/brr.md:341-343`). By its words that sentence covers paragraph (b) waivers only. The two paragraph (c) sentences quoted above are not an authority of the rule.
- Fix: specification first. BRR-WAIVER-FORM: the counsel statement is required when the waiver rests on paragraph (c), that is when the paragraph (b) paths (SBA guarantee, loan sale) do not permit it. When it is not recorded which path applies, the outcome is `unable_to_determine`. Add the paragraph (c) quotes "Waivers obtained pursuant to this paragraph must be voluntary and in writing. The document evidencing the waiver must clearly disclose the rights the borrower is waiving." as an authority. Then `rules.py` (`_waiver`), `tests/test_brr_evaluator.py` (`test_waiver_form`: add the SBA plus syndication rows), `authorities.yaml` by export.

### BRR-F02 A recorded "no notice" fails before a decision exists

- Severity / dimension / confidence: S1 / B and C / confirmed.
- Regulation: 12 CFR 617.7310(e), `12-cfr-617-7310.xml`: "After making its decision, the committee must promptly notify the applicant or borrower in writing". 12 CFR 617.7300, `12-cfr-617-7300.xml`: "must provide prompt written notice of its decision to the applicant". Both duties start with a decision.
- Repository: `specs/regimes/brr.md:558` ("or the case records that no notice was sent") and `:394`; `compliance_mcp/brr/rules.py:515` (`crc.notice_sent is False` fails with no test of a decision), `:410`, `:424`, `:434-456`.
- What is wrong: the specification and the code read "no notice was sent" as a failure also when no decision exists yet. The CRC meeting notice rule does this correctly (`rules.py:474` needs `meeting_occurred`). The decision rules do not.
- Evidence:
  - Probe P5b. `denied(review_date="2026-03-20", crc={decision_date: DROP, notice_date: DROP, notice_sent: False, notice_in_writing: DROP, notice_has_reasons: DROP, disposition_in_file: DROP, minutes_in_file: DROP})`. The meeting date is 2026-04-01, after the review date. Output: `BRR-CRC-DECISION: not_satisfied`, result Non-Compliant.
  - Probe P5. The same with review date 2026-04-15 (meeting held, day 14 of the 30 days, no decision yet): `BRR-CRC-DECISION: not_satisfied`.
  - Probe P6. A pending application: no `decision`, `decision_notice: {sent: false}`. Output: `BRR-DECISION-NOTICE`, `BRR-DECISION-RECIPIENT`, `BRR-ADVERSE-REASONS`, `BRR-ADVERSE-REVIEW-RIGHT`, `BRR-ADVERSE-REVIEW-PROCESS` all `not_satisfied`, result Non-Compliant, with `decision` as the one missing fact.
  - Probe P19. Decision date equal to the review date and `sent: false`: `not_satisfied`. The text says "prompt" and gives no number, so this case is a question, not a defect.
- Fix: specification first. BRR-CRC-DECISION: "the case records that no notice was sent" is `not_satisfied` only when a committee decision date is recorded. With no decision and an open period the outcome is `unable_to_determine`. BRR-DECISION-NOTICE, BRR-DECISION-RECIPIENT and the three BRR-ADVERSE rules: a recorded "no notice" is `not_satisfied` only when the case records a decision (`decision` is `approved` or `denied`, or a decision date). Else `unable_to_determine` with `decision` as the missing fact. Then `rules.py` (`_decision_notice`, `_adverse_notice_content`, `_crc_decision`) and `tests/test_brr_evaluator.py` (new rows in `test_decision_notice`, `test_crc_decision`, and one pending-application test).

### BRR-F03 BRR-RATE-REVIEW-NOTICE passes with no fact about the written form

- Severity / dimension / confidence: S1 / A and B / likely.
- Regulation: 12 CFR 617.7120(a), `12-cfr-617-7120.xml`: "Disclose the effective interest rate and other information required by subparts B and C of this part clearly and conspicuously in writing, in a form that is easy to read and understand and that the borrower may keep". Subpart C is 617.7200 alone ("Subpart C—Disclosure of Differential Interest Rates", fetched part text of 2026-12-07; not in a pinned file).
- Repository: `specs/regimes/brr.md:280-297` (the rule reads the number of rates, the notice date and the closing date); `compliance_mcp/brr/pack/input.schema.json:88` (`rate_review_notice` has `provided` and `date` only); `compliance_mcp/brr/rules.py:297-315`.
- What is wrong: the notice of 617.7200 is information that subpart C requires. 617.7120(a) requires it in writing, clear and conspicuous, and in a form the borrower may keep. The rule is `satisfied` on the date alone. A notice given by voice passes. The absence of the fact looks like compliance.
- Evidence: probe P3. `rate_review_notice={provided: True, date: "2026-03-05", in_writing: False}` is refused by the schema ("Additional properties are not allowed ('in_writing' was unexpected)"). Probe P3b: the base case gives `BRR-RATE-REVIEW-NOTICE: satisfied`, result Compliant, with no form fact in the record.
- Fix: specification first. Pin a source that shows the subparts of part 617 (the part-level eCFR XML or its structure), so that "subpart C" has a verified meaning. BRR-RATE-REVIEW-NOTICE: add the authority 12 CFR 617.7120(a) and the facts "in writing" and "in a form the borrower may keep" (and "clear and conspicuous" if the owner wants the full list); `not_satisfied` when one is recorded as not met, `unable_to_determine` when one is not recorded. Then `input.schema.json`, `rules.py` (`_rate_review_notice`), `tests/test_brr_evaluator.py` (`case()` and `test_rate_review_notice`), `tests/fixtures/regimes/brr.json`, `compliance_common/templates/catalog/brr.yaml` (new field entries, requirement wording). The same reading decides the issue "BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act": see the known issues review.

### BRR-F04 Facts in conflict give `satisfied` or `does_not_apply`

- Severity / dimension / confidence: S1 / C / confirmed (the behavior), likely (that it is wrong).
- Regulation: 12 CFR 617.7300: "prompt written notice of its decision". 12 CFR 617.7310(e): "not later than 30 days after the meeting". 12 CFR 617.7310(d): "an applicant may request an independent collateral evaluation".
- Repository: `specs/regimes/brr.md:392` ("a written notice is dated on or before the decision date"); `compliance_mcp/brr/rules.py:418` (`sent <= decided`), `:514-516` (no test that the decision is on or after the meeting), `:486-489` against the comment at `:494` ("A refused request shows that there was a request").
- What is wrong: the issue "BRR-CRC-DECISION with a notice dated before the decision" says that two dates in conflict give `unable_to_determine`. Three other conflicts give a pass.
- Evidence:
  - Probe P4. Decision date 2026-02-20, decision notice dated 2026-02-10: `BRR-DECISION-NOTICE: satisfied`, result Compliant. A notice that is older than the decision is not shown to be notice of that decision.
  - Probe P16. CRC meeting 2026-04-01, CRC decision and notice dated 2026-03-25: `BRR-CRC-DECISION: satisfied`, result Compliant.
  - Probe P7c. `collateral_evaluation_requested: False` with `evaluation_request_refused: True`: `BRR-CRC-EVALUATION: does_not_apply`, result Compliant. The early return at `rules.py:487` comes before the refusal test.
- Fix: specification first. Add one line to "Order of the rules": when two recorded facts are in conflict, the rule is `unable_to_determine` and names both facts. BRR-DECISION-NOTICE: `satisfied` when the notice is dated on the decision date; a notice dated before it is `unable_to_determine`. BRR-CRC-DECISION: a decision dated before the meeting is `unable_to_determine`. BRR-CRC-EVALUATION: a recorded refusal counts as a request. Then `rules.py` and one test row for each case.

### BRR-F05 Section 617.7015 holds three origination items that no line names

- Severity / dimension / confidence: S2 / A / confirmed against the fetched text (617.7015 is not pinned).
- Regulation: 12 CFR 617.7015, fetched from eCFR at 2026-12-07 (`fetch/part617.xml`):
  - (c)(4): "A qualified lender may not make a loan conditioned on the borrower consenting to the loan's sale and a waiver of borrower rights."
  - (c)(1)(ii) and (c)(2): the lender must obtain "a signed written consent to the sale, which clearly states the borrower waives statutory borrower rights", and before that "must disclose in writing to the borrower" four items (the rights waived, the changes in terms if the loan is not sold, that the waiver has effect only on a sale, that the rights return on a repurchase).
  - (b)(1): "the borrower rights provisions of sections 4.14, 4.14A, 4.14B, 4.14C, 4.14D, and 4.36 of the Act do not apply to a loan made on or after February 10, 1996, and designated for sale into a secondary market at the time the loan was made." Section 4.14 is the credit review committee section (12 U.S.C. 2202, fetched). (b)(2) returns the rights when the loan is not sold in 180 days.
- Repository: `specs/regimes/brr.md:17` (Scope: "whether a waiver of borrower rights was permitted") and `:305`; `specs/regimes/issues/brr.md:19-26` (the entry names the waiver path only).
- What is wrong: the Scope covers waivers and the CRC duties. The existing issue entry records that the conditions of a loan sale waiver are not pinned. It does not record the ban on a loan made conditional on the waiver, and it does not record that a loan designated for secondary market sale has no section 4.14 review right. For such a loan the five BRR-CRC rules can give `not_satisfied` where the Act gives no right.
- Evidence: the comparison above. No fact of `input.schema.json` carries a secondary market designation or a condition of the loan.
- Fix: specification first. Pin 12 CFR 617.7015 (manifest and `builders/sources.yaml`). Change BRR-WAIVER-PERMITTED: the loan sale path gets its conditions from (c)(1)(ii) and (c)(2), so `review_required` can become a decided outcome; a loan made conditional on the consent is `not_satisfied` under (c)(4). Add a coverage fact for (b)(1) and say which rules it removes (the CRC rules; counsel confirms the list). Until the pin exists, add these three items to the issue entry. Then schema, `rules.py`, tests, catalog.

### BRR-F06 BRR-EIR-STOCK-RISK has a condition that 617.7130(a)(5) does not state

- Severity / dimension / confidence: S2 / B / question.
- Regulation: 12 CFR 617.7130(a)(5), `12-cfr-617-7130.xml`: "That stock or participation certificates that borrowers are required to purchase are at risk and may only be retired at the discretion of the board of the institution". The list of (a) starts "A qualified lender must disclose in writing:" with no condition. Compare (a)(3), which is about the one loan: "that a borrower is required to purchase in connection with the loan".
- Repository: `specs/regimes/brr.md:188` (`does_not_apply`: "the case records that the loan requires no stock and no participation certificates"); `compliance_mcp/brr/rules.py:229-230`; `tests/test_brr_evaluator.py:198`.
- What is wrong: the rule does not apply when this loan requires no purchase. The text speaks of stock "that borrowers are required to purchase" in general. An existing borrower who holds stock and buys none for the new loan still has stock at risk. The reading is not recorded as a reading in the issue file.
- Evidence: probe P10. `stock_purchase_required=False` and `stock_risk_statement="absent"`: `BRR-EIR-STOCK-RISK: does_not_apply`, result Compliant.
- Fix: add an issue entry (kind unclear) that states the reading and asks counsel. Until counsel decides, the safer outcome for an absent statement on a loan with no new purchase is `review_required`, not `does_not_apply`. Then `rules.py`, the test row, the catalog `refer` text.

### BRR-F07 BRR-CRC-EVALUATION has no fact for "agricultural real estate"

- Severity / dimension / confidence: S2 / B / question.
- Regulation: 12 CFR 617.7310(d), `12-cfr-617-7310.xml`: "an applicant may request an independent collateral evaluation of the agricultural real estate securing the loan or being offered as security". The next sentence says "any interest(s) in the property securing the loan, except stock or participation certificates". The Act says "any interests in property securing the loan" (12 U.S.C. 2202(d)(1), fetched).
- Repository: `specs/regimes/brr.md:526-546` (the quote has the words; the rule has no condition); `compliance_mcp/brr/rules.py:495`; `compliance_mcp/brr/pack/input.schema.json:156-160`; `tests/test_brr_evaluator.py:381`.
- What is wrong: by the first sentence the right is to an evaluation of agricultural real estate. The rule gives `not_satisfied` for each refused request, also a request about equipment or livestock. That is the more restrictive reading for the lender. The Act supports it; the first sentence of the regulation does not. It is not recorded as a reading.
- Evidence: probe P7. `denied(crc={evaluation_request_refused: True})`: `BRR-CRC-EVALUATION: not_satisfied`, result Non-Compliant. Probe P7b: the schema refuses a fact about the kind of collateral.
- Fix: add an issue entry (kind unclear). Add the fact "agricultural real estate secures the loan or is offered as security" to the schema and the specification. When it is recorded as false, the outcome is `review_required` until counsel decides between the regulation sentence and the Act. Then `rules.py`, tests, catalog field entry.

### BRR-F08 Small duties in the pinned text with no requirement, no issue entry and no out-of-scope line

- Severity / dimension / confidence: S2 / A / confirmed (the text is there and no line holds it); the "each borrower" item is a question.
- Regulation and what is missing:
  1. 12 CFR 617.7315: "including participation in state mediation programs". BRR-CRC-RECORD reads the request, the minutes and the disposition (`specs/regimes/brr.md:576`).
  2. 12 CFR 617.7200: "must notify each borrower". 12 CFR 617.7100(b): "required to provide only one set of disclosures to borrowers". BRR-RATE-REVIEW-NOTICE reads no recipient (`rules.py:297-315`; probe P21: two borrowers, `satisfied`). Which sentence governs a loan with two borrowers is a question for counsel.
  3. 12 CFR 617.7005: "Part 609 of this chapter addresses when a qualified lender may use E-commerce." Part 609 is not pinned and no line says so (`specs/regimes/brr.md:350-367`).
  4. 12 CFR 617.7310(e): "The CRC must make every reasonable effort to conduct reviews and render decisions in as expeditious a manner as possible." No rule and no line. The issue file has the like sentence of 617.7300 only.
  5. 12 CFR 617.7000 (Independent evaluator): "may not be an employee or agent of a qualified lender". 12 CFR 617.7310(d)(1): "approved by the qualified lender". `crc.evaluator_count` (`input.schema.json:160`) has no description, so the case cannot show that the three names are independent and approved.
- What is wrong: each is a silent gap by the rule of the brief. None changes an outcome today.
- Fix: `specs/regimes/issues/brr.md`: one entry for items 1 to 4 (kind gap, deferred, with the reason), and the "each borrower" question as kind unclear. `input.schema.json`: a description of `evaluator_count` ("independent evaluators approved by the lender on the list"). No code change.

### BRR-F09 `not_satisfied` where it is not recorded that the rule applies

- Severity / dimension / confidence: S3 / C / confirmed.
- Regulation: 12 CFR 617.7100(b) ("more than one borrower"), 617.7130(b) ("for adjustable rate loans"), 617.7300 ("If the qualified lender makes an adverse credit decision").
- Repository: `specs/regimes/brr.md:33` ("are `not_satisfied` where the rule applies to the loan"); `compliance_mcp/brr/rules.py:172-174`, `:231-234`, `:251-252`, `:438`, `:444`, `:455-456`.
- What is wrong: the specification gives the failure only where the rule applies. The code gives it also when the fact that decides this is not recorded. BRR-EIR-RECIPIENT does hold back a failure for an unrecorded borrower count in the other branch (`rules.py:196-197`), so the code is not consistent with itself. The compliance result does not change, because another rule already fails. The record shows findings that the facts do not support.
- Evidence: probe P8. `case(eir_disclosure={provided: False}, borrower_count=DROP, rate_can_change=DROP, stock_purchase_required=DROP)`: `BRR-EIR-RECIPIENT`, `BRR-EIR-STOCK-RISK` and `BRR-EIR-ADJUSTABLE` are `not_satisfied`. Probe P20. An approved loan with no requested amount and `decision_notice.sent: False`: `BRR-ADVERSE-DECISION: unable_to_determine` and the three BRR-ADVERSE content rules `not_satisfied`. Probe P18: an unrecorded rate type with one adjustment item false gives `BRR-EIR-ADJUSTABLE: not_satisfied` (here the specification says the same, `brr.md:229`).
- Fix: the specification is right at line 33; make line 229 and the three BRR-ADVERSE content requirements (lines 426-481) say the same ("when it is not recorded that the rule applies, the outcome is `unable_to_determine`"). Then `rules.py` and test rows for each of the six rules.

### BRR-F10 BRR-DECISION-RECIPIENT names a fact that the schema cannot carry

- Severity / dimension / confidence: S3 / C / confirmed.
- Regulation: 12 CFR 617.7300: "may send the original notice to the applicant designated to receive notices and may send copies to all other applicants".
- Repository: `specs/regimes/brr.md:409` ("The rule reads the primary applicants, the designated applicant, and who received the original and the copies"); `compliance_mcp/brr/pack/input.schema.json:135` (one list, "Who received the original or a copy"); `compliance_mcp/brr/rules.py:421-429`.
- What is wrong: no fact holds the designated applicant, and the code reads none. The outcomes do not need it.
- Fix: `specs/regimes/brr.md`: remove "the designated applicant" from the sentence, and say that the rule does not tell the original from a copy. No code change.

### BRR-F11 The catalog ties `closing_date` to BRR-EIR-TIMING only

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 617.7200: "no later than the time of loan closing".
- Repository: `compliance_common/templates/catalog/brr.yaml:264-268` (`rule: BRR-EIR-TIMING`); `compliance_mcp/brr/rules.py:313-314` (BRR-RATE-REVIEW-NOTICE also reports `closing_date` as missing).
- What is wrong: for a loan that is subject to the Truth in Lending Act, BRR-EIR-TIMING is not given. The missing closing date then belongs to no finding.
- Evidence: `probe3.py`. `case(subject_to_tila=True, closing_date=DROP)`: the examiner paragraph of BRR-RATE-REVIEW-NOTICE has no "missing:" part, and the loan officer item for `closing_date` has `rule_ids: []`.
- Fix: `brr.yaml`: give the `closing_date` field entry a rule pattern that matches both rules, or two entries if the catalog format permits. Check: a test that renders the examiner paragraph for this case and finds "the closing date".

### BRR-F12 Wording that differs from the words of the text

- Severity / dimension / confidence: S3 / D / confirmed (each item is a comparison of words).
- Items:
  1. "on the date" against "on or before the date" (12 CFR 617.7105(b)(1)). `rules.py:122` ("or on the date of the 617.7105(b)(1) event") and `brr.yaml:23` ("or on the date of a listed event"). The message also cites "617.7105(b)(1)" with no "12 CFR".
  2. "easy to read" against "easy to read and understand" (617.7120(a)). `specs/regimes/brr.md:142`, `input.schema.json:59`, `rules.py:207`, `brr.yaml:39`. The catalog also drops "conspicuous".
  3. Wrong party for the copy of part 614, subpart F. Text: "The CRC must provide ... a list" and "The qualified lender must provide ... a copy" (617.7310(d)(1)). `specs/regimes/brr.md:526` ("did the committee provide the required list and the copy"), `rules.py:485`, `brr.yaml:183`.
  4. `brr.yaml:127`: "The lender decides as quickly as possible and gives the applicant prompt written notice." The rule does not test how quickly the lender decides (the issue file says so). A finding then states a requirement that the evaluator did not test.
  5. "required stock" for "stock or participation certificates" (617.7130(a)(3) and (5)). `rules.py:215`, `:227`, `brr.yaml:47`, `:55`.
  6. "the collateral review" and "collateral evaluation review" for "the independent collateral evaluation review process" (617.7300(d)). `rules.py:454`, `brr.yaml:159`.
  7. "in advance" with no number for "15 days in advance" (617.7310(a)). `rules.py:480`, `brr.yaml:175`. The finding does not say the number of days that the record showed.
  8. `specs/regimes/brr.md:54`: "no rights under this subpart". The definitions are "For the purposes of this part" (617.7000).
  9. `rules.py:116`: the message cites "12 CFR 617.7000", a whole section. The authorities of the rule are "12 CFR 617.7000 (Loan)" and the two "(Qualified lender)" paragraphs. The prompt forbids a whole-section cite (`prompts/brr.md:70-71`).
  10. `brr.yaml:217`: the label "whether you farm, ranch or fish" for "producer or harvester of aquatic products" (617.7000, Loan). The `why` line has the right words.
  11. Four catalog `cite` lines repeat one citation: `brr.yaml:94` (617.7010(c) twice), `:166` (617.7305 twice), `:182` (617.7310(d)(1) twice), `:190` (617.7310(e) twice). The examiner paragraph prints them twice (`probe2.py`: "BRR-CRC-MEMBERS, 12 CFR 617.7305; 12 CFR 617.7305").
- Fix: `rules.py` messages and `brr.yaml` wording for items 1 to 7, 9 and 10; `specs/regimes/brr.md` for items 2, 3 and 8. For item 11, de-duplicate where the catalog is built or where the paragraph is rendered, and keep `trace_spec.py` green.

### BRR-F13 The `scope_note` does not give the real limits

- Severity / dimension / confidence: S3 / D / confirmed.
- Regulation: 12 CFR 617.7010(b) (loan sale waiver), 617.7200(a)-(c), 617.7310(b)-(c) and (d)(2)-(3), 617.7125(c).
- Repository: `compliance_mcp/brr/regime.yaml:5`: "This review does not decide distressed loan restructuring, the notices of loan servicing or the value of the effective interest rate."
- What is wrong: the evaluator also does not decide a waiver that relies on a loan sale, the rate review on request, the right to appear before the CRC, the copy of the collateral evaluations, the use of the independent evaluation by the CRC, the right of first refusal, or the policies of the institution. An examiner who reads the note takes the CRC review as complete.
- Fix: `regime.yaml` `scope_note` (and the "What You Must Not Do" lines of `prompts/brr.md:47-49` by the builder). If BRR-F05 and the issue "Other CRC duties" are fixed first, the note needs fewer items.

### BRR-F14 Test gaps

- Severity / dimension / confidence: S4 / E / confirmed (read of `tests/test_brr_evaluator.py`).
- No test expects an answer that the pinned text contradicts outright. Three rows rest on readings that are questions: `:238` (rate review notice on a Truth in Lending loan), `:198` (BRR-F06), `:381` (BRR-F07).
- Cases with no test:
  1. A waiver of the three rights with an SBA guarantee on a syndicated loan (BRR-F01).
  2. A recorded "no notice" with no decision, for the application and for the CRC (BRR-F02).
  3. A notice dated before the decision; a CRC decision dated before the meeting (BRR-F04).
  4. An approved loan that is recorded as not closed (`loan_closed: False`). Probe P9 gives `unable_to_determine` and asks for a closing date.
  5. The edge of the threshold window: 2009-12-21 against 2009-12-22 (probe P12 and P12b work as the pack says; the test uses 2009-01-01 only).
  6. An approved amount above the requested amount (probe P24: `does_not_apply`); a list of four evaluators (probe P23: `satisfied`); a notice that states more than 30 days (probe P17: `not_satisfied`).
  7. Coverage `unable_to_determine` with a recorded failure (probe P15: the result is Unable To Determine, not Non-Compliant). No test fixes this precedence.
  8. Two event dates for an existing borrower with one flag not recorded.

### BRR-F15 Notes

- Severity / dimension / confidence: S4 / C and D / confirmed.
- 1. `rules.py:92-96` with `:449-450`, `:478-479`, `:504-505`, `:520-521`: for an application date before the window, `missing_facts` gets `application_date` twice, once with the reason "needed by this rule and not recorded". The date is recorded (probe P12).
- 2. Probe P14: meeting on 2026-04-01, review date 2026-03-25, `applicant_informed: False`. The 15 days can no longer be given. The outcome is `unable_to_determine` until the meeting date passes (`rules.py:474`; the specification says the same at `brr.md:511`).
- 3. Probe P13: an existing borrower with closing 2026-03-05, a new note dated 2026-03-10 and a disclosure dated 2026-03-08 is `satisfied`. 617.7105(a) says "for each loan no later than the time of loan closing". Whether (a) also binds a new loan to an existing borrower is a question for counsel. It belongs in the issue "BRR-EIR-TIMING for an existing borrower with no recorded event".
- 4. The pack window gates the day counts and the number of evaluators at 2009-12-22. It does not gate the index items of 617.7130(b)(6), the paragraph that the 2009 amendment note belongs to. No effect on a review in 2024 or 2026.
- 5. `specs/regimes/brr.md:26` names the loan origination IDs AR-09, DL-18, N-04, N-05 and N-09. `docs/suite.md:21` says "none recorded", because no requirement has a `los` field.
- 6. `sample_loan.json` `brr_case`: the result is Covered, Review Required, Potential Issue (probe P1), from a decision notice dated two days after the decision. This follows the issue "BRR-DECISION-NOTICE period for prompt notice".
- 7. The `trace_spec.py` command needs `PYTHONPATH=tests`.

## Known issues review

| Heading | Class | Sentence |
| --- | --- | --- |
| Section 617.7135 is not pinned | 2 | The fetched text has notices of a rate change, a one-time notice after April 1, 2010 and a notice of a stock increase during the term; all come after closing, so one "Out of scope" line answers the open question. |
| Section 617.7015 is not pinned | 3 | Pin it now: (c)(1)(ii) and (c)(2) give the conditions that turn `review_required` into a decided outcome, and BRR-F05 lists two more origination items. |
| Section 4.14A(a)(6) of the Act is not pinned | 1 | Which lenders the Act binds is a question for counsel; the recorded fact is the right design. |
| BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act | 2 | Subpart C is 617.7200 alone (fetched), so by the words of 617.7100(a) the notice is a subpart C disclosure "for all loans not subject to the Truth in Lending Act", while 12 U.S.C. 2199(b) (fetched) gives the review on request with no such limit; counsel decides, and until then `review_required` fits a Truth in Lending loan better than the `not_satisfied` of probe P11. |
| BRR-DECISION-NOTICE period for prompt notice | 1 | The number of days is a policy of the institution; note that each file with a notice one day after the decision is a Potential Issue, also the sample loan. |
| BRR-ADVERSE-DECISION incomplete applications and other terms | 1 | The reading of "complete" and of other terms is for counsel. |
| BRR-CRC review request after the 30-day period | 1 | The text does not say what the lender does with a late or oral request. |
| Rate review and explanation on request | 2 | The pinned text makes the duty depend on a request of the borrower; add it to "Out of scope" as a line and to the `scope_note`. |
| Other CRC duties | 3 | The Scope promises "the CRC duties that a loan file can show"; the right to appear (617.7310(b)), the copy of each evaluation the lender used ((c)) and the use of the independent evaluation ((d)(3)) are lender duties that a file can show, so add them or narrow the Scope sentence. |
| Effective interest rate policies | 1 | A duty of the institution; it stays out of a loan file review. |
| Paper notices for a primary residence | 2 | The "Out of scope" line 43 already holds these notices; the entry can close. |
| BRR-EIR-TIMING for an existing borrower with no recorded event | 3 | The code decides what the specification does not say; write the reading into BRR-EIR-TIMING and add the question of BRR-F15 item 3. |
| A disclosure or notice recorded as not provided, with other facts | 3 | Write the rule into the specification, and decide the approved loan that is recorded as not closed: probe P9 gives `unable_to_determine` and asks closing staff for a closing date that does not exist. |
| BRR-WAIVER-PERMITTED when two paths are open | 3 | One sentence in the specification on which outcome wins; the code is reasonable. |
| BRR-CRC-DECISION with a notice dated before the decision | 3 | Make it a general rule of the specification and apply it to the cases of BRR-F04. |
| BRR-CRC-RECORD when no decision date is recorded | 3 | Write the code's rule for "a meeting occurred" and "no decision exists" into the specification. |
| BRR day counts have no pinned effective date | 2 | The day counts are in 617.7300 and 617.7310, which carry the part's source note of Mar. 9, 2004 (fetched); Dec. 22, 2009 belongs to 617.7130, so the window starts later than the text needs and gives no false pass; the effective date of the 2004 rule is not verified against text. |
| Distressed loan rights | 2 | The "Out of scope" lines 42-43 hold it; the entry can close. |

## Narrative facts

1. Rule messages. 25 of 25 rules use one fixed sentence that restates the rule for `satisfied`, `not_satisfied`, `unable_to_determine` and `review_required`. 0 of 25 vary with the facts: `rules.py` has no formatted message and no rule result carries a value or a threshold. 15 rules have a second fixed sentence for `does_not_apply` (10 different sentences). BRR-COVERAGE, BRR-EIR-COVERAGE and BRR-ADVERSE-DECISION use the rule sentence also for `does_not_apply`, so the trace reads "Borrower rights apply to a loan of a qualified lender" beside the outcome `does_not_apply`. In the examiner paragraph the "Condition" repeats the "Requirement" (`probe2.py`). Example: the sample failing case informs the applicant 4 days before the meeting; the paragraph says "The applicant is informed of the committee meeting in advance" and gives no number.
2. Longest `cite` lists: BRR-EIR-ADJUSTABLE (4), BRR-EIR-CALCULATION (4), BRR-WAIVER-PERMITTED (4, one repeated). Next: BRR-EIR-TIMING, BRR-COVERAGE and BRR-CRC-EVALUATION (3 each, one repeated in the last).
3. Long `requirement` sentences: none. The longest is 115 characters (BRR-EIR-CALCULATION); the longest in words is 20 (BRR-EIR-TIMING and BRR-RATE-REVIEW-NOTICE). Each is one sentence.

## Proposed plan steps

1. Specification revision 4, waiver form. Findings: BRR-F01. Files: `specs/regimes/brr.md`, `compliance_mcp/brr/pack/authorities.yaml` (export). Check: `scripts/check_regime_spec.py brr`.
2. Specification, decisions and conflicts. Findings: BRR-F02, BRR-F04, BRR-F09, BRR-F10; issues "A disclosure or notice recorded as not provided, with other facts", "BRR-CRC-DECISION with a notice dated before the decision", "BRR-WAIVER-PERMITTED when two paths are open", "BRR-CRC-RECORD when no decision date is recorded", "BRR-EIR-TIMING for an existing borrower with no recorded event". Files: `specs/regimes/brr.md`, `specs/regimes/issues/brr.md`. Check: `scripts/check_regime_spec.py brr`.
3. Pin 12 CFR 617.7015, 617.7135 and a source for the subparts of part 617. Findings: BRR-F03, BRR-F05; issues "Section 617.7015 is not pinned", "Section 617.7135 is not pinned". Files: `compliance_mcp/brr/pack/sources/`, `pack/manifest.yaml`, `builders/sources.yaml`. Check: `scripts/check_regime_spec.py brr` (hashes).
4. Specification, rate review notice form. Findings: BRR-F03. Files: `specs/regimes/brr.md`, `authorities.yaml` (export). Check: `scripts/check_regime_spec.py brr`.
5. Specification, loan sale waiver and secondary market designation. Findings: BRR-F05. Files: `specs/regimes/brr.md`, `specs/regimes/issues/brr.md`, `authorities.yaml`. Check: `scripts/check_regime_spec.py brr`.
6. Issue file and "Out of scope" lines. Findings: BRR-F06, BRR-F07, BRR-F08, BRR-F15 item 3; issues "Rate review and explanation on request", "Paper notices for a primary residence", "Distressed loan rights", "BRR day counts have no pinned effective date", "Other CRC duties" (Scope sentence). Files: `specs/regimes/brr.md`, `specs/regimes/issues/brr.md`, `specs/regimes/README.md` (count). Check: `scripts/check_regime_spec.py brr`, `scripts/check_context.py`.
7. Evaluator and tests, waiver form. Findings: BRR-F01. Files: `compliance_mcp/brr/rules.py`, `tests/test_brr_evaluator.py`. Check: `test_waiver_form` with the SBA plus syndication rows; `PYTHONPATH=tests scripts/trace_spec.py brr`.
8. Evaluator and tests, decision before notice and conflicts. Findings: BRR-F02, BRR-F04, BRR-F09, BRR-F15 item 1. Files: `rules.py`, `tests/test_brr_evaluator.py`. Check: new rows in `test_decision_notice`, `test_crc_decision`, `test_crc_evaluation`, `test_closed_with_no_disclosure`, and a new `test_pending_application_has_no_failure`.
9. Schema, evaluator and tests, rate review notice form. Findings: BRR-F03. Files: `pack/input.schema.json`, `rules.py`, `tests/test_brr_evaluator.py`, `tests/fixtures/regimes/brr.json`, `sample_loan.json` if a fact is needed. Check: `test_rate_review_notice`; `trace_spec.py brr`.
10. Schema, evaluator and tests, loan sale waiver, secondary market, stock risk and collateral kind. Findings: BRR-F05, BRR-F06, BRR-F07, BRR-F08 item 5. Files: `pack/input.schema.json`, `rules.py`, `tests/test_brr_evaluator.py`. Check: `test_waiver_permitted`, `test_eir_stock_risk`, `test_crc_evaluation`; `trace_spec.py brr`.
11. Tests only, boundaries. Findings: BRR-F14 items 4 to 8. Files: `tests/test_brr_evaluator.py`. Check: `PYTHONPATH=tests .venv/bin/python -m unittest tests.test_brr_evaluator`.
12. Rule messages. Findings: BRR-F12 items 1 to 7 and 9. Files: `rules.py`. Check: the unit tests and `trace_spec.py brr`.
13. Catalog. Findings: BRR-F11, BRR-F12 (catalog items and item 11), new field entries of steps 9 and 10. Files: `compliance_common/templates/catalog/brr.yaml` (and the render code if the repeat is removed there). Check: `trace_spec.py brr`; a test that the BRR-RATE-REVIEW-NOTICE paragraph names the closing date.
14. Scope note and prompt. Findings: BRR-F13. Files: `compliance_mcp/brr/regime.yaml`, `prompts/brr.md` by `python3 -m builders.build body --domain brr`. Check: `python3 -m builders.build verify-prompts`.
15. Documents. Findings: BRR-F15 item 5. Files: `docs/suite.md`, `docs/traceability.md` (`scripts/trace_spec.py --matrix`), `specs/regimes/brr.md` (`los` fields or remove line 26). Check: `scripts/check_context.py`.
