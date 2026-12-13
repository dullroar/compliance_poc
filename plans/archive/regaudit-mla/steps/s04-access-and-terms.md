---
id: s04-access-and-terms
status: done
depends_on: [s03-interpretations]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:29:04Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The account access rule and the four term rules follow the interpretive rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F02, MLA-F18. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "MLA-PROHIBIT-ACCOUNT-ACCESS: exceptions that the statute does not have". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- MLA-PROHIBIT-ACCOUNT-ACCESS, `not_satisfied`: a remotely created check or payment order; a post-dated check taken at or near the time of the credit; a use that other law prohibits; a required transfer, a required direct deposit or a security interest with a MAPR greater than the limit.
- `satisfied`: no method, or only these uses, each with a record that other law does not prohibit it: a payment that the covered borrower tenders or authorizes; a required electronic fund transfer; a required direct deposit; a security interest or statutory lien in an account.
- `review_required`: other law may prohibit a use, or the method is none of the named ones. `unable_to_determine`: the methods, the other-law fact or a necessary MAPR are not recorded. Remove the conditions on the time of the deposit and the purpose of the account.
- Add the quotes of 81 FR 58840, answer 16, and of 82 FR 58739, answers 17 and 18, as authorities. Do not quote answers 17 and 18 of 81 FR 58840: the 2017 rule amended them.
- Item 5 of MLA-F18 (quote 81 FR 58840, answer 15): the waiver, arbitration, notice and prepayment rules are `satisfied` when the case records a savings clause that limits the prohibited term to borrowers who are not covered. With no such record, each outcome stays.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probes P14, P14b and P18 each have one outcome that the specification states.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec` (run as two commands).
- Result: `ok mla: 22 requirements` and `ok mla: 22 requirements traced (stage spec)`.
- Date: 2026-12-12.
- Probes: P14 is `satisfied`, P14b is `review_required` (a record that other law prohibits the use is `not_satisfied`), P18 is `satisfied`.
- Shared tests may fail until the evaluator steps run: `tests/test_mla_evaluator.py` lines 373 and 375.

## Resume notes

(none)
