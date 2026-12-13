---
id: s06-crc-duties
status: done
depends_on: [s05-readings]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:16:41Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The right to appear, the copies of evaluations and the use of the independent evaluation are rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`, part "Known issues review", and `specs/regimes/issues/brr.md`: the deferred issues "Other CRC duties". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- Add BRR-CRC-APPEARANCE (617.7310(b)). `not_satisfied`: the committee refused a personal appearance, or refused counsel or another representative. `satisfied`: the meeting occurred and the case records that neither was refused. `does_not_apply`: no review was requested. Else `unable_to_determine`.
- Add BRR-CRC-COPIES (617.7310(c), with 12 U.S.C. 2200 for "on request"). `satisfied`: the applicant got a copy of each collateral evaluation that the lender used. `not_satisfied`: the applicant asked, and the lender refused, or a committee decision exists and a copy was not given.
- BRR-CRC-COPIES is `does_not_apply` when no review was requested, or the case records that the lender used no collateral evaluation, or that the applicant asked for no copy. A needed fact that is not recorded, or a request with no decision yet, gives `unable_to_determine`.
- Add BRR-CRC-CONSIDERATION (617.7310(d)(3)). `satisfied`: the committee considered the delivered evaluation before its decision. `not_satisfied`: it did not, and the evaluation conforms to part 614, subpart F. `does_not_apply`: no review or no evaluation was requested, the request was refused, or the evaluation does not conform.
- BRR-CRC-CONSIDERATION is `review_required` when the committee decided before the applicant delivered a requested evaluation (617.7310(d)(2), "a reasonable period of time"). Conformance not recorded, or no decision yet, gives `unable_to_determine`. Each new rule has the mark V, and the secondary market designation removes it.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The duties of the board in 617.7305 and the duties of the applicant in 617.7310(d)(2). They get no rule.
- A file outside `touches`. The gate command.

## Done when

- The specification has the three requirements, each with a quote of the pinned 617.7310 and each outcome stated, and "Order of the rules" names them with the other CRC rules.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec`
- Result: `ok brr: 28 requirements` and `ok brr: 28 requirements traced (stage spec)` (run as two commands).
- Date: 2026-12-12
- The manifest needed no change: 12 U.S.C. 2200 and 2202 are already pinned.

## Resume notes

(none)
