---
id: s06-escrow-force
status: done
depends_on: [s05-own-servicer]
touches:
  - specs/regimes/fzd.md
  - specs/regimes/issues/fzd.md
  - compliance_mcp/fzd/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions fzd
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T21:50:39Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# FZD-ESCROW names its necessary facts, FZD-FORCE-PLACEMENT orders its dates, and each quote holds its conditions

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fzd/goal.md` and `plans/archive/regaudit-fzd/plan.md`.
- `plans/archive/regaudit/reference/audits/fzd.md`: the findings FZD-F05, FZD-F11, FZD-F12, FZD-F16. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/fzd.md` and `specs/regimes/issues/fzd.md`.
- The pinned text in `compliance_mcp/fzd/pack/sources/`. It is your only regulation text.

## Change

- FZD-ESCROW names its necessary facts - `term_months`, `lien_position`, and `senior_lien_flood_insured` when the lien is subordinate - and states that absent `heloc` and `nonperforming_90_days` mean false.
- Remove the duplicate FZD-ESCROW authority "12 CFR 614.4935(c)" (FZD-F11) and keep the authority of 614.4935(c)(1).
- FZD-FORCE-PLACEMENT gives `review_required` for a force placement date before the notification date.
- Extend the four quotes that FZD-F16 names (614.4935(c)(1), 614.4930(c)(3)(ii) and (c)(3)(iii), 614.4955(c)). Each stays under 1500 characters.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.
- Distinct cites, for the whole specification (not only the requirements of this step): within one requirement, each authority has its own `cite`. When two quotes come from the same paragraph, add the point of each quote to its cite, for example "12 CFR 1024.17(c)(1)(i), cushion" and "12 CFR 1024.17(c)(1)(i), escrow shortage". Change only the cite, never the quote. The catalog step joins these cites, and the wording check rejects a repeated cite.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- `python3 scripts/check_regime_spec.py --export fzd` and `python3 scripts/check_regime_spec.py fzd` pass.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py fzd && PYTHONPATH=tests python3 scripts/trace_spec.py fzd --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions fzd`
Result: each part passed on 2026-12-12 (8 requirements; no repeated cite; S-1 and S-3 stated).
Note: `check_regime_spec.py --export fzd` passes. It rewrites `compliance_mcp/fzd/pack/authorities.yaml`, which is outside `touches`. I did not commit that file. A later code step must export it. The manifest needs no change.

## Resume notes

(none)
