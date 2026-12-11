---
gist: "Read me when: you run or review the plan that brings the regime `brr` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `brr`

Farm Credit borrower rights at origination (12 CFR part 617). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/brr.md](../regaudit/reference/audits/brr.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/brr.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 4, S2 4, S3 5, S4 2.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records each new question, gap and reading | BRR-F03, BRR-F05, BRR-F06, BRR-F07, BRR-F08, BRR-F15 | Sonnet |
| `s02-waiver` | The counsel statement is required only for a paragraph (c) waiver, and the loan sale path is decided | BRR-F01, BRR-F05, issue "BRR-WAIVER-PERMITTED when two paths are open", issue "Section 617.7015 is not pinned" | Sonnet |
| `s03-decisions-and-conflicts` | A notice duty starts with a decision, and facts in conflict are not a pass | BRR-F02, BRR-F04, BRR-F09, BRR-F10, issue "A disclosure or notice recorded as not provided, with other facts", issue "BRR-CRC-DECISION with a notice dated before the decision", issue "BRR-CRC-RECORD when no decision date is recorded" | Sonnet |
| `s04-rate-review` | The rate review notice needs the written form, and a Truth in Lending loan is for review | BRR-F03 | Sonnet |
| `s05-readings` | Three readings for counsel get a safe outcome | BRR-F06, BRR-F07, BRR-F15, issue "BRR-EIR-TIMING for an existing borrower with no recorded event" | Sonnet |
| `s06-scope-and-wording` | Scope, "Out of scope" and the wording follow the text | BRR-F12, BRR-F13, BRR-F15, issue "Other CRC duties" | Sonnet |
| `e01-waiver-form` | A paragraph (b) waiver needs no counsel statement | BRR-F01 | Sonnet |
| `e02-decision-start` | A recorded "no notice" fails only after a decision | BRR-F02, BRR-F09, issue "A disclosure or notice recorded as not provided, with other facts" | Sonnet |
| `e03-conflicts` | Facts in conflict give unable_to_determine | BRR-F04, issue "BRR-CRC-DECISION with a notice dated before the decision" | Sonnet |
| `e04-rate-review` | The rate review notice reads its written form | BRR-F03 | Sonnet |
| `e05-loan-sale` | The loan sale waiver and the secondary market designation are decided | BRR-F05, issue "Section 617.7015 is not pinned" | Sonnet |
| `e06-readings` | The stock risk and the collateral evaluation follow the readings for counsel | BRR-F06, BRR-F07, BRR-F08 | Sonnet |
| `e07-boundary-tests` | The boundary cases of the audit have tests | BRR-F14, BRR-F15 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | BRR-F12 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | BRR-F11, BRR-F12, BRR-F13 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | BRR-F05, BRR-F13 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 617.7015: loan sale waiver conditions, the ban on a loan conditioned on the waiver, and the secondary market designation (BRR-F05)
- 12 CFR 617.7135: the "Out of scope" line that answers the issue "Section 617.7135 is not pinned" (known issues review, class 2)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does 12 CFR 617.7120(a) (in writing, clear and conspicuous, a form the borrower may keep) bind the rate review notice of 12 CFR 617.7200 (BRR-F03)? The pinned files do not show which sections are in subpart C.** Default of this plan: Yes. BRR-RATE-REVIEW-NOTICE reads the form facts that BRR-EIR-FORM reads for 617.7120(a). A fact that is not recorded gives `unable_to_determine`. The issue file records the reading for counsel. Effect: With the answer "no" the steps spec `rate-review` and evaluator `rate-review` keep only the Truth in Lending part, and the issue entry records the question.
2. **Is the rate review notice due on a loan that is subject to the Truth in Lending Act (issue "BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act", probe P11)?** Default of this plan: Counsel decides. Until then BRR-RATE-REVIEW-NOTICE gives `review_required` on such a loan in place of `not_satisfied`, as the known issues review of the audit says. Effect: With the answer "yes, always due" the outcome stays `not_satisfied`, and the steps spec `rate-review` and evaluator `rate-review` keep only the form facts.
3. **Does the regime take on the loan sale conditions, the ban on a loan conditioned on the waiver, and the secondary market designation of 12 CFR 617.7015 (BRR-F05)?** Default of this plan: Yes. Pin 617.7015. BRR-WAIVER-PERMITTED decides the loan sale path, and a loan designated for secondary market sale gets no CRC rules. Counsel confirms the list of rules that the designation removes. Effect: With the answer "no" the source 617.7015 and the step evaluator `loan-sale` are removed, and spec `waiver` does BRR-F01 only. The issue entry lists the three items.
4. **Does BRR-EIR-STOCK-RISK apply when this loan requires no new purchase of stock (BRR-F06)?** Default of this plan: Counsel decides. Until then an absent statement on a loan with no new purchase gives `review_required` in place of `does_not_apply`. Effect: With the answer "no" the steps spec `readings` and evaluator `readings` keep `does_not_apply`, and the issue entry records the answer.
5. **Is the right to an independent collateral evaluation limited to agricultural real estate (12 CFR 617.7310(d)) or does it cover any interest in property, as the Act says (BRR-F07)?** Default of this plan: Counsel decides. Add the fact "agricultural real estate secures the loan or is offered as security". When it is recorded as false, a refused request gives `review_required`. Effect: With the answer "any interest" the new fact is not added, the present outcome stays, and the steps spec `readings` and evaluator `readings` do BRR-F06 only.
6. **Does the CRC review cover the right to appear (617.7310(b)), the copy of each evaluation the lender used (617.7310(c)) and the use of the independent evaluation (617.7310(d)(3)) (issue "Other CRC duties")?** Default of this plan: Not in this plan. The Scope sentence is narrowed to the CRC duties that the rules test, and the three duties go to "Out of scope" and the `scope_note`, as the audit proposes. Effect: With the answer "yes" a spec step and an evaluator step for the three duties are added after spec `scope-and-wording` and evaluator `readings`.
7. **Which sentence governs the rate review notice for a loan with two borrowers, "each borrower" (617.7200) or "only one set of disclosures" (617.7100(b)) (BRR-F08 item 2)?** Default of this plan: Not in this plan. The issue file records the question as kind unclear. The rule reads no recipient. Effect: With the answer "each borrower" a spec step and an evaluator step add a recipient fact to BRR-RATE-REVIEW-NOTICE.
8. **Does 12 CFR 617.7105(a) (closing as the last day for each loan) also bind a new loan to an existing borrower (BRR-F15 item 3)?** Default of this plan: Not in this plan. The issue entry "BRR-EIR-TIMING for an existing borrower with no recorded event" records the question and probe P13. The code stays. Effect: With the answer "yes" the step evaluator `readings` also gives `not_satisfied` for a disclosure after closing.

## Findings with no step

- BRR-F12: Item 11 only. When `trace_spec.py` needs a repeated `cite` because the specification has two authorities with one citation, the parent plan removes the repeat where the shared code builds the catalog or renders the examiner paragraph.
- BRR-F15: Items 5 to 7 only. The parent plan corrects `docs/suite.md` and `docs/traceability.md` for the loan origination IDs (item 5), checks the `brr_case` of `sample_loan.json` (item 6), and keeps `PYTHONPATH=tests` in the trace command of the audit brief (item 7).

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.