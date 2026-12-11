---
id: s01-issues
status: pending
depends_on: []
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Record the open questions and the answers of the audit in the issue file

Write for an agent with no chat history.

## Read first

- `plans/regaudit-fcra/goal.md` and `plans/regaudit-fcra/plan.md`.
- `plans/regaudit/reference/audits/fcra.md`: the findings FCRA-F02, FCRA-F04, FCRA-F06, FCRA-F07, FCRA-F15, FCRA-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/fcra.md`, part "Known issues review", and `specs/regimes/issues/fcra.md`: the deferred issues "Content of 15 U.S.C. 1681g(f)(1)". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- Change `specs/regimes/issues/fcra.md` only. Add or update one entry for each finding. Record each owner question of this plan with its default.
- Record in the applied entry "A recorded failure while the duty is open" that the suite convention S-1 reverses it, with the probes Q1, Q2 and P3 (FCRA-F02).
- Extend "Definitions that the pack does not pin" with 1022.71(b), (c), (e), (m), (n), (o) and (p) (FCRA-F04), and with the question of 15 U.S.C. 1681a(k)(1)(B)(iv) (FCRA-F17).
- Add the open entry for the cutoff duty of a disclosure lender (FCRA-F06, P4b), and correct the sentence "issued on 2026-12-07" (FCRA-F15).
- Keep "Content of 15 U.S.C. 1681g(f)(1)" open; record the four items of the report and that the text is not pinned.
- Close "No deadline for the adverse action notice", "One notice for each credit extension" and "Timing in the statute and in the regulation" with the answers of "Known issues review".

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each finding of this step and each class 2 answer of "Known issues review" has an entry or a changed entry.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
