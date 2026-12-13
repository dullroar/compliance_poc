---
id: s07-scope-and-wording
status: done
depends_on: [s06-crc-duties]
touches:
  - specs/regimes/brr.md
  - specs/regimes/issues/brr.md
  - compliance_mcp/brr/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions brr
requirements: [R1]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:18:23Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Scope, "Out of scope" and the wording follow the text

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-brr/goal.md` and `plans/archive/regaudit-brr/plan.md`.
- `plans/archive/regaudit/reference/audits/brr.md`: the findings BRR-F12, BRR-F13, BRR-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/brr.md` and `specs/regimes/issues/brr.md`.
- The pinned text in `compliance_mcp/brr/pack/sources/`. It is your only regulation text.

## Change

- Name the eight CRC rules in the Scope sentence. Add to "Out of scope" the rate review on request (617.7200(a)-(c)), the disclosures of 617.7135, the duties of the board (617.7305), the duties of the applicant (617.7310(d)(2)) and the other limits of BRR-F13.
- Correct the wording of BRR-F12 items 2, 3 and 8 ("easy to read and understand", the party that gives the copy of part 614 subpart F, "for the purposes of this part").
- Give the loan origination IDs of line 26 a `los` field, or remove the line (BRR-F15 item 5).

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
- The three CRC duties of the issue "Other CRC duties". They are rules now and are not in "Out of scope".
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py brr && PYTHONPATH=tests python3 scripts/trace_spec.py brr --stage spec && python3 plans/archive/regaudit/tools/plan_tool.py check-conventions brr`
Result: each of the three checks printed "ok" (28 requirements). Date: 2026-12-12.

## Resume notes

- BRR-F12 item 2 and 3 in code and catalog (`rules.py`, `input.schema.json`, `brr.yaml`) are for steps m01 and c01.
- The `scope_note` of `regime.yaml` (BRR-F13) is for step a01 and the catalog step.
- BRR-F15 item 5: no `los` field added; the prose line is removed (no file maps the IDs to rules). `compliance_mcp/brr/pack/manifest.yaml` needed no change.
