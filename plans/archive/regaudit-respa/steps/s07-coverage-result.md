---
id: s07-coverage-result
status: done
depends_on: [s06-disclosure-timing]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:49:43Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Coverage holds the creditor condition and the limits of refinancing, and the result mapping is written

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F10, RESPA-F11, RESPA-F22, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- RESPA-F10: in RESPA-EXEMPT-TRANSACTION, quote the definition "Refinancing", the pinned 12 CFR 1026.20(a) and the preamble of the pinned 59 FR 6506 ("the transaction is not covered"). State that the first assignment of a dealer loan is not a secondary market transaction.
- A recorded change of one of the five kinds of the definition, with the same lender and the conditions of its paragraph recorded as met, is `does_not_apply`. A new lender, or conditions recorded as not met: `applies`. A fact that is not recorded: `unable_to_determine`.
- RESPA-F11: extend the (1)(ii)(D) quote of RESPA-COVERAGE-LENDER to the whole sentence with the State agency exclusion. The (D) path needs a recorded creditor that is not a State agency or instrumentality.
- Add a section "Classification and result" that states the mapping of `rules.py`. A recorded failure with coverage not determined gives Potential Issue (RESPA-F22).
- RESPA-F25: in RESPA-EXEMPT-TRANSACTION, say "permission is required" and remove "and obtained", because no fact records it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec`. Result: both commands pass (26 requirements). Date: 2026-12-12.

## Resume notes

(none)
