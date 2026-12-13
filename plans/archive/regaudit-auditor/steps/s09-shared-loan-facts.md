---
id: s09-shared-loan-facts
status: done
depends_on: [s08-regz-and-esign]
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
claimed_at: "2026-12-13T06:10:12Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# New requirements compare the community property state, the escrow account, the natural person, the open days and the lender kind

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.
- `plans/archive/regaudit/reference/audits/vmi.md`, finding VMI-F18, `plans/archive/regaudit/reference/audits/ecoa.md`, finding ECOA-F18, and `plans/archive/regaudit/reference/shared-work.md`, part "For the auditor and for the documents". Questions 12, 13 and 14 of `plan.md` give the decisions.
- The final fact names: the schema and the specification of `ecoa`, `vmi`, `respa`, `fzd`, `hpml`, `atr`, `mla`, `trid`, `brr`, `elig`, `llim`, `terr` and `cev`, as they are after the plans of stage 1. Read them only.
- `specs/regimes/auditor.md`, Scope, the sentences on a check on related facts that the step `farmer-status` wrote. They apply to each requirement of this step.

## Change

- `AUD-MARITAL` (Moderate) compares `community_property` of `ecoa_case.marital_status_inquiry` and of the VMI case, and the ECOA `credit_type` with `vmi_case.individual_unsecured` (`individual_unsecured` agrees with true, `other` with false). One pair that differs gives `not_satisfied`. Each recorded pair equal gives `satisfied`.
- `AUD-ESCROW` (Moderate) is `not_satisfied` when `respa_case.escrow.account_established` is false and `fzd_case.escrow.escrowed` or `hpml_case.escrow_established_before_consummation` is true. It is `satisfied` when the RESPA fact is true and one of the two is true. Each other combination gives no result.
- `AUD-NATURAL-PERSON` (Moderate) compares the natural-person facts of the ATR, MLA and TRID cases. `AUD-OPEN-DAYS` (Low) compares `creditor_open_days` of the TRID and HPML cases, and `creditor_closed_dates` when both record it. Equal gives `satisfied`. Different gives `not_satisfied`.
- `AUD-LENDER-KIND` (Moderate): a policy table gives each `lender_kind` value of BRR, ELIG, LLIM and TERR, and `cev_case.lender_is_system_institution`, the lender classes that it can mean: association, Farm Credit Bank, agricultural credit bank, bank for cooperatives, other financing institution, not a System lender.
- Two recorded lender values with no common class give `not_satisfied` of `AUD-LENDER-KIND`. A common class for each two values gives `satisfied`.
- Add one "Out of scope" line, with a pointer to its issue entry, for each of the six comparisons of question 14 of `plan.md`.
- Add two more "Out of scope" lines: the natural-person facts of VMI, ELIG and E-Sign have other definitions, and an ECOA application that is closed as incomplete is not compared with the notice duty of FCRA.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the five requirements states an outcome that a test can state for facts that agree, for facts that differ and for a fact that is not recorded.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate (run as two commands): `python3 scripts/check_regime_spec.py auditor` gave "ok auditor: 30 requirements". `PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec` gave "ok auditor: 30 requirements traced (stage spec)". Date: 2026-12-12.

## Resume notes

(none)
