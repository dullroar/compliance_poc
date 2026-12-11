---
gist: "Read me when: you run or review the plan that brings the regime `vmi` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `vmi`

Monitoring information under Regulation B (12 CFR 1002.13 and 1002.5). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/vmi.md](../regaudit/reference/audits/vmi.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/vmi.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 1, S2 3, S3 9, S4 6.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records the new open questions and the answers of the audit | VMI-F01, VMI-F02, VMI-F03, VMI-F04, VMI-F05, VMI-F08, VMI-F18 | Sonnet |
| `s02-not-required-results` | An unrecorded community property fact is not a violation, and each result names what failed | VMI-F01, VMI-F05, VMI-F15 | Sonnet |
| `s03-coverage-exceptions` | The coverage holds the exceptions of the interpretation, the written application and the first co-applicant | VMI-F02, VMI-F04, VMI-F17, issue "VMI co-applicants" | Sonnet |
| `s04-channels` | Mail, online and video applications and an unrecorded channel get the outcome that the interpretation gives | VMI-F03, VMI-F11 | Sonnet |
| `s05-authorities` | Each authority cites the paragraph that it quotes, and the passages with no line get one | VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F17 | Sonnet |
| `e01-community-property` | VMI-PROHIBITED gives a violation only when the case records no community property state | VMI-F01, VMI-F14 | Sonnet |
| `e02-coverage-exceptions` | The evaluator applies the exceptions of the interpretation to the duty to request | VMI-F02 | Sonnet |
| `e03-application-duties` | The evaluator tests the written application and the first co-applicant | VMI-F04, issue "VMI co-applicants" | Sonnet |
| `e04-channels` | The channel decides the outcome of a blank item and of a missing note | VMI-F03, VMI-F11 | Sonnet |
| `e05-results-missing-facts` | The classification and the missing facts of a record tell what is wrong and who has the fact | VMI-F05, VMI-F12, VMI-F15 | Sonnet |
| `e06-tests-schema` | The input schema defines each field, and the tests cover each open case | VMI-F14, VMI-F16 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | VMI-F06, VMI-F08, VMI-F09, VMI-F11 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F10, VMI-F12, VMI-F13, VMI-F17 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | VMI-F19, VMI-F02, VMI-F04, VMI-F05 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- Supplement I to 12 CFR part 1002: exceptions to the duty to request and the rules for mail, telephone and video applications, comments 13(a)-1, -3, -5, -6, 13(b)-3, 13(b)-4 and 13(b)-5 (VMI-F02, VMI-F03)
- 12 CFR 1002.4: written application for the credit of 1002.13(a), paragraphs (c) and (d)(1) (VMI-F04)
- 12 CFR 1002.15: the conditions of a self-test that the reviewer confirms in VMI-INQUIRY-LIMIT (VMI-F08)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does VMI-PROHIBITED give `unable_to_determine` when the case does not record the community property fact (VMI-F01)?** Default of this plan: Yes. `not_satisfied` only when the case records `community_property` as false. The issue file records the question for counsel, and whether `specs/regimes/ecoa.md` follows. Effect: With the answer "no", the step spec `not-required-results` records the present outcome as the more restrictive reading, and the step evaluator `community-property` only changes the message.
2. **Does the regime pin Supplement I to part 1002 and apply its exceptions to the duty to request and its rules for mail, telephone and video applications (VMI-F02, VMI-F03)?** Default of this plan: Yes. The official interpretation is part of the published regulation. Each exception replaces a false Non-Compliant with `does_not_apply` or `review_required`. Effect: With the answer "no", the source is removed, the steps spec `coverage-exceptions` and evaluator `coverage-exceptions` lose VMI-F02, and the steps spec `channels` and evaluator `channels` do VMI-F11 only. The issue entries stay open.
3. **Which regime holds the written application duty of 12 CFR 1002.4(c) for the credit of 1002.13(a) (VMI-F04)?** Default of this plan: VMI, because VMI-COVERAGE decides the same applications. A new requirement VMI-WRITTEN-APPLICATION holds it. Effect: With another regime, the step spec `coverage-exceptions` writes an out-of-scope line that names that regime, and the step evaluator `application-duties` does the co-applicant fact only.
4. **Does a joint application with no record for the first co-applicant give `unable_to_determine` (deferred issue "VMI co-applicants")?** Default of this plan: Yes. A new fact `co_applicant_present` gives `unable_to_determine` until the case holds the items of the co-applicant. The text puts the first co-applicant in the duty. Effect: With the answer "no", the issue stays deferred, and the steps spec `coverage-exceptions` and evaluator `application-duties` do not add the fact.
5. **Does a failed institution policy rule (mark S) alone give "Non-Compliant", or "Potential Issue" (VMI-F05)?** Default of this plan: Not in this plan. This plan gives new classification names, and a failed mark S rule keeps the result "Non-Compliant". The convention can be suite-wide, so the issue file records the question. Effect: With the answer "Potential Issue", the step evaluator `results-missing-facts` also changes the result of a record where only VMI-USE or VMI-FIREWALL fails.
6. **Does the self-test disclosure of 12 CFR 1002.5(b)(1)(i) to (iv) get its own rule (VMI-F08)?** Default of this plan: No rule in this plan. The `review_required` outcome of VMI-INQUIRY-LIMIT tells the reviewer to confirm the four disclosures, and a deferred issue entry records the duty. Effect: With the answer "yes", a later plan adds the requirement. No step of this plan changes.
7. **Which reading of 12 CFR 1002.5(d)(1) do VMI and ECOA share for individual unsecured credit in a community property state (VMI-F18)?** Default of this plan: Not in this plan. VMI keeps the words of the text. The step spec `issues` records the difference between the two regimes. Effect: With the "more restrictive reading" of ECOA, a later plan changes VMI-MARITAL-TERMS. No step of this plan changes.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.