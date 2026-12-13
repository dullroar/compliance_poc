---
id: s02-exempt-property
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_mcp/cev/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:01:00Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The abundance of caution exception is read for each real property item

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F02. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 4.
- CEV-APPRAISAL-REQUIRED: quote 614.4240(a). An item meets exception 3 when it records `lien_taken_in_abundance_of_caution: true` and `lien_statutorily_required: false`, and the case records `five_credit_factors_support_without_real_estate: true`. A fact that is not recorded does not meet it (probe P2).
- The credit factor fact is read without each item that is recorded as taken in an abundance of caution. State the FCA reading (86 FR 27308, named in the issue entry): the first lien of a long-term real estate loan is statutorily required.
- "Terms": an exempt real property item meets exception 3 or 4. The two exceptions give `does_not_apply` only when each real property item is exempt. Quote 614.4260(a): an exempt item needs a valuation.
- When another item makes the appraisal necessary, CEV-APPRAISER-LICENSED, CEV-APPRAISER-CERTIFIED, CEV-APPRAISER-INTERSTATE and CEV-APPRAISER-INDEPENDENCE read only the items that are not exempt. CEV-EXCEPTION-DOCUMENTED applies to an exempt item with no appraisal.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification gives the outcome of CEV-APPRAISAL-REQUIRED for the probe P2, for the probe P5 with the fact on each item and on one item only, and for an item that does not record the fact (never `does_not_apply` from exception 3).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec`. Result: both ok (24 requirements; run as two commands). Date: 2026-12-12.
The manifest needed no change. 86 FR 27308 is not pinned, so the specification does not cite it; the issue entry holds the FCA reading.

## Resume notes

(none)
