---
gist: "Read when: changing which regulation text a narrator or auditor gets, the authorities of a decision record, or the citation checks."
---

# The record carries its authority

- **Constraint.** A narrator that gets the full regulation text must find the applicable part. It can cite a paragraph that no rule used.
- **Choice.** The export of each specification is a hashed file of the rule pack, `authorities.yaml`. Each decision record holds, for the rules that it holds, the citation, the quote, the source hash and the issue date. The narrator, the auditor and the narrative role get no other regulation text. A citation that the record does not have is a violation: one retry, then code writes the text. The audit rule `AUD-AUTHORITY` checks the authorities of each record.
- **Option.** `include_regulations: true` also puts the full pinned text into the prompt. It is for a comparison run. The default is off.
- **Reason.** The certainty of a narrator comes from code, not from a longer prompt. A changed quote changes the pack hash and the decision ID.
- **What would contradict it.** Regulation text that reaches a model by default from a source other than the record. A rule that gives a record with no authority for a regulatory result. A citation check that accepts a paragraph that the record does not have.

See [code decides, agents narrate](./code-decides-agents-narrate.md).
