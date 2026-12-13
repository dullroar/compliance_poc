---
id: s07-notice-content
status: done
depends_on: [s06-prohibited-basis-use]
touches:
  - specs/regimes/ecoa.md
  - specs/regimes/issues/ecoa.md
  - compliance_mcp/ecoa/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:50:40Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The notice rules hold the disclosure content, the small business rules, the recipients and an unsent counteroffer notice

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ecoa/goal.md` and `plans/archive/regaudit-ecoa/plan.md`.
- `plans/archive/regaudit/reference/audits/ecoa.md`: the findings ECOA-F06. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/audits/ecoa.md`, part "Known issues review", and `specs/regimes/issues/ecoa.md`: the deferred issues "ECOA-NOTICE-CONTENT small business exceptions", "ECOA-NOTICE-RECIPIENT facts", "ECOA-NOTICE-TIMING counteroffer notice not sent". The audit says that each one gives a wrong answer now.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ecoa.md` and `specs/regimes/issues/ecoa.md`.
- The pinned text in `compliance_mcp/ecoa/pack/sources/`. It is your only regulation text.

## Change

- ECOA-NOTICE-CONTENT with `reasons_basis` `right_disclosure` gets two items, each from 1002.9(a)(2)(ii) - the disclosure names the 30-day and 60-day terms, and it has the name, address and telephone number of the person or office.
- For business credit with revenue of $1 million or less, apply 1002.9(a)(3)(i)(A) to (C) with their quotes and the quote of 1002.2(g). `business_revenue_over_1m` not recorded gives `unable_to_determine`.
- ECOA-NOTICE-RECIPIENT gives `unable_to_determine` when `joint_application` is not recorded. Keep the reviewer note that a primary applicant is assumed to be readily apparent.
- ECOA-NOTICE-TIMING gets the fact `counteroffer.notice_sent`. Recorded false uses the same not-sent outcomes as the notice of action taken.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome of each probe P5, P5b, P19, P21 and P22.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ecoa && PYTHONPATH=tests python3 scripts/trace_spec.py ecoa --stage spec`. Result: both parts passed (run as two commands; "ok ecoa: 10 requirements" and "10 requirements traced (stage spec)"). Date: 2026-12-12.

## Resume notes

(none)
