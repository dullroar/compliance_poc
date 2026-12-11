---
gist: "Read me when: you want to know how a real model did as a narrator after plan reg-driven-regimes (the live check of step e06)."
---

# Live check of the narrators (step e06)

- Date: 2026-12-11.
- Operator: the orchestrator of the plan run.
- Provider: local Ollama. Model: `granite4.1:3b`, `OLLAMA_NUM_CTX=32768`. No cost, no reservation.
- Command: `python -m orchestrator.cli batch <loan> --spawn-local --provider ollama --model granite4.1:3b --json-out ... --narrative-out ...`, with `agents.yaml` as it is. The default tool mode is `model`.
- Each batch ran 18 domain agents, the auditor and the narrative role. No role failed. No prompt filled the context window.

## Results

"Code, does not apply" is a regime that does not apply to the loan: code wrote the narrative and the model was not called. "Code, after rejection" is a narrative that the model wrote twice and that the guard rejected twice: code wrote it from the decision record.

| Batch | Roles | Code, does not apply | Model, accepted first time | Model, accepted after one rewrite | Code, after rejection |
| --- | --- | --- | --- | --- | --- |
| `sample_loan.json` | 19 | 4 | 9 | 3 | 3 |
| `tests/fixtures/loan_every_regime_fails.json` | 19 | 0 | 5 | 1 | 13 |

The narrative role wrote its summary in both batches (2 s and 5 s). The auditor took 13 s and 52 s.

## Rejected citations

Each rejected citation names a paragraph that is not in the authorities of the record. The guard removed each one.

| Batch | Citation | Count |
| --- | --- | --- |
| `sample_loan.json` | 12 CFR 628.2 | 2 |
| `sample_loan.json` | 12 CFR 614.4240 | 1 |
| `sample_loan.json` | § 1026.40 | 1 |
| `sample_loan.json` | § 1022.72(a) or (c) | 1 |
| `loan_every_regime_fails.json` | 12 CFR 614.4930 | 2 |
| `loan_every_regime_fails.json` | 12 CFR 1024.2(b)(1)(i) | 1 |

## Other rejections

| Batch | Kind | Count |
| --- | --- | --- |
| `loan_every_regime_fails.json` | The narrative says that the loan complies, but the result of the record is a failure | 24 |
| `loan_every_regime_fails.json` | An examiner paragraph that the model did not write correctly (code wrote it) | 10 |
| `loan_every_regime_fails.json` | A number that is not in the record, the case or the regulation text | 2 |
| `sample_loan.json` | An examiner paragraph that the model did not write correctly (code wrote it) | 2 |
| `sample_loan.json` | The narrative describes a violation, but the record has none | 2 |

The counts include the first attempt and the rewrite of each role.

## Findings for the owner

1. The guards worked. Each wrong citation and each wrong claim was stopped. No narrative with a wrong result reached the report.
2. On a loan that fails, a 3-billion-parameter model often says that the loan complies. Code then writes the text. For a demonstration with failing loans, use a stronger model for the narrators (for example a remote model, or a larger local model for the auditor and the narrative role, as `README.md` recommends).
3. The model cites paragraphs from memory (for example 12 CFR 628.2 and 12 CFR 614.4930) that are not in the record. The citation rule removes them.
4. The skip for a regime that does not apply works in the default tool mode: 4 roles of the sample loan made no model call.
