---
id: s04-rate-review
status: done
depends_on: [s03-decisions-and-conflicts]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:14:44Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The rate review notice needs the written form and a permitted recipient, and is not due on a Truth in Lending loan

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F03, BRR-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- Add to BRR-RATE-REVIEW-NOTICE the authority 12 CFR 617.7120(a) and the form facts that BRR-EIR-FORM reads for 617.7120(a). A fact recorded as not met gives `not_satisfied`. A fact not recorded gives `unable_to_determine`.
- Add the authority 12 CFR 617.7100(a). A loan that the case records as subject to the Truth in Lending Act gives `does_not_apply`. When that fact is not recorded, the rule reads the other facts, as the rules after BRR-EIR-COVERAGE do.
- Add the authority 12 CFR 617.7100(b) ("only one set of disclosures"). For more than one borrower the rule reads the recipients of the notice. `satisfied` needs the person that all borrowers designated in writing or, with no designation, a primarily liable borrower.
- A notice to no permitted recipient is `not_satisfied`. Recipients or a number of borrowers that are not recorded give `unable_to_determine`. With one borrower the rule reads no recipient.
- Say in the text of the rule that the pinned final rule 69 FR 16455 shows subpart C as 617.7200 alone. Its preamble can be a further authority for the Truth in Lending Act and for one notice for one loan.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Probes P3, P3b, P11 (`does_not_apply`) and P21 have a stated outcome in the specification.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- Gate: `python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec`
- Result: `ok brr: 25 requirements` and `ok brr: 25 requirements traced (stage spec)` (run as two commands), 2026-12-12.
- Probes: P3 (`not_satisfied`), P3b (`unable_to_determine`), P11 (`does_not_apply`) and P21 (`unable_to_determine`) have a stated outcome in BRR-RATE-REVIEW-NOTICE.
- The manifest needed no change: the pack already pins 12 CFR 617.7100, 617.7120 and 69 FR 16455.

## Resume notes

(none)
