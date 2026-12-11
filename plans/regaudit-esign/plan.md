---
gist: "Read me when: you run or review the plan that brings the regime `esign` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `esign`

Consumer consent to electronic records (15 U.S.C. 7001(c)). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/esign.md](../regaudit/reference/audits/esign.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/esign.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 4, S2 3, S3 8, S4 3.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | The issue file records each open question, reading for counsel and gap of the audit | ESIGN-F01, ESIGN-F03, ESIGN-F05, ESIGN-F06, ESIGN-F07, ESIGN-F10, ESIGN-F15, ESIGN-F16, issue "Definitions in 15 U.S.C. 7006 are not pinned", issue "No institution policy file" | Sonnet |
| `s02-time-order` | The consent, the confirmation and the change rules need a recorded order of events | ESIGN-F02, ESIGN-F03 | Sonnet |
| `s03-statements-and-facts` | Three named statements, a hardware rule of its own, a recorded access result and an outcome for each missing fact | ESIGN-F04, ESIGN-F09, ESIGN-F11, ESIGN-F12, ESIGN-F14 | Sonnet |
| `s04-scope-and-exemptions` | The specification names exempt records, the texts it does not pin, one consumer for each case and receipt facts for each record | ESIGN-F05, ESIGN-F06, ESIGN-F07, ESIGN-F18 | Sonnet |
| `s05-cites-and-result` | Each requirement cites its subclause, ESIGN-RECORD-RETAINABLE states a consequence, and the specification states the result | ESIGN-F10, ESIGN-F13, ESIGN-F16 | Sonnet |
| `e01-hardware-and-cites` | The hardware rule reads its own statement, and the catalog cites follow the changed authorities | ESIGN-F04, ESIGN-F13, ESIGN-F17 | Sonnet |
| `e02-time-order` | The evaluator gives a pass only for a recorded order of events | ESIGN-F02, ESIGN-F03, ESIGN-F17 | Sonnet |
| `e03-record-facts` | A record carries its exemption and its receipt facts, and the schema describes each fact that a person judges | ESIGN-F05, ESIGN-F14, ESIGN-F15, ESIGN-F18 | Sonnet |
| `e04-missing-facts` | Each missing fact names the right field, and the result follows the specification | ESIGN-F11, ESIGN-F12, ESIGN-F16, ESIGN-F17 | Sonnet |
| `e05-boundary-tests` | The tests cover each boundary that the audit found untested | ESIGN-F17 | Sonnet |
| `m01-messages` | The rule messages state the recorded dates and facts of the case | ESIGN-F08, ESIGN-F09, ESIGN-F14 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | ESIGN-F05, ESIGN-F07, ESIGN-F08, ESIGN-F09, ESIGN-F10, ESIGN-F11, ESIGN-F12, ESIGN-F14 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | ESIGN-F05, ESIGN-F07, ESIGN-F09, ESIGN-F14 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 15 U.S.C. 7006: the definition of a consumer in 7006(1) (ESIGN-F01 and the deferred issue "Definitions in 15 U.S.C. 7006 are not pinned"); the report names the govinfo path of the pinned 7001 with `sec7006.htm`
- 12 CFR 1002.4: the exemption from the E-SIGN consent provision in 1002.4(d)(2) for disclosures with an electronic application (ESIGN-F05)

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does ESIGN-COVERAGE follow 15 U.S.C. 7006(1) (a consumer by purpose), or does the institution keep each natural person who borrows as a consumer as institution policy (ESIGN-F01)? The fix reverses the owner decision of 2026-12-10.** Default of this plan: Not in this plan. The coverage and its outcomes stay. The first spec step records the pinned quote of 7006(1), probe P13 and the two answers in the issue file, and corrects the sentences that say that 7006 is not pinned. Effect: With the answer "follow 7006(1)", add a spec step and an evaluator step `consumer-purpose` that make the fix of the finding, and ESIGN-F01 joins the catalog step and the prompt step. With the answer "institution policy", add a policy source and a spec step that moves the wider class into a requirement with the mark P or S.
2. **Is a consent, a confirmation or a change duty on the same day as the electronic record, with no recorded order, a pass (ESIGN-F03)?** Default of this plan: No. It gives `unable_to_determine`, because a fact that is not recorded is never compliance. The issue file records the question for counsel. Effect: With the answer "yes, on or before", spec `time-order` records the less restrictive reading in the issue file, and evaluator `time-order` keeps only the order fixes of ESIGN-F02.
3. **Does a case record that a regulation exempts a required record from the consent provision (ESIGN-F05)?** Default of this plan: Yes. The plan pins 12 CFR 1002.4 and adds an exemption fact on a record. 15 U.S.C. 7004(d)(1) and 12 CFR 1026.17(a)(1) stay issue entries: the report gives no URL for 7004, and its statement about Regulation Z is from knowledge. Effect: With the answer "issue entry only", the source 12 CFR 1002.4 is removed, spec `scope-and-exemptions` writes one "Out of scope" line for exempt records, and evaluator `record-facts` and the catalog and prompt steps drop ESIGN-F05.
4. **Does the regime pin 12 CFR 609.945 and 609.950 and add 609.945 as a second authority of ESIGN-RECORD-RETAINABLE (ESIGN-F06)?** Default of this plan: No. The issue file records 15 U.S.C. 7003, 12 CFR 609.945 and 609.950 as gaps with the quotes of the report, and the specification gets an "Out of scope" line for the notices of 7003(b)(2)(B). Effect: With the answer "yes", the two sections become sources, spec `cites-and-result` adds the authority, and the catalog step keeps "must" with that cite for ESIGN-RECORD-RETAINABLE.
5. **Does a case hold one consumer, or a list with one entry for each consumer of a joint loan (ESIGN-F07)?** Default of this plan: One consumer. The Scope and the `scope_note` say so, and the issue file records the joint loan as a gap. A list of consumers is not in this plan. Effect: With the answer "a list", add an evaluator step that makes the consent facts a list, and spec `scope-and-exemptions` states that the worst outcome of a consumer is the outcome of the rule.
6. **Does a `not_satisfied` ESIGN-RECORD-RETAINABLE give Non-Compliant or Potential Issue (ESIGN-F10)?** Default of this plan: Not in this plan. The outcome and the result stay. The specification and the catalog say that the legal effect "may be denied", and the issue file records the question for counsel. Effect: With the answer "Potential Issue", evaluator `missing-facts` changes the result of that rule and adds its test.
7. **What does ESIGN-CONSENT-AFFIRMATIVE give when each required record was also given on paper (ESIGN-F12, part 1)?** Default of this plan: `does_not_apply`. The paper copy met the writing requirement, so no record depends on the consent. Effect: With the answer `satisfied`, spec `statements-and-facts` and evaluator `missing-facts` state `satisfied`. No step is added or removed.
8. **Does a lender with no paper or nonelectronic option have to say so in the consent statement (ESIGN-F15, a question for counsel)?** Default of this plan: Yes, the more restrictive reading. The rule keeps two values. The description of `states_paper_option` says that a lender with no paper option records `true` only when the consent statement says that no such option exists. Effect: With the answer "nothing to state", evaluator `record-facts` adds a fact for "no paper option" and a `satisfied` case for it.
9. **What is the result when ESIGN-COVERAGE is `unable_to_determine` and a rule is `not_satisfied` (ESIGN-F16, probe P7)?** Default of this plan: Potential Issue with the status Unable To Determine (suite convention S-1 of plan `regaudit`). A recorded failure is a violation only when the record shows that the regime covers the transaction. Effect: With the answer "Non-Compliant", spec `cites-and-result` states Non-Compliant for this case, and evaluator `missing-facts` changes the mapping to that.

## Findings with no step

- ESIGN-F05: Only the shared part: the report names `builders/sources.yaml` for each new pin (15 U.S.C. 7006 and 12 CFR 1002.4). No step of this plan may change `builders/`, so the pin step of plan `regaudit` adds the entries if the build needs them.
- ESIGN-F06: Only the shared part: `specs/regimes/README.md` holds the count of deferred issues. The new issue entries of this plan change that count, and no spec step may touch that file.
- ESIGN-F17: Only the shared part: `docs/traceability.md` (`scripts/trace_spec.py --matrix`) changes after the new tests. The test of an agricultural loan to an individual waits for the owner answer on ESIGN-F01.
- ESIGN-F18: Only the sample part: the `esign_case` of `sample_loan.json` has `electronic_record_used: false` and reaches ESIGN-COVERAGE only. A sample case that reaches the consent rules is a change of that shared file.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.