---
id: s02-coverage
status: done
depends_on: [s01-issues]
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
claimed_at: "2026-12-12T22:30:59Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# ELIG-COVERAGE separates the lenders of title III, and the defined terms of part 619 are quoted

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F06, ELIG-F08, ELIG-F20, ELIG-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/elig.md`, part "Known issues review", and `specs/regimes/issues/elig.md`: the deferred issues "ELIG-COVERAGE and a similar-entity participation under title III", "Meaning of agricultural and aquatic terms". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/elig.md` and `specs/regimes/issues/elig.md`.
- The pinned text in `compliance_mcp/elig/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3. ELIG-COVERAGE: title III gives `does_not_apply` only for a bank for cooperatives or an agricultural credit bank (619.9060, 619.9020). With an association or a Farm Credit Bank it gives `unable_to_determine`, and the other rules run.
- State the two causes of that outcome: a wrong record, or a participation in a title III loan. Add 12 CFR 614.4050(b)(2) as an authority, and an "Out of scope" line: such a participation follows the eligibility rules of the originating institution.
- ELIG-COVERAGE also states that an unrecorded `similar_entity_participation` gives `unable_to_determine`, that a similar-entity participation wins over title III, and why the 613.3005 quote is there. Quote 619.9060 or 619.9140 where the text uses their terms.
- Add the 619.9025 quote as an authority of ELIG-FARMER and name the definition of agricultural land in its text. In the issue entry, agricultural land is answered; the other terms stay open.
- Add a short "Result" section with the mapping from rule outcomes to classification and compliance result, as the code does it (ELIG-F20, probe C1). Scope: one borrower for each case. Give requirements the `los` field for AR-10 and AR-11, or delete the prose line (ELIG-F23).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- ELIG-COVERAGE states the outcome for the probes P1b and P1c, for an unrecorded similar-entity participation, and for one under title III.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py elig && PYTHONPATH=tests python3 scripts/trace_spec.py elig --stage spec`
Result: `ok elig: 22 requirements` and `ok elig: 22 requirements traced (stage spec)`.
Date: 2026-12-12.
Notes: no `los` field added. The prose line for AR-10 and AR-11 is deleted (issue entry "Result mapping and the pointers AR-10 and AR-11"). `manifest.yaml` needed no change: it already pins the part 619 and 614.4050 sources.

## Resume notes

(none)
