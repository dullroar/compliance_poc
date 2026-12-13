---
id: s06-facts-and-quotes
status: done
depends_on: [s05-capital-exclusion]
touches:
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_mcp/hvcre/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions hvcre
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:13:52Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A section "Facts of the case" defines each field in the words of the text

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F09, HVCRE-F10, HVCRE-F13, HVCRE-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/hvcre.md`, part "Known issues review", and `specs/regimes/issues/hvcre.md`: the deferred issues "HVCRE-EXCL-AGRICULTURAL sections that are not pinned". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- Add the section "Facts of the case" with one line for each field of `input.schema.json` and each new field, in the words of the text, and name the field in each requirement (HVCRE-F09). State that `facts_used` lists each recorded fact that a rule read (HVCRE-F16).
- Split `property.agricultural_land_bona_fide_farmer` into three supplied facts (land, needs, bona fide farmer under 12 CFR 613.3000), each with the quote of its pinned source.
- Extend the quote of paragraph (5) to the end of the sentence, and add the condition "in connection with the extension of the credit facility" to the bullet at `specs/regimes/hvcre.md:141` (HVCRE-F10).
- In HVCRE-EXCL-AGRICULTURAL, each purpose alone defeats the exclusion. Add an authority from the pinned 89 FR 25117 (page 25122) with the sentences that start "Loans made for land development purposes" and "Loans made for farm property construction", and define the fact in those words.
- Add three examples of the pinned FCA page to that fact as policy notes: center pivot irrigation is not land development; new vines are crop production; a demolition with no new structure keeps the exclusion.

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

- Each field of the input schema has one line in "Facts of the case", and the units of `ltv_ratio` and `ltv_limit` are stated (percent).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions hvcre`
Result: all three checks print "ok" (11 requirements). Date: 2026-12-12.

## Resume notes

- The manifest needed no change. `revision` stays 3 (an earlier step raised it).
- The line "`hvcre.md:141`" of the audit moved: the bullet is now in HVCRE-EXCL-CAPITAL ("Contributed real property has its appraised value...").
- The section "Facts of the case" names three new fields (`property.agricultural_or_aquatic_land`, `property.agricultural_or_aquatic_needs`, `property.bona_fide_farmer`). The fields `capital.ltv_limit` and `capital.ltv_limit_source` are marked as leaving the schema in step e04. The names are a choice of this step: later steps e06 and e07 must use them or change the section first.
- The FCA examples are in the definition of `property.farm_property_construction_or_land_development`, as policy notes.
