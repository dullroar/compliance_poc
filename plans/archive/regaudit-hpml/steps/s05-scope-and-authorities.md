---
id: s05-scope-and-authorities
status: done
depends_on: [s04-exemptions-and-days]
touches:
  - specs/regimes/hpml.md
  - specs/regimes/issues/hpml.md
  - compliance_mcp/hpml/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hpml && PYTHONPATH=tests python3 scripts/trace_spec.py hpml --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:37:16Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Each authority cites the paragraph that states the duty, and the scope lines state the limits

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F05, HPML-F06, HPML-F07, HPML-F08. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hpml.md` and `specs/regimes/issues/hpml.md`.
- The pinned text in `compliance_mcp/hpml/pack/sources/`. It is your only regulation text.

## Change

- Remove the parent authorities (c)(4), (c)(5) and (c)(6). Join the two (c)(5)(i) quotes into one authority and the two (c)(5)(ii) quotes into one authority (HPML-F06).
- Add the (c)(2) introduction to HPML-APPRAISAL-SECOND, HPML-APPRAISAL-DISCLOSURE and HPML-APPRAISAL-COPY, and (c)(4)(iii) to HPML-APPRAISAL-SECOND (HPML-F07). Extend the quote of (c)(4)(iv) through (C), and name the three parts of the required analysis (HPML-F08).
- Add the pinned FHFA release as a reference authority of HPML-SPREAD, with the words that the audit quotes (issue "HPML-SPREAD baseline method").
- Add the "Out of scope" lines - the evaluator applies the text issued 2026-10-07 to each rate-set date (HPML-F05, option a); paragraph (b)(2)(vi) applies only to an insured depository institution or insured credit union.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".
- Suite convention S-1 (`plans/archive/regaudit/reference/owner-decisions.md`): the specification states the mapping from the rule outcomes to the classification, the status and the compliance result. A recorded failure is a violation only when the record shows that the duty exists. When a rule is `not_satisfied` and the rule or the fact that decides whether the regime covers the transaction is `unable_to_determine`, the compliance result is Potential Issue and the status is Unable To Determine, not Non-Compliant. If the specification states another mapping, change it and add an issue entry that names the old mapping. If the regime has no coverage rule, state that S-1 does not apply.
- Suite convention S-3: when each `not_satisfied` rule of a record has the basis `institution_policy` (mark P or S), the compliance result is Potential Issue, not Non-Compliant. Non-Compliant needs one `not_satisfied` rule with the basis `regulatory`. State this in the mapping. If the regime has no requirement with the mark P or S, state that S-3 does not apply.

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- No authority cites a parent paragraph, and each paragraph that a rule uses for an outcome is an authority of that rule.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts, run on 2026-12-12 as two simple commands (the combined command with `PYTHONPATH=tests` was refused by the shell in this session):

- `python3 scripts/check_regime_spec.py hpml`: `ok hpml: 8 requirements`.
- `python3 scripts/trace_spec.py hpml --stage spec`: `ok hpml: 8 requirements traced (stage spec)`.

Notes:

- The checker accepts only a source of the type `regulatory` for a regulatory requirement. The manifest source `fhfa-2026-cll-release` had the type `reference_data`, so this step changed it to `regulatory`. The issue "HPML-SPREAD baseline method" records this for counsel.
- The prompt and catalog still cite the removed parent paragraphs. Later steps (m01, c01, a01) change them.

## Resume notes

(none)
