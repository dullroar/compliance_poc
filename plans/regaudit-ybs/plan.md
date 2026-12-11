---
gist: "Read me when: you run or review the plan that brings the regime `ybs` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `ybs`

Young, beginning and small farmers and ranchers (12 CFR 614.4165). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/ybs.md](../regaudit/reference/audits/ybs.md) of plan `regaudit`.

`plans/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/regaudit/reference/regimes/ybs.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 0, S2 5, S3 9, S4 2.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the FCA guidance differences and the open questions in the issue file | YBS-F01, YBS-F02, YBS-F03, YBS-F04, YBS-F05, YBS-F06, YBS-F07, YBS-F10 | Sonnet |
| `s02-scope-and-terms` | The Scope states the result mapping, the meaning of the labels and what the review does not test | YBS-F06, YBS-F07, YBS-F08, YBS-F10, YBS-F12, YBS-F15 | Sonnet |
| `s03-entity-rules` | An entity with no recorded kind is never compliance, and one person who does not qualify decides the entity | YBS-F10, YBS-F15, issue "YBS entity kind not recorded", issue "YBS entity mixed outcomes" | Sonnet |
| `s04-joint-subjects` | Requested subjects with different classifications give a finding with a rule ID | YBS-F07, issue "YBS different results for requested subjects" | Sonnet |
| `e01-entity-rules` | The evaluator follows the new entity rules | YBS-F16, issue "YBS entity kind not recorded", issue "YBS entity mixed outcomes" | Sonnet |
| `e02-joint-subjects` | Requested subjects with different classifications give a rule result | YBS-F07, issue "YBS different results for requested subjects" | Sonnet |
| `e03-hygiene` | The evaluator rejects bad input, reports each missing fact once and its tests cover each boundary | YBS-F07, YBS-F13, YBS-F15, YBS-F16 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | YBS-F06, YBS-F08, YBS-F09, YBS-F10 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | YBS-F06, YBS-F08, YBS-F09, YBS-F10, YBS-F12, YBS-F15 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | YBS-F07, YBS-F10, YBS-F11, YBS-F12 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

None.

## Owner questions

A finding in this list needs a decision of the owner or of counsel. The plan does the default.

1. **Does the institution adopt the FCA definitions of young, beginning and small of Bookletter BL-040 (revised 2023), with the measurement date "the date the loan is originally made" (YBS-F01, YBS-F02, YBS-F03, YBS-F04)?** Default of this plan: Not in this plan. It reverses the owner decision of 2026-12-10 and rests on guidance, not regulation text. The first spec step records one issue entry for each finding with the evidence of the report, and the specification Scope and the scope note say that the demonstration values differ from that guidance. No evaluator step changes a threshold, an operator or a date. Effect: With the answer "yes", the FCA bookletter and the FAQ become sources of the pack (the report gives their URLs and hashes), and new spec and evaluator steps change the thresholds, the measure of Small and the measurement date (report steps 1, 2 and 4). The disclosure in the steps spec `scope-and-terms`, catalog `catalog` and prompt `prompt` then says that the values follow BL-040.
2. **Does the entity rule follow question 4 of the FCA YBS FAQ of 2025 in place of "all attributable people must qualify" (YBS-F05)?** Default of this plan: Not in this plan. It reverses the owner decision of 2026-12-10 and rests on guidance. The first spec step records the issue entry and the evidence; the entity rule stays, and the steps spec `entity-rules` and evaluator `entity-rules` build on it. Effect: With the answer "yes", the steps spec `entity-rules` and evaluator `entity-rules` rewrite YBS-ENTITY-*-ATTRIBUTION with the new facts of the finding (closely held, material ownership interest, primary obligor), and the mixed-outcome answer changes.
3. **Does a determined classification give the compliance result "Compliant", or "Not Applicable" (YBS-F07)?** Default of this plan: Keep "Compliant", as the code does today. The step spec `scope-and-terms` states the mapping and says that "Compliant" means that the classification was determined from recorded facts and is not a finding that the association met 12 CFR 614.4165. Effect: With "Not Applicable", the step spec `scope-and-terms` states that mapping, and the step evaluator `hygiene` changes `_compliance_result` in `rules.py` and the assertions on `compliance_result`.
4. **Does the classification "Not Eligible" become a label such as "Not YBS" (YBS-F10)?** Default of this plan: Keep "Not Eligible". The step spec `scope-and-terms` states that it means "in none of the three categories" and not eligibility to borrow, and the prompt says the same. Effect: With a new label, the step spec `scope-and-terms` names it, and a new evaluator step changes `decision-record.schema.json`, `adapter.py`, `rules.py` and the tests of this regime.
5. **Does the producer rule take the definition "bona fide farmer or rancher" of 12 CFR 613.3000(a)(1) and (a)(4) as its reading (YBS-F06)? Section 613.3000(a) applies "for purposes of this subpart", and only FCA FAQ question 9 makes the link.** Default of this plan: Not in this plan. The producer fact means "a farmer, a rancher, or a producer or harvester of aquatic products" in the words of 12 CFR 614.4165(b)(1)(i). The first spec step records the reading of 613.3000 for counsel. No source is added. Effect: With the answer "yes", 12 CFR 613.3000 becomes a source of the pack, the step spec `scope-and-terms` adds it as an authority of YBS-PERSON-*-PRODUCER, and the step evaluator `hygiene` adds a test of a landowner who does not produce.
6. **Does the rule for requested subjects with different classifications follow FCA FAQ questions 3 and 7 (any primary obligor for Young and Beginning, combined income for Small)? This is the deferred issue "YBS different results for requested subjects".** Default of this plan: Not in this plan, because it rests on guidance. The steps spec `joint-subjects` and evaluator `joint-subjects` give the present behavior a requirement and a rule ID, so that "Review Required" always has a finding that names the subjects. Effect: With the answer "yes", the steps spec `joint-subjects` and evaluator `joint-subjects` derive the categories of the case from the primary obligors, with new facts for the primary obligors and their combined income.

## Findings with no step

- YBS-F11: Part only: the agent name and track ("FCA ... Eligibility") come from `agent_track` in `builders/sources.yaml`, a shared file. The parent plan renames it to a name without "FCA" and "Eligibility" and builds the prompt again. The prompt step does the body.
- YBS-F14: The YBS case of `sample_loan.json` names one subject for a joint loan. The parent plan adds the second borrower (with facts, or without them so that the result is "Unable To Determine") after the step evaluator `joint-subjects` of this plan, and updates `tests/fixtures/loan_every_regime_fails.json` the same way.
- YBS-F15: Part only: `sample_loan_results.json` holds an old YBS output written by a model that disagrees with the present evaluator. The parent plan writes it again or removes it. The step evaluator `hygiene` does the other items.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.