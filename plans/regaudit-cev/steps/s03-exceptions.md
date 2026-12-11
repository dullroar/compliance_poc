---
id: s03-exceptions
status: pending
depends_on: [s02-independence]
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The appraisal exceptions follow their definitions, and the transaction value is defined by transaction type

Write for an agent with no chat history.

## Read first

- `plans/regaudit-cev/goal.md` and `plans/regaudit-cev/plan.md`.
- `plans/regaudit/reference/audits/cev.md`: the findings CEV-F02, CEV-F05, CEV-F07, CEV-F08, CEV-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- CEV-APPRAISAL-REQUIRED: quote 614.4240(a). The abundance of caution exception is not met when a real property item records `lien_statutorily_required: true`. State the outcome when that fact is not recorded (CEV-F02, probe P2).
- Quote 614.4240(u)(2), (u)(3) and 614.4240(e). In "Terms", the transaction value of a loan is (u)(1). For a lease with real property collateral CEV-APPRAISAL-REQUIRED is `unable_to_determine`. Pools of loans go under "Out of scope" (CEV-F05, CEV-F07 item 5).
- Correct the cite "614.4260(c)(5)-(7)" to "614.4260(c)(5)". Make one authority from each pair with one cite in CEV-EXCEPTION-DOCUMENTED and CEV-FEE-APPRAISER-ENGAGEMENT (CEV-F07 items 1 and 2).
- CEV-APPRAISER-CERTIFIED: "When an appraisal is required and the transaction value is more than $1,000,000" (CEV-F08 item 1). Scope: a subsequent transaction is reviewed only for the need of an appraisal (CEV-F14 item 10).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification gives the outcome of CEV-APPRAISAL-REQUIRED for the probes P2, P4 and P5 of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
