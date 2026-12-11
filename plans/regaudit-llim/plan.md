---
gist: "Read me when: you run or review the plan that brings the regime `llim` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `llim`

Lending and leasing limit of a direct lender association (12 CFR 614.4353). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/llim.md](../regaudit/reference/audits/llim.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/llim.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 7, S2 3, S3 5, S4 3.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions and the answers of the audit in the issue file | LLIM-F02, LLIM-F07, LLIM-F08, LLIM-F09, LLIM-F10, LLIM-F11, LLIM-F14 | Sonnet |
| `s02-file-total` | The specification gives the method of the total and uses a file total that conflicts | LLIM-F01, LLIM-F03, issue "LLIM-TOTAL-INCLUSIONS", issue "Purchase with no purchased interest" | Sonnet |
| `s03-coverage-and-plan` | A recorded violation needs its plan for each transaction, and a plan dated before the identification is not known | LLIM-F02, LLIM-F18, issue "LLIM-COVERAGE" | Sonnet |
| `s04-permission-rules` | A failed permission is not a violation by itself, and the merger and abundance of caution permissions have their full conditions | LLIM-F04, LLIM-F07, LLIM-F09, issue "Failed exception or exclusion claim", issue "More than one exclusion claim on one loan" | Sonnet |
| `s05-authorities-terms` | The requirements cite the sentences they rest on, and the defined terms and the real limits of the review are stated | LLIM-F10, LLIM-F11, LLIM-F12, LLIM-F13, LLIM-F14 | Sonnet |
| `e01-file-total` | The evaluator uses the file total and gives no shortfall against an unknown exclusion | LLIM-F01, LLIM-F03, issue "LLIM-TOTAL-INCLUSIONS", issue "Purchase with no purchased interest" | Sonnet |
| `e02-related-amounts` | An unrecorded list of related loans or liability amount blocks the limit and the designation | LLIM-F05, LLIM-F06 | Sonnet |
| `e03-coverage-and-plan` | The coverage gate keeps the violation plan, and the plan dates are checked | LLIM-F02, LLIM-F18, issue "LLIM-COVERAGE" | Sonnet |
| `e04-permission-rules` | A failed permission rule alone gives Potential Issue, and overlapping exclusion claims are not counted against the file | LLIM-F04, issue "Failed exception or exclusion claim", issue "More than one exclusion claim on one loan" | Sonnet |
| `e05-new-facts` | The schema holds the merger end date and the kind of liability, and each defined term has its definition | LLIM-F07, LLIM-F09, LLIM-F10, LLIM-F13 | Sonnet |
| `e06-missing-reasons` | A recorded fact is never reported as missing, and the pack values have the right label | LLIM-F15, LLIM-F16 | Sonnet |
| `e07-boundary-tests` | Each boundary and rule of the specification that the report lists has a test | LLIM-F17 | Sonnet |
| `m01-messages` | The rule messages state the figures of the case | LLIM-F04, LLIM-F16 | Sonnet |
| `c01-catalog` | The catalog entries carry the definitions and the scope note states the real limits | LLIM-F10, LLIM-F11, LLIM-F12, LLIM-F13, LLIM-F14 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | LLIM-F02, LLIM-F09, LLIM-F14 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 614.4361: the transition section that 614.4360(a) names; evidence for the issue "Grandfathered loans" and the scope note (LLIM-F08, LLIM-F14)
- 12 CFR 614.4362: the board policy on concentration risk, named in the Out of scope section and the issue "Institution limits" (LLIM-F14)
- 12 CFR 614.4345: the guaranty agreements that 614.4358(b)(2) names; the answer of the issue "Guaranty agreements"

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does the review give LLIM-VIOLATION-PLAN for a recorded violation when the present transaction makes no loan (LLIM-F02)?** Default of this plan: Yes. 12 CFR 614.4360(c) has the duty for all violations. LLIM-COVERAGE stops the other rules only for a lender that is not a direct lender association and for an excluded borrower. The issue file records the question for counsel. Effect: With the answer "origination only", the steps spec `coverage-and-plan`, evaluator `coverage-and-plan` and prompt `prompt` drop LLIM-F02, and the step spec `authorities-terms` names the plan for a violation outside origination in the Out of scope section.
2. **Must the period of an extension or renewal after a merger end not later than 1 year after the merger or acquisition (LLIM-F07)?** Default of this plan: Yes, as 12 CFR 614.4360(b)(3) reads. LLIM-MERGER-ADVANCE reads a new fact, the end date of the extension or renewal. The issue "Extension after a merger" records the question for counsel. Effect: With the answer "the date of the transaction only", the steps spec `permission-rules` and evaluator `new-facts` drop LLIM-F07, and the issue entry records the answer.
3. **Is the abundance of caution exception only for a guarantee, as 614.4359(a)(1)(ii) says, or for each liability, as Table 1 says (LLIM-F09)?** Default of this plan: Only for a guarantee. The rule is `satisfied` only when the case records that the liability is a guarantee, and `unable_to_determine` when the kind of liability is not recorded. The issue "Attribution table and text differ" records the question for counsel. Effect: With the answer "each liability", the steps spec `permission-rules`, evaluator `new-facts`, catalog `catalog` and prompt `prompt` drop LLIM-F09, and the issue entry records the answer.
4. **Does the evaluator apply the transition exception of 12 CFR 614.4361(b) to an advance on a commitment made before the effective date of the subpart, and which effective date applies (LLIM-F08)?** Default of this plan: Not in this plan. The fix reverses the recorded owner decision of the issue "Grandfathered loans", and the effective date is a question for counsel. The plan pins 614.4361, and the step spec `issues` records the text, the evidence and the question. The outcome stays. Effect: With the answer "apply it", add a spec step for the transition term and the `review_required` outcome of LLIM-LIMIT, and put LLIM-F08 in the steps evaluator `new-facts` (a fact for a commitment before the effective date), catalog `catalog` and prompt `prompt`.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.