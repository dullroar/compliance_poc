---
gist: "Read me when: you run or review the plan that brings the regime `elig` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `elig`

Eligibility of the borrower and scope of financing (12 CFR 613.3000 to 613.3030). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/elig.md](../regaudit/reference/audits/elig.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/elig.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 6, S2 2, S3 11, S4 4.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions in the issue file | ELIG-F02, ELIG-F04, ELIG-F06, ELIG-F07, ELIG-F14, ELIG-F15, ELIG-F19, ELIG-F23 | Sonnet |
| `s02-coverage` | ELIG-COVERAGE separates the lenders of title III, and the defined terms of part 619 are quoted | ELIG-F06, ELIG-F08, ELIG-F20, ELIG-F23, issue "ELIG-COVERAGE and a similar-entity participation under title III", issue "Meaning of agricultural and aquatic terms" | Sonnet |
| `s03-pm-file-duties` | The three processing and marketing file rules keep each duty of 613.3010(d) | ELIG-F01, ELIG-F02, ELIG-F03, ELIG-F13, ELIG-F21, issue "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown", issue "A loan that did not close" | Sonnet |
| `s04-financed-purpose` | The rules read what the loan and the other credit finance | ELIG-F04, ELIG-F07, ELIG-F16, ELIG-F19, ELIG-F23, issue "ELIG-NONFARM-PURPOSE and the preferred part-time farmer" | Sonnet |
| `s05-rural-home` | ELIG-RURAL-PRICE gives no failure for an unrecorded fact, and the rural home rules cite (a)(2) | ELIG-F05, ELIG-F14 | Sonnet |
| `e01-coverage` | Title III removes the regime only for the lenders that lend under it | ELIG-F06, ELIG-F20, issue "ELIG-COVERAGE and a similar-entity participation under title III" | Sonnet |
| `e02-pm-integration` | ELIG-PM-INTEGRATION applies when path 5 is the only path that the facts meet | ELIG-F01 | Sonnet |
| `e03-pm-file-duties` | The documentation rules apply to each legal entity and wait for the loan to be made | ELIG-F02, ELIG-F03, ELIG-F10, issue "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown", issue "A loan that did not close" | Sonnet |
| `e04-other-credit` | A preferred part-time farmer passes only for a mortgage or family needs | ELIG-F04, ELIG-F19, issue "ELIG-NONFARM-PURPOSE and the preferred part-time farmer" | Sonnet |
| `e05-pm-basis` | A loan that finances a processing or marketing operation meets 613.3010(a) on each basis | ELIG-F07 | Sonnet |
| `e06-rural-price` | ELIG-RURAL-PRICE gives Unable To Determine when the determination is not recorded | ELIG-F05, ELIG-F14 | Sonnet |
| `e07-remaining-tests` | The pack labels are right and each boundary of the audit has a test | ELIG-F08, ELIG-F12, ELIG-F18, ELIG-F21, ELIG-F22 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | ELIG-F09, ELIG-F11, ELIG-F13, ELIG-F14, ELIG-F15, ELIG-F23 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | ELIG-F08, ELIG-F09, ELIG-F10, ELIG-F11, ELIG-F12, ELIG-F13, ELIG-F14, ELIG-F15, ELIG-F16, ELIG-F17, ELIG-F19, ELIG-F23 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | ELIG-F17, ELIG-F23 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 619.9025: definition of agricultural land for ELIG-FARMER (ELIG-F08)
- 12 CFR 619.9050: definition of associations, a lender term of ELIG-COVERAGE (ELIG-F08)
- 12 CFR 619.9060: definition of a bank for cooperatives, for title III in ELIG-COVERAGE (ELIG-F06, ELIG-F08)
- 12 CFR 619.9140: definition of Farm Credit bank(s), a lender term of ELIG-COVERAGE (ELIG-F08)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does the regime apply the "only if" of 12 CFR 613.3010(a) to a loan that finances a processing or marketing operation when the lender records another basis, such as `farmer` (ELIG-F07)?** Default of this plan: Yes. A new requirement ELIG-PM-BASIS reads a new fact. It gives `unable_to_determine` when the fact is not recorded. The guard covers processing and marketing only; the same guard for a farm-related service business (613.3020(b)) is an issue entry for the owner. Effect: With the answer "no" the evaluator step `pm-basis` is removed, the spec step `financed-purpose` drops ELIG-PM-BASIS, and the spec step `issues` writes an issue entry and an "Out of scope" line instead.
2. **Do ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT apply to each legal entity with a loan under 613.3010, also on path 1 (ELIG-F02)?** Default of this plan: Yes. The text of 613.3010(d) says "legal entities" with no limit by path. The two rules give `does_not_apply` only for an individual. The issue file records the reading for counsel. Effect: With the answer "path 1 removes the duty" the spec step `pm-file-duties` and the evaluator step `pm-file-duties` keep the path condition and only state what a recorded path 1 that the facts do not meet gives.
3. **Does a recorded title III remove the regime for an association or a Farm Credit Bank (ELIG-F06)?** Default of this plan: No. Title III gives `does_not_apply` only for a bank for cooperatives or an agricultural credit bank. With another lender the record is in conflict: `unable_to_determine`, and the other rules run. The issue file records the question for counsel, because the report states from knowledge which banks lend under title III. Effect: With the answer "yes" the spec step `coverage` and the evaluator step `coverage` keep only ELIG-F20 and the issue of the similar-entity participation under title III.
4. **Does the preferred position of a part-time farmer cover only mortgages, other agricultural purposes and family needs, and does ELIG-NONFARM-PURPOSE then give `review_required` for such credit (ELIG-F04, issue "ELIG-NONFARM-PURPOSE and the preferred part-time farmer")?** Default of this plan: Yes. A new fact records the kinds of the other credit. The issue file records the reading for counsel. Effect: With the answer "no" the evaluator step `other-credit` is removed and the spec step `financed-purpose` drops the kinds of the other credit.
5. **Is a rural homeowner an individual who "resides" in a rural area, or also one who "will reside" there (ELIG-F14 item 1)?** Default of this plan: Use the word of the text, "resides", in the specification, the schema description and the catalog. The issue file records "will reside" as a reading for counsel. Effect: With the answer "will reside" the steps keep the present words and the issue entry records the answer.
6. **Is an aquatic purpose an "agricultural" purpose for ELIG-TOTAL-AGRICULTURAL and ELIG-NONFARM-PURPOSE (ELIG-F19)?** Default of this plan: Until counsel answers, the schema description and the catalog label say "a need that is not agricultural and not aquatic". The issue file records the question. Effect: With the answer "no" the spec step `financed-purpose`, the evaluator step `other-credit` and the catalog step keep the present words.
7. **Does 12 CFR 613.3005 state a condition ("as long as the total credit results in being primarily an agricultural loan") or only an objective (ELIG-F23)?** Default of this plan: A condition, as today. The spec step `financed-purpose` states the reading, and the issue file records it for counsel. Effect: With the answer "an objective only" ELIG-TOTAL-AGRICULTURAL gives `review_required` in place of `not_satisfied`; a new evaluator step does it.
8. **May the catalog name "section 1.7(a) of the Act" for ELIG-SERVICE-LIMIT, as the quoted 12 CFR 613.3020(c) does (ELIG-F15)?** Default of this plan: Yes in the catalog `requirement` and `why`, because the words are in the quoted authority. The message names no citation (part F1). If the citation guard rejects the words, use "a lender that 12 CFR 613.3020(c) limits" and record the question in the issue file. Effect: With the answer "guard exception" or "pin the statute" the parent plan changes the guard or pins 12 U.S.C. 2015; the catalog step uses the words of the text.

## Findings with no step

- ELIG-F07: Only the `elig_case` of `sample_loan.json` (a shared file): the closing steps of plan `regaudit` add the new fact of ELIG-PM-BASIS to it so that the sample case stays Compliant. The steps of this plan do the rest of the finding.
- ELIG-F08: Only `builders/sources.yaml` (a shared file): the operator step of plan `regaudit` that pins the four part 619 sections also adds them to the `elig` entry there. The steps of this plan do the rest of the finding.
- ELIG-F23: Only `docs/suite.md:24` (a shared file): it says "none recorded" for `elig`; the parent plan writes AR-10 and AR-11 there after the spec step `coverage` adds the `los` fields. The steps of this plan do the other items.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.