---
id: s03-time-order
status: done
depends_on: [s02-consumer-purpose]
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
claimed_at: "2026-12-13T03:16:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The consent, the confirmation and the change rules need a recorded order of events

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F02, ESIGN-F03. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- ESIGN-CONSENT-AFFIRMATIVE is `satisfied` when the consent is before the date of the first electronic-only required record, or on that date when the case records that the consent came first. The same date with no recorded order gives `unable_to_determine`.
- Apply the same rule to the confirmation date of ESIGN-ACCESS-DEMONSTRATION.
- ESIGN-CHANGE-NEW-DEMONSTRATION gets the authority 15 U.S.C. 7001(c)(1)(C)(i) with its quote. `satisfied` needs a new confirmation on or after the change and after the revised statement. Before either gives `not_satisfied`; the same day with no recorded order gives `unable_to_determine`.
- Apply the same-day rule to the dates of the two dated change rules against the next electronic record. Record in the issue file that "on or before the date of the next electronic record" is a reading: the text states no time.
- Name the facts that record the order: a `time` on the items of `electronic_records` and on each confirmation, or one order flag as `statement.given_before_consent`.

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

- The specification states the outcome of each of the probes P1, P1b, P3, P3b, P12 and P16.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec`. Result: `ok esign: 20 requirements` and `ok esign: 20 requirements traced (stage spec)`. Date: 2026-12-12. The cite test `test_each_catalog_cite_is_the_citations_of_the_requirement` also passes.

## Resume notes

(none)
