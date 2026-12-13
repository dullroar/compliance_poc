---
id: s05-affiliated-business
status: done
depends_on: [s04-counseling-list]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:46:55Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The section 8 and affiliated business rules fail only where the text fails the arrangement

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F03, RESPA-F04, RESPA-F05, RESPA-F12, RESPA-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- RESPA-AFBA-RETURN: a payment listed in 1024.14(g) is not tested for variation. Add the kind of 1024.15(b)(3)(i)(B) and the authorities (b)(3)(i)(B), (ii)(A), (ii)(C) and (iv) with quotes.
- RESPA-F04: a failure with a claimed bona fide error is `review_required` in RESPA-AFBA-DISCLOSURE-CONTENT and RESPA-AFBA-DISCLOSURE-TIMING, with the (b)(1)(iii) authority. RESPA-F05: change the `does_not_apply` line of RESPA-RECORD-RETENTION as the finding says.
- RESPA-F12: in RESPA-AFBA-DISCLOSURE, "separate" is a separate paper or a separate electronic document with recorded E-Sign consent, with the pinned 1024.3 quote. An electronic document with no recorded consent fact is `unable_to_determine`; with consent recorded as not given it is `not_satisfied`.
- RESPA-F19: RESPA-REFERRAL-FEE is `unable_to_determine` when a payment has no repeated-receipt fact or no market-value fact. RESPA-UNEARNED-FEE names the added-service facts in `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The times of RESPA-AFBA-DISCLOSURE-TIMING. The step spec `disclosure-timing` changes them.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa` (ok, 26 requirements) and `PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec` (ok, 26 requirements traced). Also `python3 scripts/check_context.py` (ok). Date: 2026-12-12.

## Resume notes

(none)

- The pinned text supports each change. The new kind for a bona fide loan, advance or contribution has no name yet: the issue file leaves it to counsel and the schema step.
