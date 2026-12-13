---
id: s02-open-end-timing
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:00:11Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# A credit score disclosure for an open-end plan comes before the first transaction

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F01, FCRA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 5.
- In FCRA-CSD-TIMING, a (d) or (e) notice on an open-end plan comes before the first transaction. A notice on that day is in time only when the case records that it came before the transaction.
- For the (f) notice and for closed-end credit, a notice on the day of consummation or of the first transaction is in time.
- Mark as choices of the product the points of FCRA-F16 in FCRA-CSD-TIMING, FCRA-RBP-NOTICE-TIMING and FCRA-RBP-CUTOFF-RECALCULATION.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- FCRA-CSD-TIMING states the outcome for each kind of notice on the day of the first transaction and on the day of consummation.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`. Result: both parts passed (22 requirements). Date: 2026-12-12.
The manifest needed no change. No audit difference with the pinned text.

## Resume notes

(none)
