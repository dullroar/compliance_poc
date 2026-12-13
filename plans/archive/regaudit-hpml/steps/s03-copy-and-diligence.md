---
id: s03-copy-and-diligence
status: done
depends_on: [s02-open-periods]
touches:
  - specs/regimes/hpml.md
  - specs/regimes/issues/hpml.md
  - compliance_mcp/hpml/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:33:51Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The date of a copy is the delivery date, and prior sale facts need written source documents

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F03, HPML-F04. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`.
- The pinned text in `compliance_mcp/hpml/pack/sources/`. It is your only regulation text.

## Change

- HPML-APPRAISAL-COPY: the date of a copy is the delivery date. A mailed copy is delivered three business days after mailing, or at actual receipt if earlier. No waiver exists. Add an authority that quotes comment 35(c)(6)(ii)-1 of the pinned Supplement I.
- Name the new fact for the basis of the date of a copy (for example `delivery_basis` with the values `actual_receipt` and `mailed`).
- HPML-APPRAISAL-SECOND: add the authority 12 CFR 1026.35(c)(4)(vi)(A) with its first sentence as the quote, and the fact "the prior sale date and price come from written source documents". Without it, `does_not_apply` by dates and prices becomes `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification names both new facts and the outcome for each of their values.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec`
Result: `ok hpml: 8 requirements` and `ok hpml: 8 requirements traced (stage spec)`. Date: 2026-12-12.

## Resume notes

- `manifest.yaml` needed no change: Supplement I is already registered (step a11).
- New facts: `delivery_basis` (`actual_receipt`, `mailed`) and `prior_sale_source_documents`. Schema, code, tests and catalog follow in later steps.
- The Scope line "The official commentary ... The pack does not pin them" is now false for Supplement I. Step s05 owns the scope lines.
