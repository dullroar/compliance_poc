---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/hvcre.yaml
  - compliance_mcp/hvcre/regime.yaml
  - tests/test_hvcre_evaluator.py
  - tests/fixtures/regimes/hvcre.json
lane: none
gate: python3 scripts/check_wording.py hvcre --marker && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:27:05Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog uses the words of the text and routes each fact of the institution to a referral

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hvcre/goal.md` and `plans/archive/regaudit-hvcre/plan.md`.
- `plans/archive/regaudit/reference/audits/hvcre.md`: the findings HVCRE-F04, HVCRE-F05, HVCRE-F06, HVCRE-F07, HVCRE-F08, HVCRE-F09, HVCRE-F13. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/hvcre.yaml` and the catalog tests in `tests/test_hvcre_evaluator.py`.

## Change

- Use the words of paragraph (1) at catalog lines 23, 84-85 and 94-95 (HVCRE-F04), and the conditions of the text at lines 15, 47, 55 and 63 (HVCRE-F06). Line 72 says "the amount for which the loan was originated" (HVCRE-F09).
- Make each `who` agree with its `why` (HVCRE-F05). Add a field entry for `property.cash_flow_sufficient_for_permanent` that covers HVCRE-RECLASSIFIED, HVCRE-RECLASS-CONDITIONS and the two "existing" exclusions, and a label for each property fact (HVCRE-F08).
- Add a rule entry for HVCRE-RECLASS-CONDITIONS and for HVCRE-IMPLEMENTATION (`basis: institution policy`, the FCA page as `cite`), and a field entry for each new fact of this plan. The agricultural sentence says "construction or land development".
- Rewrite the `scope_note` of `compliance_mcp/hvcre/regime.yaml`. It names the facts that the case supplies and the evaluator does not check (HVCRE-F07), and says that the date 2026-01-01 is FCA guidance. Keep the examiner paragraph of HVCRE-EXCL-CAPITAL within `examiner_limit`.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/hvcre/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py hvcre --marker && PYTHONPATH=tests python3 scripts/trace_spec.py hvcre && PYTHONPATH=tests python3 -m unittest tests.test_hvcre_evaluator`. Result: exit 0 (wording ok, 11 requirements traced, 71 tests ok). Date: 2026-12-12.

## Resume notes

(none)
