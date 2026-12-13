---
id: s03-interpretations
status: done
depends_on: [s02-results]
touches:
  - specs/regimes/mla.md
  - specs/regimes/issues/mla.md
  - compliance_mcp/mla/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py mla && PYTHONPATH=tests python3 scripts/trace_spec.py mla --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T01:27:45Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The coverage exception, the safe harbor time and the vehicle follow the interpretive rules

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-mla/goal.md` and `plans/archive/regaudit-mla/plan.md`.
- `plans/archive/regaudit/reference/audits/mla.md`: the findings MLA-F06, MLA-F21. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/mla.md`, part "Known issues review", and `specs/regimes/issues/mla.md`: the deferred issues "Interpretations of the Department of Defense", "MLA-COVERAGE-EXCEPTION: purchase credit with other money". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/mla.md` and `specs/regimes/issues/mla.md`.
- The pinned text in `compliance_mcp/mla/pack/sources/`. It is your only regulation text.

## Change

- In "Scope", name 81 FR 58840, 82 FR 58739 and 85 FR 11842 as pinned sources: official interpretations of the Department, not regulation text. An authority cites one as, for example, "81 FR 58840, Q&A 16".
- Copy each quote from the pinned file as the checker reads it: a word split at a line end keeps its hyphen and a space, and no quote crosses a page mark. Never quote answer 2 of 82 FR 58739: it is withdrawn.
- MLA-COVERAGE-EXCEPTION: a purchase credit that also finances an amount that is not the acquisition of the property is `applies` (85 FR 11842, answer 2). For a motor vehicle, state the same outcome as the more restrictive reading. A fact that is not recorded stays `unable_to_determine`.
- MLA-STATUS-SAFE-HARBOR: a check is in time from 30 days before the initiation or application up to the obligation date (82 FR 58739, answer 20; 81 FR 58840, answer 10). A later check is `review_required`. With no obligation date, a check after the application is `unable_to_determine`.
- Item 5 of MLA-F21: add the quote of 81 FR 58840, answer 19, to MLA-PROHIBIT-VEHICLE-TITLE and to the motor vehicle exception. The case records a vehicle with this meaning: self-propelled, for on-road personal use; not a motor home, recreational vehicle, golf cart or motor scooter.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The probes P3, P12, P12b and G9 each have one outcome that the specification states, and `check_regime_spec.py mla` finds each new quote.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
