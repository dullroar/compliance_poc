---
id: s08-citations-and-scope
status: done
depends_on: [s07-interpretation-readings]
touches:
  - specs/regimes/atr.md
  - specs/regimes/issues/atr.md
  - compliance_mcp/atr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py atr && PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions atr
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:42:10Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Each citation points to the paragraph that holds the quoted words

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-atr/goal.md` and `plans/archive/regaudit-atr/plan.md`.
- `plans/archive/regaudit/reference/audits/atr.md`: the findings ATR-F13, ATR-F19. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/atr.md` and `specs/regimes/issues/atr.md`.
- The pinned text in `compliance_mcp/atr/pack/sources/`. It is your only regulation text.

## Change

- Correct the five citations of ATR-F13 to the sub-paragraph that holds the words, and add the authorities (e)(2)(iv)(B)(2), (g)(3)(iii) and (g)(3)(iv).
- Add the pinned definitions of (b)(3), (b)(7) and (b)(12) to the "Out of scope" line about definitions (ATR-F19). Move the points and fees cure of (e)(3)(iii) and (iv) to "Out of scope", with the reason of the report.
- Change the "Scope" and "Out of scope" lines about the official commentary - the pack pins Supplement I, 91 FR 80837 and 1026.36, and the evaluator uses only the comments that a requirement quotes.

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

- Each cite of the specification names the lowest paragraph that holds its quote.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py atr` (ok, 31 requirements), `PYTHONPATH=tests python3 scripts/trace_spec.py atr --stage spec` (ok), `python3 plans/archive/regaudit/tools/plan_tool.py check-conventions atr` (ok). Date: 2026-12-12.

Note: the plan file lists `plans/archive/regaudit-atr/steps/...` outside `touches`; this record is the step's own Record section. The manifest needed no change.

## Resume notes

(none)
