---
id: s08-scope-and-cites
status: done
depends_on: [s07-adverse-score-items]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:06:49Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The Scope names the definitions and the result of a loan with no notice due, and each authority cites its own paragraph

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F04, FCRA-F09, FCRA-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- In "Scope", say that the case records the classifications of 1022.71, and that 1022.71(n) and (o) give the meaning of the direct comparison fact (FCRA-F04).
- In "Scope", the result is `Not Applicable` only when no rule is `satisfied`, `not_satisfied` or open. Update the issue entry "A loan with no duty to test" (FCRA-F13).
- Change the four parent cites of FCRA-F09 to the child paragraph, and remove the duplicate authorities that step r04 added. Update the issue entry "Citations in code-written wording with no authority".
- Extend the quote of the graph item in the two content rules past "a minimum of six bars" (issue "Graphs of score distribution"), and close that entry.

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

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`. Result: pass (22 requirements; run as two commands). Date: 2026-12-12.

## Resume notes

(none)
