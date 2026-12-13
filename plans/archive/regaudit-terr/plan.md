---
gist: "Read me when: you run or review the plan that brings the regime `terr` in line with its regulation audit of 2026-12-11."
---

# Plan: regulation audit of the regime `terr`

Loans outside the chartered territory (12 CFR 614.4070). This plan is one of the series that plan [regaudit](../regaudit/plan.md) drives. Do not start it by hand before the opening steps of `regaudit` are done: its gates need `scripts/check_wording.py` and the tight forms in the shared code. `plans/archive/regaudit/tools/series.py` starts it, on a branch that comes from the plan branch of `regaudit`, and merges the result back.

The requirements and the protected checks are in [spec.md](./spec.md). The audit report is [reference/audits/terr.md](../regaudit/reference/audits/terr.md) of plan `regaudit`.

`plans/archive/regaudit/tools/make_regime_plans.py` wrote this folder from `plans/archive/regaudit/reference/regimes/terr.yaml`. Before the plan starts, change that file and run the generator. After the plan started, change the step files.

## Approach

The steps follow the order "the specification leads": first the specification and the issue file, then the evaluator and its tests, then the wording (rule messages, then the catalog), then the prompt, then one step that runs each check of the regime. Each step is small enough for one worker session. The steps make one chain, so one worker runs at a time.

Verdict of the audit: needs-work. Findings: S1 1, S2 1, S3 8, S4 3.

## Steps

| Step | Goal | Findings | Executor |
| --- | --- | --- | --- |
| `s01-issues` | Record the new open questions in the issue file | TERR-F01, TERR-F02, TERR-F13 | Sonnet |
| `s02-open-condition` | A "not given" record before the loan is made is an open condition | TERR-F01 | Sonnet |
| `s03-scope-and-terms` | Leases, loan purchases, the limit of the notice, the result mapping and what the record names | TERR-F02, TERR-F03, TERR-F05, TERR-F06, TERR-F07, TERR-F10, TERR-F12 | Sonnet |
| `e01-open-condition` | The evaluator counts "not given" as a failure only when the loan is made | TERR-F01 | Sonnet |
| `e02-lease` | A lease is a transaction that the regime does not cover | TERR-F02 | Sonnet |
| `e03-record-names` | The record names the right institutions and the right reason | TERR-F03, TERR-F05, TERR-F10, TERR-F11 | Sonnet |
| `m01-messages` | The rule messages state the fact of the case | TERR-F06, TERR-F07, TERR-F08, TERR-F10 | Sonnet |
| `c01-catalog` | The catalog entries feed the examiner line and the loan-officer sheet | TERR-F04, TERR-F05, TERR-F08, TERR-F09 | Sonnet |
| `a01-prompt` | Build the prompt of the agent again from the specification | TERR-F03, TERR-F05, TERR-F06, TERR-F07, TERR-F10 | Sonnet |
| `v01-verify` | Run each check of the regime | - | script |

## New regulation text

The audit found that the rule pack lacks the text below. The operator pins it in step `a11-pin-sources` of plan `regaudit`, before the series starts.

- 12 CFR 616.6200: leases outside the chartered territory (TERR-F02)

## Decisions

Each question of the audit has an answer, and the plan builds it. The owner accepted the defaults of the plan author on 2026-12-11. The owner gave the questions that were left open to the plan author, who decided them from the regulation text and from trusted sources (`plans/archive/regaudit/reference/owner-decisions.md`). An answer of that kind has a basis and a confidence. No lawyer reviewed an answer: the issue file records each one for counsel to confirm.

1. **Is a recorded "notice not given" or "concurrence not given" a failure before the loan is made (TERR-F01)?** Answer: No. Before the loan is made the three notice and concurrence rules give `unable_to_determine`, as they do today for a planned date. The issue file records the question for counsel. The owner accepted this default (2026-12-11). Note: With the answer "yes" the steps `s02` and `e01` are removed and the present outcome stays.
2. **Does the regime pin 12 CFR 616.6200 and report a lease as not covered, or does it only name leases as out of scope (TERR-F02)?** Answer: Pin the section. A lease gets `does_not_apply` from TERR-COVERAGE with the quote of 616.6200. The owner accepted this default (2026-12-11). Note: With the answer "out of scope only" the source and step `e02` are removed, and step `s03` writes one "Out of scope" line.

## Findings with no step

None.

## Parallelism

None in this plan. The regime plans of the series can run at the same time, because each one changes only the files of its regime.

## Risks

- A fix changes a result of a shared loan file, and a shared test fails. The steps of this plan do not run the shared tests. The closing step `z01-join` of plan `regaudit` repairs them with the full suite.
- A finding rests on text that the rule pack does not pin, and the fetch fails. The specification step then keeps the more restrictive reading and records the open question.
- An audit finding is wrong. The worker reads the pinned text first. Where the text does not support the finding, the worker makes no change and records the difference.