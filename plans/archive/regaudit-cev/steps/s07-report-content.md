---
id: s07-report-content
status: done
depends_on: [s06-qualification]
touches:
  - specs/regimes/cev.md
  - specs/regimes/issues/cev.md
  - compliance_mcp/cev/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions cev
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T23:51:54Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Each report states a date of value, and the stricter readings of the report content are named

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F06, CEV-F09. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/cev.md` and `specs/regimes/issues/cev.md`.
- The pinned text in `compliance_mcp/cev/pack/sources/`. It is your only regulation text.

## Change

- CEV-REPORT-DESCRIPTION reads a fifth item, the date of value, with a quote of 614.4240(b) or (w) (CEV-F06).
- CEV-PERSONAL-CONTENT names quality, condition and date as the more restrictive reading of the owner decision (CEV-F09 item 1).
- CEV-REPORT-ANALYSIS: a subject that the report leaves out as not appropriate counts as present, also with no reason. CEV-REAL-APPROACHES: with one applicable approach no reconciliation is necessary (CEV-F09 items 2 and 3).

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
- The owner decision on quality, condition and date of CEV-PERSONAL-CONTENT.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py cev && PYTHONPATH=tests python3 scripts/trace_spec.py cev --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions cev`. Result: each of the three checks passed (run one by one). Date: 2026-12-12.

Changes: fifth item (date of value) in CEV-REPORT-DESCRIPTION with quotes of 614.4240(b) and (w); named readings in CEV-PERSONAL-CONTENT, CEV-REPORT-ANALYSIS and CEV-REAL-APPROACHES; new "Result mapping" section (S-1 stated, S-3 does not apply) because the conventions check needed it; issue entries added or updated. The manifest needed no change. The revision stays 4.

## Resume notes

(none)
