---
gist: "Read me when: you write or change a rule message, a catalog entry, a response template, a narrator prompt or the content of a model request."
---

# The tight forms: what code writes, what a model writes, and the limits

This file is the contract for the wording of a result. The opening steps of plan `regaudit` build it into the shared code. Each regime plan brings one regime to it. `scripts/check_wording.py` and `plans/archive/regaudit/tools/measure.py` check it.

The first reader is a regulatory examiner. The rule is: **point to the regulation, do not explain it**. The rule ID and the citation point to the requirement. The specification and `docs/traceability.md` hold the sentence of the requirement, and the decision record holds the quote. A finding says what the record shows.

A printed page holds about 500 words. The limits below come from that number.

## F1. The message of a rule result

The evaluator writes `message` for each rule result. It is the "what the record shows" of a finding.

- One sentence, at most 25 words.
- It states the fact that decided the outcome: the value, the date, the party or the count that the rule read, or the fact that is not recorded, or the question that a reviewer must judge.
- It does not state the requirement. It does not have the words "must" or "shall".
- It has no citation. Code prints the citation of the requirement next to it.
- A rule does not give the same message for a finding outcome (`not_satisfied`, `unable_to_determine`, `review_required`, `not_eligible`) and for another outcome.
- Numbers, dates and names come from the case or the pack. The message does not round or convert them.

| Outcome | Not this | This |
| --- | --- | --- |
| `not_satisfied` | "A loan for operations wholly outside the territory needs the concurrence of each institution that provides similar credit, on or before the date of the loan." | "The concurrence of FCS-2 is dated 2026-03-04, after the loan date 2026-03-01." |
| `unable_to_determine` | "A State licensed or State certified real estate appraiser must do a required appraisal." | "The credential of the appraiser is not recorded." |
| `review_required` | "The lender gives prompt written notice of its decision." | "A reviewer must judge whether a notice 21 days after the decision is prompt." is wrong ("must"). Write: "The notice is dated 21 days after the decision; a reviewer judges whether that is prompt." |
| `satisfied` | the requirement sentence | "Each of the 2 listed institutions concurred on or before the loan date." |
| `does_not_apply` | the requirement sentence | "The operations are wholly within the territory." |

The sentence of the requirement stays in the catalog (`requirement`) and in the specification.

## F2. The template catalog

`compliance_common/templates/catalog/<key>.yaml`. The limits are words.

Rule entry:

| Key | Limit | Content |
| --- | --- | --- |
| `cite` | no repeat | The citations of the requirement, in the order of the specification. |
| `requirement` | 25 | One sentence. Not printed in the report. Kept for the specification index and for the option that prints the requirement. |
| `action` | 14 | What closes the finding. An instruction to the person in `who`. |
| `refer` | retired | The sheet no longer prints it. A regime plan removes the key when it brings the regime to the marker 2. |
| `who` | fixed list | `loan officer`, `loan operations`, `credit analyst`, `closing staff`, `underwriting`, `credit operations`, `compliance reviewer`. |

Field entry (one for each fact that the evaluator can report as missing):

| Key | Limit | Content |
| --- | --- | --- |
| `label` | 6 | A noun phrase that a loan officer knows. No field path. |
| `source` | fixed list | Where to get it: `customer`, `loan file`, `closing file`, `appraisal`, `credit report`, `other institution`, `institution records`. |
| `why` | 14 | The reason: what the fact decides. Not an instruction. It does not start with "The loan officer must" and does not have "must record". |
| `route` | `customer` or `refer` | Unchanged. Only a `customer` fact can become a request to the customer. |

Example:

```yaml
  - match: concurrence_date
    rule: TERR-*-CONCURRENCE
    route: refer
    source: other institution
    label: the date of each concurrence
    why: A concurrence after the loan date does not count.
```

## F3. The examiner findings of one regime

```text
### <agent name>: <classification> (<result>)

<examiner narrative, at most 80 words>

- **<RULE-ID>** (<citations>) <outcome words>: <message> Action: <action>
```

