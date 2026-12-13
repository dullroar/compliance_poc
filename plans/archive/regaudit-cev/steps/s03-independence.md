---
id: s03-independence
status: done
depends_on: [s02-exempt-property]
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
claimed_at: "2026-12-12T23:47:39Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The credit decision role and the property classes decide the independence rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F01, CEV-F03, CEV-F07. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/cev.md`, part "Known issues review", and `specs/regimes/issues/cev.md`: the deferred issues "CEV-EVALUATOR-INTEREST", "CEV-DIRECTOR-ROLE". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- CEV-APPRAISER-INDEPENDENCE: an evaluator who is recorded with a part in the credit decision (`part_in_credit_decision`) is engaged in the credit decision process. The outcome is `not_satisfied` (CEV-F01).
- CEV-APPRAISER-INDEPENDENCE and "Terms": a recorded lending role or missing qualification is `unable_to_determine` when the need for the appraisal or `primary_security` is not recorded. Say how a recorded interest is read. Change the entry "Appraiser rules when the need for the appraisal is not known" (CEV-F03).
- CEV-EVALUATOR-INTEREST, CEV-DIRECTOR-ROLE and CEV-OFFICER-ROLE: state the outcome for each property class (personal, intangible and exempt real property items; the primary security that is not exempt; other real property). An interest in the primary security cites 614.4255(c). Update the two deferred entries.
- Quote 614.4255(c) from its first words "Except as provided in", and quote 614.4255(b) with paragraph (b)(2) (CEV-F07 items 3 and 4).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of each of the four rules for the probes P1, P3a, P3b and Q4 of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec`
- Result: both checks ok (24 requirements; trace stage spec ok).
- Date: 2026-12-12
- Not changed: `compliance_mcp/cev/pack/manifest.yaml` (no change needed for the gate). The export of `pack/authorities.yaml` is outside `touches`; a later step must export the new quotes.

## Resume notes

(none)
