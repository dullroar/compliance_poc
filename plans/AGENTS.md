# Plans index

<!-- IMMUTABLE HEADER: do not edit the text above the BEGIN marker. -->

This folder holds the plans for agents. Humans read `docs/` instead.

- One plan is one folder: `plans/<plan-name>/`. Copy `for-each-plan/` to start a plan.
- `goal.md` holds the goal and Ralph loop prompt. `plan.md` holds the high-level plan and starts with a `gist` in front matter.
- `spec.md` holds requirements and protected checks. Each file in `steps/` lists the requirement IDs it covers.
- A step is small. A small model or agent can implement, test and verify it alone.
- Run a plan in its own Git worktree and on its own branch. Give each step its own branch and worktree when using Ralph. Never commit to `master`.
- Steps that run at the same time must not touch the same files (see `touches` in the step front matter).
- A plan must survive a stop at any time. Another agent must be able to continue from the files in the repository. Record status and evidence in the step files.
- Keep runtime output, including logs, temporary usage records and locks, outside the repository. Use `~/repo-work/<repo>/<plan>/` on Unix or `%USERPROFILE%\repo-work\<repo>\<plan>\` on Windows. Keep durable spending ledgers at the paths specified in the [root contract](../AGENTS.md#safety).
- Never put PII, secrets or personal paths in a plan.
- Write in Simplified Technical English (ASD-STE100).
- This file is generated. Run `python3 scripts/build_indexes.py` after any change. Do not edit the list below by hand.

Read the list. Open only the plans whose "Read me when" line matches your task.

See [archived plans](./archive/) for completed work and the [legacy template](./archive/legacy-template/spec.md) for the old plan format.

<!-- BEGIN GENERATED INDEX -->

* [for-each-plan/plan.md](./for-each-plan/plan.md)
  Read me when: you want to see the format of a plan. (Template only. Copy this folder to start a plan.)
* [regaudit/plan.md](./regaudit/plan.md)
  Read me when: you run or review the plan that brings each compliance regime in line with its regulation audit of 2026-12-11, makes the examiner text and the loan-officer text of a regime fit on a printed page, and runs one plan for each regime as a series.
* [regaudit-atr/plan.md](./regaudit-atr/plan.md)
  Read me when: you run or review the plan that brings the regime `atr` in line with its regulation audit of 2026-12-11.
* [regaudit-auditor/plan.md](./regaudit-auditor/plan.md)
  Read me when: you run or review the plan that brings the regime `auditor` in line with its regulation audit of 2026-12-11.
* [regaudit-brr/plan.md](./regaudit-brr/plan.md)
  Read me when: you run or review the plan that brings the regime `brr` in line with its regulation audit of 2026-12-11.
* [regaudit-cev/plan.md](./regaudit-cev/plan.md)
  Read me when: you run or review the plan that brings the regime `cev` in line with its regulation audit of 2026-12-11.
* [regaudit-ecoa/plan.md](./regaudit-ecoa/plan.md)
  Read me when: you run or review the plan that brings the regime `ecoa` in line with its regulation audit of 2026-12-11.
* [regaudit-elig/plan.md](./regaudit-elig/plan.md)
  Read me when: you run or review the plan that brings the regime `elig` in line with its regulation audit of 2026-12-11.
* [regaudit-esign/plan.md](./regaudit-esign/plan.md)
  Read me when: you run or review the plan that brings the regime `esign` in line with its regulation audit of 2026-12-11.
* [regaudit-fcra/plan.md](./regaudit-fcra/plan.md)
  Read me when: you run or review the plan that brings the regime `fcra` in line with its regulation audit of 2026-12-11.
* [regaudit-fzd/plan.md](./regaudit-fzd/plan.md)
  Read me when: you run or review the plan that brings the regime `fzd` in line with its regulation audit of 2026-12-11.
* [regaudit-hmda/plan.md](./regaudit-hmda/plan.md)
  Read me when: you run or review the plan that brings the regime `hmda` in line with its regulation audit of 2026-12-11.
* [regaudit-hpml/plan.md](./regaudit-hpml/plan.md)
  Read me when: you run or review the plan that brings the regime `hpml` in line with its regulation audit of 2026-12-11.
* [regaudit-hvcre/plan.md](./regaudit-hvcre/plan.md)
  Read me when: you run or review the plan that brings the regime `hvcre` in line with its regulation audit of 2026-12-11.
* [regaudit-llim/plan.md](./regaudit-llim/plan.md)
  Read me when: you run or review the plan that brings the regime `llim` in line with its regulation audit of 2026-12-11.
* [regaudit-mla/plan.md](./regaudit-mla/plan.md)
  Read me when: you run or review the plan that brings the regime `mla` in line with its regulation audit of 2026-12-11.
* [regaudit-respa/plan.md](./regaudit-respa/plan.md)
  Read me when: you run or review the plan that brings the regime `respa` in line with its regulation audit of 2026-12-11.
* [regaudit-terr/plan.md](./regaudit-terr/plan.md)
  Read me when: you run or review the plan that brings the regime `terr` in line with its regulation audit of 2026-12-11.
* [regaudit-trid/plan.md](./regaudit-trid/plan.md)
  Read me when: you run or review the plan that brings the regime `trid` in line with its regulation audit of 2026-12-11.
* [regaudit-vmi/plan.md](./regaudit-vmi/plan.md)
  Read me when: you run or review the plan that brings the regime `vmi` in line with its regulation audit of 2026-12-11.
* [regaudit-ybs/plan.md](./regaudit-ybs/plan.md)
  Read me when: you run or review the plan that brings the regime `ybs` in line with its regulation audit of 2026-12-11.

<!-- END GENERATED INDEX -->
