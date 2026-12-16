---
gist: "Read me when: you want to know what a regime is in this repository, or you add one."
---

# Regimes

## What is proven and what is not

A script proved that each quote is in the pinned regulation text. Nothing proves that a rule reads the regulation correctly. No lawyer reviewed the specifications.

## What a regime is

A regime is one set of compliance rules, for example the Military Lending Act. The repository has 18 domain regimes and one cross-regime audit (`auditor`). Each regime has these parts:

| Part | Location |
| --- | --- |
| Registry entry | `compliance_mcp/<key>/regime.yaml`. A folder of `compliance_mcp/` is a regime only when it has this file. |
| Regime specification | `specs/regimes/<key>.md`. It leads the code. |
| Issues and open questions | `specs/regimes/issues/<key>.md` |
| Rule pack | `compliance_mcp/<key>/pack/`: pinned sources, manifest, schemas, pack values and `authorities.yaml` |
| Evaluator and MCP server | `compliance_mcp/<key>/` |
| Evaluator tests | `tests/test_<key>_evaluator.py` |
| Response templates | `compliance_common/templates/catalog/<key>.yaml` |
| Prompt | `prompts/<key>.md` |
| Agent | one entry in `agents.yaml` |

The batch, the auditor input and the tests take the list of regimes from the registry. See [the premise](./design/the-regime-specification-leads-the-evaluator.md).

## Add a regime

Do the steps in this order.

1. **Pin the sources.** Put the fetched text of each regulation section in `compliance_mcp/<key>/pack/sources/`. List each file with its sha256 and issue date in `compliance_mcp/<key>/pack/manifest.yaml`. Use the text of the regulation. A summary that a person wrote is not a source. Add the sources to `builders/sources.yaml`.
2. **Write the specification.** `specs/regimes/<key>.md` has the front matter `regime`, `prefix`, `title` and `revision`, the sections "Scope", "Out of scope" and "Requirements", and one requirement for each rule. The requirement ID is the rule ID. A regulatory requirement has the mark V and a quote of 30 to 1500 characters from a pinned source. A policy requirement has the mark P, or S for a value that was made up for a demonstration. If the pinned files do not hold the text that a rule needs, do not write the rule. Write the gap in the issue file.
3. **Build the evaluator.** Write the evaluator, its adapter, its MCP server, the input and decision-record schemas and `regime.yaml`. The fields of `regime.yaml` are `key`, `prefix`, `title`, `order`, `scope_note`, `examiner_limit` and `narrative_contract` (1 or 2: the form of the texts of the regime). Add a test for each outcome of each requirement. A fact that is not recorded is never compliance. Export the authorities and list `authorities.yaml` in the manifest.
4. **Write the templates and the prompt.** The template catalog has one entry for each requirement, with its basis and its citations, and one entry for each fact that the evaluator can report as missing. Write the prompt body as [the builder contract](../builders/agent_builder.md) says. Then run `python3 -m builders.build body --domain <key> --file <body file>`.
5. **Register the agent.** Add one entry to `agents.yaml`. Add the new key to the expected agents of the auditor pack. Add a case to `sample_loan.json` and to the every-regime test loan. Add the regime to [the specification index](../specs/regimes/README.md), the [README](../README.md) and [the suite table](./suite.md).

Rule packs, evaluators, prompts, `agents.yaml` and the builders are under change control. See [YBS_CHANGE_CONTROL.md](../YBS_CHANGE_CONTROL.md).

## The two checkers

```bash
python3 scripts/check_regime_spec.py <key>        # or --all
python3 scripts/check_regime_spec.py --export <key>
PYTHONPATH=tests python3 scripts/trace_spec.py <key>               # or --all
PYTHONPATH=tests python3 scripts/trace_spec.py --matrix            # writes docs/traceability.md
```

The command `trace_spec.py` runs the tests of the evaluators. It needs `PYTHONPATH=tests`.

| Checker | What it proves | What it does not prove |
| --- | --- | --- |
| `check_regime_spec.py` | The format and the marks are valid. Each source is in the pack manifest and has the recorded hash. Each quote is in the pinned text. With `--current`, `authorities.yaml` is equal to a new export. | That the quote is the right sentence, that the rule reads it correctly, or that the specification holds each duty. |
| `trace_spec.py` | The evaluator, its tests, its template catalog and the specification agree: each rule ID has a requirement, each outcome of each requirement is produced by a test, and the basis and citations match. | That the tests have the right expected answers. |

The mark V means that a script verified the quote. It does not mean that a person verified the legal reading. Counsel must review each reading before use. Each pack stays at `draft_engineering_review`.

Also run `python3 -m builders.build verify-prompts`. It fails when a prompt has a citation that its specification does not have, a regulatory number or old standard blocks.

## Suite conventions

Four conventions apply to all regimes. The owner decided them on 2026-12-11 (`plans/archive/regaudit/reference/owner-decisions.md`, items 11, 12, 23 and 24). Each regime specification states whether a convention applies. Counsel must confirm each convention, as it must confirm each reading.

