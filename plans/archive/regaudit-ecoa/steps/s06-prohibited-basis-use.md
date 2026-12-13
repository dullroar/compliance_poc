---
id: s06-prohibited-basis-use
status: done
depends_on: [s05-prohibitions]
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:49:05Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A recorded use of race, color, religion, national origin or sex is a failure with a regulatory basis

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- Add the requirement ECOA-PROHIBITED-BASIS-USE (basis `regulatory`, mark V) with the quote of 1002.6(b)(9) from the pinned file of 1002.6. Add its line to the Scope. It reads recorded facts only; "whether unlawful discrimination occurred" stays out of scope.
- The fact `prohibited_basis_use.considered` records that race, color, religion, national origin or sex, or a decision not to provide that information, was considered in an aspect of the credit transaction. The fact `prohibited_basis_use.permitted_by_law` records that a law permits or requires the use.
- Outcomes - `satisfied` when `considered` is recorded false; `not_satisfied` when it is true and `permitted_by_law` is not recorded true; `review_required` when both are true (a reviewer confirms the law); `unable_to_determine` when `considered` is not recorded.
- In the issue "ECOA evaluation duties not decided", record that 1002.6(b)(9) is now a requirement and that 1002.6(b)(1) and (3) to (8) stay `deferred`. State in the requirement that VMI-USE is the policy control and this rule is the duty of the regulation.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- `check_regime_spec.py ecoa` finds the quote of 1002.6(b)(9), and each of the two facts has an outcome for recorded true, recorded false and not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec`. Result: passed (10 requirements, traced at stage spec). Date: 2026-12-12. The manifest needed no change: 1002.6 is already pinned.

## Resume notes

(none)
