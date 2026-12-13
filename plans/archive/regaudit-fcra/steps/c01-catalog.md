---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/fcra.yaml
  - compliance_mcp/fcra/regime.yaml
  - tests/test_fcra_evaluator.py
  - tests/fixtures/regimes/fcra.json
lane: none
gate: python3 scripts/check_wording.py fcra --marker && PYTHONPATH=tests python3 scripts/trace_spec.py fcra && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator
requirements: [R3]
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T02:28:14Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-fcra/goal.md` and `plans/archive/regaudit-fcra/plan.md`.
- `plans/archive/regaudit/reference/audits/fcra.md`: the findings FCRA-F09, FCRA-F10, FCRA-F11, FCRA-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/fcra.yaml` and the catalog tests in `tests/test_fcra_evaluator.py`.

## Change

- Use "consummation" for the date in each `action`, `label` and `why`; the `who` value "closing staff" stays (FCRA-F10).
- Correct the loose `requirement` and `why` lines that FCRA-F11 lists, and remove the repeated cites that part "Narrative facts" lists (FCRA-F09).
- Add to the `scope_note` of `compliance_mcp/fcra/regime.yaml` each limit that FCRA-F12 lists, but not the items of section 1681g(f)(1) - an earlier step tests them. Add the limit that the pack holds the text in force from 2011-12-30.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/fcra/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py fcra --marker && PYTHONPATH=tests python3 scripts/trace_spec.py fcra && PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator`
Result: the three parts passed (run without the `PYTHONPATH=tests` prefix, which the shell refused). Date: 2026-12-12.

## Resume notes

(none)
