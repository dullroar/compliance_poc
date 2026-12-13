---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/hpml.yaml
  - compliance_mcp/hpml/regime.yaml
  - tests/test_hpml_evaluator.py
  - tests/fixtures/regimes/hpml.json
lane: none
gate: python3 scripts/check_wording.py hpml --marker && PYTHONPATH=tests python3 scripts/trace_spec.py hpml && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T15:51:39Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog and the scope note use the terms of the text and state the real limits

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-hpml/goal.md` and `plans/archive/regaudit-hpml/plan.md`.
- `plans/archive/regaudit/reference/audits/hpml.md`: the findings HPML-F03, HPML-F04, HPML-F05, HPML-F06, HPML-F07, HPML-F08, HPML-F09, HPML-F10, HPML-F11, HPML-F12. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/hpml.yaml` and the catalog tests in `tests/test_hpml_evaluator.py`.

## Change

- Change the `cite` lines to the specification (HPML-F06, HPML-F07), and the requirement sentences of HPML-SPREAD, HPML-APPRAISAL-SECOND and HPML-APPRAISAL (HPML-F09).
- Use "consummation", "consumer", "higher-priced mortgage loan" and "commitment to a person that does not meet the exemption conditions" (HPML-F10). Give `appraisal_copy.not_consummated_determination_date` its own entry.
- Field entries: `appraisal_copy.copies.*` and the new delivery basis (HPML-F03), the required analysis (HPML-F08), `consummation_date` and `review_date` for each rule that reports them, with a `why` that agrees with `who` (HPML-F11). The `action` of HPML-APPRAISAL-SECOND names written source documents (HPML-F04).
- `scope_note` of `compliance_mcp/hpml/regime.yaml` (HPML-F12): the APR, the APOR and each exemption are facts that the review does not verify; it applies the text issued 2026-10-07 to each rate-set date (HPML-F05); no ability to repay, high-cost mortgage status or other disclosures.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/hpml/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py hpml --marker && PYTHONPATH=tests python3 scripts/trace_spec.py hpml && PYTHONPATH=tests python3 -m unittest tests.test_hpml_evaluator`
Result: all three commands exit 0 (74 tests ok). Date: 2026-12-12.

## Resume notes

(none)
