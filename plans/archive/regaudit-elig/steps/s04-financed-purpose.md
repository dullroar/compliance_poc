---
id: s04-financed-purpose
status: done
depends_on: [s03-pm-file-duties]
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
claimed_at: "2026-12-12T22:33:44Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The rules read what the loan and the other credit finance

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F04, ELIG-F07, ELIG-F16, ELIG-F19, ELIG-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/elig.md`, part "Known issues review", and `specs/regimes/issues/elig.md`: the deferred issues "ELIG-NONFARM-PURPOSE and the preferred part-time farmer". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`.
- The pinned text in `compliance_mcp/elig/pack/sources/`. It is your only regulation text.

## Change

- Add the fact `other_credit_kinds` (`mortgage`, `family_needs`, `other`). ELIG-TOTAL-AGRICULTURAL: the preferred position satisfies the rule only when each kind is a mortgage or family needs; kinds not recorded give `unable_to_determine`, never a pass.
- ELIG-NONFARM-PURPOSE, preferred part-time farmer whose business is essentially other than farming: `review_required` when each kind is a mortgage or family needs, `not_satisfied` with the kind `other`, `unable_to_determine` when the kinds are not recorded.
- Add ELIG-PM-BASIS (mark V, authority the 613.3010(a) lead-in) and a fact that records whether the loan finances a processing or marketing operation. For each basis except `processing_marketing`: no gives `satisfied`, yes `not_satisfied`, not recorded `unable_to_determine`. Add it to "Order of the rules".
- ELIG-TOTAL-AGRICULTURAL gets one authority with one joined quote of 613.3005 (ELIG-F16). Its text states that 613.3005 is a limit on the scope of financing, not only an objective, and names 62 FR 4429 at 4436 (question 7, ELIG-F23).
- Both 613.3005 rules state: an aquatic purpose counts with the agricultural purposes, for the bases `farmer` and `aquatic`; other credit is credit for a need that is not agricultural and not aquatic. Name 613.3000(b) and 62 FR 4429 at 4436 (question 6).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- ELIG-PM-BASIS has an outcome for each value of its fact, and ELIG-TOTAL-AGRICULTURAL for the probe P5.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec`
Result: `ok elig: 23 requirements` and `ok elig: 23 requirements traced (stage spec)`. Date: 2026-12-12.
Note: `manifest.yaml` needs no change: the sources `fr-62-4429` and `ecfr-12-cfr-613-3010` are already pinned. The new facts are `other_credit_kinds` and `finances_processing_marketing`. The schema and the code follow in later steps. `revision` stays 3.

## Resume notes

(none)
