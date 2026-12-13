---
gist: "Read me when: a narrative, a report or a model request is too long, a request guard rejects a request for its size, or you want to raise a byte bound."
---

# Why the narratives and the model requests were long

- 2026-12-11 — Measured on the code of that date (18 regimes, before plan `regaudit`). The report of the sample loan had 2 043 words for 13 findings. The report of the loan in which each regime fails had 18 072 words for 243 findings. The largest request to a model was the request of the auditor: 158 685 bytes offline, 171 000 to 244 000 bytes in the live runs of 2026-12-10.
- **The cause was the forms, not the model.** An examiner finding stated the requirement of the regulation, then the condition in almost the same words, then a fixed sentence on the basis and one on the effect. The loan-officer text did the same. Ten regimes had one fixed message for each rule, so "Condition" could only repeat "Requirement". The text that a model wrote was a small part.
- **The cause of the large request was its content.** The narratives were 11 to 18 percent of the auditor request. The rest was each satisfied rule and each authority with its quote, for each regime. A narrator does not need them: the decision record keeps them.
- **Raising the bound hid the cause.** The bound of the auditor request went from 100 000 to 250 000 bytes on 2026-12-10 to make the live run pass. Measure what a request holds before you raise a bound.
- **The rule that the owner set (2026-12-11): point to the regulation, do not explain it.** The examiner text names the paragraph and says what the record shows. The loan-officer text says what to get and why. Both fit on a printed page for one regime. The quote of the paragraph stays in the decision record.
- A prototype of one-line findings cut the examiner text of the worst case from 14 027 to 7 580 words with no change of a rule. The rest of the reduction needs a message for each outcome in each regime.
- The premise is `docs/design/point-to-the-regulation.md`, and the forms and limits (F1 to F6) are in `docs/regimes.md`, "The forms of a result". The measurement tool is `plans/regaudit/tools/measure.py` (under `plans/archive/regaudit/` after the run). The old form had `templates: model`, which is retired; the findings of one regime are now one line each, and the bound of a model request is 60 000 bytes.
