---
id: s07-farmer-status
status: done
depends_on: [s06-identities]
touches:
  - specs/regimes/auditor.md
  - specs/regimes/issues/auditor.md
  - compliance_mcp/auditor/pack/manifest.yaml
  - compliance_mcp/auditor/pack/audit-policy.yaml
lane: none
gate: python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T06:07:09Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# New requirements compare the farmer status that the ELIG, HVCRE and YBS cases record

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.
- `plans/archive/regaudit/reference/audits/hvcre.md`, part "Known issues review", the entry "HVCRE-EXCL-AGRICULTURAL sections that are not pinned", and `plans/archive/regaudit/reference/audits/ybs.md`, finding YBS-F06. Questions 8 and 9 of `plan.md` give the decisions.
- The final fact names: `compliance_mcp/<key>/pack/input.schema.json` and `specs/regimes/<key>.md` of `elig`, `hvcre` and `ybs`, as they are after the plans of stage 1. Read them only.

## Change

- Add a table of related facts to the policy file, apart from the table of shared facts: AUD-SHARED-GAP and AUD-DATES do not read it. Each requirement of this step has the mark S, quotes the policy file, cites no regulation and gives one rule result.
- State in Scope: a check on related facts reads recorded facts only. When a fact that it needs is not recorded, it gives no rule result, never `satisfied` and never `not_satisfied`. The record lists it as a check that did not run, with that fact.
- The ELIG farmer status is "yes" when `owns_agricultural_land` or `produces_agricultural_products` is true, or `produces_or_harvests_aquatic_products`, `aquatic_for_economic_gain` and `aquatic_in_open_waters_uncontrolled` are all true. It is "no" when both farmer facts are false and one aquatic fact is false. If not, it is not recorded.
- `AUD-FARMER-HVCRE` (Moderate) compares the ELIG farmer status with the bona fide farmer fact of the HVCRE case, one of the three facts that replace `property.agricultural_land_bona_fide_farmer`. Equal gives `satisfied`. Different gives `not_satisfied`.
- `AUD-FARMER-YBS` (Moderate) runs when `elig_case.borrower_type` is `individual`. It reads `is_agricultural_producer` of each person in `primary_obligor_ids`. The YBS status is "yes" when one person is true and "no" when each is false. Equal gives `satisfied`. Different gives `not_satisfied`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The table of shared facts. A related fact is not a shared fact, so a missing farmer fact in two cases is not one shared gap.
- A file outside `touches`. The gate command.

## Done when

- Each of the two requirements states its outcome for facts that agree, for facts that differ and for a fact that is not recorded, and names both regimes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`
Result: both passed (22 requirements checked and traced). Date: 2026-12-12.

## Resume notes

(none)
