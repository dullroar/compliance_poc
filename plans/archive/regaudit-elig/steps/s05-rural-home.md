---
id: s05-rural-home
status: done
depends_on: [s04-financed-purpose]
touches:
  - specs/regimes/elig.md
  - specs/regimes/issues/elig.md
  - compliance_mcp/elig/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions elig
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:35:17Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rural home rules give no failure for a fact that is not recorded or not settled, and cite (a)(2)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F05, ELIG-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/elig.md`, part "Known issues review", and `specs/regimes/issues/elig.md`: the deferred issues "ELIG-RURAL-PRICE above the 75th percentile". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`.
- The pinned text in `compliance_mcp/elig/pack/sources/`. It is your only regulation text.

## Change

- ELIG-RURAL-PRICE above the 75th percentile: `review_required` when the determination of the lender is recorded as true, `not_satisfied` when it is recorded as false, `unable_to_determine` when it is not recorded.
- State with 62 FR 4429 at 4439 (question 9) that the lender can determine a home above the line to be moderately priced, with documentation, and that a reviewer judges the documentation.
- Add 613.3030(a)(2) as an authority of ELIG-RURAL-AREA. ELIG-RURAL-HOMEOWNER uses the word of the text, "resides": the fact is residence in a rural area when the loan is made (ELIG-F14 items 1 and 2).
- ELIG-RURAL-HOMEOWNER, borrower who does not reside in a rural area: `review_required` when the borrower will occupy the financed home as principal residence, `not_satisfied` when not, `unable_to_determine` when that fact is not recorded (question 5).
- Name 66 FR 28641 at 28642 and "rural residents" of 12 U.S.C. 2019(b)(1) in the text of ELIG-RURAL-HOMEOWNER. Do not add them as authorities.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.
- Distinct cites, for the whole specification (not only the requirements of this step): within one requirement, each authority has its own `cite`. When two quotes come from the same paragraph, add the point of each quote to its cite, for example "12 CFR 1024.17(c)(1)(i), cushion" and "12 CFR 1024.17(c)(1)(i), escrow shortage". Change only the cite, never the quote. The catalog step joins these cites, and the wording check rejects a repeated cite.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- ELIG-RURAL-PRICE states the outcome for the probe P6, and ELIG-RURAL-HOMEOWNER for a borrower who will move to the financed home.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions elig`. Result: pass (each part run alone), 2026-12-12.

## Resume notes

(none)
