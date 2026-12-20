#!/usr/bin/env python3
"""Run the offline test suite with one process for each test file, some at the same time.

Run me when: you need the full offline suite and do not want to wait for a serial run. The Docker gate uses me.

Each test file gets its own Python process, TMPDIR and COMPLIANCE_LOG_DIR. The output is one report in the form of
`python3 -m unittest -v`, with one summary, because `ids = "unittest-verbose"` in test-levels.toml needs that form.
The run fails if a file fails, stops early or has no test, or if the files together do not hold the same number
of tests as one discovery of the whole folder.

Usage: run_tests.py [-j JOBS] [ROOT]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PATTERN = "test_*.py"
COUNTS = ("failures", "errors", "skipped", "expectedFailures", "unexpectedSuccesses")
LABELS = ("failures", "errors", "skipped", "expected failures", "unexpected successes")
# The tests import from the repository root. `python -c` puts that folder first on the path, and a script would not.
CHILD = """
import json, sys, unittest
pattern, report, result = sys.argv[1:]
with open(report, "w", encoding="utf-8") as stream:
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    done = unittest.main(module=None, argv=["unittest", "discover", "-s", "tests", "-p", pattern, "-v"],
                         testRunner=runner, exit=False)
counts = {name: len(getattr(done.result, name)) for name in %r}
counts.update(found=done.test.countTestCases(), ran=done.result.testsRun, ok=done.result.wasSuccessful())
with open(result, "w", encoding="utf-8") as stream:
    json.dump(counts, stream)
""" % (COUNTS,)
COUNT = ("import unittest; suite = unittest.defaultTestLoader.discover('tests', pattern=%r); "
         "print('\\nfound', suite.countTestCases())" % PATTERN)


def cpus() -> int:
    """Return the CPU count that this process can use."""
    return len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1


def run_file(root: Path, scratch: Path, name: str) -> dict:
    """Run one test file and return its counts, its report and its other output."""
    folder = scratch / name
    (folder / "tmp").mkdir(parents=True)
    env = {**os.environ, "TMPDIR": str(folder / "tmp"), "COMPLIANCE_LOG_DIR": str(folder / "logs")}
    started = time.monotonic()
    done = subprocess.run([sys.executable, "-c", CHILD, name, str(folder / "report"), str(folder / "result")],
                          cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = {"name": name, "seconds": time.monotonic() - started, "problem": "",
           "output": done.stdout.decode("utf-8", "replace"), "found": 0, "ran": 0, "ok": False, **dict.fromkeys(COUNTS, 0)}
    report = folder / "report"
    out["report"] = report.read_text(encoding="utf-8") if report.is_file() else ""
    try:
        out.update(json.loads((folder / "result").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        out["problem"] = f"stopped before the end, exit code {done.returncode}"
    else:
        if not out["found"]:
            out["problem"] = "has no test"
        elif done.returncode:
            out["problem"] = f"exit code {done.returncode} after the tests"
    return out


def count_all(root: Path) -> int:
    """Return the number of tests that one discovery of the whole folder finds, or -1."""
    done = subprocess.run([sys.executable, "-c", COUNT], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    last = done.stdout.decode("utf-8", "replace").split()[-2:]
    return int(last[1]) if done.returncode == 0 and len(last) == 2 and last[0] == "found" else -1


def split_report(text: str) -> tuple[str, str]:
    """Split a unittest report into its result rows and its failure details, without the summary."""
    body = text.rpartition("-" * 70 + "\nRan ")[0] or text
    rows, mark, details = body.partition("=" * 70 + "\n")
    return rows.strip("\n"), (mark + details).strip("\n")


def run(root: Path, jobs: int) -> int:
    names = sorted(path.name for path in (root / "tests").glob(PATTERN))
    if not names:
        print(f"no {PATTERN} in {root / 'tests'}", file=sys.stderr)
        return 1
    started = time.monotonic()
    results = {}
    with tempfile.TemporaryDirectory(prefix="run-tests-") as scratch, ThreadPoolExecutor(jobs) as pool:
        whole = pool.submit(count_all, root)
        # A long file that starts last makes the whole run longer. The size is a fair guess of the time.
        order = sorted(names, key=lambda name: -(root / "tests" / name).stat().st_size)
        for future in as_completed([pool.submit(run_file, root, Path(scratch), name) for name in order]):
            result = future.result()
            results[result["name"]] = result
            state = "ok" if result["ok"] and not result["problem"] else "FAILED"
            print(f"[{len(results)}/{len(names)}] {result['name']} {state} {result['seconds']:.1f}s", file=sys.stderr, flush=True)
        expected = whole.result()
    seconds = time.monotonic() - started
    ordered = [results[name] for name in names]

    problems = [f"{r['name']}: {r['problem']}" for r in ordered if r["problem"]]
    found = sum(r["found"] for r in ordered)
    if expected != found:
        problems.append(f"the files hold {found} tests, but one discovery of the folder finds {expected}")

    parts = [split_report(r["report"]) for r in ordered]
    for rows, _ in parts:
        if rows:
            print(rows)
    for (_, details), r in zip(parts, ordered):
        if details:
            print("\n" + details)
        if r["output"].strip() and (r["problem"] or not r["ok"]):
            print(f"\nOther output of {r['name']}:\n{r['output'].rstrip()}", file=sys.stderr)
    for problem in problems:
        print(f"run_tests: {problem}", file=sys.stderr)

    counts = [f"{label}={total}" for name, label in zip(COUNTS, LABELS) if (total := sum(r[name] for r in ordered))]
    good = not problems and all(r["ok"] for r in ordered)
    print("\n" + "-" * 70)
    print(f"Ran {sum(r['ran'] for r in ordered)} tests in {seconds:.3f}s\n")
    print(("OK" if good else "FAILED") + (f" ({', '.join(counts)})" if counts else ""), flush=True)
    slowest = sorted(ordered, key=lambda r: -r["seconds"])[:5]
    print("slowest files: " + ", ".join(f"{r['name']} {r['seconds']:.0f}s" for r in slowest), file=sys.stderr)
    return 0 if good else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-j", "--jobs", type=int, default=min(cpus(), 8),
                        help="test files to run at the same time (default: the CPU count, at most 8)")
    parser.add_argument("root", nargs="?", type=Path, default=REPO, help="folder that holds tests/ (default: this repository)")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be 1 or more")
    return run(args.root.resolve(), args.jobs)


if __name__ == "__main__":
    sys.exit(main())
