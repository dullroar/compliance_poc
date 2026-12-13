---
id: s06-affiliate-conditions
status: done
depends_on: [s05-prescreened-and-cutoff]
touches:
  - specs/regimes/fcra.md
  - specs/regimes/issues/fcra.md
  - compliance_mcp/fcra/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:04:40Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The third party and affiliate rules hold the conditions of 15 U.S.C. 1681m(b)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F05, FCRA-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fcra.md` and `specs/regimes/issues/fcra.md`.
- The pinned text in `compliance_mcp/fcra/pack/sources/`. It is your only regulation text.

## Change

- Add to FCRA-AFFILIATE-NOTICE the condition "in a transaction that the consumer started" and the "bears on" condition, with quotes of 1681m(b)(2)(B), (C)(i)(II) and (C)(ii)(II).
- Add the "bearing upon" words of 1681m(b)(1) to the reading of FCRA-THIRD-PARTY-NOTICE.
- In FCRA-ADVERSE-AGENCY, the statement names both halves of 1681m(a)(3)(B) (FCRA-F11).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fcra && PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`
Result: both parts passed (22 requirements). Date: 2026-12-12.
The manifest needed no change: no source file changed.

## Resume notes

(none)
