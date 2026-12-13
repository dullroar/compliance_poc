---
id: s04-same-event
status: done
depends_on: [s03-conclusion]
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
claimed_at: "2026-12-13T06:01:52Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# AUD-AMOUNT, AUD-DATES and AUD-PRICING name each field of each case that gives the value

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-auditor/goal.md` and `plans/archive/regaudit-auditor/plan.md`.
- `plans/archive/regaudit/reference/audits/auditor.md`: the findings AUD-F02, AUD-F03, AUD-F04, AUD-F10. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/auditor.md`, part "Known issues review", and `specs/regimes/issues/auditor.md`: the deferred issues "AUD-DATES decision date". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/auditor.md` and `specs/regimes/issues/auditor.md`.
- The pinned text in `compliance_mcp/auditor/pack/sources/`. It is your only regulation text.

## Change

- Put a table of shared facts in the policy file. It gives the full field path of each case for each fact, from the coverage table of the report.
- AUD-AMOUNT names each field, with the conditions of AUD-F02 for `llim_case.new_amount` and `brr_case.approved_amount`. It does not add `atr_case.total_loan_amount`.
- AUD-DATES uses one defined term for each event and compares the application, consummation and decision dates. The decision dates are those of ECOA, FCRA and BRR, and `transaction_date` of CEV and ELIG (question 7 of `plan.md`).
- AUD-PRICING also compares `atr_case.apr` and `atr_case.apor`.
- Record in the policy file that one date for each event is a more restrictive reading of the institution, and quote it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py auditor && PYTHONPATH=tests python3 scripts/trace_spec.py auditor --stage spec`
- Result: `ok auditor: 11 requirements` and `ok auditor: 11 requirements traced (stage spec)`. Date: 2026-12-12.
- Policy file `audit-policy.yaml` is version 3. It has the table of shared facts and the record of the one-date reading. The manifest hash is updated.
- Expected shared test failure: the evaluator tests of `auditor` still follow the old fields until step `e02-same-event`.

## Resume notes

(none)
