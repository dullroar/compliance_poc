---
gist: "Read me when: you write or change the steps of a plan, or the plan check fails in CI."
---

# Plan preflight

The checker finds latent touch overlaps and shared lanes in the plans of this repository.

Run the checker before the first run of a plan and after each change of its steps.

```bash
python3 scripts/plan_preflight.py plans/<plan>
```

CI runs `python3 scripts/plan_preflight.py --all` in the `check` job of the `context` workflow.
This command checks each folder in `plans/` that has `steps/`. It does not check `plans/archive/`.

Exit 0 is a pass. Exit 1 is a conflict. Use `--notes` to show harmless overlaps and shared lanes.