- **S-1: a recorded failure with coverage not determined.** A rule can find a failure in the record while the coverage rule of the regime is `unable_to_determine`. The classification is then "Potential Issue" and the status is "Unable To Determine", not "Non-Compliant", because the record does not show that the duty exists. The finding line still shows the failure. S-1 applies to `atr`, `brr`, `cev`, `ecoa`, `elig`, `esign`, `fcra`, `fzd`, `hmda`, `hpml`, `hvcre`, `llim`, `mla`, `respa`, `terr`, `trid` and `vmi`. It does not apply to `auditor` and `ybs`, which have no coverage rule.
- **S-2: a duty whose time limit has not passed.** When the record lacks the act, and the last day for the act is after the review date, the outcome is `unable_to_determine` and the message gives the last day. The outcome is `not_satisfied` only after the last day. The owner decision names `terr`, `brr`, `ecoa`, `elig`, `respa` and `hpml` as regimes that reported a failure too early. Their plans apply S-2, and the specifications of `brr`, `ecoa`, `elig` and `respa` state it for the rules with a time limit.
- **S-3: only institution policy rules failed.** When each rule that is `not_satisfied` has the basis `institution_policy` (mark P or S), and no regulatory rule failed, the classification is "Potential Issue", not "Non-Compliant". The finding line names the policy. S-3 applies to `atr`, `auditor`, `trid` and `vmi`. `vmi` keeps its own name "Policy Exception". In the other regimes, S-3 does not apply, because no rule that can fail has the basis `institution_policy`.
- **S-4: the type of a pack value file.** A pack value file that holds only numbers that a regulation, its official commentary or a final rule prints has the source type `reference_data` in the manifest, and each record names its source. It is not `institution_policy`. A value that the institution chose stays in a policy file with the mark P. The manifests of `atr`, `ecoa`, `hpml`, `hvcre` and `llim` use `reference_data`.

> **Result vocabulary alignment:** These four conventions generalize into the suite's nine canonical result words in the [RDD Playbook Result Vocabulary](https://github.com/dullroar/rdd-playbook/blob/main/playbook/templates/result-vocabulary.md#cross-suite-label-mapping-current-demonstrations), which includes a side-by-side mapping between this repository's report labels (`Compliant`, `Potential Issue`, `Non-Compliant`, `Unable To Determine`, `Not Applicable`) and the LOS screen marks (`In compliance`, `Attention`, `Out of compliance`, `Does not apply`).

## The forms of a result

The rule is: point to the regulation, do not explain it. See [the premise](./design/point-to-the-regulation.md). A printed page holds about 500 words, and the limits come from that number. `scripts/check_wording.py` checks the wording. The marker `narrative_contract: 2` in `regime.yaml` means that a regime follows all six forms.

- **F1. The message of a rule result.** One sentence of at most 25 words. It states the fact that decided the outcome: a value, a date, a party, a count, a fact that is not recorded, or the question for a reviewer. It does not state the requirement and does not use "must" or "shall". It has no citation. A rule gives a different message for each finding outcome.
- **F2. The template catalog.** A rule entry has `cite`, a `requirement` of at most 25 words, an `action` of at most 14 words and `who` from a fixed list. A field entry has a `label` of at most 6 words, a `source` from a fixed list, a `why` of at most 14 words and a `route` (`customer` or `refer`).
- **F3. The examiner findings.** One line for each finding: the rule ID, the citations (compressed with no loss), the outcome, the message and the action. A line has at most 60 words. When a regime has more than 12 findings, the `unable_to_determine` findings that only name missing facts become one line, and each rule ID stays in it. The limit is 420 words for 12 findings or fewer and 900 words in all cases. A section over the limit is not cut: the result has `over_page: true`.
- **F4. The loan-officer sheet.** The parts are "Get" (what to get, from whom, and why), "Do" and "With others". A line has at most 30 words and the sheet at most 250 words. A finding about what the institution did never becomes a request to the customer.
- **F5. What a model writes.** One examiner narrative of at most 80 words, from the record. Code writes `reasoning`, `data_gaps_followups`, the finding lines and the sheet. The option `templates: model` is retired.
- **F6. What a model request holds.** Compact JSON. A narration view of the decision record: the finding rules with their messages and authorities, the other rules with ID and outcome only. The auditor request holds no results of the domain agents. The largest request of a role is at most 60 000 bytes.
- **Both on one page.** For `sample_loan.json`, the sheet, the narrative and the finding lines of a regime together are at most 500 words.

The limits of F3 and F4 are measured with `regime_view` in `compliance_common/templates/report.py`. The report prints what this function gives.

## Change a regime

The regulation text decides the specification, and the specification decides the code. When the code and the text differ, write an issue, change the specification from the text, increase its `revision`, and then change the code. Do not change a specification to match the code.
