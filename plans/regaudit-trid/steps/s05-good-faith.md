---
id: s05-good-faith
status: pending
depends_on: [s04-coverage]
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
claimed_by: ""
claimed_at: ""
evidence: ""
---

# TRID-TOLERANCE leaves out services not performed, counts lender credits and does not pass an untested charge

Write for an agent with no chat history.

## Read first

- `plans/regaudit-trid/goal.md` and `plans/regaudit-trid/plan.md`.
- `plans/regaudit/reference/audits/trid.md`: the findings TRID-F02, TRID-F06, TRID-F09, TRID-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/audits/trid.md`, part "Known issues review", and `specs/regimes/issues/trid.md`: the deferred issues "TRID charges of (e)(3)(iii)". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/trid.md` and `specs/regimes/issues/trid.md`.
- The pinned text in `compliance_mcp/trid/pack/sources/`. It is your only regulation text.

## Change

- The disclosed total of the ten percent group holds only the estimates of services that were performed (comment 19(e)(3)(ii)-5, new fact `service_performed`). When the fact is not recorded and the actual amount is 0, both cases are tested; a changed outcome gives `unable_to_determine`.
- Lender credits (comments 19(e)(3)(i)-5 and -6): a shortfall of the credits that the consumer received against the disclosed total, or a documented revised total, is an excess of the zero tolerance group.
- A charge of the category `no_tolerance_bona_fide` needs a recorded fact that the estimate was consistent with the best information reasonably available, and that it is bona fide when paid to the creditor or an affiliate. Not recorded gives `unable_to_determine`.
- State the reading "a revised amount replaces the disclosed amount" and mark it "more restrictive" (TRID-F09). Add one sentence: when the group facts are not recorded and the excess differs by group, the result gives the range (TRID-F12 (d)).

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

- The specification states the outcome of the probes P3, P4 and P9.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
