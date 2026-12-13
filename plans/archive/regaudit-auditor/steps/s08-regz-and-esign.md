---
id: s08-regz-and-esign
status: done
depends_on: [s07-farmer-status]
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
claimed_at: "2026-12-13T06:08:40Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# New requirements compare the Regulation Z coverage and the consent to electronic delivery

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F05. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", the entry "Regulation Z meanings and exemptions are not pinned", and `plans/archive/regaudit/reference/audits/trid.md`, finding TRID-F17, item 10. Questions 10 and 11 of `plan.md` give the decisions.
- The final names of the facts and of the classifications: the schema and the specification of `mla`, `hmda`, `trid`, `atr`, `hpml`, `esign` and `respa`, as they are after the plans of stage 1. Read them only.
- `specs/regimes/auditor.md`, Scope, the sentences on a check on related facts that the step `farmer-status` wrote. They apply to each requirement of this step: the table of related facts, the mark S, one rule result.

## Change

- `AUD-REGZ-COVERAGE` (High) reads statements about Regulation Z. "Subject": `mla_case.regulation_z_exempt_or_not_subject` false, `hmda_case.subject_to_reg_z` true, or a covered classification of TRID, ATR or HPML. "Not subject": the MLA fact true or the HMDA fact false. Each other classification is no statement.
- It is `not_satisfied` when one statement says subject and one says not subject, and `satisfied` when a case fact and one more statement agree. The policy file lists the covered classifications: today `TRID Covered`, `Covered`, `Exempt From Repayment Ability`, `HPML` and `Not HPML`.
- `AUD-ESIGN-TRID` (High) runs when the TRID case records a Loan Estimate or a Closing Disclosure, also a revised or corrected one, with the delivery method `electronic`. It reads `electronic_record_used` and, for each consumer of the E-Sign case, `consent.given`, `consent.date` and the withdrawal.
- `not_satisfied`: `electronic_record_used` is false, or each consumer has `consent.given` false, or each consent is dated after the first electronic delivery date or was withdrawn before it. `satisfied`: the record is used, and one consumer has a consent on or before that date, not withdrawn.
- `AUD-ESIGN-RESPA` (Moderate) runs when the RESPA case records a disclosure as electronic. `not_satisfied`: `electronic_record_used` is false, or the RESPA consent fact is true and each consumer has `consent.given` false, or the reverse. `satisfied`: the record is used and the consent facts agree.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the three requirements states its outcome for facts that agree, for facts that differ and for a fact that is not recorded.
- No requirement of this step says that a disclosure rule of Regulation Z or of the E-Sign Act failed. The domain regimes decide that.
- The specification states that a rule whose run condition is false gives no rule result and no entry in the list of checks that did not run.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py auditor` gave `ok auditor: 25 requirements`. `PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec` gave `ok auditor: 25 requirements traced (stage spec)`. Date: 2026-12-12.

Note: the three requirements have the mark S, not V. The auditor regime has no regulation, and its only pinned source is the policy file. The issue file records this.

## Resume notes

(none)
