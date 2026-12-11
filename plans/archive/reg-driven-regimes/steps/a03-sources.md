---
id: a03-sources
status: done
depends_on: [a02-protected-files]
touches:
  - compliance_mcp/atr/pack/*
  - compliance_mcp/respa/pack/*
  - compliance_mcp/mla/pack/*
  - compliance_mcp/fcra/pack/*
  - compliance_mcp/esign/pack/*
  - compliance_mcp/brr/pack/*
  - compliance_mcp/elig/pack/*
  - compliance_mcp/terr/pack/*
  - compliance_mcp/cev/pack/*
  - compliance_mcp/llim/pack/*
  - compliance_mcp/ybs/pack/sources/12-cfr-614-4165.xml
  - plans/reg-driven-regimes/reference/fetched-sources.yaml
lane: none
gate: python3 plans/reg-driven-regimes/tools/plan_tool.py check-sources
requirements: [R1, R6]
agent: operator
claimed_by: operator
claimed_at: "2026-12-09T21:32:03Z"
evidence: gate passed 2026-12-09 (operator step, driver-verified)
---

# The operator fetches the regulation text of the new regimes and pins it

This is an operator step. No agent does it: the loop agents have no web access. The driver runs the gate, which needs no network.

## Operator action

1. On a machine with network access, in the worktree of this step, run:
   `python3 plans/reg-driven-regimes/tools/plan_tool.py fetch-sources`
   It fetches each source that `plans/reg-driven-regimes/reference/regimes.yaml` names: sections of the eCFR (titles 12 and 32) and three sections of the United States Code from govinfo.gov. It writes each file to `compliance_mcp/<key>/pack/sources/`, writes a first `manifest.yaml` (sources only, no rule-pack files) for each new regime, and writes the record `plans/reg-driven-regimes/reference/fetched-sources.yaml`.
2. Read the list that the command prints. Each line is one file and its size.
3. Commit the new files on the branch of this step.

If a source cannot be fetched, the command stops and names it. Do not write a source file by hand. Record the failed source under "Resume notes": the owner decides (a later date, another public source, or a regime less).

## Do not change

- A file of a pack that an evaluator uses. The command changes no existing manifest. For YBS it adds one source file only; step `a05-ybs-source` makes it the source of the pack.

## Done when

- The gate prints `ok   60 pinned source files have the recorded sha256` (the number is smaller if the owner removed a regime).

## Record

The driver records the evidence when the gate passes.

## Resume notes

(none)
