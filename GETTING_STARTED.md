# Getting started

The [README](README.md) contains setup, offline checks, CLI and programmatic usage, optional engines and provider notes. Start there and use the [suite guide](docs/suite.md) for the relationship between the two demonstrations.

To run the offline release checks in an installed environment:

```bash
python3 scripts/import_rdd.py --check
python3 scripts/project_rdd.py --check
python3 scripts/check_rdd_coverage.py --poc-report
```

The full release also requires `python3 scripts/check_rdd_coverage.py --strict`; its remaining reconciliation work is recorded in the [plan](plans/rdd-review/steps/11-reconcile.md). No live provider call is required by these commands.
