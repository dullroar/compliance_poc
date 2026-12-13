---
id: s06-annual-amounts
status: done
depends_on: [s05-payment-and-penalties]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:39:13Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The qualified mortgage limits use the amounts of the official interpretation for each year from 2024 to 2027

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F05, ATR-F06. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- In "Pack values", the pack holds one dated record for each year: points and fees tiers and dollar limits (3 percent tier, dollar tier, its limit, 5 percent tier, low tier, its limit), and the two price tiers, which equal the first two amounts.
- The amounts are - 2024: 130461, 78277, 3914, 26092, 16308, 1305. 2025: 134841, 80905, 4045, 26968, 16855, 1348. 2026: 137958, 82775, 4139, 27592, 17245, 1380. 2027: 143215, 85929, 4296, 28643, 17902, 1432. Compare each with the pinned source `fr-91-80837`.
- Add to ATR-QM-POINTS-FEES and ATR-QM-PRICE one authority for each year, with a quote of the tier lines of that year from the source `fr-91-80837`. The cite begins "91 FR 80837" and names the comment. A quote cannot cross a mark `[[Page ...]]`.
- Do not quote an amount from Supplement I - its 2025 line D prints $1,305, and 91 FR 80837 corrects it to $1,348. State this in "Pack values". A consummation date before 2024 or after 2027 gives `unable_to_determine`.
- State that `pack/annual_amounts.yaml` holds only these amounts (source type `reference_data`), and that the tolerances in `pack/thresholds.yaml` do not depend on the consummation date. A rule that needs a dated amount reports the missing fact `pack_amounts_for_consummation_date`, never `consummation_date`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The quotes of 1026.43(e)(3)(i) and (e)(2)(vi) with "(indexed for inflation)". They state the tiers; the new authorities give the amounts.
- A file outside `touches`. The gate command.

## Done when

- The probe cases R1, R2, P5a, P5b, P5c, P5d, P1 and P14 of the report each have an outcome that the specification states.
- Each amount of "Pack values" is in a quote of the source `fr-91-80837`.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec`.
Result on 2026-12-12: `ok atr: 29 requirements` and `ok atr: 29 requirements traced (stage spec)`. The two parts ran as separate commands; the second ran without the `PYTHONPATH=tests` prefix, because the shell refused the prefix.

## Resume notes

(none)
