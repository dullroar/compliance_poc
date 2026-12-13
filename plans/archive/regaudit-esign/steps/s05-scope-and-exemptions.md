---
id: s05-scope-and-exemptions
status: done
depends_on: [s04-statements-and-facts]
touches:
  - specs/regimes/esign.md
  - specs/regimes/issues/esign.md
  - compliance_mcp/esign/pack/manifest.yaml
  - compliance_common/templates/catalog/esign.yaml
lane: none
gate: python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T03:19:17Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The specification names exempt records, the texts it does not pin and receipt facts for each record

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F05, ESIGN-F06, ESIGN-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- Add the term "exempt record" and the pinned 12 CFR 1002.4(d)(2), with its quote, as an authority of ESIGN-CONSENT-AFFIRMATIVE. That rule, ESIGN-CONSENT-NOT-WITHDRAWN and ESIGN-ACCESS-DEMONSTRATION do not count a record that the case records as exempt. A fact that is not recorded means not exempt.
- Add "Out of scope" lines for the notices of 15 U.S.C. 7003(b)(2)(B) after origination and for 7004(d)(1) and 12 CFR 1026.17, each with a pointer to its issue entry.
- ESIGN-RECEIPT-ACKNOWLEDGMENT reads the receipt facts of each record, because 7001(c)(2)(B) is a rule for each record. `consent.given` means a consent to the use of that record.

## Rules of this kind of step

- Orchestrator, 2026-12-12: `tests/test_esign_evaluator.py` (`test_each_catalog_cite_is_the_citations_of_the_requirement`) checks that the `cite` of each catalog entry joins the cites of its requirement, and the gate of this step runs it. When you add, remove or change an authority of a requirement, change the `cite` of that entry in `compliance_common/templates/catalog/esign.yaml` to match, in the same step. Change nothing else in the catalog: the step `c01-catalog` does the rest.
- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the prompt, and the catalog except the cite rule above. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification gives probe P14 the outcome `satisfied` when the case records the appraisal notice as exempt.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec`
- Result: `ok esign: 20 requirements`; `ok esign: 20 requirements traced (stage spec)`. The cite test `tests.test_esign_evaluator -k cite` passes.
- Date: 2026-12-12

## Resume notes

(none)