- One line for each finding. No finding is left out, cut or merged with another, except by the grouping rule below.
- The heading holds the classification and the result. A line does not repeat them.
- `<citations>` is the `cite` of the catalog, compressed with no loss: one entry for each section, then its paragraphs. `12 CFR 1003.4(a)(12)(i); 12 CFR 1003.4(a)(12); 12 CFR 1003.2(b)(2)` becomes `12 CFR 1003.4(a)(12)(i), (a)(12); 1003.2(b)(2)`. The part number is repeated only when it changes.
- The printed citations of one line have at most 15 words (orchestrator decision, 2026-12-13). When the compressed `cite` is longer, the line prints the governing section: the first entry of the `cite` that is a section of the Code of Federal Regulations or of the United States Code (not a comment of Supplement I, a Federal Register page or an appendix), with its paragraphs cut to their first two levels and each written once, then `and <n> more in the record`, where `<n>` is the number of the other entries of the `cite`. When the `cite` has no such section, the line prints its first entry and the count. The decision record and the catalog keep each authority. Why: the audit gave each requirement its own authorities, and a finding line that printed all of them had up to 207 words; the line points to the regulation, and the record holds the list.
- `<outcome words>` is `not satisfied`, `unable to determine`, `review required` or `not eligible`.
- A subject ID follows the rule ID when the record has subjects: `**YBS-AGE** (subject B2)`.
- The line has no requirement sentence, no "Basis" and no "Effect".
- One line is at most 60 words.
- Grouping: when a regime has more than 12 findings, the `unable_to_determine` findings whose message only names facts that are not recorded become one line: `- Unable to determine, <n> rules: <RULE-ID> (<citations>), ... Not recorded: <labels>. Action: Record these facts and run the review again.` Each rule ID is in the line. The grouping of the HMDA register items by section stays as it is.
- Limits for the finding lines of one regime: at most 420 words when it has 12 findings or fewer (with the narrative of 80 words, one page); at most 900 words in each case (two pages). A section over a limit is never cut: the result has `over_page: true` and the batch reports it.

## F4. The loan-officer sheet of one regime

It answers two questions: what to get, and why.

```text
**<regime title>**

Get:
- <label> (from <source>): <why> [<RULE-ID>]

Do:
- <action> [<RULE-ID>]

With others:
- <who>: <RULE-ID>, <RULE-ID>
```

- "Get" has one line for each missing fact that is a request to the customer (`route: customer`, kind G or V as today), and for each other missing fact whose rule has `who: loan officer`. A fact that the applicant may decline says so: "The applicant may decline; record the decline."
- "Do" has one line for each finding with `who: loan officer` that no missing fact explains. The text is the `action` of the rule.
- "With others" has one line for each other `who`, with the rule IDs only. The examiner findings hold the detail.
- A part with no line is not printed. A regime with no line is not printed.
- The routing rule does not change: a finding about what the institution did never becomes a request to the customer.
- One line is at most 30 words. The sheet of one regime is at most 250 words (half a page).

## Both on one page

For `sample_loan.json`, the sheet, the narrative and the finding lines of each regime are together at most 500 words: one printed page for both readers. For the loan in which every regime fails, the limits of F3 and F4 hold: half a page for the loan officer and at most two pages for the examiner, for each regime. `plans/archive/regaudit/tools/measure.py` measures both loans.

## F5. What a model writes

For a regime, the model writes one thing: `examiner_narrative`.

- At most 80 words, two to four sentences, plain text.
- It gives the classification and the result as the record gives them, names the decisive findings by rule ID, and says what stays open.
- The other rules of the Output Contract stay: each sentence comes from the record, no new number or date, a citation only from the authorities of the record.

Code writes everything else: `reasoning` (from the rule results, as the code-written narrative of today), `data_gaps_followups` (from the missing facts), the finding lines and the sheet. The option `templates: model` is retired: no model writes a finding line again in other words. `templates` in `agents.yaml` is accepted and has no effect; the runner logs one warning.

The narrative role keeps its summary of at most 150 words.

## F6. What a model request holds

- JSON for a model is compact: no indent.
- The model gets a narration view of the decision record: each finding rule with its message and its authorities (citation and quote); each other rule with its ID and outcome only; the missing facts; the classification, the result and the status. The full record stays in the result and in the logs.
- No request of the auditor role holds the results of the domain agents or their cases. The seeded tool call of a role with `NARRATE_CASE = False` carries the case ID and the sha256 of the input, not the input.
- The audit input holds only what a rule of the auditor reads.
- Bound: on both shared loans the largest request of each role, with each provider client, is at most 60 000 bytes. The guard bound of the live parity tests is 100 000 bytes for each role, and the auditor has no bound of its own.

## F7. The interface that the measurement reads

`compliance_common/templates/report.py` has one function that gives the printed parts of one regime result. `build_report` prints what this function gives, so the measurement and the report cannot differ.

```python
regime_view(key, result) -> {
    "heading": str,          # "<agent name>: <classification> (<result>)"
    "narrative": str,        # the examiner narrative
    "findings": [str],       # the printed finding lines of F3, after the grouping
    "finding_count": int,    # the number of findings before the grouping
    "sheet": [str],          # the printed lines of the loan-officer sheet of F4; empty when the regime prints no sheet
    "over_page": bool,       # the finding lines are over the limit of F3
}
```

`plans/archive/regaudit/tools/measure.py` runs each regime for both shared loans with a backend that answers with no text, so the code-written narrative is measured, and it measures the model requests with the scripted provider clients of the tests. The runner keeps the backend method names `complete_seeded` and `complete_with_tool`.

## Order of work

The opening steps of `regaudit` change the shared code and give each regime the marker `narrative_contract: 1` in `regime.yaml`. A regime with the marker 1 is held to the structure of F3 and F4 but not to the word limits of F1 and F2. A regime plan brings its regime to F1 and F2 and sets the marker to 2. The closing steps require the marker 2 for each regime.
