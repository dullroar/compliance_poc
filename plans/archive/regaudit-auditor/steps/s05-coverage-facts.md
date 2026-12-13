---
id: s05-coverage-facts
status: done
depends_on: [s04-same-event]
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
claimed_at: "2026-12-13T06:03:55Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# New requirements compare the HPML flag of ATR and the coverage facts that the regimes share

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F04, AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.

## Change

- Add `AUD-HPML-FLAG` (mark S, High) for `atr_case.higher_priced_mortgage_loan` against the HPML classification `HPML` or `Not HPML`.
- Add `AUD-PURPOSE`, `AUD-LIEN`, `AUD-DWELLING`, `AUD-CREDIT-TYPE`, `AUD-TERM`, `AUD-DECISION` and a requirement for the number of borrowers, or an out-of-scope line for each fact left out.
- Compare `subject_to_1026_19f` and `subject_to_1026_43c` of `hmda_case.lar_context` with the TRID and ATR results, in a new requirement or in AUD-SCOPE.
- Put in the policy file the table of values of two different enums that agree, for example `consumer_purpose` true and `primary_purpose` consumer.
- AUD-PURPOSE also reads `esign_case.primary_purpose` (plan `regaudit-esign` adds it). AUD-DWELLING also reads `hpml_case.secured_by_principal_dwelling` - true agrees with secured by a dwelling, and false gives no value.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each probe of AUD-F05 has a requirement with an outcome that a test can state, or an out-of-scope line.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`
Result: `ok auditor: 20 requirements` and `ok auditor: 20 requirements traced (stage spec)`. Date: 2026-12-12.
Added AUD-HPML-FLAG, AUD-PURPOSE, AUD-LIEN, AUD-DWELLING, AUD-CREDIT-TYPE, AUD-TERM, AUD-BORROWERS, AUD-DECISION and
AUD-COVERAGE-FLAGS. Out of scope with an issue entry: `cev_case.business_loan` and `mla_case.installments`.

## Resume notes

(none)
