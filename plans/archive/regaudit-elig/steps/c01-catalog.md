---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/elig.yaml
  - compliance_mcp/elig/regime.yaml
  - tests/test_elig_evaluator.py
  - tests/fixtures/regimes/elig.json
lane: none
gate: python3 scripts/check_wording.py elig --marker && PYTHONPATH=tests python3 scripts/trace_spec.py elig && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T22:51:32Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-elig/goal.md` and `plans/archive/regaudit-elig/plan.md`.
- `plans/archive/regaudit/reference/audits/elig.md`: the findings ELIG-F08, ELIG-F09, ELIG-F10, ELIG-F11, ELIG-F12, ELIG-F13, ELIG-F14, ELIG-F15, ELIG-F16, ELIG-F17, ELIG-F19, ELIG-F23. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/elig.yaml` and the catalog tests in `tests/test_elig_evaluator.py`.

## Change

- Each field that two or more rules read gets a `rule` glob that matches each of them (ELIG-F10 item 2). Add the test that each `unable_to_determine` paragraph with a missing fact names it.
- Use the words of the text: F11 (person), F12 ("essentially other than farming", route `refer`), F13, F14 items 1 and 3 to 5, F15, F19 ("not agricultural and not aquatic"), F23 (no "must"), the `why` of `owns_agricultural_land` (F08).
- The `action` of ELIG-COVERAGE names the review of a loan of an other financing institution, of a similar-entity participation and of a title III record of an association (ELIG-F09). The `cite` of ELIG-TOTAL-AGRICULTURAL is "12 CFR 613.3005" once (ELIG-F16).
- The `action` of ELIG-RURAL-HOMEOWNER names the review of a borrower who will move to the financed home. The label of `resides_in_rural_area` says "resides", and `borrower_will_occupy_as_principal_residence` also matches this rule (question 5).
- `compliance_mcp/elig/regime.yaml`: the `scope_note` names the three limits of ELIG-F17, and `title` is the title of the specification (ELIG-F23).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/elig/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py elig --marker && PYTHONPATH=tests python3 scripts/trace_spec.py elig && PYTHONPATH=tests python3 -m unittest tests.test_elig_evaluator`
Result: all three parts pass (wording ok, 23 requirements traced, 74 tests OK). Date: 2026-12-12.

Notes:
- Each `cite` equals the specification, as `trace_spec.py` requires. ELIG-TOTAL-AGRICULTURAL cites "12 CFR 613.3005" once, followed by the 62 FR 4429 authority that the specification holds.
- A glob `rule` that covers rules of more than one family (`ELIG-*`, `ELIG-*-*`) can also match a finding of an unrelated rule of the same record. The loan-officer sheet then lists that rule ID with the fact. A test (`SHARED_FIELDS`) proves that each glob matches every reader.
- The old catalog test `test_the_catalog_text_is_short` read the retired `refer` key. It now checks the tight limits.

## Resume notes

(none)
