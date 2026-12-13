---
id: s04-transaction-terms
status: done
depends_on: [s03-independence]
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
claimed_at: "2026-12-12T23:48:48Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The transaction value and the business loan are defined as the text and the FCA read them

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F05, CEV-F07, CEV-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- Quote 614.4240(u)(2) and (u)(3). In "Terms", the transaction value of a loan is (u)(1). For a lease with real property collateral CEV-APPRAISAL-REQUIRED is `unable_to_determine`. Pools of loans go under "Out of scope" (CEV-F05).
- CEV-APPRAISAL-REQUIRED: quote 614.4240(e) and, from the pinned 59 FR 46725, "The exemption is not intended to ease credit requirements for real estate investors or passive landowners." (CEV-F07 item 5, CEV-F11).
- `business_loan` is true only when the borrower is named in 614.4240(e) and the credit finances a farming enterprise or another business activity. A consumer purpose (personal, family or household, also a rural home) is not a business loan. Name this the more restrictive reading.
- A `business_loan` fact that is not recorded does not meet exception 2. State this outcome in CEV-APPRAISAL-REQUIRED (CEV-F11).
- Correct the cite "614.4260(c)(5)-(7)" to "614.4260(c)(5)". Make one authority from each pair with one cite in CEV-EXCEPTION-DOCUMENTED and CEV-FEE-APPRAISER-ENGAGEMENT (CEV-F07 items 1 and 2).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification gives the outcome of CEV-APPRAISAL-REQUIRED for the probe P4, and for a loan of $600,000 with `business_loan` true, false and not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec`. Result: both checks pass (24 requirements). Date: 2026-12-12. `manifest.yaml` needed no change: source `fr-59-46725` is already pinned.

## Resume notes

(none)
