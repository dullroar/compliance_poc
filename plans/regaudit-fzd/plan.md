---
gist: "Read me when: you run or review the plan that brings the regime `fzd` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `fzd`

Flood zone determination and flood insurance (12 CFR part 614, subpart S). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/fzd.md](../regaudit/reference/audits/fzd.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/fzd.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 5, S2 3, S3 8, S4 4.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file holds each open question and reading of the audit | FZD-F03, FZD-F04, FZD-F05, FZD-F07, FZD-F09, FZD-F19 | Sonnet |
| `s02-scope` | Scope and Out of scope give every limit of the regime, and the FEMA servicer notice is a requirement | FZD-F06, FZD-F07, FZD-F08, FZD-F15 | Sonnet |
| `s03-insurance` | FZD-INSURANCE states the exemptions, one required amount and the reading of an absent document | FZD-F01, FZD-F03, FZD-F09, issue "FZD-INSURANCE with no insurance record" | Sonnet |
| `s04-form-and-notice` | A form record gap fails only FZD-DETERMINATION, and FZD-NOTICE reads receipt, (b)(3) and timing as the text gives them | FZD-F02, FZD-F04, FZD-F13, issue "FZD-NOTICE element (b)(3)", issue "FZD-NOTICE reasonable time" | Sonnet |
| `s05-escrow-force` | FZD-ESCROW names its necessary facts, FZD-FORCE-PLACEMENT orders its dates, and each quote holds its conditions | FZD-F05, FZD-F11, FZD-F12, FZD-F16 | Sonnet |
| `e01-exemptions` | Exempt small loans and State-owned self-insured property get does_not_apply from FZD-INSURANCE | FZD-F01, FZD-F17, issue "FZD-INSURANCE with no insurance record" | Sonnet |
| `e02-form-gate` | A gap in the record of the form does not hide a recorded insurance failure | FZD-F02, FZD-F17 | Sonnet |
| `e03-amount` | Building and personal property covers together reach one required amount | FZD-F03, FZD-F17 | Sonnet |
| `e04-receipt` | A retained seller or lessor assurance needs no record of receipt by the borrower | FZD-F04, FZD-F19 | Sonnet |
| `e05-notice-terms` | FZD-NOTICE requires (b)(3) only where insurance is available and judges a short lead time | FZD-F13, FZD-F17, issue "FZD-NOTICE element (b)(3)", issue "FZD-NOTICE reasonable time" | Sonnet |
| `e06-escrow` | An unrecorded escrow exception fact gives unable_to_determine, and a date before the pack start is not judged | FZD-F05, FZD-F07, FZD-F19 | Sonnet |
| `e07-servicer-duties` | The FEMA servicer notice is tested, and a force placement before the notification goes to review | FZD-F06, FZD-F12, FZD-F17 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | FZD-F10, FZD-F11, FZD-F12, FZD-F13, FZD-F20, issue "FZD-INSURANCE with no insurance record" | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | FZD-F06, FZD-F10, FZD-F13, FZD-F14, FZD-F15, issue "Repeated citations in the catalog" | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | FZD-F01, FZD-F06, FZD-F07 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 614.4920: scope of subpart S; 614.4940 and 614.4950 apply regardless of location (FZD-F08)
- 12 CFR 614.4932: exemptions from the flood insurance requirement (FZD-F01)
- 12 CFR 614.4950: determination fees, an Out of scope line (FZD-F08)
- 12 CFR 614.4960: notice of the servicer identity to FEMA (FZD-F06)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does one required amount, the lesser of the outstanding principal balance and the sum of the two maximum limits, cover the building and the personal property together (FZD-F03)?** Default of this plan: Yes. The text gives one amount. The issue entry "FZD-INSURANCE amount for personal property" opens again and records the question for counsel. Effect: With the answer "no" the step evaluator `amount` is removed, and the step spec `insurance` records the present reading in the requirement text.
2. **Does an absent `heloc` or `nonperforming_90_days` fact mean "no exception" for FZD-ESCROW (FZD-F05)?** Default of this plan: Yes. The specification states this reading. An absent `term_months`, `lien_position`, or `senior_lien_flood_insured` for a subordinate lien gives `unable_to_determine`. Effect: With the answer "no" the steps spec `escrow-force` and evaluator `escrow` add the two facts to the necessary facts, and the step catalog adds two field entries.
3. **Does the regime test the notice of the servicer identity to FEMA (614.4960(a)) as a new requirement, or name it only as out of scope (FZD-F06)?** Default of this plan: A new requirement FZD-SERVICER-IDENTITY, due when the property is in an SFHA. Paragraph (b), a change of servicer, is out of scope. Effect: With the answer "out of scope only" the step evaluator `servicer-duties` does F12 only, the step spec `scope` writes one Out of scope line, and the step prompt adds no subject.
4. **From which transaction date does the pinned text apply (FZD-F07)?** Default of this plan: From 2019-07-01, the effective date of the amendment at 84 FR 4973 (from knowledge, not from pinned text). An earlier transaction date gives Unable To Determine. Effect: With another date the steps spec `scope` and evaluator `escrow` use that date; no step is removed.
5. **Does an absent written sufficiency conclusion or FCA determination give `not_satisfied` (FZD-F09)?** Default of this plan: Yes, as the issue entry records. The step spec `insurance` states this more restrictive reading in the requirement; the code does not change. Effect: With the answer "no" the step evaluator `exemptions` also changes the code to `unable_to_determine` with a missing fact, the tests of the finding and two catalog field entries.
6. **How many days before the transaction is "a reasonable time" for the notice to the borrower (issue "FZD-NOTICE reasonable time")?** Default of this plan: A pack value of 10 calendar days with the mark P (an institution method; the number comes from interagency guidance, not pinned). Fewer days give `review_required`. Effect: With another number the steps spec `form-and-notice` and evaluator `notice-terms` use it. With "no number" the issue stays deferred and evaluator `notice-terms` does (b)(3) only.
7. **When the institution is its own servicer, is a separate servicer notice and record of receipt necessary (FZD-F19 item 1)?** Default of this plan: Not in this plan. The step spec `issues` records the question for counsel; the outcome `unable_to_determine` with no servicer date stays. Effect: With the answer "no" a later plan adds the fact `notice.institution_is_servicer`; no step of this plan changes.

## Findings with no step

- FZD-F18: The fix is a designated loan in the shared file `sample_loan.json` (`fzd_case`, with consistent facts in the other `*_case` objects); the owner decides, and the closing steps of plan `regaudit` change the shared loan.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.