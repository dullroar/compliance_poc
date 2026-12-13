---
id: s02-supplement-i
status: done
depends_on: [s01-issues]
touches:
  - specs/regimes/hmda.md
  - specs/regimes/issues/hmda.md
  - compliance_mcp/hmda/pack/manifest.yaml
lane: none
gate: python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec
requirements: [R1]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:08:08Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Supplement I is a pinned source, the exclusions and the limit of four denial reasons quote it, and a fiduciary application needs review

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hmda/goal.md` and `plans/archive/regaudit-hmda/plan.md`.
- `plans/archive/regaudit/reference/audits/hmda.md`: the findings HMDA-F05, HMDA-F06, HMDA-F09, HMDA-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `docs/regimes.md` and `specs/regimes/README.md`: the format of a specification, the marks and the rule "the specification leads".
- `specs/regimes/hmda.md` and `specs/regimes/issues/hmda.md`.
- The pinned text in `compliance_mcp/hmda/pack/sources/`. It is your only regulation text.

## Change

- Raise `revision` to 3. In the Scope, name Supplement I to part 1003 as a pinned source. In "Out of scope", name only the FFIEC Filing Instructions Guide.
- HMDA-EXCL-AGRICULTURAL states both prongs of comment 3(c)(9)-1 (use of the funds, or a dwelling on real property used primarily for agricultural purposes), with that quote, and names the facts. Either prong excludes; a prong not recorded gives `unable_to_determine`.
- HMDA-EXCL-UNIMPROVED-LAND and HMDA-EXCL-TEMPORARY-FINANCING quote comments 3(c)(2)-1, 3(c)(3)-1 and 3(c)(3)-2 (a construction loan that converts to permanent financing is not temporary financing).
- HMDA-LAR-DENIAL-REASON-LIMIT gets the basis `regulatory`, mark V and the authority comment 4(a)(16)-1 with its quote. Update the applied issue "HMDA-LAR-DENIAL-REASON-LIMIT value with no pinned text".
- HMDA-EXCL-FIDUCIARY-CAPACITY - an origination or a purchase gives `applies`; each other action gives `review_required`, not `does_not_apply`. Add the authorities 1003.2(b)(1), 1003.2(e) and comment 3(c)(1)-1 with quotes, and state both readings (structural, with comment 3(c)(11)-1; textual limit of 1003.3(c)(1)).
- With that `review_required`, HMDA-COVERAGE gives `review_required` and the classification is Potentially Covered (status Review Required, result Potential Issue), unless another exclusion applies (Not Covered) or a coverage fact is not recorded (Unable To Determine). The register checks run.

## Rules of this kind of step

- Add or change the issue entry first, then the specification. Raise `revision` by one in the first specification step of this plan only.
- Each regulatory requirement keeps the mark V and a quote of 30 to 1500 characters that is in a pinned file. Quote the sentence that states the duty.
- If the pinned text does not support a change that the audit asks for, do not make it: write the difference in the issue file and under "Resume notes".

## Do not change

- Code, tests, the catalog and the prompt. A later step changes them.
- A requirement that no finding of this step names.
- A file outside `touches`. The gate command.

## Done when

- `check_regime_spec.py hmda` passes, and each new quote is in the pinned Supplement I file or in the pinned 1003.2 file.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_regime_spec.py hmda && PYTHONPATH=tests python3 scripts/trace_spec.py hmda --stage spec`
Result: `ok hmda: 58 requirements` and `ok hmda: 58 requirements traced (stage spec)` on 2026-12-12.
Note: `manifest.yaml` already pins Supplement I (set by the operator), so this step did not change it. The two new quotes of the pinned 1003.2 file and the Supplement I quotes pass the check.

## Resume notes

(none)
