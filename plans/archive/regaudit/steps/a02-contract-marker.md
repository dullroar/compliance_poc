---
id: a02-contract-marker
status: done
depends_on: [a01-install-checker]
touches:
  - compliance_common/regimes.py
  - compliance_common/templates/catalog.py
  - compliance_mcp/atr/regime.yaml
  - compliance_mcp/auditor/regime.yaml
  - compliance_mcp/brr/regime.yaml
  - compliance_mcp/cev/regime.yaml
  - compliance_mcp/ecoa/regime.yaml
  - compliance_mcp/elig/regime.yaml
  - compliance_mcp/esign/regime.yaml
  - compliance_mcp/fcra/regime.yaml
  - compliance_mcp/fzd/regime.yaml
  - compliance_mcp/hmda/regime.yaml
  - compliance_mcp/hpml/regime.yaml
  - compliance_mcp/hvcre/regime.yaml
  - compliance_mcp/llim/regime.yaml
  - compliance_mcp/mla/regime.yaml
  - compliance_mcp/respa/regime.yaml
  - compliance_mcp/terr/regime.yaml
  - compliance_mcp/trid/regime.yaml
  - compliance_mcp/vmi/regime.yaml
  - compliance_mcp/ybs/regime.yaml
  - tests/test_regime_registry.py
  - tests/test_response_catalog.py
  - docs/regimes.md
lane: none
gate: python3 plans/archive/regaudit/tools/plan_tool.py check-markers 1 && python3 scripts/check_wording.py --all --report && python3 plans/archive/regaudit/tools/plan_tool.py suite
requirements: [R2]
agent: claude
fallback: claude
tier: standard
claimed_by: claude sonnet
claimed_at: "2026-12-12T10:05:41Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Each regime has the marker `narrative_contract`, and the catalog accepts the keys of the tight form

Write for an agent with no chat history.

## Read first

- `plans/archive/regaudit/goal.md`, `plan.md` and `spec.md`.
- `plans/archive/regaudit/reference/formats.md`, parts F2 and "Order of work".
- `compliance_common/regimes.py` and `compliance_common/templates/catalog.py`.
- `scripts/check_wording.py`: how it reads the marker and the catalog.

## Change

- `compliance_common/regimes.py`: the registry file `regime.yaml` gets the required field `narrative_contract` (the integer 1 or 2). Another value is an error.
- Each `compliance_mcp/<key>/regime.yaml`: add `narrative_contract: 1`. Change no other field.
- `compliance_common/templates/catalog.py`: a field entry can have `source`, with a value from the fixed list of part F2. A rule entry can lack `refer`. The loader accepts both forms, because the regime plans change one catalog at a time. Do not check the word limits in the loader: `scripts/check_wording.py` does that.
- Add tests for the new field, for a bad marker value, for a `source` that is not in the list, and for a rule entry with no `refer`.
- `docs/regimes.md`: add the field to the list of the fields of `regime.yaml`, in one sentence.

## Do not change

- A catalog file. The regime plans change them.
- `scripts/check_wording.py`.
- A file outside `touches`. The gate command. A file in `plans/archive/regaudit/acceptance/`, `reference/` or `tools/`.

## Done when

- `python3 plans/archive/regaudit/tools/plan_tool.py check-markers 1` passes.
- The gate passes.

## Record

When the gate passes, write the gate command, the result and the date below this line, and commit. The driver runs the gate again and records the status and the evidence.
If work remains, or a blocker prevents progress, write it under "Resume notes" and commit.

Gate parts, run 2026-12-12 in the worktree:

- `python3 plans/archive/regaudit/tools/plan_tool.py check-markers 1`: exit 0, 19 regimes have the marker.
- `python3 scripts/check_wording.py --all --report`: exit 0 (notes only).
- `python3 plans/archive/regaudit/tools/plan_tool.py suite`: exit 0.

## Resume notes

(none)
