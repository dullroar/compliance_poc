---
id: s04-rate-review
status: pending
depends_on: [s03-decisions-and-conflicts]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The rate review notice needs the written form, and a Truth in Lending loan is for review

Write for an agent with no chat history.

## Read first

- `plans/regaudit-brr/goal.md` and `plans/regaudit-brr/plan.md`.
- `plans/regaudit/reference/audits/brr.md`: the findings BRR-F03. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- Add to BRR-RATE-REVIEW-NOTICE the authority 12 CFR 617.7120(a) and the form facts that BRR-EIR-FORM reads for 617.7120(a). A fact recorded as not met gives `not_satisfied`. A fact not recorded gives `unable_to_determine`.
- On a loan that is subject to the Truth in Lending Act, the outcome is `review_required` until counsel decides (issue "BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act").

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Probes P3, P3b and P11 have a stated outcome in the specification.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
