---
id: s06-each-consumer
status: done
depends_on: [s05-scope-and-exemptions]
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
claimed_at: "2026-12-13T03:19:54Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A case holds each consumer who got a required record only in electronic form, and the worst outcome of a consumer decides

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-esign/goal.md` and `plans/archive/regaudit-esign/plan.md`.
- `plans/archive/regaudit/reference/audits/esign.md`: the findings ESIGN-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/esign.md` and `specs/regimes/issues/esign.md`.
- The pinned text in `compliance_mcp/esign/pack/sources/`. It is your only regulation text.

## Change

- Scope and Terms say that a case holds the consent facts of each consumer to whom the lender gave a required record only in electronic form. The fact `electronic_recipient_count` records the number of these consumers.
- Name the facts: a list `consumers` with one entry for each such consumer (`id`, `consent`, `statement`, `hardware_statement`, `withdrawal`, `change`), and `recipients` on a record. A record with no `recipients` counts for each consumer. The single objects of today stay valid for one consumer.
- Each rule that reads these objects is decided for each consumer. The outcome of the rule is the worst one, in the order `not_satisfied`, `review_required`, `unable_to_determine`, `satisfied`, `does_not_apply`. The rule result names each consumer with that outcome.
- When `electronic_recipient_count` is not recorded, or the case holds fewer consumers than the count, ESIGN-CONSENT-AFFIRMATIVE is `unable_to_determine`, unless a recorded consumer gives `not_satisfied`. The consent of one consumer never serves for a second consumer.
- Add an "Out of scope" line: other law decides which consumer of a joint loan gets a record (for example 12 CFR 1026.17(d) and 12 CFR 1002.9(f), not pinned). Point to the issue entry.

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

- The specification states the outcome of ESIGN-CONSENT-AFFIRMATIVE for two consumers of whom one did not consent (`not_satisfied`) and for a case with no recorded count (`unable_to_determine`).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py esign && PYTHONPATH=tests python3 scripts/trace_spec.py esign --stage spec`. Result: both parts passed (20 requirements). Date: 2026-12-12. No authority changed, so the catalog cite needs no change.

## Resume notes

(none)
