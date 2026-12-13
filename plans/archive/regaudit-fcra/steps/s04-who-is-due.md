---
id: s04-who-is-due
status: done
depends_on: [s03-open-duty]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:02:31Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rules on who is due a notice follow the tiers and the documents in the file

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F03, FCRA-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fcra.md`, part "Known issues review", and `specs/regimes/issues/fcra.md`: the deferred issues "Tiered pricing with five or more tiers". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- In FCRA-RBP-REQUIRED the top group of the lender is a recorded fact. The text permits each group with two tiers or more and 30 to 40 percent of the tiers. With seven tiers it permits only the two top tiers (decision 4).
- A consumer in a tier of the smallest permitted group is due no notice. A consumer below the largest permitted group is due a notice. Between them, the recorded top group decides; when it is not recorded, the rule is `unable_to_determine` and names the fact.
- A recorded top group that is larger than the text permits does not remove a notice. Set the issue entry "Tiered pricing with five or more tiers" to applied, with decision 4.
- In FCRA-RBP-NOTICE-TIMING, "no notice" fails only when the case also records no credit score disclosure. State the outcome when the recorded approach and the document in the file differ (FCRA-F03).
- State the conflict of the credit score proxy method with a recorded "no score in the terms" (FCRA-F16).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- FCRA-RBP-REQUIRED states the outcome for 7, 10, 13, 15 and 20 tiers, with and without a recorded top group.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`
Result: `ok fcra: 22 requirements` and `ok fcra: 22 requirements traced (stage spec)`. Date: 2026-12-12.

## Resume notes

(none) The manifest needed no change. The specification names the new fact `pricing.top_group_tiers`; evaluator step `e04-tiered-top-group` adds it to the schema.
