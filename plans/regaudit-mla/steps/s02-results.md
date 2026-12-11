---
id: s02-results
status: pending
depends_on: [s01-issues]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The specification states the result mapping, the rate limit by type of credit and the lookback readings

Write for an agent with no chat history.

## Read first

- `plans/regaudit-mla/goal.md` and `plans/regaudit-mla/plan.md`.
- `plans/regaudit/reference/audits/mla.md`: the findings MLA-F03, MLA-F04, MLA-F05, MLA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 5.
- Add a section "Results" that maps rule outcomes to the classification, the compliance result and the status. With the classification `Unable To Determine`, a `not_satisfied` cost, information or term rule gives `Potential Issue`.
- In "Results", a status rule with `unable_to_determine` gives `Potential Issue` and the status `Unable To Determine`, also when the classification is `Not Covered`. A `not_satisfied` status rule stays Non-Compliant.
- MLA-RATE-CAP: closed-end credit needs `mapr`; open-end credit needs `mapr` at the opening and tests each recorded billing cycle; a missing necessary value is `unable_to_determine`. Correct the out-of-scope line about billing cycles.
- In MLA-STATUS-NO-LOOKBACK, record items 1 and 2 of MLA-F16 as readings (a query on the obligation date; a status date before the obligation date).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probes G1, G2, P2, P2b, P4, P4b and P4c each have one outcome and one result that the specification states.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
