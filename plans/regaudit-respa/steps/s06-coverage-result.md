---
id: s06-coverage-result
status: pending
depends_on: [s05-affiliated-business]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Coverage holds the creditor condition and the limits of refinancing, and the result mapping is written

Write for an agent with no chat history.

## Read first

- `plans/regaudit-respa/goal.md` and `plans/regaudit-respa/plan.md`.
- `plans/regaudit/reference/audits/respa.md`: the findings RESPA-F10, RESPA-F11, RESPA-F22, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- RESPA-F10: quote the definition "Refinancing" in RESPA-EXEMPT-TRANSACTION. A recorded change that the definition does not treat as a refinancing is `unable_to_determine`. State that the first assignment of a dealer loan is not a secondary market transaction.
- RESPA-F11: extend the (1)(ii)(D) quote of RESPA-COVERAGE-LENDER to the whole sentence with the State agency exclusion. The (D) path needs a recorded creditor that is not a State agency or instrumentality.
- Add a section "Classification and result" that states the mapping of `rules.py`. A recorded failure with coverage not determined gives Potential Issue (RESPA-F22).
- RESPA-F25: in RESPA-EXEMPT-TRANSACTION, say "permission is required" and remove "and obtained", because no fact records it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
