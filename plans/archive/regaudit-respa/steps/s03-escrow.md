---
id: s03-escrow
status: done
depends_on: [s02-citations]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:44:02Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The escrow rules hold each account at settlement, the separate statement and the voluntary agreement

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F01, RESPA-F07, RESPA-F08, RESPA-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/respa.md`, part "Known issues review", and `specs/regimes/issues/respa.md`: the deferred issues "Other escrow duties that are left out". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- RESPA-ESCROW-STATEMENT-TIMING applies to each account established at or before settlement, with quotes of (c)(2), (g)(2) and the pinned 12 U.S.C. 2609(c)(1)(A) and (B). The last day is 45 calendar days after settlement for a loan-condition account, else 45 calendar days after `escrow.established_date`.
- With an established account that is not a loan condition and no recorded `escrow.established_date`, the rule is `unable_to_determine`. It is `does_not_apply` only when the file records that no account is established.
- Add to RESPA-ESCROW-STATEMENT-CONTENT the separate-document item of 1024.17(g)(1)(ii) and the payee and date items of 1024.17(h)(3), with quotes. Add the requirement for 1024.17(k)(4) (loan approval does not depend on an agreement about the disbursement basis) that one recorded fact decides.
- In RESPA-ESCROW-CUSHION, RESPA-ESCROW-SETTLEMENT-DEPOSIT and RESPA-ESCROW-MONTHLY-PAYMENT, an amount above the limit with a recorded voluntary agreement of 1024.17(f)(2)(iii) for one escrow accounting year is `review_required`.
- Quote 1024.17(a). With a recorded number of escrow payments in a year other than 12, RESPA-ESCROW-MONTHLY-PAYMENT is `review_required`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each changed rule states an outcome for the probes P5, P22 and P23 of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec`
Result: pass. `ok respa: 26 requirements` and `ok respa: 26 requirements traced (stage spec)`. Date: 2026-12-12.

Changes: the issue file and `specs/regimes/respa.md`. The new requirement is RESPA-ESCROW-DISBURSEMENT-BASIS (the code, the catalog and the schema come in steps e01 and e02). `compliance_mcp/respa/pack/manifest.yaml` needed no change: it already pins 12 U.S.C. 2609. The revision stays at 6, because step s01 or s02 of this plan raised it first. Probes P5, P22 and P23 have stated outcomes in the timing rule, the monthly payment rule and the cushion rule.

## Resume notes

(none)
