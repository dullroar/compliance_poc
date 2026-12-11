---
id: s05-authorities
status: pending
depends_on: [s04-channels]
touches:
  - specs/regimes/vmi.md
  - specs/regimes/issues/vmi.md
  - compliance_mcp/vmi/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py vmi && PYTHONPATH=tests python3 scripts/trace_spec.py vmi --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Each authority cites the paragraph that it quotes, and the passages with no line get one

Write for an agent with no chat history.

## Read first

- `plans/regaudit-vmi/goal.md` and `plans/regaudit-vmi/plan.md`.
- `plans/regaudit/reference/audits/vmi.md`: the findings VMI-F06, VMI-F07, VMI-F08, VMI-F09, VMI-F17. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/vmi.md` and `specs/regimes/issues/vmi.md`.
- The pinned text in `compliance_mcp/vmi/pack/sources/`. It is your only regulation text.

## Change

- VMI-DISCLOSURE: make the two authorities of 1002.13(c) one. VMI-REQUEST-*: replace (a)(1)(i)(A) and (a)(1)(iii) with one authority that quotes from "(i) Ethnicity and race using either:" to "(iv) Age."; keep (a)(1) and (b).
- VMI-INQUIRY-LIMIT: add authorities for (b)(1), (a)(3) and the stem of (a)(4); remove (b)(2) and the parent (a). The `review_required` outcome names the conditions that the reviewer confirms for each permission.
- VMI-F09: remove the parent authority 12 CFR 1002.13(a) of VMI-COVERAGE, and cite the other one as 12 CFR 1002.5(a)(1).
- Add out-of-scope lines: color, religion and other persons of 1002.5(b), sex-neutral terms of 1002.5(b)(2), the optional answer, and the categories of the form (the class 2 answers).
- Add the sentence of 1002.5(d)(1) about "unmarried" to VMI-MARITAL-TERMS.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- `python3 scripts/check_regime_spec.py vmi` finds each new quote in a pinned file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
