---
id: s03-scope-and-terms
status: done
depends_on: [s02-fca-definitions]
touches:
  - specs/regimes/ybs.md
  - specs/regimes/issues/ybs.md
  - compliance_mcp/ybs/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T18:45:13Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The Scope states the result mapping, the meaning of the labels, the meaning of a farmer and what the review does not test

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F06, YBS-F07, YBS-F10, YBS-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/ybs.md` and `specs/regimes/issues/ybs.md`.
- The pinned text in `compliance_mcp/ybs/pack/sources/`. It is your only regulation text.

## Change

- Scope: state the mapping from the classification to the compliance result and what "Compliant" means (YBS-F07), and that "Not Eligible" means "in none of the three categories" and is not eligibility to borrow (YBS-F10).
- Scope: the review does not test program credit or the territory, a classification is not a finding on the program duties, and the definitions follow FCA Bookletter BL-040 (revised 2023-12-29) and the FCA FAQ as the policy of the institution (YBS-F12).
- YBS-PERSON-*-PRODUCER: the fact means a bona fide farmer or rancher (a person who owns agricultural land or produces agricultural products) or a producer or harvester of aquatic products. Add 12 CFR 613.3000(a)(1) and (a)(4) as authorities with quotes (YBS-F06).
- Scope: FCA FAQ questions 5 and 9 link 12 CFR 613.3000 to the YBS definitions; section 613.3000(a) says "For purposes of this subpart". The outcome lines say "farmer, rancher, or producer or harvester of aquatic products", not "agricultural producer". A status not recorded stays `unable_to_determine`.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- The values of `thresholds.yaml` and the name of the fact `is_agricultural_producer`.
- A file outside `touches`. The gate command.

## Done when

- The Scope holds each of the points, and YBS-PERSON-*-PRODUCER quotes 12 CFR 613.3000(a)(1) and (a)(4).
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py ybs && PYTHONPATH=tests python3 scripts/trace_spec.py ybs --stage spec`
Result: `ok ybs: 9 requirements` and `ok ybs: 9 requirements traced (stage spec)`.
Date: 2026-12-12.
Note: `manifest.yaml` needed no change. It already pins 12 CFR 613.3000 as `ecfr-12-cfr-613-3000-2026-12-10`.

## Resume notes

(none)
