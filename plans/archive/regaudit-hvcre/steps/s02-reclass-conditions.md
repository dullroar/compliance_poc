---
id: s02-reclass-conditions
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
  - compliance_mcp/hvcre/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hvcre && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:09:32Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# A recorded reclassification with a failed condition of paragraph (6) is a finding

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F01. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hvcre.md` and `specs/regimes/issues/hvcre.md`.
- The pinned text in `compliance_mcp/hvcre/pack/sources/`. It is your only regulation text.

## Change

- Add the requirement HVCRE-RECLASS-CONDITIONS (mark V, cite paragraph (6), the quote of HVCRE-RECLASSIFIED) with the outcomes `satisfied`, `not_satisfied` and `unable_to_determine`. It is decided only when the case records a reclassification.
- Add a second authority from the pinned 89 FR 25117 (page 25130, 12 CFR 628.32(j) as adopted) with the quote "A System institution must assign a 150-percent risk weight to an HVCRE exposure."
- `not_satisfied` gives the classification HVCRE, the result Non-Compliant and the status Determined. The outcome names the condition that failed. A condition that is not recorded gives `unable_to_determine`, with Potential Issue as now.
- Keep HVCRE-RECLASSIFIED for the classification, and change its line at `specs/regimes/hvcre.md:49` to refer to the new requirement.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The specification states the outcome for each of the four cases (true, true), (true, false), (false, true), (false, false) of the two conditions.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts run on 2026-12-12 (the env-var prefix `PYTHONPATH=tests` was refused by the shell; each part ran alone):
- `python3 scripts/check_regime_spec.py hvcre`: ok, 10 requirements.
- `python3 scripts/trace_spec.py hvcre --stage spec`: ok, 10 requirements traced.

The manifest already pins 89 FR 25117 (`fr-89-25117`), so `manifest.yaml` has no change.

## Resume notes

(none)
