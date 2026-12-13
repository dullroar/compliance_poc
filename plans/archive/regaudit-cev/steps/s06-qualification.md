---
id: s06-qualification
status: done
depends_on: [s05-dates-and-scope]
touches:
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_mcp/cev/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:50:35Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The qualification of an evaluator cites 12 CFR 614.4267(b)

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F04, CEV-F07, CEV-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- Add 614.4267 to the list of pinned sources in "Scope". CEV-EVALUATOR-QUALIFIED: put 614.4260(a) first, add a quote of 614.4267(b), and state that a State license or certificate alone is not qualification (CEV-F04, CEV-F07 item 6).
- Put 614.4267(a), the selection of appraisers, under "Out of scope". One loan file cannot show it.
- CEV-APPRAISER-LICENSED: add the case `evaluation.kind` "not_identified". "Terms and order of the rules": the case holds one evaluation for each collateral item (CEV-F14 items 1 and 6).

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- The quote of 614.4267(b) is found in the pinned file, and no requirement cites 614.4245(a)(3) as its first authority.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec`
Result: both parts pass ("ok cev: 24 requirements", "traced (stage spec)"). Date: 2026-12-12.
The manifest already listed 614.4267, so `manifest.yaml` has no change. The revision stays 4.

## Resume notes

(none)
