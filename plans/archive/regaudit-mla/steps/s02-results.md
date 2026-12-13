---
id: s02-results
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:26:05Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The specification states the result mapping, the rate limit by type of credit and the lookback readings

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F03, MLA-F04, MLA-F05, MLA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 5. Add a section "Results" that maps rule outcomes to the classification, the compliance result and the status. With the classification `Unable To Determine`, a `not_satisfied` cost, information or term rule gives `Potential Issue`.
- In "Results", a status rule with `unable_to_determine` gives `Potential Issue` and the status `Unable To Determine`, also when the classification is `Not Covered`. A `not_satisfied` status rule stays Non-Compliant.
- MLA-RATE-CAP: closed-end credit needs `mapr`; open-end credit needs `mapr` at the opening and tests each recorded billing cycle; a missing necessary value is `unable_to_determine`. Correct the out-of-scope line about billing cycles.
- In MLA-STATUS-NO-LOOKBACK, record items 1 and 2 of MLA-F16 as readings, and add the quote of 81 FR 58840, answer 10: a query for another purpose, such as the present status, is not a lookback.
- In "Order of the rules", state the decision of question 2: the two status rules do not run for a credit that a coverage rule removes, because 232.3(g)(1) defines a covered borrower only for a consumer credit transaction.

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

- Gate: `python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec`
- Result: both parts ran as separate commands. `ok   mla: 22 requirements` and `ok   mla: 22 requirements traced (stage spec)`.
- Date: 2026-12-12
- The manifest needed no change.

## Resume notes

(none)
