# Scripts index

<!-- IMMUTABLE HEADER: do not edit the text above the BEGIN marker. -->

This folder holds deterministic scripts for agents and CI: run, test, debug and build. CI scripts start here.

- Each new script starts with a comment block that has a line `Run me when: <situation>` in its first 25 lines.
- Scripts must give the same result for the same input. Print clear errors and use exit code 0 only for success.
- Do not put secrets or personal paths in a script, because Git tracks scripts. Read them from the environment.
- This file is generated. Run `python3 scripts/build_indexes.py` after any change. Do not edit the list below by hand.

Read the list. Run only the scripts whose "Run me when" line matches your task.

See [the scripts guide](./README.md) for the project spending tools and their usage rules.

<!-- BEGIN GENERATED INDEX -->

* [anthropic_cost_estimator.py](./anthropic_cost_estimator.py)
  Run me when: you plan an Anthropic API call and must estimate or reserve its cost.
* [build_context_indexes.py](./build_context_indexes.py)
  Run me when: you update generated indexes with the old command name.
* [build_indexes.py](./build_indexes.py)
  Run me when: I added, renamed, deleted or changed the gist of a memory, a plan or a script, and before every pull request.
* [check_context.py](./check_context.py)
  Run me when: I changed any context file, and before every pull request.
* [check_links.py](./check_links.py)
  Run me when: I changed or moved any Markdown file, and before every pull request.
* [check_plan.py](./check_plan.py)
  Run me when: you create or change a plan or step, and before a plan loop starts.
* [check_rdd_coverage.py](./check_rdd_coverage.py)
  Run me when: checking the Foundation candidate and duty inventories.
* [check_rdd_demo_domains.py](./check_rdd_demo_domains.py)
  Run me when: replaying released synthetic domain cases and scoped auditor probes offline.
* [check_rdd_docs.py](./check_rdd_docs.py)
  Run me when: checking the release's business directory and setup links.
* [check_rdd_issues.py](./check_rdd_issues.py)
  Run me when: checking the frozen issue accounting for the joined proof.
* [check_regime_spec.py](./check_regime_spec.py)
  Run me when: you wrote or changed a file in specs/regimes/, a pinned source of a rule pack, or a pack file `authorities.yaml`.
* [check_wording.py](./check_wording.py)
  Run me when: you changed a rule message of an evaluator or an entry of a template catalog file.
* [collect_rdd_acceptance.py](./collect_rdd_acceptance.py)
  Run me when: collecting pinned LOS acceptance-reference evidence offline.
* [controls-requirements.txt](./controls-requirements.txt)
  Run me when: I install or upgrade the pinned deterministic-controls library (the check_context.py shim reads this pin).
* [ctx_common.py](./ctx_common.py)
  Run me when: you edit a context script that uses file discovery or front matter.
* [fzd_amount_reconstruction.py](./fzd_amount_reconstruction.py)
  Run me when: you need to reproduce the separate building and contents amount check.
* [import_rdd.py](./import_rdd.py)
  Run me when: installing or checking a trusted offline RDD Foundation release.
* [install_hooks.sh](./install_hooks.sh)
  Run me when: I cloned a repository, or the hooks are missing (check with --check).
* [openai_cost_estimator.py](./openai_cost_estimator.py)
  Run me when: you plan an OpenAI API call and must check its cost against the budget.
* [plan_preflight.py](./plan_preflight.py)
  Run me when: I wrote or changed a plan, before its first run, and in CI.
* [prit-01-check.sh](./prit-01-check.sh)
  Run me when: the user says "PR it" or runs /prit, as the first step, and again after you commit, discard or stash.
* [prit-02-push.sh](./prit-02-push.sh)
  Run me when: step 1 of /prit reported a clean tree, and the branch is not on the remote or has new commits.
* [prit-03-open-pr.sh](./prit-03-open-pr.sh)
  Run me when: step 2 of /prit pushed the branch, and you have a PR title and a PR body file.
* [prit-04-merge.sh](./prit-04-merge.sh)
  Run me when: step 3 of /prit opened or found the PR, and the user wants it merged.
* [prit-05-cleanup.sh](./prit-05-cleanup.sh)
  Run me when: step 4 of /prit merged the PR, or the user asks to remove obsolete branches.
* [prit-lib.sh](./prit-lib.sh)
  Run me when: never directly. The prit-*.sh scripts source it.
* [project_rdd.py](./project_rdd.py)
  Run me when: you install or check the Foundation release's native pack values.
* [rdd_acceptance_evidence.py](./rdd_acceptance_evidence.py)
  Run me when: validating pinned LOS acceptance-reference execution evidence.
* [rdd_acceptance_pytest_plugin.py](./rdd_acceptance_pytest_plugin.py)
  Run me when: collecting exact LOS acceptance markers during a pinned pytest run.
* [rdd_candidate_context.py](./rdd_candidate_context.py)
  Run me when: reviewing exact Python candidate identities and their source contexts.
* [run_tests.py](./run_tests.py)
  Run me when: you need the full offline suite and do not want to wait for a serial run. The Docker gate uses me.
* [scan_context_secrets.py](./scan_context_secrets.py)
  Run me when: you run the context secret scan with the old command name.
* [scan_secrets.py](./scan_secrets.py)
  Run me when: I changed AGENTS.md, CLAUDE.md, docs/, memory/ or plans/, and before every pull request.
* [secret_guard.py](./secret_guard.py)
  Run me when: before a commit or a push (the hooks do it), in CI, before a merge, or to audit a repository for secrets.
* [test_docker.sh](./test_docker.sh)
  Run me when: you need to run the offline compliance and context checks in Docker.
* [trace_spec.py](./trace_spec.py)
  Run me when: you changed a regime specification, an evaluator, an evaluator test or a template catalog file.

<!-- END GENERATED INDEX -->
