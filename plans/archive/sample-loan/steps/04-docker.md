---
id: 04-docker
status: done
depends_on: [03-page]
touches:
  - plans/sample-loan
lane: docker
agent: operator
gate: test -s plans/sample-loan/records/docker.md && grep -q "^result: pass$" plans/sample-loan/records/docker.md
test_level: full
requirements: [R3]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-19: bash scripts/test_docker.sh at commit 09afd55, after the repair of the auditor row: exit 0, Ran 3241 tests, OK (skipped=16). The gate command: pass."
---

# Run the offline suite in the Docker image with the sample loan

This step needs Docker with Linux containers, Bash and GNU tar. An agent can do it when `docker info` passes. If Docker does not run, the operator does it.

## Change

- Run `bash scripts/test_docker.sh` from the root of the worktree. The image holds each file of the Git index, so it holds `sample_loan.json`, `SAMPLE_LOAN.md` and the two new tests.
- Write `plans/sample-loan/records/docker.md` with these lines and no personal path: `result: pass`, `commit: <short commit>`, `date: <date>`, and the last line of the test report.

## Do not change

- Files outside `touches`. The `gate` command. `Dockerfile` and `scripts/test_docker.sh`.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.

## Resume notes

(none)
