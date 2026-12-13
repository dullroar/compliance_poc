---
id: s03-coverage-exceptions
status: done
depends_on: [s02-not-required-results]
touches:
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_mcp/vmi/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:19:44Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The coverage holds the exceptions of the interpretation, the written application and the first co-applicant

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-vmi/goal.md` and `plans/archive/regaudit-vmi/plan.md`.
- `plans/archive/regaudit/reference/audits/vmi.md`: the findings VMI-F02, VMI-F04, VMI-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/vmi.md`, part "Known issues review", and `specs/regimes/issues/vmi.md`: the deferred issues "VMI co-applicants". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`.
- The pinned text in `compliance_mcp/vmi/pack/sources/`. It is your only regulation text.

## Change

- VMI-COVERAGE: add the fact `applicant_natural_person` (false gives `does_not_apply`, not recorded gives `unable_to_determine`) with a quote of comment 13(a)-1. State how comments 13(a)-3 and 13(a)-5 limit a purchase or refinancing.
- Add VMI-REQUEST-EXCEPTION, outcome `review_required`, for a claimed same-creditor refinancing (13(a)-6) or loan-shopping service (13(b)-5). Like VMI-SUBSTITUTE, it replaces the request, declination, observation and disclosure rules.
- Add VMI-WRITTEN-APPLICATION with the fact `written_application`, quoting 1002.4(c). It applies when collection is required.
- Add the fact `co_applicant_present`. True gives `unable_to_determine` until the case holds the items of the co-applicant. Quote sentence 6 of 1002.13(b).
- Add the dwelling examples of 1002.13(a)(2) sentence 2 to VMI-COVERAGE (VMI-F17).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each new fact and rule has an outcome for true, false and not recorded that a test can state.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec`. Result: both checks ok (15 requirements). Date: 2026-12-12.

Note: the step file is outside `touches`; the driver may reject this record. The manifest needed no change: the sources were pinned already.

## Resume notes

(none)
