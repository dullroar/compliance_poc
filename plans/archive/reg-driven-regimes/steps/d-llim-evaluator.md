---
id: d-llim-evaluator
status: done
depends_on: [d-llim-spec, c06-skip-not-applicable]
touches:
  - compliance_mcp/llim/*
  - tests/test_llim_evaluator.py
  - specs/regimes/issues/llim.md
lane: none
gate: python3 scripts/trace_spec.py llim --no-catalog && python3 -m unittest tests.test_llim_evaluator
requirements: [R2, R3, R6]
claimed_by: claude sonnet
claimed_at: "2026-12-10T07:16:48Z"
evidence: gate passed 2026-12-10 (driver-verified)
---

# Build the deterministic evaluator of Lending and leasing limit of a direct lender association (llim)

Write for an agent with no chat history.

## Read first

- `plans/reg-driven-regimes/reference/method.md`, all of it. It has the format of a specification and the rules of the checkers.
- `specs/regimes/llim.md`. It decides. Do not change it.
- One small evaluator as an example: `compliance_mcp/hpml/` (all files), `tests/test_hpml_evaluator.py`, and `tests/evaluator_contract.py`.
- `builders/scaffold.py` (`scaffold_domain`): it writes the standard files of a new evaluator.
- `YBS_CHANGE_CONTROL.md`.

## Change

- `compliance_mcp/llim/`: the evaluator, with the layout of the other regimes.
  - Keep the `sources` of `pack/manifest.yaml` and the files of `pack/sources/` as step `a03-sources` wrote them. Add the rule-pack files: the input schema, the decision-record schema, the pack values (thresholds with an effective date, policy values), and `authorities.yaml` from `python3 scripts/check_regime_spec.py --export llim`. List a policy file as a source of the type `institution_policy` when a requirement names it.
  - `rules.py`: `evaluate_llim(case)`. One rule result for each requirement that the facts reach, with the ID, the basis and an outcome of the requirement. A missing fact gives `unable_to_determine` and an entry in `missing_facts`. It never gives a pass. A loan that the regime does not cover gives the compliance result `Not Applicable`, from the applicability requirements.
  - `adapter.py`: the case comes from the key `llim_case` of the loan payload. `server.py` and `__init__.py` as the scaffold writes them. `regime.yaml` as step `a07-regime-registry` defined it.
- `tests/test_llim_evaluator.py`: the shared contract tests of `tests/evaluator_contract.py`, and for each requirement one test for each outcome. A test states the facts of a case and the expected rule outcome.
- `specs/regimes/issues/llim.md`: an entry for each point where the specification was unclear and you built the more restrictive reading.

## Do not change

- `specs/regimes/llim.md`, a shared module, a shared test, `agents.yaml`. Step `d90-register` adds the regime to the shared lists.
- The template catalog and the prompt (step `d-llim-agent`).

## Done when

- The gate passes: the trace has no finding without the catalog, and the tests of the regime pass.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

- 2026-12-10: `python3 scripts/trace_spec.py llim --no-catalog && python3 -m unittest tests.test_llim_evaluator` with `PYTHONPATH=tests`: exit 0 for both commands (18 requirements traced; the tests of the regime are OK).

## Resume notes

(none)
