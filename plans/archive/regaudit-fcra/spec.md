# Regulation audit of the regime `fcra` - specification and execution agreement

Status: approved (owner, 2026-12-11), with the series as a whole: see `plans/archive/regaudit/spec.md`.

Each rule is marked **documented** (with its source) or **inferred** (the judgement of the author; the owner can change it).

## Goal and exclusions

Bring the regime `fcra` (FCRA adverse action and risk-based pricing notices (15 U.S.C. 1681m, 12 CFR 1022.70 to 1022.75)) in line with the findings of its regulation audit and with the tight forms of `plans/archive/regaudit/reference/formats.md`.

This plan does not change a shared file, does not make a legal review, does not change an answer that `plan.md` records, and makes no model call.

## Requirements

### R1. The specification holds what the pinned regulation text says

- Basis: documented (audit report, findings of the dimensions A and B; `specs/regimes/README.md`).
- Example: a duty of a pinned paragraph has a requirement, an issue entry or a line under "Out of scope".
- Acceptance check: `python3 scripts/check_regime_spec.py fcra` and `PYTHONPATH=tests python3 scripts/trace_spec.py fcra --stage spec`.

### R2. The evaluator follows the specification, and each changed outcome has a test

- Basis: documented (audit report, findings of the dimensions C and E; `docs/design/the-regime-specification-leads-the-evaluator.md`).
- Example: the probe input of an S1 finding gives the outcome that the specification states.
- Acceptance check: `PYTHONPATH=tests python3 scripts/trace_spec.py fcra --no-catalog` and `PYTHONPATH=tests python3 -m unittest tests.test_fcra_evaluator`.

### R3. The wording points to the regulation and does not explain it

- Basis: documented (owner, 2026-12-11: the loan-officer text says what to get and why; the examiner text points to the regulation; both on a printed page; `plans/archive/regaudit/reference/formats.md`, parts F1 and F2).
- Example: a rule message is one sentence of at most 25 words that says what the record shows.
- Acceptance check: `python3 scripts/check_wording.py fcra --marker`.

### R4. The prompt of the agent comes from the specification

- Basis: documented (`builders/agent_builder.md`).
- Example: the prompt names no citation that the specification lacks.
- Acceptance check: `python3 -m builders.build verify-prompts --domain fcra`.

### R5. Each check of the regime passes together

- Basis: inferred.
- Acceptance check: the gate of the last step.

## Constraints and assumptions

- The audit report is the reading of a model. No lawyer reviewed it. (The owner or counsel can confirm a finding.)
- The loop agents have no web access. New regulation text comes only from the operator step of plan `regaudit`.
- Claude only: a Sonnet worker does each agent step. No local model, no OpenAI model (owner, 2026-12-11).

## Domain challenge

The audit report holds the counterexamples: each S1 finding has a probe input and the output of the evaluator. A finding that the report marks "likely" or "a reading for counsel" is *suspicious - explain it*: the default of this plan is the more restrictive reading, and the issue file records the question.

## Delegated authority

- The executor MAY: change the files in the `touches` of its step; add an issue entry; raise the versions of the artifacts that it changes; make no change for a finding that the pinned text does not support, with a record.
- The executor MUST NOT: weaken, skip or delete a protected check; change a file of `plans/archive/regaudit/`; change a shared file; change an answer that `plan.md` records; push, publish or call a model.

## Acceptance and evidence

- Protected checks: `scripts/check_regime_spec.py`, `scripts/trace_spec.py`, `scripts/check_wording.py`, `tests/test_regime_method.py`.
- Combined validation: the gate of the last step. The combined validation of the series is in plan `regaudit`.
- Completion evidence is in the `evidence` field of each step.

## Escalate when

A finding needs a decision that the list in `plan.md` does not hold; a protected check cannot pass as written; a fix needs a shared file to change before the plan can continue.

## Exceptions and retirements

None at the start. When a test changes its expected outcome, the step records which of the four cases of `plans/for-each-plan/spec.md` applies.