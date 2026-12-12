---
gist: "Read me when: you write, launch, watch or repair a plan that ralph-looper runs in this repository, or a gate fails for a reason that is not the work of the step."
---

# Running a plan in this repository

Findings from the runs of the plans `langgraph-trial` and `reg-driven-regimes` (2026-12-09 to 2026-12-11) and from the writing of plan `regaudit`.

- **`PYTHONPATH=tests`.** Several evaluator tests import `evaluator_contract` by its bare name. A gate that runs `python3 -m unittest tests.test_<key>_evaluator` or `scripts/trace_spec.py` from the repository root fails with an import error without it. Put it in the gate command or in the environment of the driver.
- **Keep the offline suite fast. Do not accept a slow gate.** Until 2026-12-12 the suite took about 35 minutes, and a step that ran it two times took 1 to 2 hours. The cause was not a delay: each evaluator call loaded its rule pack again (YAML, schema checks, source hashes), and the fixture sweeps call the evaluators thousands of times. `compliance_common/pack.py` now keeps each parsed file for each content, and `tests/test_pack_load_speed.py` fails if a change brings the old cost back. `plans/regaudit/tools/plan_tool.py suite` runs the test modules in parallel: about 1.5 minutes. When a gate becomes slow again, profile the slowest test module (`python3 -m cProfile`) and fix the cause in the code, between two steps, with the driver paused.
- **A loop agent has no web access.** It cannot fetch regulation text, and it must not quote from memory. An operator step pins the text before the steps that need it. A step that needs text that is not pinned writes an issue entry and builds the more restrictive reading.
- **Pin first, add to the manifest later.** A file in `compliance_mcp/<key>/pack/sources/` that no manifest names changes nothing. A new source in a manifest changes the hash and the ID of each decision record of that regime, so the step that adds it also repairs the tests that hold a hash.
- **A wildcard in `touches` allows the whole folder before the wildcard.** `tests/*` allows each test file. List exact files when a step must not change the files next to its own.
- **A change of `touches` or `gate` does not reach a step worktree that exists.** After you correct a step file on the plan branch, reset the base, the attempts and the results of that step in the work folder of the driver, or the driver tests the old values.
- **`agent: claude` in a step ignores the `--agent` option of the driver.** A step with no `agent:` key follows the option. For a run with Claude only, set `agent: claude` and `fallback: claude`.
- **An operator step stops the driver with exit code 12.** The driver runs only its gate. Do the work, commit on the plan branch, and start the driver again.
- **Regime work runs in parallel only when a step changes files of one regime.** The shared loan files, the shared tests, `builders/` and `docs/` belong to a join step after the parallel steps. A regime worker records what a shared file needs and does not change it.
- **A generated plan is not edited by hand.** The regime plans of `regaudit` come from `plans/regaudit/reference/regimes/<key>.yaml` and `tools/make_regime_plans.py`. Change the input and run the generator, or the check `--check` fails.
- **A Markdown file with placeholder links fails the link check** of `scripts/check_context.py`. Give a template another extension.
- **Models.** Sonnet at medium effort did each worker step of 76 steps with few repeats. An orchestrator with more reasoning (Opus) read the logs and corrected step files. A 3-billion-parameter local narrator was not good enough for a live check: see [claude-only-testing.md](./claude-only-testing.md).
