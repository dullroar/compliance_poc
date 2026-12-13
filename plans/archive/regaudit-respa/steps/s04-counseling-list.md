---
id: s04-counseling-list
status: done
depends_on: [s03-escrow]
touches:
  - specs/regimes/respa.md
  - specs/regimes/issues/respa.md
  - compliance_mcp/respa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:45:19Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The counseling list fails only after its last day, with the right reverse mortgage and home equity line tests

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-respa/goal.md` and `plans/archive/regaudit-respa/plan.md`.
- `plans/archive/regaudit/reference/audits/respa.md`: the findings RESPA-F02, RESPA-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/respa.md` and `specs/regimes/issues/respa.md`.
- The pinned text in `compliance_mcp/respa/pack/sources/`. It is your only regulation text.

## Change

- In RESPA-COUNSELING-LIST-SOURCE and RESPA-COUNSELING-LIST-FORM, a recorded "no list provided" is `not_satisfied` only when RESPA-COUNSELING-LIST-TIMING is `not_satisfied`. In each other case it is `unable_to_determine`.
- RESPA-F23: name two facts, the coverage fact of 1024.2(b) paragraph (1)(ii)(F) and "reverse mortgage transaction subject to 12 CFR 1026.33(a)" for the exemption of 1024.20(c)(1).
- Quote the pinned 12 CFR 1026.40(b). A late or missing list on a home equity line is `not_satisfied`, not `review_required`. State the answer of 1024.20(a)(6) with its quote in RESPA-COUNSELING-LIST-TIMING.
- Quote the first sentence of the pinned 12 CFR 1026.2(a)(6) and the business day of 12 CFR 1024.2. State that both use the days on which the offices are open, so one recorded third business day serves both. With no recorded day: `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- Each of the three list rules states its outcome for the probes P6 and P7 of the report.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py respa && PYTHONPATH=tests python3 scripts/trace_spec.py respa --stage spec`. Result: both ok (26 requirements). Date: 2026-12-12.
Probes: P6 (no list, review date on the last day) gives `unable_to_determine` in the timing, source and form rules. P7 (home equity line, no list, review date after the last day) gives `not_satisfied` in the three rules.
This step changed `specs/regimes/respa.md` and `specs/regimes/issues/respa.md` only. It did not change `revision`. The manifest already pins 12 CFR 1026.40 and 1026.2, so it needed no change.

## Resume notes

(none)
