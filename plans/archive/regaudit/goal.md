# Goal: regulation audit

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `regaudit` in this repository. Read `AGENTS.md`, then `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
> Open the step file you were given. Read its "Resume notes" and the history of the worktree. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> Read `plans/archive/regaudit/reference/formats.md` before you change a template, a catalog, a rule message, a prompt or a builder. It is the contract of the tight forms. Its one rule is: point to the regulation, do not explain it.
> The regime specification leads the code. `specs/regimes/<key>.md` says what the evaluator of a regime decides. If a specification is wrong, silent or unclear, write an entry in `specs/regimes/issues/<key>.md` and build the more restrictive reading. Never change a specification to match the code.
> Your only source of regulation text is the pinned source files in `compliance_mcp/<key>/pack/sources/`. You have no web access. Do not use what you remember about a regulation. Do not cite a paragraph that you did not read in a pinned file.
> The audit reports in `plans/archive/regaudit/reference/audits/` are the reading of a model. They are a pointer to the pinned text, not a source. Verify a finding in the pinned text before you act on it.
> The protected checks are `scripts/check_wording.py`, `scripts/check_regime_spec.py`, `scripts/trace_spec.py`, `tests/test_regime_method.py`, the four `tests/test_graph_*.py` files and `tests/test_batch_concurrency.py`. Do not change, skip or delete them. Do not change `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`. If a protected check cannot pass as written, write the exact check and the reason under "Resume notes" and stop. Do not work around it.
> Code decides and models narrate. A model never decides a result, a citation or a quote. Absence of a fact is never compliance.
> Each question of the audit has an answer. `plans/archive/regaudit/reference/owner-decisions.md` holds the decisions of the owner and the suite conventions. `plans/archive/regaudit/reference/regime-decisions.md` holds the answers for each regime, with their basis. Build the answer that your step names. Do not change an answer. If your step needs a decision that neither file holds, build the more restrictive reading, write the question in the issue file of the regime and under "Resume notes", and continue.
> Make no model call and no provider API call. All tests use fakes. Do not set a `RUN_LIVE_*` variable. Do not use a local model. Do not install or upgrade a package. Do not fetch from the network.
> A rule pack, an evaluator, a prompt, `agents.yaml` and the builders are under change control (`YBS_CHANGE_CONTROL.md`). Update the hashes, schemas and regression tests that your change affects in the same step. Do not weaken a test to get a pass. Keep every pack at the status `draft_engineering_review`.
> Run the `gate` command from the repository root, with `PYTHONPATH=tests` in the environment. If it fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, write the gate command, the result and the date under "Record" in the step file, and commit. The driver runs the gate again and records the status and the evidence. Do not write that the step passed.
> If you cannot finish, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, or a tool that the step needs is refused, write the failed check and the necessary decision under "Resume notes". Do not guess.
> Never write secrets, personal data or personal paths in any file. Write code comments and documents in Simplified Technical English.
> Another agent can continue your step. Leave the worktree in a state that the next agent can read: commit often, and keep "Resume notes" current.

## Goal

On 2026-12-11 the owner asked for an audit of each regime of this repository against its regulation: completeness, accuracy of the implementation, and the language of the implementation. The audience is an examiner first. A frontier model (Claude Fable 5.2, high effort) audited the 18 regimes and the cross-regime auditor. No regime passed. The reports are in `reference/audits/`.

The owner also asked why the narratives are long, and asked for both texts of a regime on one printed page. The answer is in `reference/why-so-long.md`: the texts explain the regulation in each finding, and the request to the model carries the full record.

When this plan and its series are done:

1. The examiner text of a regime is one line for each finding. A line says what the record shows and names the paragraph of the regulation. It does not explain the paragraph.
2. The loan-officer text of a regime is a sheet: what to get, what to do, and with whom. Each line gives the reason in a few words.
3. Both texts of a regime fit on one printed page for the sample loan. A regime with more findings than a page can hold says so in one line.
4. A model writes one thing for a regime: a short examiner narrative. Code writes all other text. No request to a model is larger than 60 000 bytes, and no role needs a bound of its own.
5. Each regime follows the findings of its audit: the specification holds what the pinned regulation text says, the evaluator follows the specification, and each changed outcome has a test.
6. The builder agents know the tight forms. Each agent prompt is built again. Each built agent and each builder has the agent version 1.0.0.
7. Testing uses Claude only. No local model is in a test, a live check or a benchmark until the owner says so.
8. Each question that the audit raised has an answer with its basis, and the regime plans build the answers. The owner accepted the defaults of the plan author and gave the open questions to the plan author, who decided them from the regulation text and from trusted sources (2026-12-11). Counsel must confirm each answer.
9. The documents, the traceability file and the specification index are current.

This plan is a loop of loops. Plan `regaudit` holds the shared work. One plan for each regime (`regaudit-<key>`, 19 plans) holds the work of that regime. The opening steps of this plan run first, because they change what each regime plan builds on. Then the regime plans run. Then the closing steps of this plan join the results.

## Done when

- `python3 plans/archive/regaudit/tools/plan_tool.py verify` exits with 0.
- `python3 plans/archive/regaudit/tools/series.py verify` exits with 0.
- `bash scripts/test_docker.sh` exits with 0.
- `python3 scripts/check_context.py` and `python3 scripts/plan_preflight.py plans/archive/regaudit` exit with 0.
- `plans/archive/regaudit/results.md` holds the numbers of a run with a real narrator (`gpt-6-luna`, owner decision 2026-12-13).

## Out of scope

- A legal review. An audit report is the reading of a model, and no lawyer reviewed it. The documents say this plainly.
- A change of an answer that `reference/owner-decisions.md` or `reference/regime-decisions.md` records. A new question gets the more restrictive reading and an issue entry.
- A new regime, a new engine, and a change of the default batch engine.
- Funds pricing, loan servicing and the general ledger (owner, 2026-12-09).
- The loan origination proof of concept (`reg-driven-los-poc`). This plan does not audit it.
- A model call by the loop. Step `z08-live-check` is an operator step.
- A change of a spending rule. The removal of the local model code: only its use in testing stops.

## Launch (operator)

The operator is a person, or Claude Opus with the owner at hand. The workers are Claude Sonnet at medium effort. No other provider and no local model is used.

1. Read `reference/owner-decisions.md` and the memories that the memory index routes to a plan run (`memory/plan-run-lessons.md`, `memory/owner-standing-decisions.md`, `memory/claude-only-testing.md`). The owner approved `spec.md` on 2026-12-11. No question waits for the owner.
2. Start from `master`, which holds the plans.
3. Use the Python environment of the repository (`requirements.txt`, `requirements-langgraph.txt`). Give its `bin` folder in the variable `REGAUDIT_VENV_BIN`. Docker must be available for step `z07-verify`.
4. Start the driver of this plan: `python3 plans/archive/regaudit/tools/series.py parent`. It runs `ralph-looper` for plan `regaudit` with Claude Sonnet, sets `PYTHONPATH=tests`, and removes each `RUN_LIVE_*` variable, each tracing variable and each variable of another provider from the environment.
5. The driver stops at step `a11-pin-sources` with exit code 12. On a machine with network access, run `python3 plans/archive/regaudit/tools/fetch_sources.py fetch` in the plan worktree, as the step says. Commit, and start the driver again.
6. The driver stops at step `m01-series`. Run `python3 plans/archive/regaudit/tools/series.py run --width 3`. It runs the 18 regime plans, three at a time, then the plan of the auditor, and merges each finished plan into the branch `plan/regaudit`. `python3 plans/archive/regaudit/tools/series.py list` shows the state. Start the driver of this plan again when each plan is merged.
7. The driver stops at step `z08-live-check`. It is the one step with model calls: a `gpt-6-luna` narrator through the OpenAI API (owner decision, 2026-12-13: the Anthropic API has no funds), inside the OpenAI spending rules of `AGENTS.md`. Do it as the step says, and start the driver again.
8. After the last step: archive the 20 plan folders, merge the plan branch (`/prit`), and put the tag `v1.0.0` on the merge commit.
