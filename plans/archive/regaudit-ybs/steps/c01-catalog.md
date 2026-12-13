---
id: c01-catalog
status: done
depends_on: [m01-messages]
touches:
  - compliance_common/templates/catalog/ybs.yaml
  - compliance_mcp/ybs/regime.yaml
  - tests/test_ybs_evaluator.py
  - tests/fixtures/regimes/ybs.json
lane: none
gate: python3 scripts/check_wording.py ybs --marker && PYTHONPATH=tests python3 scripts/trace_spec.py ybs && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator
requirements: [R3]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T20:03:27Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# The catalog entries feed the examiner line and the loan-officer sheet

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit-ybs/goal.md` and `plans/archive/regaudit-ybs/plan.md`.
- `plans/archive/regaudit/reference/audits/ybs.md`: the findings YBS-F02, YBS-F03, YBS-F04, YBS-F05, YBS-F06, YBS-F08, YBS-F09, YBS-F10, YBS-F12, YBS-F15. Each finding gives the regulation words, the place in the repository, the evidence and the fix.
- `plans/archive/regaudit/reference/formats.md`, parts F2, F3 and F4: the catalog and the two forms that it feeds.
- `compliance_common/templates/catalog/ybs.yaml` and the catalog tests in `tests/test_ybs_evaluator.py`.

## Change

- YBS-PERSON-*-PRODUCER: requirement "The YBS program is for farmers, ranchers, and producers or harvesters of aquatic products." with no "only"; the `why` names each group and the owner of agricultural land (YBS-F06).
- Requirements: "Young means 35 years old or younger on the date the loan is originally made" (YBS-F02); Small names the normal annual gross cash farm income under the limit (YBS-F03). The `why` texts name the policy of the institution, not an FCA limit.
- The field entries of `loan_origination_date`, `annual_gross_cash_farm_income`, `closely_held`, `material_ownership_interest` and `primary_obligor_ids` meet part F2 (YBS-F04, YBS-F05). The `action` of YBS-ENTITY-*-ATTRIBUTION covers a missing fact of an attributed person (YBS-F09).
- The field `attribution` matches each entity rule family (YBS-F09). The trust entries use "controlling person" (YBS-F10). Each `cite` follows the specification (YBS-F08).
- `scope_note` of `regime.yaml`: the review does not test program credit or the territory, a classification is not a finding on the program duties, and the definitions follow FCA Bookletter BL-040 (revised 2023) and the FCA FAQ as institution policy (YBS-F12). No paragraph cite.

## Rules of this kind of step

- Bring each entry to part F2. Rule entry: `requirement` at most 25 words, `action` at most 14 words, `who` from the fixed list, `cite` with no repeat, and remove the key `refer`. Field entry: `label` at most 6 words, `source` from the fixed list, `why` at most 14 words that give the reason.
- Keep `basis` and `cite` equal to the specification (`scripts/trace_spec.py` checks them). Keep each `route`: a fact about what the institution did never becomes a request to the customer.
- In `compliance_mcp/ybs/regime.yaml`, set `narrative_contract: 2` and set `examiner_limit` to 60 or less: it is the word limit of one finding line.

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

- 2026-12-12, orchestrator: resolved. The specification now gives the two quotes of FCA FAQ question 4 distinct cites (plan branch commit "distinct cites for the two quotes of FCA FAQ question 4"), and the two catalog cites follow it. The gate passed in this worktree on 2026-12-12: `python3 scripts/check_wording.py ybs --marker && PYTHONPATH=tests python3 scripts/trace_spec.py ybs && PYTHONPATH=tests python3 -m unittest tests.test_ybs_evaluator` (53 tests OK). The notes below are the history of the block.

Work done: the catalog `ybs.yaml` is in the tight form, `regime.yaml` has `narrative_contract: 2`, `examiner_limit: 60` and the new `scope_note`, and `tests/test_ybs_evaluator.py` has the class `YBSCatalogTests`. `check_wording.py ybs --marker` and `tests.test_ybs_evaluator` pass. `tests/fixtures/regimes/ybs.json` is not needed and not created.

Blocked: two protected checks contradict each other for two entries.

- Failing command: `PYTHONPATH=tests python3 scripts/trace_spec.py ybs` (exit 1, first error line: `catalog entry YBS-ENTITY-*-ATTRIBUTION: 'cite' must be 'FCA YBS FAQ, question 4; FCA YBS FAQ, question 4; YBS pilot ...'`). The same error holds for `YBS-ENTITY-*-CLOSELY-HELD`.
- Cause: `specs/regimes/ybs.md` gives the two entries two authorities each with the same cite `FCA YBS FAQ, question 4`. `trace_spec.py` needs the catalog cite to join all authority cites, repeat included. `check_wording.py` (part F2, "`cite` with no repeat") fails a repeat (`cite repeats FCA YBS FAQ, question 4`).
- Fix needed (outside `touches`): in `specs/regimes/ybs.md`, merge the two authorities of each entry, or give each a distinct cite (for example "FCA YBS FAQ, question 4, closely held entities"). Then the catalog cite follows the specification. Only a specification step may change that file.
- Working revision: the last commit of this branch.
- Observed phase: gate
- Saved work: `compliance_common/templates/catalog/ybs.yaml`, `compliance_mcp/ybs/regime.yaml`, `tests/test_ybs_evaluator.py`
- Missing permission or path: `specs/regimes/ybs.md` (outside `touches`)
- Next verification: after the specification cites are distinct, set the two catalog cites to match and run the gate.
