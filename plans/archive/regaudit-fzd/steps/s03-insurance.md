---
id: s03-insurance
status: done
depends_on: [s02-scope]
touches:
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_mcp/fzd/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:47:02Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# FZD-INSURANCE states the exemptions, one required amount and the reading of an absent document

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F01, FZD-F03, FZD-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/fzd.md`, part "Known issues review", and `specs/regimes/issues/fzd.md`: the deferred issues "FZD-INSURANCE with no insurance record". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`.
- The pinned text in `compliance_mcp/fzd/pack/sources/`. It is your only regulation text.

## Change

- Add the outcome `does_not_apply` with authorities 614.4932(a) and (b) and the facts `original_principal_balance` and `collateral.state_owned_self_insured`. State that FZD-DETERMINATION and FZD-NOTICE stay due, and that escrow and force placement do not apply.
- State the outcome when the term is 12 months or less and `original_principal_balance` is not recorded (`unable_to_determine`).
- Required amount is the lesser of the outstanding principal balance and the sum of the building and personal property maximum limits. The sum of the two covers must reach it, and each cover is more than zero. The rule does not judge the division.
- State that each supplied maximum limit is the lesser of the NFIP limit for the type of property and the insurable value. This is a reading of the third sentence of 614.4930(a); the issue entry names the guidance (Amount 6).
- State in the last paragraph that an absent written conclusion or FCA determination gives `not_satisfied`, because the text makes each a condition of acceptance. With no recorded insurance type the outcome stays `not_satisfied`, with the missing fact `insurance.type`.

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

Gate: `python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec`
Result: both pass (`ok fzd: 8 requirements`; `ok fzd: 8 requirements traced (stage spec)`). I ran the two commands one at a time, and the second without the `PYTHONPATH=tests` prefix because the shell refused the prefixed form.
Date: 2026-12-12

The manifest needed no change. The revision stays at 3: step s02-scope raised it.

## Resume notes

(none)
