---
gist: "Read me when: you run or review the plan that brings the regime `llim` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `llim`

Lending and leasing limit of a direct lender association (12 CFR 614.4353). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/archive/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/llim.md](../regaudit/reference/audits/llim.md) of plan `regaudit`.

`plans/archive/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/archive/regaudit/reference/regimes/llim.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 7, S2 3, S3 5, S4 3.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the decisions of the plan, the open questions and the answers of the audit in the issue file | LLIM-F02, LLIM-F07, LLIM-F08, LLIM-F09, LLIM-F10, LLIM-F11, LLIM-F14 | Sonnet |
| `s02-file-total` | The specification gives the method of the total and uses a file total that conflicts | LLIM-F01, LLIM-F03, issue "LLIM-TOTAL-INCLUSIONS", issue "Purchase with no purchased interest" | Sonnet |
| `s03-coverage-and-plan` | A recorded violation needs its plan for each transaction, and a plan dated before the identification is not known | LLIM-F02, LLIM-F18, issue "LLIM-COVERAGE" | Sonnet |
| `s04-permission-rules` | A failed permission is not a violation by itself, and the merger and abundance of caution permissions have their full conditions | LLIM-F04, LLIM-F07, LLIM-F09, issue "Failed exception or exclusion claim", issue "More than one exclusion claim on one loan" | Sonnet |
| `s05-transition` | An advance on a commitment made before 1 July 2012 has the transition rule of 614.4361(b) | LLIM-F08 | Sonnet |
| `s06-authorities-terms` | The requirements cite the sentences they rest on, and the defined terms and the real limits of the review are stated | LLIM-F10, LLIM-F11, LLIM-F12, LLIM-F13, LLIM-F14 | Sonnet |
| `e01-file-total` | The evaluator uses the file total and gives no shortfall against an unknown exclusion | LLIM-F01, LLIM-F03, issue "LLIM-TOTAL-INCLUSIONS", issue "Purchase with no purchased interest" | Sonnet |
| `e02-related-amounts` | An unrecorded list of related loans or liability amount blocks the limit and the designation | LLIM-F05, LLIM-F06 | Sonnet |
| `e03-coverage-and-plan` | The coverage gate keeps the violation plan, and the plan dates are checked | LLIM-F02, LLIM-F18, issue "LLIM-COVERAGE" | Sonnet |
| `e04-permission-rules` | A failed permission rule alone gives Potential Issue, and overlapping exclusion claims are not counted against the file | LLIM-F04, issue "Failed exception or exclusion claim", issue "More than one exclusion claim on one loan" | Sonnet |
| `e05-new-facts` | The schema holds the merger end date and the kind of liability, and each defined term has its definition | LLIM-F07, LLIM-F09, LLIM-F10, LLIM-F13 | Sonnet |
| `e06-transition` | The evaluator gives LLIM-TRANSITION-COMMITMENT, and a permitted advance on an old commitment is not Non-Compliant | LLIM-F08 | Sonnet |
| `e07-missing-reasons` | A recorded fact is never reported as missing, and the pack values have the right label and start date | LLIM-F15, LLIM-F16 | Sonnet |
| `e08-boundary-tests` | Each boundary and rule of the specification that the report lists has a test | LLIM-F17 | Sonnet |
| `m01-messages` | The rule messages state the figures of the case | LLIM-F04, LLIM-F08, LLIM-F16 | Sonnet |
| `c01-catalog` | The catalog entries carry the definitions and the scope note states the real limits | LLIM-F08, LLIM-F10, LLIM-F11, LLIM-F12, LLIM-F13, LLIM-F14 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | LLIM-F02, LLIM-F08, LLIM-F09, LLIM-F14 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 614.4361: the transition section that 614.4360(a) names; the authority of the new rule LLIM-TRANSITION-COMMITMENT (paragraph (b)) and of the term that an old loan stays in the total of a new loan (paragraph (a)) (LLIM-F08, LLIM-F14)
- 12 CFR 614.4362: the board policy on concentration risk, named in the Out of scope section and the issue "Institution limits" (LLIM-F14)
- 12 CFR 614.4345: the guaranty agreements that 614.4358(b)(2) names; the answer of the issue "Guaranty agreements"
- 77 FR 39387 (2012-07-03), notice of the effective date of the final rule 76 FR 29992: the DATES line gives 2012-07-01 as the effective date of the amendment that set the 15 percent limit: the date of LLIM-TRANSITION-COMMITMENT and the start of the pack values (LLIM-F08, LLIM-F16)
- 76 FR 29992 (2011-05-24), final rule, lending and leasing limits and risk management: the preamble at 29994 says that existing loans are grandfathered under the transition provisions unless changed terms make a new loan; the amendment of 614.4353 from 25 to 15 percent is at 29997 (LLIM-F08)
- 75 FR 50936 (2010-08-18), proposed rule, lending and leasing limits and risk management: part III.H of the preamble says how the FCA reads 614.4361: it covers loans and commitments made before the effective date of the subpart or of the amendments, during the existing contract terms, if they complied with the limit when made (LLIM-F08)

## Decisions

Each question of the audit has an answer, and the plan builds it. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources (`plans/archive/regaudit/reference/owner-decisions.md`). An answer of that kind has a basis and a confidence. No lawyer reviewed an answer: the issue file records each one for counsel to confirm.

1. **Does the review give LLIM-VIOLATION-PLAN for a recorded violation when the present transaction makes no loan (LLIM-F02)?** Answer: Yes. 12 CFR 614.4360(c) has the duty for all violations. LLIM-COVERAGE stops the other rules only for a lender that is not a direct lender association and for an excluded borrower. The preamble of the final rule of the subpart supports this reading. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf - final rule 58 FR 40311 (1993-07-28, PDF only), preamble at 40317: the board uses the plan 'to monitor both the level of loans in excess of the lending limit and the length of time such loans remain on its books'. Confidence: high. Note: Counsel confirms that the review of a transaction that makes no loan reports the plan duty for a violation that the file records.
2. **Must the period of an extension or renewal after a merger end not later than 1 year after the merger or acquisition (LLIM-F07)?** Answer: Yes, as 12 CFR 614.4360(b)(3) reads. LLIM-MERGER-ADVANCE reads a new fact, the end date of the extension or renewal. The preamble of the final rule of the subpart says the same: the new maturity is within the year, and after the year the excess is a violation. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf - final rule 58 FR 40311 (1993-07-28, PDF only), preamble at 40317: the institution can 'renew or extend the maturity of a loan for a period of not more than 1 year from the date of the merger'. (2) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf - the same page, on the end of the 1-year waiver: 'any remaining balances and undisbursed commitments in excess of the applicable lending limit will be considered lending limit violations'. Confidence: high. Note: Counsel confirms which year is "the prior calendar year" and that the cap is for all advances of the period; the issue "Extension after a merger" keeps these two questions.
3. **Is the abundance of caution exception only for a guarantee, as 614.4359(a)(1)(ii) says, or for each liability, as Table 1 says (LLIM-F09)?** Answer: Only for a guarantee. The rule is `satisfied` only when the case records that the liability is a guarantee, and `unable_to_determine` when the kind of liability is not recorded. The preamble of the final rule of the subpart speaks of guarantees only. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf - final rule 58 FR 40311 (1993-07-28, PDF only), preamble at 40314: 'guarantees are presumed to be taken in support of the credit decision and not out of an abundance of caution'. (2) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf - the same page: with no documentation, 'the portion of the loan that is guaranteed must be combined with the borrower's other debt for lending limit purposes'. Confidence: high. Note: Counsel confirms that Table 1 of 614.4359(c) does not widen the exception to a liability that is not a guarantee.
4. **Does the evaluator apply the transition exception of 12 CFR 614.4361(b) to an advance on a commitment made before the effective date of the subpart, and which effective date applies (LLIM-F08)?** Answer: Yes, and the date is 2012-07-01, the start of the 15 percent limit; this reverses the owner decision of 2026-12-10 in the issue "Grandfathered loans". A new permission rule LLIM-TRANSITION-COMMITMENT tests a recorded commitment made before that date; when it is `satisfied` and the total is over the limit, LLIM-LIMIT is `review_required`. With no recorded commitment date the outcome stays `not_satisfied`, and an old loan stays in the total of a new loan. Decided by the plan author for the owner (2026-12-11). Basis: (1) https://www.govinfo.gov/content/pkg/FR-2010-08-18/html/2010-20367.htm - proposed rule 75 FR 50936, part III.H, on how the FCA reads 614.4361: 'nonconforming loans (including commitments) made or attributed to a borrower prior to the effective date of existing subpart J, or the amendments proposed herein'; the condition is 'provided such loans complied with the regulatory lending limit when made'. (2) https://www.govinfo.gov/content/pkg/FR-2011-05-24/html/2011-12771.htm - final rule 76 FR 29992 at 29994 (25 to 15 percent; 614.4361 not amended): 'all existing loans are grandfathered under the transition provisions of this regulation', unless changed terms make a new loan. (3) https://www.govinfo.gov/content/pkg/FR-2012-07-03/html/2012-16318.htm - notice 77 FR 39387: 'the regulation amending 12 CFR part 614 published on May 24, 2011 (76 FR 29992) is effective July 1, 2012'. (4) https://www.govinfo.gov/content/pkg/FR-1993-07-28/pdf/FR-1993-07-28.pdf - final rule 58 FR 40311 (PDF only), effective January 1, 1994; at 40320: 'loans or commitments which exceed the lending limits because of a regulatory change in the lending limits will be grandfathered until the current contract expires'. Confidence: medium. Note: Counsel confirms the reading of the second sentence of 614.4361(b) (no plan under 614.4360(c) for an advance within a transition commitment) and that compliance with the limit when the commitment was made is a condition.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.