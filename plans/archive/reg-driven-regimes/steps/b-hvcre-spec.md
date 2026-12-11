---
id: b-hvcre-spec
status: done
depends_on: [a07-regime-registry]
touches:
  - specs/regimes/hvcre.md
  - specs/regimes/issues/hvcre.md
lane: none
gate: python3 scripts/check_regime_spec.py hvcre && python3 scripts/trace_spec.py hvcre --stage spec
requirements: [R1, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-09T22:52:09Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Write the regime specification of High volatility commercial real estate (hvcre) from the pinned regulation text

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `compliance_mcp/hvcre/pack/manifest.yaml` and each file in `compliance_mcp/hvcre/pack/sources/`. They are your only regulation text.
- `compliance_mcp/hvcre/rules.py` and the other modules of that folder: the rules of today, with their IDs, outcomes and bases.
- `compliance_common/templates/catalog/hvcre.yaml`: the rule entries of today, with their citations.
- `specs/hvcre.md`, if it exists, for the scope and the words of the domain. It is not a source of regulation text.

## Change

Write the whole specification of the regime in this step.

- `specs/regimes/hvcre.md`: the regime specification, in the format of `method.md`. The prefix is `HVCRE`. Start at `revision: 1`.
  - One requirement for each rule that the evaluator decides. Keep the rule IDs of today, unless the regulation text shows that a rule is wrong.
  - For each regulatory requirement, read the paragraph in the pinned file, and write the citation and the quote from the file. Do not trust the citation in the rule message or in the catalog: check it.
  - A threshold, a policy method or a value of the pack is an institution policy requirement (mark P, or S for a made-up value), with the policy source of the manifest.
  - Pointer for the reader: the loan origination specification has this regime under the IDs AR-19. Put an ID in `los` only where the requirement is about the same rule.
- `specs/regimes/issues/hvcre.md`: one entry for each difference between the regulation text and the code or the catalog (a wrong citation, a wrong basis, a rule with no text in the pinned files, a rule that the text requires and the code lacks). The specification follows the regulation text. The code step repairs the code.

## Do not change

- Code, tests, the template catalog or a pack file. This step writes the specification only.
- A pinned source. If the pinned files lack a text that a rule needs, record the gap in the issue file.

## Done when

- The gate passes.
- Each rule ID that the evaluator tests produce has a requirement, or the issue file names the ID and says why the specification does not have it.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

2026-12-09

- `python3 scripts/check_regime_spec.py hvcre`: exit 0, 9 requirements.
- `python3 scripts/trace_spec.py hvcre --stage spec`: exit 0, 9 requirements traced.
- `python3 scripts/check_context.py`: exit 0.
- No institution policy requirement: each number in `thresholds.yaml` is in a quoted sentence of 12 CFR 628.2.

## Resume notes

(none)
