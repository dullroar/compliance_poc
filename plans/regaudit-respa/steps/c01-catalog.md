---
id: c01-catalog
status: pending
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/respa.yaml
  - compliance_mcp/respa/regime.yaml
  - tests/test_respa_evaluator.py
  - tests/fixtures/regimes/respa.json
lane: none
gate: python3 scripts/check_wording.py respa --marker && PYTHONPATH=tests python3 scripts/trace_spec.py respa && PYTHONPATH=tests python3 -m unittest tests.test_respa_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: ""
claimed_at: ""
evidence: ""
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/regaudit-respa/goal.md` and `plans/regaudit-respa/plan.md`.
- `plans/regaudit/reference/audits/respa.md`: the findings RESPA-F14, RESPA-F15, RESPA-F16, RESPA-F18, RESPA-F20, RESPA-F21, RESPA-F24, RESPA-F25. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/respa.yaml` and the catalog tests in `tests/test_respa_evaluator.py`.

## Change

- Bring each `cite` to the specification (RESPA-F14, F15, F16), with no repeat. Today 8 entries repeat a cite (part "Narrative facts").
- RESPA-F18: state the affiliated business conditions as conditions of an exemption, add "within two years of settlement" to RESPA-EXEMPT-VACANT-LAND, and replace "this federal home loan law" with "the federal settlement procedures law (RESPA)".
- RESPA-F18: the `action` of each of the five RESPA-AFBA entries tells the loan officer to give the reviewer each thing of value that the person who refers receives from the provider, because the exemption is lost.
- RESPA-F20 and RESPA-F25: the `scope_note` names the good faith estimate and the facts that the file records (business day, affiliate relationship, kind of payment), and says "after settlement".
- RESPA-F21: add a test that renders the empty case in strict mode. If RESPA-COVERAGE-LENDER still needs more than 115 words, raise `examiner_limit` to the smallest value that fits.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/respa/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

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
