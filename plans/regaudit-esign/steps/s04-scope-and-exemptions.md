---
id: s04-scope-and-exemptions
status: pending
depends_on: [s03-statements-and-facts]
touches:
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_mcp/esign/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The specification names exempt records, the texts it does not pin, one consumer for each case and receipt facts for each record

Write for an agent with no chat history.

## Read first

- `plans/regaudit-esign/goal.md` and `plans/regaudit-esign/plan.md`.
- `plans/regaudit/reference/audits/esign.md`: the findings ESIGN-F05, ESIGN-F06, ESIGN-F07, ESIGN-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- Add the term "exempt record" and the pinned 12 CFR 1002.4(d)(2), with its quote, as an authority of ESIGN-CONSENT-AFFIRMATIVE. That rule, ESIGN-CONSENT-NOT-WITHDRAWN and ESIGN-ACCESS-DEMONSTRATION do not count a record that the case records as exempt. A fact that is not recorded means not exempt.
- Add "Out of scope" lines for the notices of 15 U.S.C. 7003(b)(2)(B) after origination and for 7004(d)(1) and 12 CFR 1026.17, each with a pointer to its issue entry.
- Scope says that a case holds the facts of one consumer, and points to the issue entry for a loan with two or more consumers.
- ESIGN-RECEIPT-ACKNOWLEDGMENT reads the receipt facts of each record, because 7001(c)(2)(B) is a rule for each record. `consent.given` means a consent to the use of that record.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification gives probe P14 the outcome `satisfied` when the case records the appraisal notice as exempt.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
