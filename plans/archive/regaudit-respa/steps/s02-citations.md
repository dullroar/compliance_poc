---
id: s02-citations
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:42:10Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each rule cites the paragraphs it depends on, with full quotes and labeled readings

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F14, RESPA-F15, RESPA-F16, RESPA-F17, RESPA-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- Remove the parent authorities "12 CFR 1024.17(c)" and "12 CFR 1024.20(a)" and update the issue entry "Citations in code-written wording with no authority". The step messages removes the citations from the rule messages.
- Add one authority with a quote for each paragraph that RESPA-F15 lists, and write the exception of "Required use" (package, discounts, rebates) in the prose of RESPA-AFBA-REQUIRED-USE.
- Add the second quote that RESPA-F16 gives for each of the four fractions. No outcome changes in this step.
- RESPA-F17: name the institution readings in the Scope (line 25), label the rounding in RESPA-ESCROW-MONTHLY-PAYMENT, and quote 12 CFR 1026.3(a)(1) in RESPA-EXEMPT-BUSINESS-PURPOSE. Move the proceeds test to the issue file as institution practice.
- RESPA-F21: write the citations of the six (1)(ii) authorities of RESPA-COVERAGE-LENDER in the shortest form that `check_regime_spec.py` accepts.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The outcomes of each rule.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec`
Result: `ok respa: 25 requirements` and `ok respa: 25 requirements traced (stage spec)`.
Date: 2026-12-12.

## Resume notes

- Revision of the specification is now 6.
- The catalog cites, the rule messages and `pack/authorities.yaml` still hold the old cites. Steps `m01-messages` and `c01-catalog` change them. The export of `authorities.yaml` is outside `touches`.
- The six (1)(ii) cites of RESPA-COVERAGE-LENDER now have the form "12 CFR 1024.2(b)(1)(ii)(A)". The catalog step must use the same form.
