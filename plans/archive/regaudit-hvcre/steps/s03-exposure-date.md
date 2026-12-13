---
id: s03-exposure-date
status: done
depends_on: [s02-reclass-conditions]
touches:
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_mcp/hvcre/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:10:21Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The date rules test the day of closing or of a material change, and the FCA implementation date is a policy requirement

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- HVCRE-EFFECTIVE tests the exposure date: the closing day, or the later day of a material change. Add an authority from the pinned 89 FR 25117 (page 25128) with the quote "the institution must treat the loan as a new exposure and reevaluate the exposure".
- Define the facts `material_change_after_closing` and `material_change_date`: a modification of the loan or an alteration of the project that materially changes the underwriting (an increase of the loan amount, a change of the size and scope of the project, removal of the 15 percent capital).
- Add the outcome `unable_to_determine` to HVCRE-EFFECTIVE: the loan closed before 2025-01-01, and the case does not record whether a material change occurred, or records one with no date. A fact that is not recorded never gives `does_not_apply`.
- Add the requirement HVCRE-IMPLEMENTATION (basis `institution_policy`, mark P, the same three outcomes, the same test with 2026-01-01). Its authority is the pinned FCA page, with the quote "we extended the implementation date until Jan. 1, 2026". `does_not_apply` gives Non-HVCRE.
- State in "Scope" that paragraph (3) still names January 1, 2025, that the later date is FCA guidance which the institution adopts as policy, and that `loan_date` is the day of closing (FCA page: "A loan is considered to be made when it closes").

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of both date rules for a loan that closed in 2024, in 2025 and in 2026, each with no material change, with one in 2026, and with the fact not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec`
Result: both passed (11 requirements). Date: 2026-12-12.
The issue file and the manifest needed no change: s01 recorded both entries, and the manifest already pins `fr-89-25117` and `fca-hvcre-faq`. `revision` stays 3 (s02 raised it).

## Resume notes

(none)
