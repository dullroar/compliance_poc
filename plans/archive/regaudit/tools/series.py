#!/usr/bin/env python3
"""Run the regime plans of plan regaudit as a series: one plan loop that drives the other plan loops.

Run me when: you are the operator of plan regaudit (parent, run, list, merge), or a gate calls me (verify, stamp).

  series.py parent                  OPERATOR: run the driver of plan regaudit itself (the opening steps, then the closing steps).
                                    Exit code 12: an operator step waits (a11-pin-sources, m01-series or z08-live-check)
  series.py list                    each regime plan: its branch, its steps that are done, and if it is merged
  series.py run [--width N] [PLAN ...]
                                    OPERATOR: for each regime plan that is not merged, make its branch from the plan branch of
                                    regaudit, run its loop with ralph-looper and Claude, and merge the result into the plan branch
                                    of regaudit. N plans run at the same time (default 1). Start it again at any time.
  series.py merge PLAN              OPERATOR: merge one finished regime plan (when `run` stopped before the merge)
  series.py verify                  the gate of step m01-series: in this tree, each plan of series.tsv has each step done
  series.py stamp PLAN              the run command of the last step of a regime plan: write its record file

How it works. The driver of plan regaudit stops at the operator step m01-series (exit code 12). `run` then starts one driver for
each regime plan. A regime plan has its own branch (plan/regaudit-<key>), which starts at the head of plan/regaudit, so it has the
shared code of the opening steps. A regime plan changes only the files of its regime, so the merges do not conflict. After the last
merge, start the driver of plan regaudit again: the gate of m01-series passes and the closing steps run.

Environment of `run`: RALPH_LOOPER (the folder of the ralph-looper clone; default: a folder `ralph-looper` next to this repository),
RALPH_WORK (as for ralph-looper), REGAUDIT_VENV_BIN (optional: a folder to put first on PATH, with the python3 of the run environment),
REGAUDIT_MODEL (default claude-sonnet-5-5), REGAUDIT_EFFORT (default medium), REGAUDIT_AGENT (the first agent, default claude).
On a usage limit the driver stops (--on-limit handoff) and the other agent (claude or codex) continues (owner, 2026-12-12). No local model.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

PLAN = Path(__file__).resolve().parent.parent
ROOT = next(p for p in PLAN.parents if (p / "compliance_mcp").is_dir())  # plans/<plan> or plans/archive/<plan>
PARENT = "regaudit"
STATUS = re.compile(r"^status:\s*(\S+)\s*$", re.M)
LAUNCH = r'''
set -u
. "$RL/lib/agents.sh"
export AGENT_CMD_CLAUDE="$(agent_cmd claude) --model $REGAUDIT_MODEL --effort $REGAUDIT_EFFORT"
exec "$RL/ralph-looper" --repo "$REPO" --plan "$CHILD" --agent "$REGAUDIT_AGENT" --on-limit handoff
'''


def git(*args: str, cwd: Path | None = None, check: bool = True) -> str:
    done = subprocess.run(["git", "-C", str(cwd or main_repo()), *args], capture_output=True, text=True)
    if check and done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout.strip()


def main_repo() -> Path:
    """The main clone, also when this file is in a worktree."""
    common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()
    return Path(common).parent


def series_rows(text: str) -> list[tuple[str, str]]:
    """(plan, key) of each row, stage 1 first."""
    return [(plan, key) for plan, key, _ in staged_rows(text)]


def staged_rows(text: str) -> list[tuple[str, str, int]]:
    rows = [line.split("\t") for line in text.splitlines() if line.strip() and not line.startswith("#")]
    return sorted(((row[0], row[1], int(row[2])) for row in rows[1:]), key=lambda row: row[2])


def branch_exists(branch: str) -> bool:
    return subprocess.run(["git", "-C", str(main_repo()), "rev-parse", "-q", "--verify", f"refs/heads/{branch}"], capture_output=True).returncode == 0


def steps_on(branch: str, plan: str) -> dict[str, str]:
    """Step ID -> status, as committed on a branch."""
    names = git("ls-tree", "--name-only", f"{branch}:plans/{plan}/steps/", check=False).split()
    out = {}
    for name in names:
        if name.endswith(".md"):
            found = STATUS.search(git("show", f"{branch}:plans/{plan}/steps/{name}"))
            out[name[:-3]] = found.group(1) if found else "?"
    return out


def merged(plan: str) -> bool:
    child = f"plan/{plan}"
    if not branch_exists(child):
        return False
    is_ancestor = subprocess.run(["git", "-C", str(main_repo()), "merge-base", "--is-ancestor", child, f"plan/{PARENT}"]).returncode == 0
    steps = steps_on(f"plan/{PARENT}", plan)
    return is_ancestor and bool(steps) and all(s == "done" for s in steps.values())


def plans_of_parent() -> list[tuple[str, str]]:
    if not branch_exists(f"plan/{PARENT}"):
        raise RuntimeError(f"the branch plan/{PARENT} does not exist. Start the driver of plan {PARENT} first (series.py parent); it makes the branch.")
    return series_rows(git("show", f"plan/{PARENT}:plans/{PARENT}/series.tsv"))


def work_dir(plan: str) -> Path:
    return Path(os.environ.get("RALPH_WORK") or Path.home() / "repo-work") / main_repo().name / plan


def cmd_list() -> int:
    for plan, key in plans_of_parent():
        child = f"plan/{plan}"
        steps = steps_on(child if branch_exists(child) else f"plan/{PARENT}", plan)
        done = sum(s == "done" for s in steps.values())
        state = "merged" if merged(plan) else ("branch" if branch_exists(child) else "not started")
        print(f"{plan}\t{done}/{len(steps)} steps done\t{state}")
    return 0


MERGE_LOCK = threading.Lock()


def merge(plan: str) -> bool:
    child, tree = f"plan/{plan}", work_dir(PARENT) / "worktrees" / "_plan"
    steps = steps_on(child, plan)
    if not steps or any(s != "done" for s in steps.values()):
        print(f"series: {plan}: not merged, {sum(s != 'done' for s in steps.values())} steps are not done on {child}", file=sys.stderr)
        return False
    with MERGE_LOCK:
        if merged(plan):
            return True
        if not tree.is_dir():
            raise RuntimeError(f"the plan worktree of {PARENT} is not at {tree}. Start the driver of plan {PARENT} one time; it makes the worktree.")
        if git("status", "--porcelain", cwd=tree):
            raise RuntimeError(f"the plan worktree {tree} has changes that are not committed. Is the driver of plan {PARENT} running? Stop it first.")
        done = subprocess.run(["git", "-C", str(tree), "merge", "--no-ff", "-m", f"Merge {child} into plan/{PARENT}", child], capture_output=True, text=True)
        if done.returncode != 0:
            subprocess.run(["git", "-C", str(tree), "merge", "--abort"], capture_output=True)
            print(f"series: {plan}: MERGE CONFLICT, merge stopped and undone. A regime plan changed a file that it does not own:\n{done.stdout}{done.stderr}", file=sys.stderr)
            return False
    print(f"series: {plan}: merged into plan/{PARENT}")
    return True


def launch_env(plan: str) -> dict[str, str]:
    """The environment of one driver: plan agents Claude or Codex, no live test, no tracing, and the test helpers on the Python path."""
    looper = Path(os.environ.get("RALPH_LOOPER") or main_repo().parent / "ralph-looper")
    if not (looper / "ralph-looper").is_file():
        raise RuntimeError("ralph-looper is not found. Set RALPH_LOOPER to the folder of its clone.")
    env = {k: v for k, v in os.environ.items() if not re.match(r"(RUN_LIVE_|LANGSMITH_|LANGCHAIN_|AGENT_CMD|CLAUDECODE|CLAUDE_CODE_ENTRYPOINT|OPENAI_|OLLAMA_)", k)}
    env.update(RL=str(looper), REPO=str(main_repo()), CHILD=plan, PYTHONPATH="tests", REPOS_ROOT=str(main_repo().parent),
               REGAUDIT_MODEL=os.environ.get("REGAUDIT_MODEL", "claude-sonnet-5-5"), REGAUDIT_EFFORT=os.environ.get("REGAUDIT_EFFORT", "medium"),
               MAX_STEP_USD=os.environ.get("MAX_STEP_USD", "40"))
    if os.environ.get("REGAUDIT_VENV_BIN"):
        env["PATH"] = os.environ["REGAUDIT_VENV_BIN"] + os.pathsep + env["PATH"]
    return env


AGENTS = ("claude", "codex")      # owner, 2026-12-12: the plan is model-neutral; on a usage limit the other agent continues
LIMIT = 75                         # ralph-looper exit code: usage limit, with --on-limit handoff


def drive(plan: str, out=None) -> int:
    """Run the driver of one plan. On a usage limit, start it again with the other agent. When both agents are limited one after
    the other, wait (LIMIT_WAIT_SECS, default 900) and try again."""
    agent, limited = os.environ.get("REGAUDIT_AGENT", "claude"), 0
    while True:
        env = launch_env(plan)
        env["REGAUDIT_AGENT"] = agent
        code = subprocess.run(["bash", "-c", LAUNCH], env=env, stdout=out, stderr=subprocess.STDOUT if out else None, stdin=subprocess.DEVNULL).returncode
        if code != LIMIT:
            return code
        limited += 1
        other = AGENTS[(AGENTS.index(agent) + 1) % len(AGENTS)] if agent in AGENTS else "claude"
        print(f"series: {plan}: {agent} hit a usage limit; {other} continues", flush=True)
        if limited % 2 == 0:
            wait = int(os.environ.get("LIMIT_WAIT_SECS", "900"))
            print(f"series: {plan}: each agent hit a usage limit; waiting {wait} s", flush=True)
            time.sleep(wait)
        agent = other


def cmd_parent() -> int:
    """Run the driver of plan regaudit in this terminal, with the same environment as the regime plans."""
    return drive(PARENT)


def run_one(plan: str) -> tuple[str, int]:
    child = f"plan/{plan}"
    if merged(plan):
        return plan, 0
    if not branch_exists(child):
        git("branch", child, f"plan/{PARENT}")
    steps = steps_on(child, plan)
    code = 0
    if any(s != "done" for s in steps.values()):
        log = work_dir(plan)
        log.mkdir(parents=True, exist_ok=True)
        print(f"series: {plan}: driver starts (log: the work folder of the plan, file series.out)", flush=True)
        with (log / "series.out").open("a") as out:
            code = drive(plan, out)
        print(f"series: {plan}: driver ended with exit code {code}", flush=True)
    if code == 0 and not merge(plan):
        code = 11
    return plan, code


def cmd_run(width: int, only: list[str]) -> int:
    opening = {step: state for step, state in steps_on(f"plan/{PARENT}", PARENT).items() if step.startswith("a")}
    not_done = sorted(step for step, state in opening.items() if state != "done")
    if not opening or not_done:
        raise RuntimeError(f"the opening steps of plan {PARENT} are not done on plan/{PARENT}: {', '.join(not_done) or 'no step file'}. The series starts after them.")
    staged = staged_rows(git("show", f"plan/{PARENT}:plans/{PARENT}/series.tsv"))
    unknown = sorted(set(only) - {plan for plan, _, _ in staged})
    if unknown:
        raise RuntimeError(f"not a plan of the series: {', '.join(unknown)}")
    results: list[tuple[str, int]] = []
    for stage in sorted({stage for _, _, stage in staged}):
        if any(code != 0 for _, code in results):
            print(f"series: stage {stage} does not start: a plan of an earlier stage is open")
            break
        earlier = [plan for plan, _, s in staged if s < stage and not merged(plan)]
        if earlier:
            print(f"series: stage {stage} does not start: not merged yet: {', '.join(earlier)}")
            results += [(plan, 11) for plan, _, s in staged if s == stage and (not only or plan in only)]
            break
        plans = [plan for plan, _, s in staged if s == stage and (not only or plan in only)]
        with ThreadPoolExecutor(max_workers=max(1, width)) as pool:
            results += list(pool.map(run_one, plans))
    for plan, code in results:
        print(f"{'ok  ' if code == 0 else 'OPEN'} {plan}" + ("" if code == 0 else f" (exit code {code}: 10 stopped early, 11 blocked or not merged, 12 waits for the operator, 75 usage limit)"))
    open_plans = [plan for plan, code in results if code != 0]
    if not open_plans:
        print(f"series: each plan is merged. Start the driver of plan {PARENT} again: the gate of m01-series passes now.")
    return 0 if not open_plans else 10


def cmd_verify() -> int:
    """Read this tree, not a branch: the driver runs the gate in a worktree of the plan branch."""
    rows = series_rows((PLAN / "series.tsv").read_text(encoding="utf-8"))
    bad = 0
    for plan, _ in rows:
        files = sorted((ROOT / "plans" / plan / "steps").glob("*.md"))
        states = [(STATUS.search(f.read_text(encoding="utf-8")) or [None, "?"])[1] for f in files]
        open_steps = [f.stem for f, s in zip(files, states) if s != "done"]
        if not files or open_steps:
            bad += 1
            print(f"FAIL {plan}: {len(open_steps)} of {len(files)} steps are not done here ({', '.join(open_steps[:4])}{' ...' if len(open_steps) > 4 else ''})", file=sys.stderr)
    if bad:
        print(f"FAIL {bad} of {len(rows)} regime plans are not done and merged. The operator runs: python3 plans/{PARENT}/tools/series.py run", file=sys.stderr)
        return 1
    print(f"ok   {len(rows)} regime plans: each step is done")
    return 0


def cmd_stamp(plan: str) -> int:
    if not re.fullmatch(rf"{PARENT}-[a-z]+", plan) or not (ROOT / "plans" / plan / "steps").is_dir():
        print(f"FAIL {plan!r} is not a regime plan of the series", file=sys.stderr)
        return 1
    path = ROOT / "plans" / plan / "records" / "verify.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"The checks of this plan ran on {date.today().isoformat()}. The gate of the last step holds the commands, and the step file holds the evidence.\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("parent")
    run = sub.add_parser("run")
    run.add_argument("--width", type=int, default=1)
    run.add_argument("plans", nargs="*")
    sub.add_parser("merge").add_argument("plan")
    sub.add_parser("verify")
    sub.add_parser("stamp").add_argument("plan")
    args = parser.parse_args(argv)
    try:
        if args.command == "list":
            return cmd_list()
        if args.command == "parent":
            return cmd_parent()
        if args.command == "run":
            return cmd_run(args.width, args.plans)
        if args.command == "merge":
            return 0 if merge(args.plan) else 11
        if args.command == "verify":
            return cmd_verify()
        return cmd_stamp(args.plan)
    except RuntimeError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
