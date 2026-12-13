---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/cev.yaml
  - compliance_mcp/cev/regime.yaml
  - tests/test_cev_evaluator.py
  - tests/fixtures/regimes/cev.json
lane: none
gate: python3 scripts/check_wording.py cev --marker && PYTHONPATH=tests python3 scripts/trace_spec.py cev && PYTHONPATH=tests python3 -m unittest tests.test_cev_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-13T00:07:06Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-cev/goal.md` and `plans/archive/regaudit-cev/plan.md`.
- `plans/archive/regaudit/reference/audits/cev.md`: the findings CEV-F01, CEV-F02, CEV-F04, CEV-F05, CEV-F07, CEV-F08, CEV-F09, CEV-F10, CEV-F11. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/cev.yaml` and the catalog tests in `tests/test_cev_evaluator.py`.

## Change

- Each `cite` follows the specification: "614.4260(c)(5)", no repeated cite for CEV-EXCEPTION-DOCUMENTED and CEV-FEE-APPRAISER-ENGAGEMENT, and 614.4260(a) and 614.4267(b) for CEV-EVALUATOR-QUALIFIED (CEV-F07, CEV-F04).
- CEV-APPRAISAL-REQUIRED and CEV-APPRAISER-CERTIFIED use the terms "real estate-related financial transaction" and "transaction value". CEV-OFFICER-ROLE has no "only" and names its property classes (CEV-F08, CEV-F01).
- CEV-PERSONAL-CONTENT says that the institution reads quality, condition and date as always necessary (CEV-F09). The `why` of `transaction_value` fits the lease case (CEV-F05).
- The field `lien_taken_in_abundance_of_caution` is a fact of the collateral item, and the `why` of `business_loan` names the business purpose of the credit (CEV-F02, CEV-F11).
- The `scope_note` of `compliance_mcp/cev/regime.yaml` is one sentence that parses. It names the FCA-required appraisal, the credential and USPAP checks, the loan-to-value limit, and that the evaluator does not read a report (CEV-F10).

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/cev/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

## Do not change

- The evaluator and the specification.
- A shared test or a shared loan file.
- A file outside `touches`. The gate command.

## Done when

- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate: `python3 scripts/check_wording.py cev --marker` ok, `scripts/trace_spec.py cev` ok (24 requirements), `tests.test_cev_evaluator` ok (77 tests). Date: 2026-12-12.

## Resume notes

(none)
