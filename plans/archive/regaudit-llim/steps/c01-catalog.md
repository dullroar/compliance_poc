---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/llim.yaml
  - compliance_mcp/llim/regime.yaml
  - tests/test_llim_evaluator.py
  - tests/fixtures/regimes/llim.json
lane: none
gate: python3 scripts/check_wording.py llim --marker && PYTHONPATH=tests python3 scripts/trace_spec.py llim && PYTHONPATH=tests python3 -m unittest tests.test_llim_evaluator
requirements: [R3]
tier: standard
claimed_by: codex cli-default
claimed_at: "2026-12-13T04:41:53Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries carry the definitions and the scope note states the real limits

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-llim/goal.md` and `plans/archive/regaudit-llim/plan.md`.
- `plans/archive/regaudit/reference/audits/llim.md`: the findings LLIM-F08, LLIM-F10, LLIM-F11, LLIM-F12, LLIM-F13, LLIM-F14. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/llim.yaml` and the catalog tests in `tests/test_llim_evaluator.py`.

## Change

- Put the test of each defined term in the `why` of its field (LLIM-F13), and the items of the definitions of loan and commitment in the `why` of `borrower_loans` and `undisbursed_commitment` (LLIM-F10).
- Add field entries for the new facts of the evaluator steps, and the rule entry of LLIM-TRANSITION-COMMITMENT with its five fields (LLIM-F08), if an earlier step did not add them.
- Add to the `scope_note` of `compliance_mcp/llim/regime.yaml`: the review applies the transition rule only to a recorded commitment made before the 15 percent limit started, keeps each old loan in the total, and does not test a limit of the institution's own policy (LLIM-F08, LLIM-F14).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/llim/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

## Resume notes

(none)
