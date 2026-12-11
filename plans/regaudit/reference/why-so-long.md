# Why the narratives and the auditor request are long

The owner asked on 2026-12-11 why the narratives are long, and why the input bound of the auditor had to go to 250 000 bytes. This file holds the measurement. The plan author made it on 2026-12-11 on `master` at commit `8022c66`, offline, with the real evaluators and a fake model, so each text is the text that code writes.

Two loans were measured: `sample_loan.json` (13 findings in 6 roles) and `tests/fixtures/loan_every_regime_fails.json` (243 findings, the worst case that the repository has).

## Short answer

1. The 250 000 bytes are not narrative text. The request of the auditor role carries the whole audit input: for each of the 18 regimes each rule result, each authority ID with its citation, the narrative, the missing facts and the input case. The narrator of the audit does not need that input. It explains the decision record of the audit, which is 14 000 to 27 000 bytes.
2. The findings do explain the regulation instead of pointing to it. In the ten regimes that were added last, the "Condition" of a finding is one fixed sentence for each rule. It says the rule again. It does not say what the record shows.
3. A finding has five labelled parts, and three of them do not change from one finding to the next.
4. The loan-officer sheet says who must record a fact. It does not say why the fact is necessary.

## The auditor request

Bytes of the audit input (the `case` of `auditor_evaluate`), written as JSON with an indent of 2, as the prompt code writes it:

| Part | `sample_loan.json` | every regime fails | Who reads it |
| --- | --- | --- | --- |
| Authority ID and citation, for each rule of each regime | 52 056 | 67 304 | `AUD-AUTHORITY` (code) |
| Rule results, each with its message, also the rules with no finding | 38 963 | 54 664 | code; only the findings are used as text |
| Narratives of the 18 regimes (`reasoning`, `examiner_narrative`, `data_gaps_followups`) | 18 761 | 44 731 | `AUD-AUTHORITY` (code), to check the citations |
| Input cases of the 18 regimes | 21 691 | 35 649 | the consistency checks (code) |
| Source hashes, missing facts, validation reasons, IDs | 9 300 | 15 300 | code |
| Total with indent | 168 224 | 253 508 | |
| Total as compact JSON | 128 602 | 197 774 | |

Facts:

- The quotes of the regulation are not in this input. The adapter already removes them (`compliance_mcp/auditor/adapter.py`).
- The narrative text is 11 percent of the input for the sample loan and 18 percent for the worst case.
- The white space of the indent is 22 to 24 percent.
- Of 184 rule results of the sample loan, 141 are `satisfied` or `does_not_apply`. Each carries a message sentence.
- The model gets this input because the seeded tool call puts the tool arguments into the conversation (`compliance_common/tools.py`, `seed_anthropic`, `seed_openai`, `seed_ollama`). The prompt of the auditor says that the model is not shown the audit input (`NARRATE_CASE = False`). The seeded call defeats that.

So one change to the seeded call of the auditor takes the largest request from about 244 000 bytes to about 35 000 bytes. No narrative changes for that.

## The requests of the domain roles

The largest request of a domain role is 98 513 bytes (`fcra`, every regime fails), against a bound of 100 000. The decision record is the large part, and in the record it is the field `authorities`: the citation and the quote for each rule of the record, also for the rules that are `satisfied` or `does_not_apply`.

| Field of the assembled results, all 18 regimes | `sample_loan.json` | every regime fails |
| --- | --- | --- |
| `authorities` (citation, quote, source hash) | 250 560 | 333 780 |
| `response_templates` (loan-officer sheet and examiner paragraphs) | 18 385 | 214 509 |
| `determination_trace` | 35 283 | 49 624 |
| `compliance_determination_summary` (the narrative) | 18 761 | 44 731 |

A narrator needs the quote of a rule only when it writes about that rule.

## The examiner findings

Words of the examiner findings for one regime:

| Regime | Findings | Words today | Pages (500 words) |
| --- | --- | --- | --- |
| `hmda`, sample loan | 7 | 691 | 1.4 |
| `cev`, every regime fails | 23 | 1 584 | 3.2 |
| `brr`, every regime fails | 22 | 1 433 | 2.9 |
| `atr`, every regime fails | 21 | 1 344 | 2.7 |
| The whole report, every regime fails | 243 | 18 072 | 36 |

One finding today (`cev`, 71 words):

> Requirement: CEV-APPRAISER-LICENSED, 12 CFR 614.4260(b)(1): A required appraisal must be done by a State licensed or State certified real estate appraiser. Condition: A State licensed or State certified real estate appraiser must do a required appraisal. Basis: Unable to determine: a fact is absent or conflicts. Effect: classification Covered, result Non-Compliant. Action: Record an appraisal and the credential of the appraiser, or get an appraisal from a licensed or certified appraiser. [CEV-APPRAISER-LICENSED; code]

What makes it long:

- **Requirement** explains the rule in a sentence. The rule ID and the citation already point to it.
- **Condition** says the rule a second time. The evaluator gives one fixed message for each rule in `atr`, `brr`, `cev`, `elig`, `esign`, `fcra`, `llim`, `mla`, `respa` and `terr`. The record knows which fact is absent, but the sentence does not say it.
- **Basis** is one of three fixed sentences. The outcome word says the same.
- **Effect** is the classification and the result of the regime. It is the same in each finding of the regime, and the heading has it.
- The citation list holds each citation of the requirement, with repeats (`12 CFR 614.4260(c); 12 CFR 614.4260(c)`), and up to 12 entries (`HMDA-COVERAGE`).
- The model can then write each paragraph again in other words (`templates: model`), inside the same word limit of 90 to 200.

The same finding in the form of this plan (22 words):

> - **CEV-APPRAISER-LICENSED** (12 CFR 614.4260(b)(1)) unable to determine: The credential of the appraiser is not recorded. Action: Record the credential, or get an appraisal from a licensed appraiser.

The plan author ran a first version of that form on the two loans, with the messages and the actions of today: the examiner findings of the worst case went from 14 027 to 7 580 words. Messages that state the fact and shorter actions take the rest.

## The loan-officer sheet

An item today: "The loan officer must record the date of each concurrence that was given. Who: loan officer." It names a duty to record. It does not say what to get, from whom, or why. The list "Refer to compliance, not a customer request" also holds the items of loan operations, the credit analyst and closing staff, so a loan officer reads up to 23 lines for one regime (`cev`) to find the lines that are his or hers.

## The narrative of the model

Each agent writes `reasoning` (26 to 412 words) and `examiner_narrative` (39 to 69 words) and `data_gaps_followups`. The report does not print `reasoning`: code writes the rule trace, the findings and the sheet. The text goes into the result and into the audit input, where code checks its citations.

## What the plan changes

See [formats.md](./formats.md) for the forms and the limits, and [../spec.md](../spec.md) for the requirements.
