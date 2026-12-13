---
id: s03-pm-file-duties
status: done
depends_on: [s02-coverage]
touches:
  - specs/regimes/elig.md
  - specs/regimes/issues/elig.md
  - compliance_mcp/elig/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:32:20Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The three processing and marketing file rules keep each duty of 613.3010(d)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F01, ELIG-F02, ELIG-F03, ELIG-F13, ELIG-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/elig.md`, part "Known issues review", and `specs/regimes/issues/elig.md`: the deferred issues "ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT when path 1 is recorded and not shown", "A loan that did not close". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`.
- The pinned text in `compliance_mcp/elig/pack/sources/`. It is your only regulation text.

## Change

- ELIG-PM-INTEGRATION applies when the lender relies on path 5, or when path 5 is the only path that the recorded facts meet. It gives `does_not_apply` only in the other cases. Make the sentence "ELIG-PM-INTEGRATION read that recorded path" agree.
- ELIG-PM-DOCUMENTATION and ELIG-PM-INTENT give `does_not_apply` only for an individual. A legal entity gets both rules on each path. An unrecorded `borrower_type` gives `unable_to_determine`. Close the issue of path 1.
- Before the loan is made (`loan_closed: false`), a record of no documentation gives `unable_to_determine`; `not_satisfied` needs a made loan. State what an absent `loan_closed` gives.
- State the reading of "the time a loan is made" with the quote of 73 FR 30460 at 30474 (question 2): before the lender disburses money to a borrower with a legal obligation to repay. The closing date is the recorded date for it.
- Add the 613.3010(d) lead-in as an authority of the three rules. Each checks the file for the record that the procedures of the institution produce. The factors of (d)(3) are examples of "all relevant facts and circumstances". Conflicting path 4 facts (probe B5) give `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The three rules state the outcome for the probes P2, P2b, P3 and P4, and ELIG-PM-ELIGIBILITY for the probe B5.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec`. Result: both commands exit 0 ("ok elig: 22 requirements", "22 requirements traced (stage spec)"). Date: 2026-12-12.

Changes: issue file (path 1 entry now applied; "A loan that did not close" gives the absent-flag outcome; new entry for the (d) lead-in and conflicting path 4 facts). Specification: ELIG-PM-DOCUMENTATION, ELIG-PM-INTENT (legal entity on each path, `does_not_apply` only for an individual, no-closing outcome, reading of "made", lead-in authority), ELIG-PM-INTEGRATION (applies when path 5 is the only path met), ELIG-PM-ELIGIBILITY (conflict gives `unable_to_determine`). The manifest needed no change: `fr-73-30460` was pinned already.

## Resume notes

(none)
