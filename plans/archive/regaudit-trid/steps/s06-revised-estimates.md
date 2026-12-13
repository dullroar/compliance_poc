---
id: s06-revised-estimates
status: done
depends_on: [s05-good-faith]
touches:
  - specs/regimes/trid.md
  - specs/regimes/issues/trid.md
  - compliance_mcp/trid/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T16:01:03Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A revised estimate below the original estimate does not lower the good faith baseline, except after a rate lock

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-trid/goal.md` and `plans/archive/regaudit-trid/plan.md`.
- `plans/archive/regaudit/reference/audits/trid.md`: the findings TRID-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`.
- The pinned text in `compliance_mcp/trid/pack/sources/`. It is your only regulation text.

## Change

- TRID-TOLERANCE, zero tolerance: for a documented revision the baseline is the larger of the disclosed and the revised amount. For the reason `interest_rate_dependent` the revised amount replaces the disclosed amount, also when it is lower (comment 19(e)(3)(iv)(D)-1; mark this part "more restrictive").
- Ten percent group: the baseline total is the larger of two totals: the disclosed amounts, and the amounts with each revision that counts. Lender credits: the smaller of the disclosed total and a documented revised total; a rate lock total replaces the disclosed total.
- A lower revised amount with the reason `interest_rate_dependent` replaces the disclosed amount with or without `revision_documented`. A lower revised amount with no recorded reason: both baselines are tested; a changed outcome gives `unable_to_determine` with the missing fact `revision_reason`.
- Add three authorities with quotes: comment 19(e)(3)(iv)-1 ("may use a revised estimate"), comment 19(e)(3)(iv)(D)-1 ("are compared to the revised points and lender credits"), and source `fr-82-37656` at 37682 ("the creditor is not required to use the decreased estimate").
- State that the result names each revised amount that was not used. A higher revised amount with no recorded reason or no recorded documentation is not used, as in revision 3.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of the probe P15 (`satisfied`) and of P15 with the reason `interest_rate_dependent` (`not_satisfied`, excess 100).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py trid && PYTHONPATH=tests python3 scripts/trace_spec.py trid --stage spec`
Result: `ok trid: 10 requirements`, then `ok trid: 10 requirements traced (stage spec)`. Date: 2026-12-12.

## Resume notes

(none)
