---
id: s05-rural-home
status: pending
depends_on: [s04-financed-purpose]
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# ELIG-RURAL-PRICE gives no failure for an unrecorded fact, and the rural home rules cite (a)(2)

Write for an agent with no chat history.

## Read first

- `plans/regaudit-elig/goal.md` and `plans/regaudit-elig/plan.md`.
- `plans/regaudit/reference/audits/elig.md`: the findings ELIG-F05, ELIG-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`.
- The pinned text in `compliance_mcp/elig/pack/sources/`. It is your only regulation text.

## Change

- ELIG-RURAL-PRICE above the 75th percentile: `review_required` when the determination of the lender is recorded as true, `not_satisfied` when it is recorded as false, `unable_to_determine` when it is not recorded.
- Add 613.3030(a)(2) as an authority of ELIG-RURAL-AREA. ELIG-RURAL-HOMEOWNER uses the word of the text, "resides" (ELIG-F14 items 1 and 2).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- ELIG-RURAL-PRICE states the outcome for the probe P6.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
